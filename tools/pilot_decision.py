"""Go/no-go decision for Study 1 from the pilot (feasibility set, C0 and C1, primary precision). Floor rule D5.

    python3 -I tools/pilot_decision.py --spg <house.ndjson> --out runs/gb10/pilot/pilot_decision.json \\
        runs/gb10/pilot/bf16/shard0/<tag>.jsonl runs/gb10/pilot/bf16/shard1/<tag>.jsonl

Designed 14 Nov 2026 at the owner's request ("I don't know at all, you can design and summarize to me"),
before any model output exists. The rule is fixed here; do not change it after seeing pilot outputs.

Inputs: all shards of ONE pilot run at the primary precision, scored with the frozen rule (perp). The tool
refuses mixed models, digests, rules or sets, and an incomplete pilot (all 50 feasibility edits x C0, C1).

Checks, on the 50 feasibility edits, separately for C0 and C1:
  F1 format     parseable output (class != no_output) in >= 90% of edits (>= 45/50) in BOTH inputs
  F2 copying    copied the in-context example house in <= 10% of edits (<= 5/50) in BOTH inputs
                (same detector as tools/diagnose_outputs.py)
  F3 chance     in AT LEAST ONE of C0, C1 the success count beats a size-matched random-placement null:
                one-sided exact p < 0.025 (0.05 split over the two inputs). For each output, a box of the
                model's own width and height is dropped at R uniform positions in the sketch's extent
                (as the random mock does) and scored with the same rule; p_i is its success share; the
                count under the null is Poisson-binomial(p_1..p_n). Outputs with no strokes get p_i = 0.
  C  ceiling    C0 success >= 80% (>= 40/50): the proposal's stop rule (names cannot show a gain).
Decision, in this order: NO_GO_FORMAT (F1 fails), NO_GO_COPY (F2), NO_GO_CHANCE (F3), STOP_CEILING (C), GO.
Every check is computed and reported whatever the decision. A no-go is a finding about this model and
setup; report it. It is not a reason to change prompts, rules or thresholds.

The file written is the "gate" that Study 1 configs require (harness/run_config.py).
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
import build             # noqa: E402
import models            # noqa: E402
import run               # noqa: E402
import score             # noqa: E402
import stats_util as su  # noqa: E402
from compare_runs import RunError, check_rescore, digest_of, load_run  # noqa: E402
from diagnose_outputs import copied_example  # noqa: E402

RULE = 'perp'
CONDS = ('C0', 'C1')
PARSE_MIN, COPY_MAX, CEILING = 0.90, 0.10, 0.80
ALPHA_EACH = 0.025
R_NULL = 2000


def placement_p(row, house, R=R_NULL, w=None, h=None):
    """Share of R uniform placements of a w x h box (default: the output's own box) that pass the rule."""
    if w is None:
        if not row.get('added_box'):
            return 0.0
        b = row['added_box']
        w, h = b[2] - b[0], b[3] - b[1]
    rng = random.Random(f"null|{row['edit_id']}|{row['cond']}|{w}|{h}")
    ext = house['extent']
    old = score.PERP
    score.PERP = True
    try:
        hits = 0
        for _ in range(R):
            x, y = rng.uniform(ext[0], ext[2]), rng.uniform(ext[1], ext[3])
            bx = [x - w / 2, y - h / 2, x + w / 2, y + h / 2]
            strokes = [[(int(round(bx[0])), int(round(bx[3]))), (int(round(bx[2])), int(round(bx[1])))]]
            strokes = [[(min(max(px, 1), 50), min(max(py, 1), 50)) for px, py in s] for s in strokes]
            hits += score.classify(row, row['parts'], strokes) == 'success'
        return hits / R
    finally:
        score.PERP = old


def decide(runs, spg_path, R=R_NULL):
    rows = [r for run_ in runs for r in run_['rows']]
    cfgs = [run_['config'] for run_ in runs]
    problems = []
    if len({c['model'] for c in cfgs}) != 1:
        problems.append('runs come from different models')
    if len({digest_of(x) for x in runs}) != 1:
        problems.append('runs have different model digests')
    if not all(c.get('perp_rule') for c in cfgs):
        problems.append(f'every run must be scored with the frozen rule ({RULE})')
    if any(c['set'] != 'feasibility' for c in cfgs):
        problems.append('the pilot uses the feasibility set only')
    bad = sum(check_rescore(x) for x in runs)
    if bad:
        problems.append(f'{bad} stored classes are not reproduced by re-scoring (outputs edited?)')
    data, qual, sp, edits = run.prepare(spg_path)
    want = {(e['edit_id'], c) for e in edits if e['set'] == 'feasibility' for c in CONDS}
    have = {(r['edit_id'], r['cond']) for r in rows}
    if len(have) != len(rows):
        problems.append(f'{len(rows) - len(have)} duplicate (edit, input) rows across the files given (a rerun?)')
    missing = sorted(want - have)
    if missing:
        problems.append(f'incomplete pilot: {len(missing)} of {len(want)} (edit, input) pairs missing')
    spg16 = hashlib.sha256(open(spg_path, 'rb').read()).hexdigest()[:16]
    if any(c.get('spg_sha256_16') != spg16 for c in cfgs):
        problems.append('the SPG file given here is not the one the runs used')
    out = {'tool': 'tools/pilot_decision.py (14 Nov 2026)', 'rule': RULE,
           'utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'model': cfgs[0]['model'] if cfgs else None, 'digest': digest_of(runs[0]) if runs else None,
           'inputs': [{'path': x['path'], 'sha256': hashlib.sha256(open(x['path'], 'rb').read()).hexdigest()}
                      for x in runs],
           'thresholds': {'parse_min': PARSE_MIN, 'copy_max': COPY_MAX, 'ceiling_C0': CEILING,
                          'alpha_each_input': ALPHA_EACH, 'null_placements': R},
           'problems': problems}
    if problems:
        out['decision'] = 'INVALID'
        return out
    houses = {}
    per = {}
    for cond in CONDS:
        rs = [r for r in rows if r['cond'] == cond and (r['edit_id'], cond) in want]
        n = len(rs)
        succ = sum(r['class'] == 'success' for r in rs)
        parse = sum(r['class'] != 'no_output' for r in rs)
        copied = sum(copied_example(score.parse(r.get('raw') or '')) for r in rs)
        ps, ps3 = [], []
        for r in rs:
            h = houses.setdefault(r['house'], build.house(data, r['house']))
            ps.append(placement_p(r, h, R))
            ps3.append(placement_p(r, h, R, w=3, h=3))
        p_size = su.poisson_binomial_sf(ps, succ)
        p_fixed = su.poisson_binomial_sf(ps3, succ)
        k_size = next((k for k in range(n + 2) if su.poisson_binomial_sf(ps, k) < ALPHA_EACH), None)
        lo, hi = su.clopper_pearson(succ, n)
        per[cond] = {'n': n, 'success': succ, 'success_rate': succ / n, 'success_ci95': [lo, hi],
                     'parse': parse, 'parse_rate': parse / n, 'copied_example': copied, 'copy_rate': copied / n,
                     'null_size_matched_expected': sum(ps), 'null_size_matched_p': p_size,
                     'null_size_matched_threshold': k_size,
                     'null_3x3_expected': sum(ps3), 'null_3x3_p': p_fixed}
    f1 = all(per[c]['parse_rate'] >= PARSE_MIN for c in CONDS)
    f2 = all(per[c]['copy_rate'] <= COPY_MAX for c in CONDS)
    f3 = any(per[c]['null_size_matched_p'] < ALPHA_EACH for c in CONDS)
    ceil = per['C0']['success_rate'] >= CEILING
    out['per_input'] = per
    out['checks'] = {'F1_format': f1, 'F2_copy': f2, 'F3_above_chance': f3, 'C_ceiling_hit': ceil}
    out['decision'] = ('NO_GO_FORMAT' if not f1 else 'NO_GO_COPY' if not f2 else 'NO_GO_CHANCE' if not f3
                       else 'STOP_CEILING' if ceil else 'GO')
    return out


def summary(d):
    lines = [f"Pilot decision: {d['decision']}  (rule {d['rule']}, model {d['model']}, digest {d['digest']})"]
    for p in d['problems']:
        lines.append(f'  problem: {p}')
    for cond, m in (d.get('per_input') or {}).items():
        lines.append(f"  {cond}: success {m['success']}/{m['n']} ({m['success_rate']:.0%}, 95% CI "
                     f"{m['success_ci95'][0]:.0%}-{m['success_ci95'][1]:.0%}); parse {m['parse']}/{m['n']}; "
                     f"copied example {m['copied_example']}/{m['n']}; size-matched chance "
                     f"{m['null_size_matched_expected']:.1f}/{m['n']} (p = {m['null_size_matched_p']:.4f}; "
                     f"needed >= {m['null_size_matched_threshold']}); 3x3 chance {m['null_3x3_expected']:.1f}")
    if d.get('checks'):
        lines.append('  checks: ' + ', '.join(f'{k}={v}' for k, v in d['checks'].items()))
    return '\n'.join(lines)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--spg', required=True)
    ap.add_argument('--out', required=True, help='decision JSON to write (the gate file)')
    ap.add_argument('runs', nargs='+', help='the .jsonl files of every shard of the primary-precision pilot')
    a = ap.parse_args()
    try:
        runs = [load_run(p) for p in a.runs]
    except RunError as e:
        raise SystemExit(f'cannot load runs: {e}')
    d = decide(runs, a.spg)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'w') as f:
        json.dump(d, f, indent=1)
    print(summary(d))
    print(f'written: {a.out}')
    sys.exit(0 if d['decision'] == 'GO' else 3)
