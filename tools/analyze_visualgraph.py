"""Stage 3 visual-graph analysis (pre-registered 20 Nov 2026 in handoff/13_prereg_visualgraph.md, before output).

    python3 -I tools/analyze_visualgraph.py --out runs/stage3_visual/analysis runs/stage3_visual/q8_0/<tag>.jsonl

The same tests as Stage 1 (tools/analyze_graphcheck.py, reused unchanged), with V0, V1, V2 in the roles of
GN, GE, GR:
  V-A  drawn relations, given drawn nodes:  V1 vs V0   (exact McNemar, Holm across the two)
  V-B  the model reads the drawn edges:     V1 vs V2
Also: flips V1 vs V2, by edit type, wrong-part rate V1 vs V0, truncation. Descriptive only: Stage 1's GN/GE/GR
(same edits, same output limit, graph given as text).
"""
import argparse
import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import analyze_graphcheck as agc  # noqa: E402

MAP = {'V0': 'GN', 'V1': 'GE', 'V2': 'GR'}
NAMES = {'G-A_GE_vs_GN': 'V-A_V1_vs_V0', 'G-B_GE_vs_GR': 'V-B_V1_vs_V2'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--B', type=int, default=10000)
    ap.add_argument('--n-edits', type=int, default=agc.N_EDITS, help='dry runs only')
    ap.add_argument('run')
    a = ap.parse_args()
    tmp = os.path.join(a.out, '_mapped.jsonl')
    os.makedirs(a.out, exist_ok=True)
    with open(a.run) as f, open(tmp, 'w') as g:
        for line in f:
            r = json.loads(line)
            if r['cond'] not in MAP:
                agc.fail(f"unexpected input {r['cond']}")
            r['cond'] = MAP[r['cond']]
            g.write(json.dumps(r) + '\n')
    cfg_src = a.run.replace('.jsonl', '.config.json')
    with open(cfg_src) as f, open(tmp.replace('.jsonl', '.config.json'), 'w') as g:
        g.write(f.read())
    try:
        rows, cfg = agc.load(tmp, a.n_edits)
        res = agc.analyse(rows, a.B)
    finally:
        os.remove(tmp)
        os.remove(tmp.replace('.jsonl', '.config.json'))
    inv = {v: k for k, v in MAP.items()}
    res['descriptive'] = {inv[k]: v for k, v in res['descriptive'].items()}
    res['confirmatory'] = {NAMES[k]: v for k, v in res['confirmatory'].items()}
    res['edge_use_flips_V1_vs_V2'] = res.pop('edge_use_flips_GE_vs_GR')
    res['wrong_part_V1_vs_V0'] = res.pop('wrong_part_GE_vs_GN')
    res['by_edit_type'] = {t: {('V-A' if k == 'G-A' else 'V-B'): v for k, v in d.items()} for t, d in res['by_edit_type'].items()}
    log = os.path.join(os.path.dirname(a.run), 'cache_ollama', 'calls_log.jsonl')
    if os.path.exists(log):
        c = collections.Counter((json.loads(l)['cond'], json.loads(l)['done_reason']) for l in open(log))
        res['truncation'] = {k: {kk[1]: v for kk, v in c.items() if kk[0] == k} for k in MAP}
    st1 = os.path.join(ROOT, 'runs/stage1_graph/analysis/analysis.json')
    if os.path.exists(st1):
        s1 = json.load(open(st1))['descriptive']
        res['stage1_text_graph_reference'] = {k: s1[k]['success'] for k in ('GN', 'GE', 'GR')}
    res['run'] = {'file': os.path.relpath(a.run, ROOT), 'model': cfg['model'], 'dry_run': a.n_edits != agc.N_EDITS}
    json.dump(res, open(os.path.join(a.out, 'analysis.json'), 'w'), indent=1)

    def p(x):
        return f'{100 * x:.1f}'
    L = ['# Stage 3 visual-graph arm', '', '| Input | Success % (95% CI) | Classes |', '|---|---|---|']
    for k in MAP:
        s = res['descriptive'][k]['success']
        L.append(f"| {k} | {p(s['rate'])} [{p(s['ci95'][0])}, {p(s['ci95'][1])}] | {res['descriptive'][k]['classes']} |")
    L += ['', '| Test | Rates (%) | Diff (pts, 95% CI) | Gain/loss | McNemar p | Holm p | Supported |', '|---|---|---|---|---|---|---|']
    for k, t in res['confirmatory'].items():
        L.append(f"| {k} | {p(t['rate_a'])} -> {p(t['rate_b'])} | {p(t['diff'])} [{p(t['ci95'][0])}, {p(t['ci95'][1])}] | "
                 f"{t['gain_pairs']}/{t['loss_pairs']} | {t['mcnemar_p']:.4g} | {t['holm_p']:.4g} | {t['supported']} |")
    f = res['edge_use_flips_V1_vs_V2']
    L += ['', f"Flips V1 vs V2: DR {p(f['DR']['rate'])}%, class divergence {p(f['class_divergence'])}%.", '',
          'Report every row, including nulls. Stage 1 text-graph rates are descriptive only.']
    md = '\n'.join(L)
    open(os.path.join(a.out, 'analysis.md'), 'w').write(md + '\n')
    print(md)


if __name__ == '__main__':
    main()
