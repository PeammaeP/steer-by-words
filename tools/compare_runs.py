"""Load run outputs and check them; compare two runs of the same config (determinism, cross-server calibration).

    python3 -I tools/compare_runs.py A.jsonl B.jsonl

Added 14 Nov 2026. Exit codes for the comparison:
  0  every (edit, input) pair has the same input hash and byte-identical raw output in A and B
  1  not comparable: the inputs differ (input_sha), or the two files do not cover the same pairs
  2  same inputs, but some raw outputs differ (prints how many, and how many changed class)
Uses: G4 determinism (the same config twice on one server, cache off) and the cross-server calibration
(the same config on server A and server B). A difference is a measurement to record, not a reason to edit code.

The loader (load_run, label_of) is shared by tools/pilot_decision.py and tools/analyze_study1.py.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'harness'))
import score  # noqa: E402

CLASSES = ('success', 'wrong_part', 'wrong_direction', 'no_output')


class RunError(SystemExit):
    pass


def companion(jsonl, suffix):
    base = jsonl[:-len('.jsonl')] if jsonl.endswith('.jsonl') else jsonl
    p = base + suffix
    return p if os.path.exists(p) else None


def load_run(jsonl):
    """Rows of one run plus its config.json (written by run.py) and experiment.json (written by run_config.py)."""
    with open(jsonl) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    cfg_path = companion(jsonl, '.config.json')
    if not cfg_path:
        raise RunError(f'{jsonl}: no matching .config.json next to it')
    with open(cfg_path) as f:
        cfg = json.load(f)
    exp_path = companion(jsonl, '.experiment.json')
    exp = None
    if exp_path:
        with open(exp_path) as f:
            exp = json.load(f)
    seen = set()
    for r in rows:
        key = (r['edit_id'], r['cond'])
        if key in seen:
            raise RunError(f'{jsonl}: duplicate row for {key}')
        seen.add(key)
    return {'path': jsonl, 'rows': rows, 'config': cfg, 'experiment': exp}


def label_of(run):
    """Precision label from the model tag (qwen3-vl:8b-instruct-bf16 -> bf16); otherwise the model name."""
    m = run['config']['model']
    return m.split('instruct-')[-1] if 'instruct-' in m else m


def digest_of(run):
    s = run['config'].get('sampling') or {}
    return s.get('digest')


def rescore(row, perp, m=None, k=None):
    """Re-score a stored row from its saved strokes (no model call). m, k override the provisional M, K."""
    old = (score.PERP, score.M, score.K)
    try:
        score.PERP = perp
        if m is not None:
            score.M = m
        if k is not None:
            score.K = k
        strokes = [[tuple(p) for p in s] for s in (row.get('added') or [])]
        return score.classify(row, row['parts'], strokes)
    finally:
        score.PERP, score.M, score.K = old


def check_rescore(run):
    """Every stored class must be reproduced by re-scoring under the run's own rule. Returns the mismatch count."""
    perp = bool(run['config'].get('perp_rule'))
    return sum(rescore(r, perp) != r['class'] for r in run['rows'])


def compare(a, b):
    ka = {(r['edit_id'], r['cond']): r for r in a['rows']}
    kb = {(r['edit_id'], r['cond']): r for r in b['rows']}
    out = {'pairs_a': len(ka), 'pairs_b': len(kb), 'same_pairs': set(ka) == set(kb)}
    common = sorted(set(ka) & set(kb))
    out['input_mismatch'] = sum(ka[k]['input_sha'] != kb[k]['input_sha'] for k in common)
    out['raw_differs'] = sum(ka[k]['raw'] != kb[k]['raw'] for k in common)
    out['class_differs'] = sum(ka[k]['class'] != kb[k]['class'] for k in common)
    out['success_flips'] = sum((ka[k]['class'] == 'success') != (kb[k]['class'] == 'success') for k in common)
    out['digest_a'], out['digest_b'] = digest_of(a), digest_of(b)
    out['model_a'], out['model_b'] = a['config']['model'], b['config']['model']
    if not out['same_pairs'] or out['input_mismatch']:
        out['verdict'], out['exit'] = 'NOT COMPARABLE (inputs or pairs differ)', 1
    elif out['raw_differs']:
        out['verdict'], out['exit'] = 'SAME INPUTS, OUTPUTS DIFFER', 2
    else:
        out['verdict'], out['exit'] = 'IDENTICAL', 0
    return out


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    res = compare(load_run(sys.argv[1]), load_run(sys.argv[2]))
    print(json.dumps(res, indent=1))
    sys.exit(res['exit'])
