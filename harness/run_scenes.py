"""Study 2 entry point (SketchyScene scenes), added 19 Nov 2026. Design: handoff/11_prereg_study2.md.

    python3 -I harness/run_scenes.py config/study2/<experiment>.json

Same fixed run contract as run_config.py (whose backends and pilot gate it reuses): every setting comes from the
committed JSON. Keys: notes, set ("pilot" or "test"), conds (from S0-S4), limit, out, backend, gate,
derived_sha256 ({split: sha256 of data/SketchyScene/derived/<split>_objects.json}). Rows are written in the same
JSONL shape as Study 1, plus "kind", "anchor_id", "scene" and the scene's objects.

Mock backends for dry runs only: "oracle" draws a small box just beside the requested instance; "random"
draws a 3 x 3 box uniformly in the scene; "name_follower" reads the box of the node whose id is the anchor
id in the input it received (so it succeeds only where names are given and correct).
"""
import collections
import datetime
import hashlib
import json
import os
import platform
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import run_config  # noqa: E402
import scenes      # noqa: E402
import score       # noqa: E402

KEYS = {'notes', 'set', 'conds', 'limit', 'out', 'backend', 'gate', 'derived_sha256'}
MOCKS = {'oracle', 'random', 'name_follower'}


def fail(msg):
    raise SystemExit(f'config error: {msg}')


def load(path):
    cfg = json.load(open(path))
    if set(cfg) - KEYS:
        fail(f'unknown keys {sorted(set(cfg) - KEYS)}')
    for k in ('set', 'conds', 'out', 'backend', 'derived_sha256'):
        if k not in cfg:
            fail(f'missing {k}')
    if cfg['set'] not in ('pilot', 'test'):
        fail('set must be pilot or test')
    if not cfg['conds'] or any(c not in scenes.CONDS for c in cfg['conds']):
        fail(f'conds must be drawn from {list(scenes.CONDS)}')
    b = cfg['backend']
    if b.get('type') == 'mock':
        if b.get('kind') not in MOCKS:
            fail(f'mock kind must be one of {sorted(MOCKS)}')
    elif b.get('type') == 'ollama':
        extra = set(b) - run_config.BACKEND_KEYS['ollama']
        if extra:
            fail(f'unknown backend keys {sorted(extra)}')
        if not isinstance(b.get('num_ctx'), int):
            fail('backend.num_ctx must be set explicitly')
        if cfg['set'] == 'test' and not cfg.get('gate'):
            fail('a real-model run on the test set needs "gate" (tools/pilot_decision_scenes.py)')
    else:
        fail('backend.type must be mock or ollama')
    for split, want in cfg['derived_sha256'].items():
        p = os.path.join(scenes.DERIVED, f'{split}_objects.json')
        if not os.path.exists(p):
            fail(f'derived file missing: {p} (tools/ss_extract.py)')
        if run_config.sha256_file(p) != want:
            fail(f'derived file sha256 mismatch for {split}')
    if set(cfg['derived_sha256']) != set(scenes.SPLITS):
        fail(f'derived_sha256 must cover {list(scenes.SPLITS)}')
    return cfg


def mock(kind):
    def call(inp, edit, sc):
        rng = random.Random(f"{kind}|{edit['edit_id']}|{inp['cond']}")
        if kind == 'random':
            x, y = rng.uniform(2, 48), rng.uniform(2, 48)
            box = [x - 1.5, y - 1.5, x + 1.5, y + 1.5]
        else:
            if kind == 'oracle':
                b = next(o['box'] for o in sc['objects'] if o['id'] == edit['anchor_id'])
            else:  # name_follower: the node whose id equals the anchor id in the input it was given
                nodes = json.loads(re.search(r'<objects>(.*)</objects>', inp['sketch_xml']).group(1))['nodes']
                hit = [n['box'] for n in nodes if n['id'] == edit['anchor_id']]
                if not hit:
                    x, y = rng.uniform(2, 48), rng.uniform(2, 48)
                    hit = [[x - 1, y - 1, x + 1, y + 1]]
                b = hit[0]
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            box = {'left of': [b[0] - 3, cy - 1, b[0] - 1, cy + 1], 'right of': [b[2] + 1, cy - 1, b[2] + 3, cy + 1],
                   'above': [cx - 1, b[3] + 1, cx + 1, b[3] + 3], 'below': [cx - 1, b[1] - 3, cx + 1, b[1] - 1]}[edit['relation']]
        c = [min(max(int(round(v)), 1), 50) for v in box]
        return (f"<answer><strokes><s1><points>'x{c[0]}y{c[1]}', 'x{c[2]}y{c[1]}', 'x{c[2]}y{c[3]}', "
                f"'x{c[0]}y{c[3]}', 'x{c[0]}y{c[1]}'</points><t_values>0,0.25,0.5,0.75,1</t_values>"
                f"<id>mock</id></s1></strokes></answer>")
    return call


def main(path):
    cfg = load(path)
    score.PERP = True
    gate_info = run_config.check_gate({**cfg, 'rule': 'perp'})
    out_dir = run_config.resolve(cfg['out'])
    os.makedirs(out_dir, exist_ok=True)
    P = scenes.plan()
    edits = P[cfg['set']][:cfg.get('limit')]
    if cfg['backend']['type'] == 'mock':
        backend, name, sampling = mock(cfg['backend']['kind']), f"mock:{cfg['backend']['kind']}", None
    else:
        backend, name, sampling = run_config.make_backend({'backend': cfg['backend']}, out_dir)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    tag = f"study2_{cfg['set']}_{name.replace(':', '-').replace('/', '-')}_{stamp}"
    meta = {'run': tag, 'utc': stamp, 'model': name, 'set': cfg['set'], 'conds': cfg['conds'], 'n_edits': len(edits),
            'selection': {k: (v if k != 'spare' else len(v)) for k, v in P['selection'].items()},
            'seed': scenes.SEED, 'perp_rule': True, 'M': score.M, 'K': score.K, 'sampling': sampling,
            'derived_sha256': cfg['derived_sha256'],
            'harness_sha256_16': {f: hashlib.sha256(open(os.path.join(HERE, f), 'rb').read()).hexdigest()[:16]
                                  for f in sorted(os.listdir(HERE)) if f.endswith('.py')},
            'python': platform.python_version(), 'host': platform.platform()}
    json.dump(meta, open(os.path.join(out_dir, tag + '.config.json'), 'w'), indent=1)
    tally, cache = collections.Counter(), {}
    with open(os.path.join(out_dir, tag + '.jsonl'), 'w') as f:
        for e in edits:
            sc = cache.setdefault(e['scene'], scenes.load_scene(e['scene']))
            for cond in cfg['conds']:
                inp = scenes.build_input(sc, e, cond)
                raw = backend(inp, e, sc)
                strokes = score.parse(raw)
                cls = scenes.classify(e, sc['objects'], strokes)
                tally[(cond, cls)] += 1
                f.write(json.dumps({**e, 'cond': cond, 'input_sha': scenes.input_hash(inp), 'raw': raw,
                                    'added': strokes, 'added_box': score.box_of(strokes) if strokes else None,
                                    'objects': [{k: o[k] for k in ('id', 'cat', 'box')} for o in sc['objects']],
                                    'extent': sc['extent'], 'class': cls}) + '\n')
    raw_cfg = open(path, 'rb').read()
    json.dump({'experiment_file': os.path.relpath(os.path.abspath(path), ROOT),
               'experiment_sha256': hashlib.sha256(raw_cfg).hexdigest(), 'experiment': cfg,
               'entry_point': 'harness/run_scenes.py', 'gate': gate_info},
              open(os.path.join(out_dir, tag + '.experiment.json'), 'w'), indent=1)
    print(tag, f'edits={len(edits)}')
    head = 'cond  ' + '  '.join(f'{c:>16}' for c in scenes.CLASSES)
    print(head)
    for c in cfg['conds']:
        print(f'{c:5} ' + '  '.join(f'{tally[(c, k)]:>4} ({100 * tally[(c, k)] / max(1, len(edits)):5.1f}%)'
                                    for k in scenes.CLASSES))
    return tag


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python3 -I harness/run_scenes.py config/study2/<experiment>.json')
    main(sys.argv[1])
