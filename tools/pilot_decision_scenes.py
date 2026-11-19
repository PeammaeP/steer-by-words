"""Go/no-go decision for Study 2 from its pilot (50 pilot edits, S0 and S1, q8_0). Added 19 Nov 2026.

    python3 -I tools/pilot_decision_scenes.py --out runs/study2/pilot/pilot_decision.json runs/study2/pilot/<tag>.jsonl

The floor rule is Study 1's (tools/pilot_decision.py, D5), fixed before any Study 2 output
(handoff/11_prereg_study2.md), applied to scenes:
  F1 format   parseable output (class != no_output) in >= 90% of edits in BOTH S0 and S1
  F2 copying  copied the in-context example house in <= 10% of edits in BOTH (same detector as Study 1)
  F3 chance   in AT LEAST ONE of S0, S1 the success count beats a size-matched random-placement null at one-sided
              exact p < 0.025: a box of the output's own size dropped at 2,000 uniform positions in the scene's
              object extent and scored with the scene rule; Poisson-binomial over edits
  C  ceiling  S0 success >= 80%: names cannot show a gain
Decision, in this order: NO_GO_FORMAT, NO_GO_COPY, NO_GO_CHANCE, STOP_CEILING, else GO. All checks reported.
"""
import argparse
import datetime
import hashlib
import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'harness'), os.path.join(ROOT, 'tools')]
import scenes            # noqa: E402
import score             # noqa: E402
import stats_util as su  # noqa: E402
from diagnose_outputs import copied_example  # noqa: E402

CONDS = ('S0', 'S1')
PARSE_MIN, COPY_MAX, CEILING, ALPHA_EACH, R_NULL = 0.90, 0.10, 0.80, 0.025, 2000


def placement_p(row, R=R_NULL, w=None, h=None):
    if w is None:
        if not row.get('added_box'):
            return 0.0
        b = row['added_box']
        w, h = b[2] - b[0], b[3] - b[1]
    rng = random.Random(f"null|{row['edit_id']}|{row['cond']}|{w}|{h}")
    ext = row['extent']
    hits = 0
    for _ in range(R):
        x, y = rng.uniform(ext[0], ext[2]), rng.uniform(ext[1], ext[3])
        bx = [x - w / 2, y - h / 2, x + w / 2, y + h / 2]
        s = [[(min(max(int(round(bx[0])), 1), 50), min(max(int(round(bx[3])), 1), 50)),
              (min(max(int(round(bx[2])), 1), 50), min(max(int(round(bx[1])), 1), 50))]]
        hits += scenes.classify(row, row['objects'], s) == 'success'
    return hits / R


def decide(path):
    rows = [json.loads(l) for l in open(path)]
    cfg = json.load(open(path.replace('.jsonl', '.config.json')))
    problems = []
    if cfg.get('set') != 'pilot':
        problems.append('the pilot uses the pilot set only')
    want = {(e['edit_id'], c) for e in scenes.plan()['pilot'] for c in CONDS}
    have = {(r['edit_id'], r['cond']) for r in rows}
    if len(have) != len(rows):
        problems.append('duplicate (edit, input) rows')
    if want - have:
        problems.append(f'incomplete pilot: {len(want - have)} of {len(want)} pairs missing')
    score.PERP = True
    bad = sum(scenes.classify(r, r['objects'], r['added'] or []) != r['class'] for r in rows)
    if bad:
        problems.append(f'{bad} stored classes not reproduced by re-scoring')
    out = {'tool': 'tools/pilot_decision_scenes.py (19 Nov 2026)', 'rule': 'perp',
           'utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'model': cfg.get('model'), 'sampling': cfg.get('sampling'),
           'inputs': [{'path': os.path.relpath(path, ROOT), 'sha256': hashlib.sha256(open(path, 'rb').read()).hexdigest()}],
           'thresholds': {'parse_min': PARSE_MIN, 'copy_max': COPY_MAX, 'ceiling_S0': CEILING,
                          'alpha_each_input': ALPHA_EACH, 'null_placements': R_NULL},
           'problems': problems}
    if problems:
        out['decision'] = 'INVALID'
        return out
    per = {}
    for cond in CONDS:
        rs = [r for r in rows if r['cond'] == cond and (r['edit_id'], cond) in want]
        n, succ = len(rs), sum(r['class'] == 'success' for r in rs)
        parse = sum(r['class'] != 'no_output' for r in rs)
        copied = sum(copied_example(score.parse(r.get('raw') or '')) for r in rs)
        ps = [placement_p(r) for r in rs]
        ps3 = [placement_p(r, w=3, h=3) for r in rs]
        lo, hi = su.clopper_pearson(succ, n)
        per[cond] = {'n': n, 'success': succ, 'success_rate': succ / n, 'success_ci95': [lo, hi],
                     'parse': parse, 'parse_rate': parse / n, 'copied_example': copied, 'copy_rate': copied / n,
                     'null_size_matched_expected': sum(ps), 'null_size_matched_p': su.poisson_binomial_sf(ps, succ),
                     'null_size_matched_threshold': next((k for k in range(n + 2) if su.poisson_binomial_sf(ps, k) < ALPHA_EACH), None),
                     'null_3x3_expected': sum(ps3), 'null_3x3_p': su.poisson_binomial_sf(ps3, succ)}
    f1 = all(per[c]['parse_rate'] >= PARSE_MIN for c in CONDS)
    f2 = all(per[c]['copy_rate'] <= COPY_MAX for c in CONDS)
    f3 = any(per[c]['null_size_matched_p'] < ALPHA_EACH for c in CONDS)
    ceil = per['S0']['success_rate'] >= CEILING
    out['per_input'] = per
    out['checks'] = {'F1_format': f1, 'F2_copy': f2, 'F3_above_chance': f3, 'C_ceiling_hit': ceil}
    out['decision'] = ('NO_GO_FORMAT' if not f1 else 'NO_GO_COPY' if not f2 else 'NO_GO_CHANCE' if not f3
                       else 'STOP_CEILING' if ceil else 'GO')
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('run')
    a = ap.parse_args()
    d = decide(a.run)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(d, open(a.out, 'w'), indent=1)
    print(f"Pilot decision: {d['decision']}")
    for p in d['problems']:
        print('  problem:', p)
    for c, m in (d.get('per_input') or {}).items():
        print(f"  {c}: success {m['success']}/{m['n']}; parse {m['parse']}/{m['n']}; copied {m['copied_example']}; "
              f"chance {m['null_size_matched_expected']:.1f} (p = {m['null_size_matched_p']:.4f}; needed >= "
              f"{m['null_size_matched_threshold']})")
    if d.get('checks'):
        print('  checks:', d['checks'])
    sys.exit(0 if d['decision'] == 'GO' else 3)
