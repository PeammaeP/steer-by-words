"""Tests for the 14 Nov 2026 additions: stats_util, run_config shard and gate, pilot_decision, compare_runs and
analyze_study1. Mock models and synthetic houses only: nothing here is a result.

    python3 -I -m unittest discover -s harness/tests -v        (from the repository root)

Each decision path has a control that must come out the other way (for example, a degraded mock must show
a precision drop and an identical mock must not).
"""
import copy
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
import analyze_study1    # noqa: E402
import compare_runs      # noqa: E402
import models            # noqa: E402
import pilot_decision    # noqa: E402
import run               # noqa: E402
import run_config        # noqa: E402
import score             # noqa: E402
import stats_util as su  # noqa: E402
import synthetic_spg     # noqa: E402
from mock_ollama import MockOllama  # noqa: E402
from sketchagent_prompts import gt_example  # noqa: E402


def degraded(inp, e, h):
    """A 'lower precision' mock: the name follower, except one edit in four answers at random."""
    if int(hashlib.sha256(e['edit_id'].encode()).hexdigest(), 16) % 4 == 0:
        return models.mock('random')(inp, e, h)
    return models.mock('name_follower')(inp, e, h)


def copier(inp, e, h):
    return '<thinking>copy</thinking><answer>' + gt_example + '</answer>'


def do_run(tmp, spg, backend, which, conds, perp=True, limit=None, name='mock:x'):
    """One mock run in a fresh directory; returns the path of its .jsonl."""
    out = tempfile.mkdtemp(dir=tmp)
    score.PERP = perp
    try:
        tag, _, _ = run.run(spg, which, conds, backend, name, out, limit, None)
    finally:
        score.PERP = False
    return os.path.join(out, tag + '.jsonl')


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='sbw_an_')
        cls.spg = synthetic_spg.write(os.path.join(cls.tmp, 'house.ndjson'))
        with open(cls.spg, 'rb') as f:
            cls.spg_sha = hashlib.sha256(f.read()).hexdigest()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def do_run(self, backend, which, conds, **kw):
        return do_run(self.tmp, self.spg, backend, which, conds, **kw)


class TestStats(unittest.TestCase):
    """Reference values computed with SciPy 1.18.1 on 14 Nov 2026."""
    def test_against_scipy(self):
        self.assertAlmostEqual(su.binom_sf(13, 50, 0.16), 0.047547949444, places=10)
        self.assertAlmostEqual(su.mcnemar_exact(30, 12), 0.007915897335, places=10)
        self.assertAlmostEqual(su.mcnemar_exact(7, 0), 0.015625, places=12)
        self.assertAlmostEqual(su.mcnemar_exact(400, 350), 0.073507774058, places=10)
        self.assertEqual(su.mcnemar_exact(0, 0), 1.0)
        for (k, n), (lo, hi) in {(45, 50): (0.7818646336, 0.9667249064), (0, 50): (0.0, 0.0711217365),
                                 (13, 50): (0.1463005844, 0.4034476787)}.items():
            got = su.clopper_pearson(k, n)
            self.assertAlmostEqual(got[0], lo, places=8)
            self.assertAlmostEqual(got[1], hi, places=8)
        self.assertAlmostEqual(su.poisson_binomial_sf([0.05, 0.1, 0.2, 0.3, 0.15, 0.08, 0.5, 0.02], 3),
                               0.131065474, places=9)
        self.assertAlmostEqual(su.poisson_binomial_sf([0.16] * 50, 13), su.binom_sf(13, 50, 0.16), places=12)
        self.assertEqual(su.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])

    def test_resampling_controls(self):
        zero = [(0.0, 6)] * 20
        est, lo, hi, _ = su.cluster_bootstrap(zero, lambda t: t[0] / t[1], B=200)
        self.assertEqual((est, lo, hi), (0.0, 0.0, 0.0))
        self.assertEqual(su.signflip_test([0.0] * 20, R=200), 1.0)
        self.assertLess(su.signflip_test([-2.0] * 20, R=2000), 0.01)            # every house drops
        mixed = [(-1.0 if i % 2 else 1.0) for i in range(20)]
        self.assertGreater(su.signflip_test(mixed, R=2000), 0.5)               # balanced: no evidence


class TestShardAndGate(Base):
    def write_cfg(self, **over):
        cfg = {'spg': self.spg, 'spg_sha256': self.spg_sha, 'set': 'feasibility', 'conds': ['C0'],
               'limit': None, 'rule': 'perp', 'out': tempfile.mkdtemp(dir=self.tmp),
               'backend': {'type': 'mock', 'kind': 'oracle'}}
        cfg.update(over)
        p = os.path.join(tempfile.mkdtemp(dir=self.tmp), 'exp.json')
        with open(p, 'w') as f:
            json.dump(cfg, f)
        return p, cfg

    def rows(self, cfg, tag):
        with open(os.path.join(cfg['out'], tag + '.jsonl')) as f:
            return sorted(f.read().splitlines())

    def test_partition_balanced_and_fixed(self):
        edits = run.prepare(self.spg)[3]
        for which, sizes in (('feasibility', 25), ('test', 30)):
            a = run_config.shard_houses(edits, which, 2)
            self.assertEqual(a, run_config.shard_houses(edits, which, 2))          # deterministic
            houses = {e['house'] for e in edits if e['set'] == which}
            self.assertEqual(set(a), houses)                                        # complete
            self.assertEqual(sorted(list(a.values()).count(i) for i in (0, 1)), [sizes, sizes])
        a = run_config.shard_houses(edits, 'test', 2)
        door = {e['house'] for e in edits if e['set'] == 'test' and e['anchor'] == 'door'}
        self.assertEqual(sorted(sum(1 for h in door if a[h] == i) for i in (0, 1)), [15, 15])

    def test_shards_reassemble_the_full_run(self):
        p, cfg = self.write_cfg(conds=['C0', 'C1'])
        tag, _, n = run_config.main(p)
        full = self.rows(cfg, tag)
        parts = []
        for i in (0, 1):
            p, c = self.write_cfg(conds=['C0', 'C1'], shard={'count': 2, 'index': i})
            t, _, n_i = run_config.main(p)
            parts += self.rows(c, t)
            with open(os.path.join(c['out'], t + '.experiment.json')) as f:
                self.assertEqual(len(json.load(f)['shard']['houses']), 25)
        self.assertEqual(n, 50)
        self.assertEqual(sorted(parts), full)

    def test_bad_shard_rejected(self):
        for sh in ({'count': 1, 'index': 0}, {'count': 2, 'index': 2}, {'count': 2}, {'count': '2', 'index': 0}):
            p, _ = self.write_cfg(shard=sh)
            with self.assertRaises(SystemExit) as cm:
                run_config.main(p)
            self.assertIn('shard', str(cm.exception))

    def test_gate(self):
        srv = MockOllama().start()
        try:
            be = {'type': 'ollama', 'model': 'qwen3-vl:8b', 'host': srv.url, 'num_ctx': 16384, 'cache': False}
            p, _ = self.write_cfg(set='test', limit=1, backend=be)
            with self.assertRaises(SystemExit) as cm:
                run_config.main(p)
            self.assertIn('needs "gate"', str(cm.exception))
            gate = os.path.join(self.tmp, 'gate.json')
            for content, msg in (({'decision': 'NO_GO_CHANCE', 'rule': 'perp'}, "not 'GO'"),
                                 ({'decision': 'GO', 'rule': 'deck'}, 'rule')):
                with open(gate, 'w') as f:
                    json.dump(content, f)
                p, _ = self.write_cfg(set='test', limit=1, backend=be, gate=gate)
                with self.assertRaises(SystemExit) as cm:
                    run_config.main(p)
                self.assertIn(msg, str(cm.exception))
            p, _ = self.write_cfg(set='test', limit=1, backend=be, gate=os.path.join(self.tmp, 'missing.json'))
            with self.assertRaises(SystemExit) as cm:
                run_config.main(p)
            self.assertIn('gate file not found', str(cm.exception))
            with open(gate, 'w') as f:
                json.dump({'decision': 'GO', 'rule': 'perp'}, f)
            p, cfg = self.write_cfg(set='test', limit=1, conds=['C0'], backend=be, gate=gate)
            tag, _, n = run_config.main(p)
            self.assertEqual(n, 1)
            with open(os.path.join(cfg['out'], tag + '.experiment.json')) as f:
                self.assertEqual(json.load(f)['gate']['decision'], 'GO')
        finally:
            srv.shutdown()
            srv.server_close()
            score.PERP = False


class TestPilotDecision(Base):
    def decide(self, *paths):
        return pilot_decision.decide([compare_runs.load_run(p) for p in paths], self.spg, R=300)

    def test_decision_paths(self):
        cases = {'GO': models.mock('name_follower'), 'STOP_CEILING': models.mock('oracle'),
                 'NO_GO_FORMAT': models.mock('garbage'), 'NO_GO_CHANCE': models.mock('random'),
                 'NO_GO_COPY': copier}
        for want, backend in cases.items():
            d = self.decide(self.do_run(backend, 'feasibility', ['C0', 'C1']))
            self.assertEqual(d['decision'], want, (want, pilot_decision.summary(d)))
        d = self.decide(self.do_run(models.mock('name_follower'), 'feasibility', ['C0', 'C1']))
        m = d['per_input']
        self.assertEqual((m['C1']['success'], m['C1']['n']), (50, 50))
        self.assertLess(m['C1']['null_size_matched_p'], 0.025)
        self.assertGreater(m['C0']['null_size_matched_expected'], 0)

    def test_invalid_inputs(self):
        d = self.decide(self.do_run(models.mock('name_follower'), 'feasibility', ['C0', 'C1'], limit=10))
        self.assertEqual(d['decision'], 'INVALID')
        self.assertTrue(any('incomplete' in p for p in d['problems']))
        d = self.decide(self.do_run(models.mock('name_follower'), 'feasibility', ['C0', 'C1'], perp=False))
        self.assertEqual(d['decision'], 'INVALID')
        twice = self.do_run(models.mock('name_follower'), 'feasibility', ['C0', 'C1'])
        d = self.decide(twice, twice)                                       # the same run passed twice
        self.assertEqual(d['decision'], 'INVALID')
        self.assertTrue(any('duplicate' in p for p in d['problems']))
        path = self.do_run(models.mock('name_follower'), 'feasibility', ['C0', 'C1'])
        with open(path) as f:
            rows = [json.loads(x) for x in f]
        rows[0]['class'] = 'success' if rows[0]['class'] != 'success' else 'wrong_part'   # a hand-edited output
        with open(path, 'w') as f:
            f.write(''.join(json.dumps(r) + '\n' for r in rows))
        d = self.decide(path)
        self.assertTrue(any('re-scoring' in p for p in d['problems']))


class TestCompareAndAnalyse(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        conds = ['C0', 'C1', 'C2', 'C3']
        cls.ref = do_run(cls.tmp, cls.spg, models.mock('name_follower'), 'test', conds, limit=60)
        cls.same = do_run(cls.tmp, cls.spg, models.mock('name_follower'), 'test', conds, limit=60)
        cls.low = do_run(cls.tmp, cls.spg, degraded, 'test', conds, limit=60, name='mock:degraded')

    def test_compare_runs(self):
        a, b, c = (compare_runs.load_run(p) for p in (self.ref, self.same, self.low))
        self.assertEqual(compare_runs.compare(a, b)['exit'], 0)
        r = compare_runs.compare(a, c)
        self.assertEqual(r['exit'], 2)
        self.assertGreater(r['raw_differs'], 0)
        bad = copy.deepcopy(b)
        bad['rows'][0]['input_sha'] = '0' * 16
        self.assertEqual(compare_runs.compare(a, bad)['exit'], 1)

    def analyse(self, **kw):
        data = analyze_study1.load_all([f'bf16={self.ref}', f'q8_0={self.same}', f'q4_K_M={self.low}'])
        return analyze_study1.analyse(data, 'bf16', B=300, R=1000, **kw)

    def test_refuses_incomplete_set(self):
        with self.assertRaises(SystemExit) as cm:
            self.analyse()
        self.assertIn('not the complete pre-registered set', str(cm.exception))

    def test_effects_and_null_control(self):
        res = self.analyse(allow_subset=True)
        self.assertTrue(res['subset'])
        h1 = res['confirmatory']['H1_C1_vs_C0']
        self.assertTrue(h1['supported'])                        # names follower: C1 >> C0
        self.assertGreater(h1['ci95'][0], 0)
        self.assertGreater(res['confirmatory']['manipulation_C1_vs_C3']['diff'], 0)
        null = res['precision']['q8_0']
        self.assertEqual(null['pooled_vs_ref']['diff'], 0)       # identical outputs: no change, no flips
        self.assertEqual(null['flips']['pooled']['DR']['rate'], 0)
        self.assertTrue(null['pooled_vs_ref']['equivalent_within_5pts'])
        low = res['precision']['q4_K_M']
        self.assertLess(low['pooled_vs_ref']['diff'], 0)         # degraded mock: a drop, mostly correct -> incorrect
        self.assertLess(low['pooled_vs_ref']['ci95'][1], 0)
        self.assertFalse(low['pooled_vs_ref']['equivalent_within_5pts'])
        self.assertGreater(low['flips']['pooled']['NDR']['rate'], low['flips']['pooled']['PR']['rate'])
        self.assertIn('Precision ablation', analyze_study1.markdown(res))

    def tampered_copy(self, field, value):
        dst = os.path.join(tempfile.mkdtemp(dir=self.tmp), os.path.basename(self.same))
        shutil.copy(self.same[:-len('.jsonl')] + '.config.json', dst[:-len('.jsonl')] + '.config.json')
        with open(self.same) as f:
            rows = [json.loads(x) for x in f]
        rows[3][field] = value
        with open(dst, 'w') as f:
            f.write(''.join(json.dumps(r) + '\n' for r in rows))
        return dst

    def test_refuses_mismatched_inputs(self):
        data = analyze_study1.load_all([f'bf16={self.ref}', f"q8_0={self.tampered_copy('input_sha', '0' * 16)}"])
        with self.assertRaises(SystemExit) as cm:
            analyze_study1.analyse(data, 'bf16', B=50, R=50, allow_subset=True)
        self.assertIn('inputs differ', str(cm.exception))

    def test_refuses_edited_outputs(self):
        with open(self.same) as f:
            cls = [json.loads(x) for x in f][3]['class']
        dst = self.tampered_copy('class', 'no_output' if cls == 'success' else 'success')
        with self.assertRaises(SystemExit) as cm:
            analyze_study1.load_all([f'bf16={self.ref}', f'q8_0={dst}'])
        self.assertIn('re-scoring', str(cm.exception))


if __name__ == '__main__':
    unittest.main()
