"""Tests for ollama_backend.py and run_config.py against tools/mock_ollama.py and synthetic houses.

    python3 -I -m unittest discover -s harness/tests -v        (from the repository root)

What passing means: the request sent to an Ollama-shaped server has the intended structure, the guards
stop bad runs, caching keys on the model digest, and run_config.py reproduces run.py exactly.
What it does NOT mean: anything about a real Ollama server or a real model. Two mutation controls show
the structure check can fail.
"""
import base64
import glob
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HARNESS = os.path.dirname(HERE)
ROOT = os.path.dirname(HARNESS)
sys.path[:0] = [HARNESS, os.path.join(ROOT, 'tools'), HERE]
import build           # noqa: E402
import models          # noqa: E402
import ollama_backend  # noqa: E402
import run             # noqa: E402
import run_config      # noqa: E402
import score           # noqa: E402
import spg             # noqa: E402
import synthetic_spg   # noqa: E402
from mock_ollama import MockOllama  # noqa: E402

NUM_CTX = 16384


def read(path):
    with open(path) as f:
        return f.read()


def check_structure(tc, body, inp):
    """The request must carry the harness input unchanged, in the intended places."""
    roles = [m['role'] for m in body['messages']]
    tc.assertEqual(roles, ['system', 'user', 'assistant', 'user'])
    tc.assertEqual(body['messages'][0]['content'], inp['system'])
    tc.assertEqual(body['messages'][1]['content'], inp['messages'][0]['content'][0]['text'])
    tc.assertEqual(body['messages'][2]['content'], inp['messages'][1]['content'][0]['text'])
    with_img = [i for i, m in enumerate(body['messages']) if m.get('images')]
    tc.assertEqual(with_img, [3])
    tc.assertEqual(base64.b64decode(body['messages'][3]['images'][0]), inp['messages'][2]['content'][0]['data'])
    tc.assertEqual(body['messages'][3]['content'], inp['messages'][2]['content'][1]['text'])
    o = body['options']
    tc.assertEqual((o['temperature'], o['top_k'], o['num_ctx'], o['stop']), (0.0, 1, NUM_CTX, ['</answer>']))
    tc.assertIn('seed', o)
    tc.assertIs(body['stream'], False)


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='sbw_test_')
        cls.spg_path = synthetic_spg.write(os.path.join(cls.tmp, 'house.ndjson'))
        with open(cls.spg_path, 'rb') as f:
            cls.spg_sha = hashlib.sha256(f.read()).hexdigest()
        data, qual, sp, edits = run.prepare(cls.spg_path)
        assert len(qual) == 120, len(qual)
        cls.edit = [e for e in edits if e['set'] == 'feasibility'][0]
        cls.house = build.house(data, cls.edit['house'])
        cls.inp = build.build_input(cls.house, cls.edit, 'C1')
        cls.inp['cond'] = 'C1'

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def setUp(self):
        self.srv = MockOllama().start()
        self.cache = tempfile.mkdtemp(dir=self.tmp)

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    def backend(self, **kw):
        return ollama_backend.Ollama('qwen3-vl:8b', self.cache, host=self.srv.url, num_ctx=NUM_CTX, **kw)


class TestOllamaBackend(Base):
    def test_request_structure_and_parse(self):
        be = self.backend()
        text = be(self.inp, self.edit, self.house)
        bodies = self.srv.chat_requests()
        self.assertEqual(len(bodies), 1)
        check_structure(self, bodies[0], self.inp)
        self.assertTrue(text.endswith('</answer>'))           # stop string re-added, as the Anthropic client does
        strokes = score.parse(text, [s['cells'] for s in self.house['strokes']])
        self.assertEqual(strokes, [[(10, 10), (12, 12)]])
        d = be.describe()
        self.assertEqual((d['backend'], d['digest'], d['ollama_version']), ('ollama', self.srv.digest, '0.0.0-mock'))
        self.assertIn('vision', d['capabilities'])
        self.assertNotIn('tokenizer.ggml.tokens', d['model_info'])

    def test_mutation_control_image_on_wrong_turn(self):
        class Bad(ollama_backend.Ollama):
            def payload(self, inp):
                p = super().payload(inp)
                p['messages'][1]['images'] = p['messages'][3].pop('images')
                return p
        Bad('qwen3-vl:8b', self.cache, host=self.srv.url, num_ctx=NUM_CTX)(self.inp, self.edit, self.house)
        with self.assertRaises(AssertionError):
            check_structure(self, self.srv.chat_requests()[-1], self.inp)

    def test_mutation_control_missing_stop(self):
        be = self.backend()
        be.options = {k: v for k, v in be.options.items() if k != 'stop'}
        be(self.inp, self.edit, self.house)
        with self.assertRaises((AssertionError, KeyError)):
            check_structure(self, self.srv.chat_requests()[-1], self.inp)

    def test_cache_hit_and_digest_in_key(self):
        be = self.backend()
        a = be(self.inp, self.edit, self.house)
        b = be(self.inp, self.edit, self.house)
        self.assertEqual(a, b)
        self.assertEqual(len(self.srv.chat_requests()), 1)       # second call served from cache
        self.srv.digest = 'sha256:' + 'cd' * 32                  # same tag, different weights
        self.backend()(self.inp, self.edit, self.house)
        self.assertEqual(len(self.srv.chat_requests()), 2)       # cache miss: digest is part of the key
        log = [json.loads(x) for x in read(os.path.join(self.cache, 'calls_log.jsonl')).splitlines()]
        self.assertEqual([x['cache_hit'] for x in log], [False, True, False])

    def test_cache_off(self):
        be = self.backend(cache=False)
        be(self.inp, self.edit, self.house)
        be(self.inp, self.edit, self.house)
        self.assertEqual(len(self.srv.chat_requests()), 2)
        self.assertEqual(glob.glob(os.path.join(self.cache, '*.json')), [])

    def test_retry_on_503(self):
        self.srv.fail_503_once = True
        self.backend()(self.inp, self.edit, self.house)
        self.assertEqual(len(self.srv.chat_requests()), 2)

    def test_stop_on_400(self):
        self.srv.fail_400 = True
        with self.assertRaises(SystemExit) as cm:
            self.backend()(self.inp, self.edit, self.house)
        self.assertIn('mock: invalid request', str(cm.exception))

    def test_truncation_guard(self):
        self.srv.prompt_eval_override = NUM_CTX
        with self.assertRaises(SystemExit) as cm:
            self.backend()(self.inp, self.edit, self.house)
        self.assertIn('truncated', str(cm.exception))
        self.assertEqual(glob.glob(os.path.join(self.cache, '*.json')), [])

    def test_requires_vision_and_model(self):
        self.srv.no_vision = True
        with self.assertRaises(SystemExit) as cm:
            self.backend()
        self.assertIn('vision', str(cm.exception))
        self.srv.no_vision = False
        with self.assertRaises(SystemExit) as cm:
            ollama_backend.Ollama('missing:1b', self.cache, host=self.srv.url, num_ctx=NUM_CTX)
        self.assertIn('not on the server', str(cm.exception))

    def test_expected_digest(self):
        self.backend(expected_digest=self.srv.digest)
        self.backend(expected_digest=self.srv.digest.split(':')[1][:12])      # `ollama list` prefix form
        for bad in ('sha256:' + 'ef' * 32, 'efefefefefef', 'abab'):           # wrong digest; too-short prefix
            with self.assertRaises(SystemExit) as cm:
                self.backend(expected_digest=bad)
            self.assertIn('digest changed', str(cm.exception))

    def test_num_ctx_must_be_explicit(self):
        with self.assertRaises(SystemExit):
            ollama_backend.Ollama('qwen3-vl:8b', self.cache, host=self.srv.url, num_ctx=None)


class TestRunConfig(Base):
    def write_cfg(self, **over):
        cfg = {'spg': self.spg_path, 'spg_sha256': self.spg_sha, 'set': 'feasibility', 'conds': ['C0'],
               'limit': 6, 'rule': 'deck', 'out': tempfile.mkdtemp(dir=self.tmp),
               'backend': {'type': 'mock', 'kind': 'oracle'}}
        cfg.update(over)
        p = os.path.join(tempfile.mkdtemp(dir=self.tmp), 'exp.json')
        with open(p, 'w') as f:
            json.dump(cfg, f)
        return p, cfg

    def test_same_rows_as_run_py(self):
        p, cfg = self.write_cfg()
        tag, tally, n = run_config.main(p)
        a = read(os.path.join(cfg['out'], tag + '.jsonl'))
        out2 = tempfile.mkdtemp(dir=self.tmp)
        score.PERP = False
        tag2, tally2, n2 = run.run(self.spg_path, 'feasibility', ['C0'], models.mock('oracle'), 'mock:oracle', out2, 6, None)
        b = read(os.path.join(out2, tag2 + '.jsonl'))
        self.assertEqual(a, b)
        self.assertEqual(tally, tally2)
        self.assertTrue(os.path.exists(os.path.join(cfg['out'], tag + '.experiment.json')))

    def test_rule_perp_recorded(self):
        p, cfg = self.write_cfg(rule='perp')
        tag, _, _ = run_config.main(p)
        c = json.loads(read(os.path.join(cfg['out'], tag + '.config.json')))
        self.assertTrue(c['perp_rule'])
        score.PERP = False

    def test_rejects_bad_configs(self):
        for over, msg in [({'typo_key': 1}, 'unknown keys'), ({'spg_sha256': '0' * 64}, 'sha256 mismatch'),
                          ({'rule': 'DECIDE: deck|perp'}, 'placeholder'), ({'conds': ['C4']}, 'conds'),
                          ({'backend': {'type': 'ollama', 'model': 'qwen3-vl:8b'}}, 'num_ctx')]:
            p, _ = self.write_cfg(**over)
            with self.assertRaises(SystemExit) as cm:
                run_config.main(p)
            self.assertIn(msg, str(cm.exception), over)

    def test_ollama_end_to_end(self):
        p, cfg = self.write_cfg(conds=['C0', 'C3'], limit=2,
                                backend={'type': 'ollama', 'model': 'qwen3-vl:8b', 'host': self.srv.url,
                                         'num_ctx': NUM_CTX, 'expected_digest': self.srv.digest})
        tag, tally, n = run_config.main(p)
        rows = [json.loads(x) for x in read(os.path.join(cfg['out'], tag + '.jsonl')).splitlines()]
        self.assertEqual(len(rows), 4)
        self.assertTrue(all(r['class'] in ('success', 'wrong_part', 'wrong_direction', 'no_output') for r in rows))
        c = json.loads(read(os.path.join(cfg['out'], tag + '.config.json')))
        self.assertEqual((c['sampling']['backend'], c['sampling']['digest']), ('ollama', self.srv.digest))
        log = read(os.path.join(cfg['out'], 'cache_ollama', 'calls_log.jsonl')).splitlines()
        self.assertEqual(len(log), 4)

    def test_ollama_digest_pin_via_config(self):
        p, _ = self.write_cfg(backend={'type': 'ollama', 'model': 'qwen3-vl:8b', 'host': self.srv.url,
                                       'num_ctx': NUM_CTX, 'expected_digest': 'sha256:' + '12' * 32})
        with self.assertRaises(SystemExit) as cm:
            run_config.main(p)
        self.assertIn('digest changed', str(cm.exception))


if __name__ == '__main__':
    unittest.main()
