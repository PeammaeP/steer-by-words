"""Study 2 analysis (pre-registered 19 Nov 2026 in handoff/11_prereg_study2.md, before any Study 2 output).

    python3 -I tools/analyze_study2.py --out runs/study2/analysis runs/study2/test/<tag>.jsonl

Input: one complete run of the 400 test edits (100 scenes x 2 unique + 2 repeated) under S0-S4. Refuses
partial data, duplicates and stored classes that re-scoring does not reproduce. The cluster is the scene.

Confirmatory (Holm across the three; supported if the adjusted p < .05 and the estimate is above 0):
  H1s  names:      S1 vs S0, exact two-sided McNemar on paired edits
  H2s  relations:  S2 vs S1, exact two-sided McNemar
  H3   ambiguity:  (S2 - S1) on repeated-anchor edits minus (S2 - S1) on unique-anchor edits; estimate = difference
                   of the two means; p from 20,000 permutations of the edit-type labels within each scene
                   (two-sided); 95% CI from a scene-cluster bootstrap (10,000 draws)
Checks: S1 vs S3 (names used), S2 vs S4 and flip rates (graph used).
Secondary: H1s and H2s within each edit type; wrong-instance rate S2 vs S1 on repeated edits; class tables;
truncation counts (calls_log.jsonl). Every row is reported, including nulls.
"""
import argparse
import collections
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, 'harness')]
import analyze_study1 as a1  # noqa: E402
import scenes                # noqa: E402
import score                 # noqa: E402
import stats_util as su      # noqa: E402

N_EDITS = 400


def fail(msg):
    raise SystemExit(f'refused: {msg}')


def load(path, n_edits=N_EDITS):
    rows = {}
    for line in open(path):
        r = json.loads(line)
        key = (r['edit_id'], r['cond'])
        if key in rows:
            fail(f'duplicate {key}')
        r['house'] = r['scene']                       # the cluster, for the shared Study 1 helpers
        rows[key] = r
    edits = {e for e, _ in rows}
    if len(edits) != n_edits or any((e, c) not in rows for e in edits for c in scenes.CONDS):
        fail(f'incomplete: {len(rows)} rows for {len(edits)} edits; need {n_edits} x {len(scenes.CONDS)}')
    score.PERP = True
    for r in rows.values():
        if scenes.classify(r, r['objects'], r['added'] or []) != r['class']:
            fail(f'stored class not reproduced for {r["edit_id"]} {r["cond"]}')
    return rows, json.load(open(path.replace('.jsonl', '.config.json')))


def h3(arm, B=10000, R=20000, seed=20261119):
    """Per edit d = success(S2) - success(S1); estimate = mean(d | repeated) - mean(d | unique)."""
    by = collections.defaultdict(list)
    for e, r in arm['S2'].items():
        d = (r['class'] == 'success') - (arm['S1'][e]['class'] == 'success')
        by[r['scene']].append((r['kind'], d))
    scenes_ = sorted(by)

    def est(items):
        rep = [d for k, d in items if k == 'repeated']
        uni = [d for k, d in items if k == 'unique']
        return (np.mean(rep) if rep else 0.0) - (np.mean(uni) if uni else 0.0)

    flat = [x for s in scenes_ for x in by[s]]
    obs = est(flat)
    rng = random.Random(seed)
    ge = 0
    for _ in range(R):
        perm = []
        for s in scenes_:
            kinds = [k for k, _ in by[s]]
            rng.shuffle(kinds)
            perm += list(zip(kinds, [d for _, d in by[s]]))
        ge += abs(est(perm)) >= abs(obs) - 1e-12
    boots = []
    rb = random.Random(seed + 1)
    for _ in range(B):
        pick = [rb.choice(scenes_) for _ in scenes_]
        boots.append(est([x for s in pick for x in by[s]]))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {'n_edits': len(flat), 'n_scenes': len(scenes_), 'diff': float(obs), 'ci95': [float(lo), float(hi)],
            'perm_p': (ge + 1) / (R + 1),
            'gain_repeated': float(np.mean([d for k, d in flat if k == 'repeated'])),
            'gain_unique': float(np.mean([d for k, d in flat if k == 'unique']))}


def analyse(rows, B=10000, R=20000):
    arm = {c: {e: r for (e, cc), r in rows.items() if cc == c} for c in scenes.CONDS}
    kinds = {k: {e for e, r in arm['S1'].items() if r['kind'] == k} for k in ('unique', 'repeated')}

    def sub(c, keep):
        return {e: r for e, r in arm[c].items() if e in keep}

    res = {'descriptive': {c: {'success': a1.rate_ci(list(arm[c].values()), 'success', B),
                               'classes': dict(collections.Counter(r['class'] for r in arm[c].values())),
                               'by_kind': {k: a1.rate_ci(list(sub(c, kinds[k]).values()), 'success', B) for k in kinds}}
                           for c in scenes.CONDS}}
    t1 = a1.paired(arm['S0'], arm['S1'], B)
    t2 = a1.paired(arm['S1'], arm['S2'], B)
    t3 = h3(arm, B, R)
    for t, p in zip((t1, t2, t3), su.holm([t1['mcnemar_p'], t2['mcnemar_p'], t3['perm_p']])):
        t['holm_p'] = p
        t['supported'] = bool(p < 0.05 and t['diff'] > 0)
    res['confirmatory'] = {'H1s_S1_vs_S0': t1, 'H2s_S2_vs_S1': t2, 'H3_repeated_minus_unique': t3}
    res['checks'] = {'names_used_S1_vs_S3': a1.paired(arm['S3'], arm['S1'], B),
                     'graph_used_S2_vs_S4': a1.paired(arm['S4'], arm['S2'], B),
                     'flips_S2_vs_S4': a1.flips({(e, 'X'): r for e, r in arm['S2'].items()},
                                                {(e, 'X'): r for e, r in arm['S4'].items()}, B)}
    res['secondary'] = {k: {'H1s': a1.paired(sub('S0', kinds[k]), sub('S1', kinds[k]), B),
                            'H2s': a1.paired(sub('S1', kinds[k]), sub('S2', kinds[k]), B)} for k in kinds}
    res['secondary']['wrong_instance_S2_vs_S1_repeated'] = a1.paired(sub('S1', kinds['repeated']),
                                                                     sub('S2', kinds['repeated']), B,
                                                                     outcome='wrong_instance')
    return res


def truncation(run_dir):
    log = os.path.join(run_dir, 'cache_ollama', 'calls_log.jsonl')
    if not os.path.exists(log):
        return None
    c = collections.Counter((json.loads(l)['cond'], json.loads(l)['done_reason']) for l in open(log))
    return {cond: {k[1]: v for k, v in c.items() if k[0] == cond} for cond in scenes.CONDS}


def markdown(res, cfg):
    def p(x):
        return f'{100 * x:.1f}'

    L = [f"# Study 2 analysis ({cfg['run']})", '', f"Model: {cfg['model']}; perp rule on instance boxes.", '',
         '| Input | Success % (95% CI) | Unique | Repeated | Classes |', '|---|---|---|---|---|']
    for c in scenes.CONDS:
        d = res['descriptive'][c]
        L.append(f"| {c} | {p(d['success']['rate'])} [{p(d['success']['ci95'][0])}, {p(d['success']['ci95'][1])}] | "
                 f"{p(d['by_kind']['unique']['rate'])} | {p(d['by_kind']['repeated']['rate'])} | {d['classes']} |")
    L += ['', '| Test | Estimate (pts, 95% CI) | p | Holm p | Supported |', '|---|---|---|---|---|']
    for k, t in res['confirmatory'].items():
        pv = t.get('mcnemar_p', t.get('perm_p'))
        L.append(f"| {k} | {p(t['diff'])} [{p(t['ci95'][0])}, {p(t['ci95'][1])}] | {pv:.4g} | {t['holm_p']:.4g} | {t['supported']} |")
    for k in ('names_used_S1_vs_S3', 'graph_used_S2_vs_S4'):
        t = res['checks'][k]
        L.append(f"| check {k} | {p(t['diff'])} [{p(t['ci95'][0])}, {p(t['ci95'][1])}] | {t['mcnemar_p']:.4g} | - | - |")
    f = res['checks']['flips_S2_vs_S4']
    L += ['', f"Flips S2 vs S4: DR {p(f['DR']['rate'])}%, class divergence {p(f['class_divergence'])}%.", '',
          'Report every row, including nulls.']
    return '\n'.join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--B', type=int, default=10000)
    ap.add_argument('--R', type=int, default=20000)
    ap.add_argument('--n-edits', type=int, default=N_EDITS, help='dry runs only')
    ap.add_argument('run')
    a = ap.parse_args()
    rows, cfg = load(a.run, a.n_edits)
    res = analyse(rows, a.B, a.R)
    res['truncation'] = truncation(os.path.dirname(a.run))
    res['run'] = {'file': os.path.relpath(a.run, ROOT), 'model': cfg['model'], 'sampling': cfg.get('sampling'),
                  'dry_run': a.n_edits != N_EDITS}
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, 'analysis.json'), 'w'), indent=1)
    md = markdown(res, cfg)
    open(os.path.join(a.out, 'analysis.md'), 'w').write(md + '\n')
    print(md)


if __name__ == '__main__':
    main()
