"""Post-hoc and descriptive numbers used in the final report and slides that the pre-registered analysis files do not
print. Read-only on runs/ and data/; writes one JSON file. Added 28 Nov 2026 (consolidates the checks written for the
final presentation on 24 Nov).

    uv run --locked python -I tools/report_extras.py --out results/extras.json

Everything here is descriptive or post hoc unless a pre-registration says otherwise. Sections that need the datasets
(selection counts) are skipped, and marked "skipped", when data/ is absent; the rest needs only runs/.
"""
import argparse
import collections
import glob
import json
import os
import random
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'harness'))
import build          # noqa: E402
import graph_inputs   # noqa: E402
import score          # noqa: E402

RUNS = os.path.join(ROOT, 'runs')
FILES = {'study1_q8_0': 'rtx5080/study1/q8_0', 'study1_q4_K_M': 'rtx5080/study1/q4_K_M', 'stage1': 'stage1_graph/q8_0',
         'study2': 'study2/test', 'stage3': 'stage3_visual/q8_0', 'stage4': 'stage4_lean/test'}


def rows_of(rel):
    fs = sorted(glob.glob(os.path.join(RUNS, rel, '*.jsonl')))
    if len(fs) != 1:
        raise SystemExit(f'expected one complete .jsonl in runs/{rel}, found {len(fs)}')
    by = {}
    for line in open(fs[0]):
        r = json.loads(line)
        by.setdefault(r['edit_id'], {})[r['cond']] = r
    return by


def win(r):
    return r['class'] == 'success'


def count(by, c, f=win, kind=None):
    """(successes, n) for input c; kind restricts to unique- or repeated-anchor edits."""
    e = [x for x in by if kind is None or by[x][c].get('kind') == kind]
    return sum(f(by[x][c]) for x in e), len(e)


def pct(by, c, f=win, kind=None):
    k, n = count(by, c, f, kind)
    return 100 * k / n


def pp(by, a, b, f=win, kind=None):
    """Percentage-point difference b - a, computed from integer counts so exact halves stay exact."""
    (ka, n), (kb, _) = count(by, a, f, kind), count(by, b, f, kind)
    return 100 * (kb - ka) / n


def on_anchor(r):
    """A success whose added box has its centre inside the named anchor's box (one-anchor edits only)."""
    if not win(r) or r.get('relation') in ('between', 'inside'):
        return False
    A = r['parts'][r['anchor']] if 'parts' in r else next(o['box'] for o in r['objects'] if o['id'] == r['anchor_id'])
    B = r['added_box']
    cx, cy = (B[0] + B[2]) / 2, (B[1] + B[3]) / 2
    return A[0] <= cx <= A[2] and A[1] <= cy <= A[3]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--draws', type=int, default=2000, help='random marks per edit for the chance level')
    a = ap.parse_args()
    D = {k: rows_of(v) for k, v in FILES.items()}
    out = {'tool': 'tools/report_extras.py (28 Nov 2026)', 'status': 'descriptive / post hoc'}

    # 1. call counts: scored rows, logged calls, cache hits
    calls = {}
    for k, rel in FILES.items():
        log = [json.loads(x) for x in open(os.path.join(RUNS, rel, 'cache_ollama', 'calls_log.jsonl'))]
        calls[k] = {'scored_rows': sum(len(v) for v in D[k].values()), 'logged_calls': len(log),
                    'cache_hits': sum(bool(x.get('cache_hit')) for x in log)}
    out['calls'] = {'by_run': calls, 'total_scored': sum(c['scored_rows'] for c in calls.values())}

    # 2. reuse of the same edits across experiments
    req = lambda by, c: {(e, v[c]['request']) for e, v in by.items()}  # noqa: E731
    out['edit_reuse'] = {'houses_study1_stage1_stage3_identical': req(D['study1_q8_0'], 'C0') == req(D['stage1'], 'GN') == req(D['stage3'], 'V0'),
                         'scenes_study2_stage4_identical': req(D['study2'], 'S1') == req(D['stage4'], 'S1'),
                         'house_edits': len(D['study1_q8_0']), 'scene_edits': len(D['study2'])}

    # 3. run-to-run variation: Study 2's names input (S1) run again inside Stage 4
    s2, s4 = D['study2'], D['stage4']
    out['rerun_same_input'] = {'n': len(s4), 'same_input_hash': sum(s4[e]['S1']['input_sha'] == s2[e]['S1']['input_sha'] for e in s4),
                               'identical_raw_answer': sum(s4[e]['S1']['raw'] == s2[e]['S1']['raw'] for e in s4),
                               'same_class': sum(s4[e]['S1']['class'] == s2[e]['S1']['class'] for e in s4),
                               'success_flips': sum(win(s4[e]['S1']) != win(s2[e]['S1']) for e in s4),
                               'success_pct_study2': pct(s2, 'S1'), 'success_pct_stage4': pct(s4, 'S1')}
    out['rerun_same_input']['success_flip_pct'] = 100 * out['rerun_same_input']['success_flips'] / len(s4)
    out['flips_true_vs_inverted_stage4_all_pct'] = 100 * sum(win(s4[e]['L1']) != win(s4[e]['L2']) for e in s4) / len(s4)

    # 4. the neutral-tag wrong-part errors of Study 1: which other part fits
    score.PERP = True
    s1 = D['study1_q8_0']
    wp = [s1[e]['C0'] for e in s1 if s1[e]['C0']['class'] == 'wrong_part']
    other = body_only = 0
    for r in wp:
        if r['relation'] == 'between':
            continue
        fit = [p for p in score.PARTS if p != r['anchor'] and score.holds(r['relation'], r['added_box'], r['parts'][p])]
        body_only += fit == ['body']
        other += fit != ['body']
    out['wrong_part_c0'] = {'total': len(wp), 'another_part': other, 'only_house_body': body_only,
                            'between_edits': sum(r['relation'] == 'between' for r in wp)}

    # 5. Study 1 text lists: physically wrong "inside" statements, and C2 - C1 in the houses without one
    houses = {v['C0']['house']: v['C0']['parts'] for v in s1.values()}
    wrong, ordering, stm = set(), set(), collections.Counter()
    for h, parts in houses.items():
        for st in build.relations_text(parts).split('; '):
            if ' inside ' in st:
                x, y = st.split(' inside ')
                if x == 'body' or st == 'window inside door':
                    wrong.add(h)
                    stm[st] += 1
                if graph_inputs.relation(parts[x], parts[y]) != 'inside':
                    ordering.add(h)
    clean = [e for e in s1 if s1[e]['C0']['house'] not in wrong]
    out['study1_text_list_flaw'] = {'houses': len(houses), 'houses_with_wrong_inside': len(wrong),
                                    'of_which_ordering_error': len(wrong & ordering), 'statements': dict(stm),
                                    'clean_houses': len(houses) - len(wrong), 'clean_edits': len(clean),
                                    'C1_clean_pct': 100 * sum(win(s1[e]['C1']) for e in clean) / len(clean),
                                    'C2_clean_pct': 100 * sum(win(s1[e]['C2']) for e in clean) / len(clean),
                                    'C2_minus_C1_clean_pp': 100 * (sum(win(s1[e]['C2']) for e in clean) - sum(win(s1[e]['C1']) for e in clean)) / len(clean)}

    # 6. the strict rule accepts overlap: share of successes centred inside the anchor, and contrasts without them
    shares = {}
    for k in ('study1_q8_0', 'stage1', 'study2', 'stage3', 'stage4'):
        for c in sorted(next(iter(D[k].values()))):
            s = [D[k][e][c] for e in D[k] if win(D[k][e][c]) and D[k][e][c].get('relation') not in ('between', 'inside')]
            shares[f'{k}:{c}'] = 100 * sum(map(on_anchor, s)) / len(s)
    strict = lambda r: win(r) and not on_anchor(r)  # noqa: E731
    con = {}
    for name, k, a_, b_, kind in (('H1 names, houses', 'study1_q8_0', 'C0', 'C1', None), ('H2 text relations, houses', 'study1_q8_0', 'C1', 'C2', None),
                                  ('names vs shuffled, houses', 'study1_q8_0', 'C3', 'C1', None), ('G-A JSON, houses', 'stage1', 'GN', 'GE', None),
                                  ('G-B JSON true vs inverted, houses', 'stage1', 'GR', 'GE', None), ('H1s names, scenes', 'study2', 'S0', 'S1', None),
                                  ('H2s JSON, scenes', 'study2', 'S1', 'S2', None), ('names vs shuffled, scenes', 'study2', 'S3', 'S1', None),
                                  ('JSON true vs inverted, scenes', 'study2', 'S4', 'S2', None), ('V-A arrows, houses', 'stage3', 'V0', 'V1', None),
                                  ('V-B arrows true vs inverted', 'stage3', 'V2', 'V1', None), ('H-L1 compact, repeated', 'stage4', 'S1', 'L1', 'repeated'),
                                  ('H-L2 compact true vs inverted, repeated', 'stage4', 'L2', 'L1', 'repeated'), ('H-L3 filler, all', 'stage4', 'S1', 'L3', None)):
        con[name] = {'all_successes_pp': pp(D[k], a_, b_, win, kind), 'overlap_removed_pp': pp(D[k], a_, b_, strict, kind)}
    by = D['study2']
    h3 = {}
    for nm, f in (('all_successes_pp', win), ('overlap_removed_pp', strict)):
        h3[nm] = pp(by, 'S1', 'S2', f, 'repeated') - pp(by, 'S1', 'S2', f, 'unique')
    con['H3 repeated minus unique, scenes'] = h3
    out['overlap_check'] = {'share_min_pct': min(shares.values()), 'share_max_pct': max(shares.values()),
                            'input_runs': len(shares), 'note': "19 input runs = 18 distinct inputs; Stage 4 re-ran Study 2's names input (S1)",
                            'shares': shares, 'contrasts': con}

    # 7. random 3 x 3 marks on the 360 house edits (chance level of the two rules), mean over many draws
    rng = random.Random(20261124)
    tot = {'strict': 0, 'one_axis': 0}
    for e in s1:
        r = s1[e]['C0']
        P = r['parts']
        ext = [min(b[0] for b in P.values()), min(b[1] for b in P.values()), max(b[2] for b in P.values()), max(b[3] for b in P.values())]
        for _ in range(a.draws):
            x, y = rng.uniform(ext[0], ext[2]), rng.uniform(ext[1], ext[3])
            B = [max(1, min(int(round(v)), 50)) for v in (x - 1.5, y - 1.5, x + 1.5, y + 1.5)]
            for k, perp_flag in (('strict', True), ('one_axis', False)):
                score.PERP = perp_flag
                ok = score.between(B, P['door'], P['window']) if r['relation'] == 'between' else score.holds(r['relation'], B, P[r['anchor']])
                tot[k] += bool(ok)
    score.PERP = True
    out['random_marks_mean_pct'] = {'draws_per_edit': a.draws, 'strict': 100 * tot['strict'] / a.draws / len(s1), 'one_axis': 100 * tot['one_axis'] / a.draws / len(s1)}

    # 8. prompt length (tokens) per input: was the filler length-matched?
    tok = {}
    for k in ('study2', 'stage4'):
        acc = collections.defaultdict(list)
        for x in open(os.path.join(RUNS, FILES[k], 'cache_ollama', 'calls_log.jsonl')):
            x = json.loads(x)
            acc[x['cond']].append(x['prompt_eval_count'])
        tok[k] = {c: statistics.mean(v) for c, v in sorted(acc.items())}
    out['prompt_tokens_mean'] = tok

    # 9. examples chosen by fixed rules
    rep = [e for e in by if by[e]['S1']['kind'] == 'repeated']
    out['examples'] = {'scene_first_names_correct_graph_wrong_instance': min(e for e in rep if win(by[e]['S1']) and by[e]['S2']['class'] == 'wrong_instance'),
                       'scene_names_correct_graph_wrong_instance': sum(win(by[e]['S1']) and by[e]['S2']['class'] == 'wrong_instance' for e in rep),
                       'scene_graph_correct_names_wrong_instance': sum(win(by[e]['S2']) and by[e]['S1']['class'] == 'wrong_instance' for e in rep),
                       'house_first_fixed_by_names': min(e for e in s1 if s1[e]['C0']['class'] == 'wrong_part' and win(s1[e]['C1'])),
                       'house_first_broken_by_names': min(e for e in s1 if win(s1[e]['C0']) and not win(s1[e]['C1']))}

    # 10. selection counts (need the datasets)
    spg_path = os.path.join(ROOT, 'data', 'SketchX-PRIS-Dataset', 'Perceptual Grouping', 'house.ndjson')
    sel = {}
    if os.path.exists(spg_path):
        import spg
        data = spg.load(spg_path)
        q = spg.qualifying_indices(data)
        sp = build.splits(q)
        sel['spg'] = {'sketches': len(data), 'qualifying': len(q), 'pilot_test_spare': [len(sp[k]) for k in ('feasibility', 'test', 'spare')]}
    else:
        sel['spg'] = 'skipped: SPG data not present'
    try:
        import lean
        import scenes
        have = os.path.exists(scenes.DERIVED)
    except Exception:  # noqa: BLE001
        have = False
    if have:
        keys = scenes.all_keys()
        s = scenes.select()
        test = [scenes.load_scene(k) for k in s['test']]
        n = [len(t['objects']) for t in test]
        ed = [scenes.graph(t, 'S2')['edges'] for t in test]
        area = lambda b: max(0, b[2] - b[0]) * max(0, b[3] - b[1])  # noqa: E731
        ins = big = 0
        for t, es in zip(test, ed):
            bx = {o['id']: o['box'] for o in t['objects']}
            for x, p, y in es:
                if p == 'inside':
                    ins += 1
                    big += area(bx[x]) > area(bx[y])
        plan = {e['edit_id']: e for e in scenes.plan()['test']}
        byk = {t['key']: t for t in test}
        le = [len(lean.lean_edges(byk[e['scene']], e)) for e in plan.values()]
        sel['sketchyscene'] = {'scenes': len(keys), 'qualifying': s['qualifying'], 'qualifying_test_split': sum(k.startswith('test:') for k in keys if k in set(s['pilot']) | set(s['test']) | set(s['spare'])),
                               'pilot_test': [len(s['pilot']), len(s['test'])], 'test_splits': dict(collections.Counter(k.split(':')[0] for k in s['test'])),
                               'objects_min_median_max': [min(n), statistics.median(n), max(n)], 'relations_per_graph_min_max': [min(map(len, ed)), max(map(len, ed))],
                               'compact_relations_min_max': [min(le), max(le)], 'inside_edges': ins, 'inside_edges_larger_in_smaller': big}
    else:
        sel['sketchyscene'] = 'skipped: derived SketchyScene files not present'
    out['selection'] = sel

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(out, open(a.out, 'w'), indent=1, sort_keys=False)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
