"""Study 1 analysis: the pre-registered tests (4 Nov proposal) and the precision ablation (designed 14 Nov 2026).

    python3 -I tools/analyze_study1.py --primary bf16 --out runs/gb10/analysis \\
        runs/gb10/study1/bf16/shard0/<tag>.jsonl runs/gb10/study1/bf16/shard1/<tag>.jsonl \\
        runs/gb10/study1/q8_0/shard0/<tag>.jsonl ...      (every shard of every precision)

A run's label (its precision) is read from its config (qwen3-vl:8b-instruct-q8_0 -> q8_0), or given as
LABEL=path.jsonl. Shards of the same label are merged. Written: <out>/analysis.json and <out>/analysis.md.

Refuses to analyse if: a label mixes models, digests or rules; a (edit, input) pair appears twice; the same
pair has different input hashes in two labels (inputs were not identical); a stored class is not reproduced by
re-scoring. Confirmatory tests run only on the complete pre-registered set (360 test edits x C0-C3) unless
--allow-subset is given, and then every table is marked SUBSET (for tests and dry runs only).

What is computed (all pairs are matched by edit; CIs resample houses, the unit of clustering):
 Confirmatory, primary precision (proposal v14, slide 17; unchanged):
   H1  C1 vs C0, H2  C2 vs C1: exact two-sided McNemar, Holm across the two. Supported if the Holm-adjusted
       p < .05 and the gain is above 0.  Manipulation check: C1 vs C3 (McNemar).
 Pre-specified secondary (14 Nov): the same under the proposal ("deck") rule; wrong-part rate C1 vs C0;
   gains by edit type (one-part, between); sensitivity without the oracle-failure edits and over an m/k grid.
 Precision ablation (14 Nov; reference = primary):
   P1  pooled over C0-C3, success(Q) - success(ref): house-level sign-flip permutation test, Holm across the
       other precisions; 95% CI; equivalence (TOST) if the 90% CI lies inside +-5 points.
       Per input: exact McNemar, Holm across all inputs and precisions (secondary).
   P4  flips per input and pooled: DR (any change of success), NDR (correct -> incorrect), PR (incorrect ->
       correct), and class-level divergence (any change of failure class).
   P2  (exploratory) difference-in-differences of the names gain (C1-C0) and the relations gain (C2-C1).
   P3  (exploratory) failure-class counts per precision.
Statistics are in tools/stats_util.py (pure Python, cross-checked against SciPy).
"""
import argparse
import collections
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'harness'), os.path.join(ROOT, 'tools')]
import models            # noqa: E402
import score             # noqa: E402
import stats_util as su  # noqa: E402
from compare_runs import CLASSES, RunError, check_rescore, digest_of, label_of, load_run, rescore  # noqa: E402

CONDS = ('C0', 'C1', 'C2', 'C3')
FULL_EDITS = 360
MARGIN = 0.05
MK_GRID = [(m, k) for m in (0.0, 1.0, 2.0) for k in (0.5, 1.0, 2.0)]


def fail(msg):
    raise SystemExit(f'analysis refused: {msg}')


def load_all(specs):
    groups = collections.OrderedDict()
    for spec in specs:
        label, path = spec.split('=', 1) if '=' in spec and not os.path.exists(spec) else (None, spec)
        r = load_run(path)
        groups.setdefault(label or label_of(r), []).append(r)
    data = {}
    for label, runs in groups.items():
        if len({x['config']['model'] for x in runs}) != 1:
            fail(f'{label}: shards come from different models')
        if len({digest_of(x) for x in runs}) != 1:
            fail(f'{label}: shards have different model digests')
        if not all(x['config'].get('perp_rule') for x in runs):
            fail(f'{label}: every run must be scored with the frozen rule (perp)')
        if any(x['config']['set'] != 'test' for x in runs):
            fail(f'{label}: Study 1 uses the test set')
        bad = sum(check_rescore(x) for x in runs)
        if bad:
            fail(f'{label}: {bad} stored classes are not reproduced by re-scoring')
        rows = {}
        for x in runs:
            for row in x['rows']:
                key = (row['edit_id'], row['cond'])
                if key in rows:
                    fail(f'{label}: {key} appears in two shards')
                rows[key] = row
        data[label] = {'rows': rows, 'model': runs[0]['config']['model'], 'digest': digest_of(runs[0]),
                       'files': [x['path'] for x in runs]}
    return data


def check_inputs(data):
    labels = list(data)
    for i, a in enumerate(labels):
        for b in labels[i + 1:]:
            common = set(data[a]['rows']) & set(data[b]['rows'])
            bad = [k for k in common if data[a]['rows'][k]['input_sha'] != data[b]['rows'][k]['input_sha']]
            if bad:
                fail(f'inputs differ between {a} and {b} for {len(bad)} pairs (e.g. {bad[0]}); not comparable')


def ok(row, outcome):
    return 1 if row['class'] == outcome else 0


def by_house(items):
    """items: (house, value) -> list of (sum, n) tuples per house."""
    acc = collections.OrderedDict()
    for h, v in items:
        s = acc.setdefault(h, [0.0, 0])
        s[0] += v
        s[1] += 1
    return [tuple(v) for v in acc.values()]


def mean_stat(t):
    return t[0] / t[1] if t[1] else None


def rate_ci(rows, outcome, B):
    tup = by_house((r['house'], ok(r, outcome)) for r in rows)
    est, lo, hi, _ = su.cluster_bootstrap(tup, mean_stat, B=B)
    return {'n': len(rows), 'count': sum(ok(r, outcome) for r in rows), 'rate': est, 'ci95': [lo, hi]}


def paired(A, B_, B, R=None, outcome='success'):
    """A, B_: dicts (edit_id) -> row for the two arms. Difference = B_ minus A, matched by edit."""
    keys = sorted(set(A) & set(B_))
    ya = {k: ok(A[k], outcome) for k in keys}
    yb = {k: ok(B_[k], outcome) for k in keys}
    b10 = sum(yb[k] and not ya[k] for k in keys)
    b01 = sum(ya[k] and not yb[k] for k in keys)
    tup = by_house((A[k]['house'], yb[k] - ya[k]) for k in keys)
    est, lo, hi, _ = su.cluster_bootstrap(tup, mean_stat, B=B)
    _, lo90, hi90, _ = su.cluster_bootstrap(tup, mean_stat, B=B, alpha=0.10)
    out = {'n': len(keys), 'rate_a': sum(ya.values()) / len(keys) if keys else None,
           'rate_b': sum(yb.values()) / len(keys) if keys else None, 'diff': est, 'ci95': [lo, hi],
           'ci90': [lo90, hi90], 'gain_pairs': b10, 'loss_pairs': b01, 'mcnemar_p': su.mcnemar_exact(b10, b01)}
    if R:
        out['signflip_p'] = su.signflip_test([t[0] for t in tup], R=R)
    return out


def arm(rows, cond, edits=None):
    return {r['edit_id']: r for (e, c), r in rows.items() if c == cond and (edits is None or e in edits)}


def flips(P, Q, B):
    """Flip rates between reference P and comparison Q (dicts keyed by (edit, cond) -> row)."""
    keys = sorted(set(P) & set(Q))
    out = {'n': len(keys)}
    for name, f in (('DR', lambda p, q: p != q), ('NDR', lambda p, q: p and not q), ('PR', lambda p, q: q and not p)):
        tup = by_house((P[k]['house'], 1 if f(ok(P[k], 'success'), ok(Q[k], 'success')) else 0) for k in keys)
        est, lo, hi, _ = su.cluster_bootstrap(tup, mean_stat, B=B)
        out[name] = {'rate': est, 'ci95': [lo, hi]}
    out['class_divergence'] = sum(P[k]['class'] != Q[k]['class'] for k in keys) / len(keys) if keys else None
    return out


def did(rowsP, rowsQ, c_lo, c_hi, B, R):
    """Per edit: (Q[c_hi]-Q[c_lo]) - (P[c_hi]-P[c_lo]). Positive = the gain is larger at Q."""
    edits = sorted({e for (e, c) in rowsP if c == c_lo} & {e for (e, c) in rowsQ if c == c_lo})
    items = []
    for e in edits:
        try:
            d = ((ok(rowsQ[(e, c_hi)], 'success') - ok(rowsQ[(e, c_lo)], 'success'))
                 - (ok(rowsP[(e, c_hi)], 'success') - ok(rowsP[(e, c_lo)], 'success')))
        except KeyError:
            continue
        items.append((rowsP[(e, c_lo)]['house'], d))
    tup = by_house(items)
    est, lo, hi, _ = su.cluster_bootstrap(tup, mean_stat, B=B)
    return {'n': len(items), 'did': est, 'ci95': [lo, hi], 'signflip_p': su.signflip_test([t[0] for t in tup], R=R)}


def oracle_fail_edits(rows):
    """Edits the oracle mock fails under perp (computed from part boxes; same for every input)."""
    fails = set()
    seen = set()
    for (e, c), r in rows.items():
        if e in seen:
            continue
        seen.add(e)
        P = r['parts']
        b = (models.target('between', P['door'], P['window']) if r['relation'] == 'between'
             else models.target(r['relation'], P[r['anchor']]))
        strokes = score.parse(models._stroke_xml(b))
        old = score.PERP
        score.PERP = True
        try:
            if score.classify(r, P, strokes) != 'success':
                fails.add(e)
        finally:
            score.PERP = old
    return fails


def rescored(rows, perp, m=None, k=None):
    return {key: dict(r, **{'class': rescore(r, perp, m, k)}) for key, r in rows.items()}


def confirmatory(rows, B, edits=None):
    h1 = paired(arm(rows, 'C0', edits), arm(rows, 'C1', edits), B)
    h2 = paired(arm(rows, 'C1', edits), arm(rows, 'C2', edits), B)
    adj = su.holm([h1['mcnemar_p'], h2['mcnemar_p']])
    for h, a in ((h1, adj[0]), (h2, adj[1])):
        h['holm_p'] = a
        h['supported'] = bool(a < 0.05 and h['diff'] is not None and h['diff'] > 0)
    manip = paired(arm(rows, 'C3', edits), arm(rows, 'C1', edits), B)
    return {'H1_C1_vs_C0': h1, 'H2_C2_vs_C1': h2, 'manipulation_C1_vs_C3': manip}


def analyse(data, primary, B=10000, R=20000, allow_subset=False):
    if primary not in data:
        fail(f'primary label {primary!r} not among {list(data)}')
    check_inputs(data)
    P = data[primary]['rows']
    edits_p = {e for (e, c) in P}
    full = len(edits_p) == FULL_EDITS and all((e, c) in P for e in edits_p for c in CONDS)
    if not full and not allow_subset:
        fail(f'the primary run is not the complete pre-registered set ({len(edits_p)} edits, {len(P)} rows; '
             f'need {FULL_EDITS} x 4). Analyse only complete data (handoff/08_plan_to_18Nov.md).')
    status = {}
    for label, d in data.items():
        same = set(d['rows']) == set(P)
        status[label] = 'complete' if (same and full) else ('same pairs as primary (SUBSET)' if same else 'incomplete')
    res = {'tool': 'tools/analyze_study1.py (14 Nov 2026)',
           'utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'primary': primary, 'subset': not full, 'bootstrap_B': B, 'permutations_R': R,
           'labels': {k: {'model': v['model'], 'digest': v['digest'], 'files': v['files'],
                          'rows': len(v['rows']), 'status': status[k]} for k, v in data.items()}}
    # descriptive
    desc = {}
    for label, d in data.items():
        desc[label] = {}
        deck = rescored(d['rows'], perp=False)
        for c in CONDS:
            rs = [r for (e, cc), r in d['rows'].items() if cc == c]
            if not rs:
                continue
            desc[label][c] = {'success': rate_ci(rs, 'success', B),
                              'classes': {k: sum(r['class'] == k for r in rs) for k in CLASSES},
                              'success_deck_rule': sum(r['class'] == 'success'
                                                       for (e, cc), r in deck.items() if cc == c)}
    res['descriptive'] = desc
    # confirmatory and secondary, primary precision
    res['confirmatory'] = confirmatory(P, B)
    res['secondary'] = {
        'deck_rule': confirmatory(rescored(P, perp=False), B),
        'wrong_part_C1_vs_C0': paired(arm(P, 'C0'), arm(P, 'C1'), B, outcome='wrong_part'),
        'by_edit_type': {
            t: confirmatory(P, B, edits={e for (e, c), r in P.items()
                                         if (r['relation'] == 'between') == (t == 'between')})
            for t in ('one_part', 'between')},
    }
    of = oracle_fail_edits(P)
    res['secondary']['oracle_fail_edits'] = sorted(of)
    res['secondary']['without_oracle_fail_edits'] = confirmatory(P, B, edits=edits_p - of)
    grid = {}
    for m, k in MK_GRID:
        rr = rescored(P, perp=True, m=m, k=k)
        grid[f'm={m:g},k={k:g}'] = {h: {'diff': v['diff'], 'mcnemar_p': v['mcnemar_p']}
                                     for h, v in confirmatory(rr, 0).items()}
    res['secondary']['mk_grid'] = grid
    # precision ablation
    others = [l for l in data if l != primary and set(data[l]['rows']) == set(P)]
    prec = {}
    pooled_p = []
    per_input_p = []
    for q in others:
        Q = data[q]['rows']
        keys = sorted(P)
        pooled = paired({k: P[k] for k in keys}, {k: Q[k] for k in keys}, B, R=R)
        pooled['equivalent_within_5pts'] = bool(pooled['ci90'][0] is not None and
                                                -MARGIN < pooled['ci90'][0] and pooled['ci90'][1] < MARGIN)
        per_input = {c: paired(arm(P, c), arm(Q, c), B) for c in CONDS}
        prec[q] = {'pooled_vs_ref': pooled, 'per_input_vs_ref': per_input,
                   'flips': {**{c: flips({k: v for k, v in P.items() if k[1] == c},
                                         {k: v for k, v in Q.items() if k[1] == c}, B) for c in CONDS},
                             'pooled': flips(P, Q, B)},
                   'did_names_C1_minus_C0': did(P, Q, 'C0', 'C1', B, R),
                   'did_relations_C2_minus_C1': did(P, Q, 'C1', 'C2', B, R)}
        pooled_p.append(pooled['signflip_p'])
        per_input_p += [(q, c, per_input[c]['mcnemar_p']) for c in CONDS]
    for q, a in zip(others, su.holm(pooled_p)):
        prec[q]['pooled_vs_ref']['holm_p'] = a
    for (q, c, _), a in zip(per_input_p, su.holm([p for _, _, p in per_input_p])):
        prec[q]['per_input_vs_ref'][c]['holm_p'] = a
    res['precision'] = prec
    res['precision_skipped'] = [l for l in data if l != primary and l not in others]
    return res


def pct(x):
    return '—' if x is None else f'{100 * x:.1f}'


def fmt_p(p):
    return '—' if p is None else f'{p:.4g}'


def ci(c):
    return '—' if c is None or c[0] is None else f'[{100 * c[0]:.1f}, {100 * c[1]:.1f}]'


def markdown(res):
    L = [f"# Study 1 analysis ({res['utc']})", '',
         f"Primary precision: **{res['primary']}**. Bootstrap B = {res['bootstrap_B']} (houses resampled); "
         f"permutations R = {res['permutations_R']}." + (' **SUBSET: not the pre-registered analysis.**'
                                                        if res['subset'] else ''), '',
         '| Label | Model | Digest | Rows | Status |', '|---|---|---|---|---|']
    for k, v in res['labels'].items():
        L.append(f"| {k} | {v['model']} | {v['digest']} | {v['rows']} | {v['status']} |")
    L += ['', '## Success by input (perp rule; % with 95% CI)', '',
          '| Label | ' + ' | '.join(CONDS) + ' |', '|---' * (len(CONDS) + 1) + '|']
    for label, d in res['descriptive'].items():
        L.append(f'| {label} | ' + ' | '.join(
            f"{pct(d[c]['success']['rate'])} {ci(d[c]['success']['ci95'])}" if c in d else '—' for c in CONDS) + ' |')
    L += ['', '## Confirmatory tests (primary precision)', '',
          '| Test | n | Rate A → B (%) | Gain (pts, 95% CI) | Gain/loss pairs | McNemar p | Holm p | Supported |',
          '|---|---|---|---|---|---|---|---|']
    for name, h in res['confirmatory'].items():
        L.append(f"| {name} | {h['n']} | {pct(h['rate_a'])} → {pct(h['rate_b'])} | {pct(h['diff'])} {ci(h['ci95'])} | "
                 f"{h['gain_pairs']}/{h['loss_pairs']} | {h['mcnemar_p']:.4g} | {fmt_p(h.get('holm_p'))} | "
                 f"{h.get('supported', '—')} |")
    if res['precision']:
        L += ['', '## Precision ablation (vs the primary precision)', '',
              '| Precision | Pooled change (pts, 95% CI) | 90% CI | Equivalent ±5 | Sign-flip p | Holm p | '
              'DR % | NDR % | PR % |', '|---|---|---|---|---|---|---|---|---|']
        for q, v in res['precision'].items():
            p, f = v['pooled_vs_ref'], v['flips']['pooled']
            L.append(f"| {q} | {pct(p['diff'])} {ci(p['ci95'])} | {ci(p['ci90'])} | {p['equivalent_within_5pts']} | "
                     f"{p['signflip_p']:.4g} | {p['holm_p']:.4g} | {pct(f['DR']['rate'])} {ci(f['DR']['ci95'])} | "
                     f"{pct(f['NDR']['rate'])} | {pct(f['PR']['rate'])} |")
        L += ['', 'Exploratory: change of the names gain (C1−C0) and relations gain (C2−C1) at each precision', '',
              '| Precision | Names DiD (pts, 95% CI) | p | Relations DiD (pts, 95% CI) | p |', '|---|---|---|---|---|']
        for q, v in res['precision'].items():
            a, b = v['did_names_C1_minus_C0'], v['did_relations_C2_minus_C1']
            L.append(f"| {q} | {pct(a['did'])} {ci(a['ci95'])} | {a['signflip_p']:.3g} | "
                     f"{pct(b['did'])} {ci(b['ci95'])} | {b['signflip_p']:.3g} |")
    if res.get('precision_skipped'):
        L += ['', f"Not compared (not the same pairs as the primary run): {', '.join(res['precision_skipped'])}"]
    L += ['', 'Report every row, including nulls. Mock or SUBSET outputs are not results.']
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--primary', default='bf16')
    ap.add_argument('--out', required=True)
    ap.add_argument('--B', type=int, default=10000)
    ap.add_argument('--R', type=int, default=20000)
    ap.add_argument('--allow-subset', action='store_true', help='tests and dry runs only; marks every table SUBSET')
    ap.add_argument('runs', nargs='+')
    a = ap.parse_args()
    try:
        data = load_all(a.runs)
    except RunError as e:
        raise SystemExit(f'cannot load runs: {e}')
    res = analyse(data, a.primary, a.B, a.R, a.allow_subset)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, 'analysis.json'), 'w') as f:
        json.dump(res, f, indent=1)
    with open(os.path.join(a.out, 'analysis.md'), 'w') as f:
        f.write(markdown(res))
    print(markdown(res))
