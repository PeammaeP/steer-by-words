"""Re-checks the numbers the handoff states about the harness, by recomputing them from the data and the code.

    python3 -I tools/check_handoff.py "data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson" [--plant]

Compares the recomputed values with the 'value' fields in handoff/claims.json and with the numbers quoted in
START_HERE.md. Mock rates are recomputed by running the mocks (a few seconds). The planted-fault results (H17)
are read from handoff/sources/rerun_2026-11-13/*.summary.json, because re-planting takes about 4 minutes
(validate_all.sh does that). With --plant, six faults are applied to in-memory copies; each must be caught.
Exit 0 only if every check passes (or, with --plant, every fault is caught).
"""
import collections
import copy
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'harness'))
import build   # noqa: E402
import models  # noqa: E402
import run     # noqa: E402
import score   # noqa: E402
import spg     # noqa: E402

CONDS = ['C0', 'C1', 'C2', 'C3']


def screen(P):
    """Copy of screen() in harness/checks/numcheck_progress.py (thresholds fixed 7 Nov)."""
    w, d, b = P['window'], P['door'], P['body']
    sepx = max(w[0], d[0]) - min(w[2], d[2])
    sepy = max(w[1], d[1]) - min(w[3], d[3])
    return (min(w[2] - w[0], w[3] - w[1]) < 2 or min(d[2] - d[0], d[3] - d[1]) < 2
            or build.contains(d, build.centre(w)) or build.contains(w, build.centre(d)) or max(sepx, sepy) < 1
            or (w[2] - w[0]) * (w[3] - w[1]) > 0.4 * (b[2] - b[0]) * (b[3] - b[1]))


def recompute(spg_path):
    v = {}
    data, qual, sp, edits = run.prepare(spg_path)
    v['n_qualifying'], v['n_sketches'] = len(qual), len(data)
    v['sensitivity'] = {str(k): n for k, n in spg.sensitivity(data).items()}
    v['n_four_parts'] = sum(set(spg.part_boxes(spg.decode(sk))) == set(spg.PART_NAMES.values()) for sk in data)
    v['split'] = [len(sp[k]) for k in ('feasibility', 'test', 'spare')]
    test = [e for e in edits if e['set'] == 'test']
    feas = [e for e in edits if e['set'] == 'feasibility']
    v['n_test_edits'] = len(test)
    v['feas_relations'] = dict(collections.Counter(e['relation'] for e in feas))
    v['feas_anchors'] = dict(collections.Counter(e['anchor'] for e in feas))
    H = {i: build.house(data, i) for i in qual}
    v['roof_above_body'] = sum(build.relation(H[i]['parts']['roof'], H[i]['parts']['body']) == 'above' for i in qual)
    flagged = [i for i in qual if screen(H[i]['parts'])]
    v['screen'] = {'flagged': len(flagged), 'test': sum(i in sp['test'] for i in flagged),
                   'feas': sum(i in sp['feasibility'] for i in flagged), 'spare': sum(i in sp['spare'] for i in flagged)}
    out = tempfile.mkdtemp(prefix='check_handoff_')
    rates = {}
    for rule in ('deck', 'perp'):
        score.PERP = rule == 'perp'
        rates[rule] = {}
        for kind in ('oracle', 'name_follower', 'random', 'other_part', 'opposite', 'garbage'):
            tag, tally, n = run.run(spg_path, 'test', CONDS, models.mock(kind), f'mock:{kind}', out)
            rates[rule][kind] = [tally[(c, 'success')] / n for c in CONDS]
            if rule == 'deck' and kind == 'oracle':
                with open(os.path.join(out, tag + '.jsonl')) as f:
                    rows = [json.loads(x) for x in f]
                fail = [r for r in rows if r['cond'] == 'C0' and r['class'] != 'success']
                v['oracle_fail'] = {'n': len(fail), 'houses': sorted({r['house'] for r in fail}),
                                    'between': sum(r['relation'] == 'between' for r in fail)}
        v.setdefault('feas', {})[rule] = {}
        for kind in ('oracle', 'random', 'other_part'):
            tag, tally, n = run.run(spg_path, 'feasibility', ['C0'], models.mock(kind), f'mock:{kind}', out)
            v['feas'][rule][kind] = tally[('C0', 'success')]
    score.PERP = False
    v['rates'] = rates
    e = [x for x in edits if x['edit_id'] == 't0270-h574'][0]
    inp = build.build_input(H[574], e, 'C2')
    v['chars_total_574_C2'] = len(inp['system']) + sum(len(p['text']) for m in inp['messages'] for p in m['content'] if p['type'] == 'text')
    v['max_c2_xml_chars'] = max(len(build.sketch_xml(build.house(data, h), 'C2', build.SEED + h))
                                for h in sorted({x['house'] for x in test + feas}))
    v['jpeg_bytes'] = len(build.render(H[574]))
    return v


def pct(x):
    return round(100 * x, 1)


def run_checks(v, claims, start_text, summaries):
    C = {c['id']: c.get('value') for c in claims['claims']}
    out = []

    def ck(name, ok, detail=''):
        out.append((name, bool(ok), str(detail)))

    ck('H2 qualifying + sensitivity', C['H2'] == {'n_qualifying': v['n_qualifying'], 'sensitivity': v['sensitivity']}, (C['H2'], v['n_qualifying'], v['sensitivity']))
    ck('H3 four parts', C['H3'] == {'n_four_parts': v['n_four_parts'], 'n_sketches': v['n_sketches']}, C['H3'])
    ck('H5 split', C['H5'] == {'split': v['split']}, v['split'])
    ck('H6 test edits', C['H6'] == {'n_test_edits': v['n_test_edits']}, v['n_test_edits'])
    ck('H7 feasibility mix', C['H7'] == {'feas_relations': v['feas_relations'], 'feas_anchors': v['feas_anchors']}, (v['feas_relations'], v['feas_anchors']))
    ck('H8 roof above body', C['H8'] == {'roof_above_body': v['roof_above_body']}, v['roof_above_body'])
    R = v['rates']
    ck('H10 deck rates', C['H10'] == {'deck': {k: [pct(x) for x in R['deck'][k]] for k in C['H10']['deck']}},
       {k: [pct(x) for x in R['deck'][k]] for k in R['deck']})
    ck('H11 name-follower gain', C['H11'] == {'nf_gain_points': pct(R['deck']['name_follower'][1] - R['deck']['name_follower'][0])},
       pct(R['deck']['name_follower'][1] - R['deck']['name_follower'][0]))
    ck('H12 rule comparison', C['H12'] == {'random_c0': {'deck': pct(R['deck']['random'][0]), 'perp': pct(R['perp']['random'][0])},
                                          'other_part_c0': {'deck': pct(R['deck']['other_part'][0]), 'perp': pct(R['perp']['other_part'][0])},
                                          'oracle_c0': {'deck': pct(R['deck']['oracle'][0]), 'perp': pct(R['perp']['oracle'][0])}}, C['H12'])
    ck('H13 perp rates', C['H13'] == {'perp': {k: [pct(x) for x in R['perp'][k]] for k in ('name_follower', 'random', 'other_part')}},
       {k: [pct(x) for x in R['perp'][k]] for k in ('name_follower', 'random', 'other_part')})
    ck('H14 feasibility chance', C['H14'] == {'feas': v['feas']}, v['feas'])
    of = v['oracle_fail']
    ck('H15 oracle failures', C['H15'] == {'oracle_fail': of['n'], 'houses': of['houses'], 'between': of['between']}, of)
    ck('H16 screen', C['H16'] == v['screen'], v['screen'])
    plants = {p: sum(not c[1] for c in s['checks']) for p, s in summaries.items() if p != 'clean'}
    ck('H17 checks and plants', C['H17'] == {'checks': len(summaries['clean']['checks']), 'plants_failed_checks': plants}
       and all(c[1] for c in summaries['clean']['checks']), plants)
    ck('H21 request size', C['H21'] == {'chars_total_574_C2': v['chars_total_574_C2'], 'max_c2_xml_chars': v['max_c2_xml_chars']},
       (v['chars_total_574_C2'], v['max_c2_xml_chars']))
    ck('H22 canvas bytes', C['H22'] == {'jpeg_bytes': v['jpeg_bytes']}, v['jpeg_bytes'])
    f = v['feas']
    quoted = [f"{pct(R['deck']['random'][0])}%", f"{pct(R['deck']['other_part'][0])}%", f"{pct(R['perp']['random'][0])}%",
              f"{pct(R['perp']['other_part'][0])}%", f"{pct(R['deck']['oracle'][0])}%",
              f"random {round(100 * f['deck']['random'] / 50)}% under the proposal rule, {round(100 * f['perp']['random'] / 50)}% under perp; oracle {round(100 * f['deck']['oracle'] / 50)}%",
              f"fails {of['n']} of {v['n_test_edits']} test edits, on {len(of['houses'])} houses",
              f"{len(summaries['clean']['checks'])} of {len(summaries['clean']['checks'])} checks", f"{len(plants)} of {len(plants)} planted faults"]
    for s in quoted:
        ck(f'START_HERE quotes "{s}"', s in start_text)
    return out


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    v = recompute(args[0])
    with open(os.path.join(ROOT, 'handoff', 'claims.json')) as f:
        claims = json.load(f)
    with open(os.path.join(ROOT, 'START_HERE.md')) as f:
        start = f.read()
    sd = os.path.join(ROOT, 'handoff', 'sources', 'rerun_2026-11-13')
    summaries = {}
    for p in ['clean', 'flip_left', 'no_yflip', 'c3_identity', 'c0_leak', 'c3_moves_points', 'classify_any_part']:
        with open(os.path.join(sd, f'deck_{p}.summary.json')) as f:
            summaries[p] = json.load(f)
    if '--plant' not in args:
        res = run_checks(v, claims, start, summaries)
        for n, ok, d in res:
            print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '  | recomputed: ' + d))
        bad = [n for n, ok, _ in res if not ok]
        print(f"{'OK' if not bad else 'FAILED'}: {len(res) - len(bad)}/{len(res)} checks pass")
        sys.exit(1 if bad else 0)

    def with_claim(cid, fn):
        c2 = copy.deepcopy(claims)
        for c in c2['claims']:
            if c['id'] == cid:
                fn(c['value'])
        return c2
    plants = {
        'qualifying count 121': (with_claim('H2', lambda x: x.update(n_qualifying=121)), start),
        'random 22.6 in ledger': (with_claim('H12', lambda x: x['random_c0'].update(deck=22.6)), start),
        'oracle failures 8': (with_claim('H15', lambda x: x.update(oracle_fail=8)), start),
        'feasibility random 17': (with_claim('H14', lambda x: x['feas']['deck'].update(random=17)), start),
        'START_HERE says 35%': (claims, start.replace('random 36%', 'random 35%')),
        'START_HERE says 23.5%': (claims, start.replace('22.5%', '23.5%')),
    }
    caught = 0
    for name, (cl, st) in plants.items():
        res = run_checks(v, cl, st, summaries)
        failed = [n for n, ok, _ in res if not ok]
        caught += bool(failed)
        print(f"plant '{name}': {'caught by ' + '; '.join(failed) if failed else 'NOT CAUGHT'}")
    print(f'{caught}/{len(plants)} planted faults caught')
    sys.exit(0 if caught == len(plants) else 1)


if __name__ == '__main__':
    main()
