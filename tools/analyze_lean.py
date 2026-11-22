"""Stage 4 analysis (pre-registered 22 Nov 2026 in handoff/17_prereg_leangraph.md, before any Stage 4 output).

    python3 -I tools/analyze_lean.py --out runs/stage4_lean/analysis runs/stage4_lean/test/<tag>.jsonl \
        --study2 runs/study2/test/<tag>.jsonl

Input: one complete run of the 400 Study 2 test edits under S1, L1, L2, L3. Refuses partial data, duplicates and
stored classes that re-scoring does not reproduce. The cluster is the scene.

Confirmatory (exact two-sided McNemar; Holm across the three; supported if adjusted p < .05 and the sign is as stated):
  H-L1  lean relations help where needed:  L1 > S1 on the 200 repeated-anchor edits
  H-L2  lean relation content is used:     L1 > L2 on the 200 repeated-anchor edits
  H-L3  length alone costs accuracy:       L3 < S1 on all 400 edits
Secondary (reported, not corrected): the three contrasts on all edits and by kind; wrong-instance rate L1 vs S1 on
repeated edits; every contrast under the stricter rule "success and the added box's centre outside the anchor box";
L3 vs Study 2's S2 and S1 vs Study 2's S1 (separate runs: descriptive and a run-to-run agreement check);
class tables; truncation.
"""
import argparse
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, 'harness')]
import analyze_study1 as a1  # noqa: E402
import scenes                # noqa: E402
import score                 # noqa: E402
import stats_util as su      # noqa: E402

CONDS = ('S1', 'L1', 'L2', 'L3')


def fail(msg):
    raise SystemExit(f'refused: {msg}')


def load(path, conds):
    rows = {}
    score.PERP = True
    for line in open(path):
        r = json.loads(line)
        if r['cond'] not in conds:
            continue
        key = (r['edit_id'], r['cond'])
        if key in rows:
            fail(f'duplicate {key}')
        if scenes.classify(r, r['objects'], r['added'] or []) != r['class']:
            fail(f'stored class not reproduced for {key}')
        r['house'] = r['scene']
        rows[key] = r
    edits = {e for e, _ in rows}
    if len(edits) != 400 or any((e, c) not in rows for e in edits for c in conds):
        fail(f'incomplete: {len(rows)} rows for {len(edits)} edits; need 400 x {len(conds)}')
    return rows


def strict(rows):
    """Copy with success demoted when the added box's centre lies inside the anchor box."""
    out = {}
    for k, r in rows.items():
        r2 = dict(r)
        if r['class'] == 'success':
            B = r['added_box']
            A = next(o['box'] for o in r['objects'] if o['id'] == r['anchor_id'])
            cx, cy = (B[0] + B[2]) / 2, (B[1] + B[3]) / 2
            if A[0] <= cx <= A[2] and A[1] <= cy <= A[3]:
                r2['class'] = 'on_anchor'
        out[k] = r2
    return out


def contrasts(rows, B):
    kinds = {'all': None}
    for kind in ('repeated', 'unique'):
        kinds[kind] = {e for (e, c), r in rows.items() if c == 'S1' and r['kind'] == kind}
    out = {}
    for name, (a, b) in {'L1_vs_S1': ('S1', 'L1'), 'L1_vs_L2': ('L2', 'L1'), 'L3_vs_S1': ('S1', 'L3')}.items():
        out[name] = {k: a1.paired(a1.arm(rows, a, ed), a1.arm(rows, b, ed), B) for k, ed in kinds.items()}
    return out, kinds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('jsonl')
    ap.add_argument('--study2', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--B', type=int, default=10000)
    args = ap.parse_args()
    rows = load(args.jsonl, CONDS)
    cfg = json.load(open(args.jsonl.replace('.jsonl', '.config.json')))
    if cfg['model'].startswith('mock'):
        fail('mock run: not a result')
    con, kinds = contrasts(rows, args.B)
    conf = {'H-L1_L1_vs_S1_repeated': con['L1_vs_S1']['repeated'], 'H-L2_L1_vs_L2_repeated': con['L1_vs_L2']['repeated'],
            'H-L3_L3_vs_S1_all': con['L3_vs_S1']['all']}
    want = {'H-L1_L1_vs_S1_repeated': 1, 'H-L2_L1_vs_L2_repeated': 1, 'H-L3_L3_vs_S1_all': -1}
    for (k, t), hp in zip(conf.items(), su.holm([t['mcnemar_p'] for t in conf.values()])):
        t['holm_p'] = hp
        t['supported'] = bool(hp < 0.05 and t['diff'] * want[k] > 0)
    desc = {}
    for c in CONDS:
        arm = list(a1.arm(rows, c).values())
        desc[c] = {'success': a1.rate_ci(arm, 'success', args.B),
                   'classes': dict(collections.Counter(r['class'] for r in arm)),
                   'by_kind': {k: a1.rate_ci([r for r in arm if r['kind'] == k], 'success', args.B)
                               for k in ('unique', 'repeated')}}
    rep = kinds['repeated']
    old = load(args.study2, ('S1', 'S2'))
    both = {**{(e, 'old' + c): r for (e, c), r in old.items()}, **rows}
    s1_new, s1_old = a1.arm(rows, 'S1'), a1.arm(old, 'S1')
    res = {'descriptive': desc, 'confirmatory': conf, 'secondary': {
        'contrasts': con,
        'wrong_instance_L1_vs_S1_repeated': a1.paired(a1.arm(rows, 'S1', rep), a1.arm(rows, 'L1', rep), args.B,
                                                      outcome='wrong_instance'),
        'strict_outside_anchor': contrasts(strict(rows), args.B)[0],
        'L3_vs_study2_S2_separate_runs': a1.paired(a1.arm(both, 'oldS2'), a1.arm(rows, 'L3'), args.B),
        'S1_rerun_vs_study2_S1': {'same_class': sum(s1_new[e]['class'] == s1_old[e]['class'] for e in s1_new),
                                  'same_raw': sum(s1_new[e]['raw'] == s1_old[e]['raw'] for e in s1_new),
                                  'same_input_sha': sum(s1_new[e]['input_sha'] == s1_old[e]['input_sha'] for e in s1_new),
                                  'n': len(s1_new),
                                  'success_new': sum(r['class'] == 'success' for r in s1_new.values()),
                                  'success_old': sum(r['class'] == 'success' for r in s1_old.values())}},
        'run': {'file': os.path.relpath(args.jsonl, ROOT), 'model': cfg['model'], 'sampling': cfg['sampling']}}
    log = os.path.join(os.path.dirname(args.jsonl), 'cache_ollama', 'calls_log.jsonl')
    if os.path.exists(log):
        t = collections.defaultdict(collections.Counter)
        for line in open(log):
            r = json.loads(line)
            t[r['cond']][r['done_reason']] += 1
        res['truncation'] = {c: dict(v) for c, v in t.items()}
    os.makedirs(args.out, exist_ok=True)
    json.dump(res, open(os.path.join(args.out, 'analysis.json'), 'w'), indent=1)
    for c in CONDS:
        s = desc[c]['success']
        print(f"{c}: {100 * s['rate']:.1f}% [{100 * s['ci95'][0]:.1f}, {100 * s['ci95'][1]:.1f}]  "
              f"unique {100 * desc[c]['by_kind']['unique']['rate']:.1f}  repeated {100 * desc[c]['by_kind']['repeated']['rate']:.1f}  {desc[c]['classes']}")
    for k, t in conf.items():
        print(f"{k}: {100 * t['diff']:+.1f} [{100 * t['ci95'][0]:.1f}, {100 * t['ci95'][1]:.1f}] gain/loss {t['gain_pairs']}/{t['loss_pairs']} "
              f"p={t['mcnemar_p']:.4g} holm={t['holm_p']:.4g} supported={t['supported']}")
    print('S1 rerun vs Study 2 S1:', res['secondary']['S1_rerun_vs_study2_S1'])


if __name__ == '__main__':
    main()
