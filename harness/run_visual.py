"""Entry point for the Stage 3 visual-graph arm (added 20 Nov 2026; handoff/13_prereg_visualgraph.md).

    python3 -I harness/run_visual.py config/stage3_visual/<experiment>.json

Copied from run_graph.py (Stage 1) with the routing changed to visual_graph.py (conditions V0, V1, V2).

Same fixed run contract as run_config.py, whose loader, backends and pilot gate it reuses unchanged. The only
differences: "conds" must be drawn from the visual conditions V0, V1, V2 (visual_graph.py), and build.build_input
is routed to visual_graph.build_input for those conditions for the duration of the call (the same wrapping
pattern run_config.py uses for shards). Study 1 conditions C0-C3 are refused here, so no Study 1 input can
change through this file.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build         # noqa: E402
import visual_graph  # noqa: E402
import run           # noqa: E402
import run_config    # noqa: E402
import score         # noqa: E402


def load(path):
    with open(path) as f:
        cfg = json.load(f)
    conds = cfg.get('conds') or []
    if not conds or any(c not in visual_graph.VIS_CONDS for c in conds):
        run_config.fail(f'conds must be a non-empty list drawn from {list(visual_graph.VIS_CONDS)}')
    if cfg.get('shard'):
        run_config.fail('shards are not used in the Stage 3 visual-graph arm')
    # validate every other key with run_config's checks, using a stand-in condition list
    tmp = os.path.join(ROOT, '.run_visual_check.json')
    with open(tmp, 'w') as f:
        json.dump({**cfg, 'conds': ['C1']}, f)
    try:
        checked = run_config.load(tmp)
    finally:
        os.remove(tmp)
    checked['conds'] = conds
    return checked


def main(path):
    cfg = load(path)
    spg_path = run_config.resolve(cfg['spg'])
    if not os.path.exists(spg_path):
        run_config.fail(f'SPG file not found: {spg_path} (see data/README.md)')
    if run_config.sha256_file(spg_path) != cfg['spg_sha256']:
        run_config.fail('SPG sha256 mismatch')
    gate_info = run_config.check_gate(cfg)
    score.PERP = cfg['rule'] == 'perp'
    out_dir = run_config.resolve(cfg['out'])
    os.makedirs(out_dir, exist_ok=True)
    backend, name, sampling = run_config.make_backend(cfg, out_dir)
    orig = build.build_input

    def routed(h, edit, cond):
        return visual_graph.build_input(h, edit, cond) if cond in visual_graph.VIS_CONDS else orig(h, edit, cond)

    build.build_input = routed
    try:
        tag, tally, n = run.run(spg_path, cfg['set'], cfg['conds'], backend, name, out_dir, cfg.get('limit'), sampling)
    finally:
        build.build_input = orig
    with open(path, 'rb') as f:
        raw = f.read()
    with open(os.path.join(out_dir, tag + '.experiment.json'), 'w') as f:
        json.dump({'experiment_file': os.path.relpath(os.path.abspath(path), ROOT),
                   'experiment_sha256': hashlib.sha256(raw).hexdigest(), 'experiment': cfg,
                   'entry_point': 'harness/run_visual.py', 'gate': gate_info}, f, indent=1)
    print(tag, f'edits={n}', f'rule={cfg["rule"]}')
    print(run.table(tally, n, cfg['conds']))
    return tag, tally, n


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python3 -I harness/run_visual.py config/stage3_visual/<experiment>.json')
    main(sys.argv[1])
