"""Stage 1 graph check analysis (pre-registered 19 Nov 2026 in handoff/10_plan_stage2.md, before any output).

    python3 -I tools/analyze_graphcheck.py --out runs/stage1_graph/analysis runs/stage1_graph/q8_0/<tag>.jsonl

Inputs: one complete run of the 360 test edits under GN, GE and GR (harness/run_graph.py). The tool refuses
partial data, duplicate (edit, input) pairs, a run not scored with perp, and stored classes that re-scoring
does not reproduce. Statistics reuse tools/analyze_study1.py and tools/stats_util.py unchanged.

Pre-registered tests (exact two-sided McNemar on paired edits, Holm across the two; supported if the adjusted
p < .05 and the difference is above 0; 95% CIs from house-cluster bootstrap, 10,000 draws):
  G-A  relations, given the nodes:  GE vs GN
  G-B  the model uses the edges:     GE vs GR
Also reported: flip rates between GE and GR (DR, NDR, PR; class divergence); the same tests by edit type
(one-part, between); the wrong-part rate GE vs GN; truncation counts per input (from calls_log.jsonl).
Descriptive only (no test; different output limit): Study 1's C1 and C2 success at q8_0.
"""
import argparse
import collections
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'harness'))
import analyze_study1 as a1  # noqa: E402
import score                 # noqa: E402
import stats_util as su      # noqa: E402

CONDS = ('GN', 'GE', 'GR')
N_EDITS = 360


def fail(msg):
    raise SystemExit(f'refused: {msg}')


def load(path, n_edits=N_EDITS):
    rows, seen = {}, set()
    for line in open(path):
        r = json.loads(line)
        key = (r['edit_id'], r['cond'])
        if key in seen:
            fail(f'duplicate row {key}')
        seen.add(key)
        if r['cond'] not in CONDS:
            fail(f'unexpected input {r["cond"]}')
        rows[key] = r
    edits = {e for e, _ in rows}
    if len(edits) != n_edits or any((e, c) not in rows for e in edits for c in CONDS):
        fail(f'incomplete: {len(rows)} rows for {len(edits)} edits; need {n_edits} x {len(CONDS)}')
    cfg = json.load(open(path.replace('.jsonl', '.config.json')))
    if not cfg.get('perp_rule'):
        fail('run was not scored with the perp rule')
    score.PERP = True
    for r in rows.values():
        if score.classify(r, r['parts'], r['added'] or []) != r['class']:
            fail(f'stored class not reproduced for {r["edit_id"]} {r["cond"]}')
    return rows, cfg


def truncation(run_dir):
    log = os.path.join(run_dir, 'cache_ollama', 'calls_log.jsonl')
    if not os.path.exists(log):
        return None
    c = collections.Counter()
    for line in open(log):
        r = json.loads(line)
        c[(r['cond'], r['done_reason'])] += 1
    return {cond: {k[1]: v for k, v in c.items() if k[0] == cond} for cond in CONDS}


def analyse(rows, B=10000):
    arm = {c: {e: r for (e, cc), r in rows.items() if cc == c} for c in CONDS}
    one = {e for e, r in arm['GE'].items() if r['relation'] != 'between'}
    btw = {e for e, r in arm['GE'].items() if r['relation'] == 'between'}

    def sub(d, keep):
        return {e: r for e, r in d.items() if e in keep}

    res = {'descriptive': {c: {'success': a1.rate_ci(list(arm[c].values()), 'success', B),
                               'classes': dict(collections.Counter(r['class'] for r in arm[c].values()))}
                           for c in CONDS}}
    ga = a1.paired(arm['GN'], arm['GE'], B)
    gb = a1.paired(arm['GR'], arm['GE'], B)
    for t, p in zip((ga, gb), su.holm([ga['mcnemar_p'], gb['mcnemar_p']])):
        t['holm_p'] = p
        t['supported'] = bool(p < 0.05 and t['diff'] > 0)
    res['confirmatory'] = {'G-A_GE_vs_GN': ga, 'G-B_GE_vs_GR': gb}
    res['edge_use_flips_GE_vs_GR'] = a1.flips({(e, 'X'): r for e, r in arm['GE'].items()},
                                              {(e, 'X'): r for e, r in arm['GR'].items()}, B)
    res['by_edit_type'] = {name: {'G-A': a1.paired(sub(arm['GN'], keep), sub(arm['GE'], keep), B),
                                  'G-B': a1.paired(sub(arm['GR'], keep), sub(arm['GE'], keep), B)}
                           for name, keep in (('one_part', one), ('between', btw))}
    res['wrong_part_GE_vs_GN'] = a1.paired(arm['GN'], arm['GE'], B, outcome='wrong_part')
    return res


def study1_reference():
    out = {}
    for f in glob.glob(os.path.join(ROOT, 'runs/rtx5080/study1/q8_0/*.jsonl')):
        for line in open(f):
            r = json.loads(line)
            if r['cond'] in ('C1', 'C2'):
                d = out.setdefault(r['cond'], [0, 0])
                d[0] += r['class'] == 'success'
                d[1] += 1
    return {c: {'success': v[0], 'n': v[1], 'rate': v[0] / v[1]} for c, v in out.items()}


def markdown(res, cfg):
    def p(x):
        return f'{100 * x:.1f}'

    L = [f"# Stage 1 graph check ({cfg['run']})", '', f"Model: {cfg['model']}; perp rule; {N_EDITS} test edits.", '',
         '| Input | Success % (95% CI) | Classes |', '|---|---|---|']
    for c in CONDS:
        s = res['descriptive'][c]['success']
        L.append(f"| {c} | {p(s['rate'])} [{p(s['ci95'][0])}, {p(s['ci95'][1])}] | {res['descriptive'][c]['classes']} |")
    L += ['', '| Test | Rates (%) | Diff (pts, 95% CI) | Gain/loss | McNemar p | Holm p | Supported |',
          '|---|---|---|---|---|---|---|']
    for k, t in res['confirmatory'].items():
        L.append(f"| {k} | {p(t['rate_a'])} -> {p(t['rate_b'])} | {p(t['diff'])} [{p(t['ci95'][0])}, "
                 f"{p(t['ci95'][1])}] | {t['gain_pairs']}/{t['loss_pairs']} | {t['mcnemar_p']:.4g} | "
                 f"{t['holm_p']:.4g} | {t['supported']} |")
    f = res['edge_use_flips_GE_vs_GR']
    L += ['', f"Edge-use flips GE vs GR: DR {p(f['DR']['rate'])}%, NDR {p(f['NDR']['rate'])}%, PR "
          f"{p(f['PR']['rate'])}%, class divergence {p(f['class_divergence'])}%.", '',
          'Report every row, including nulls. Study 1 reference rates are descriptive only (different output limit).']
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--B', type=int, default=10000)
    ap.add_argument('--n-edits', type=int, default=N_EDITS, help='dry runs only; the real analysis needs 360')
    ap.add_argument('run', help='the complete .jsonl of the graph-check run')
    a = ap.parse_args()
    rows, cfg = load(a.run, a.n_edits)
    res = analyse(rows, a.B)
    res['truncation'] = truncation(os.path.dirname(a.run))
    res['study1_reference_q8_0'] = study1_reference()
    res['run'] = {'file': os.path.relpath(a.run, ROOT), 'model': cfg['model'], 'sampling': cfg.get('sampling'),
                  'n_edits_required': a.n_edits, 'dry_run': a.n_edits != N_EDITS}
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, 'analysis.json'), 'w'), indent=1)
    md = markdown(res, cfg)
    open(os.path.join(a.out, 'analysis.md'), 'w').write(md + '\n')
    print(md)


if __name__ == '__main__':
    main()
