"""Anchored number check for the Progress 1 deck.

Every number the slides state is recomputed from the harness and the validation runs and compared with the
row, cell or sentence that states it (not searched for anywhere in a file). Stale dates are scanned for.
Exit 0 only if every check passes. With --plant, six planted faults are applied to a copy of the slide text;
each must make at least one check fail, and the script exits 0 only if all six are caught.

Usage: python3 -I numcheck_progress.py <slides dir> <deck.json> <harness dir> <house.ndjson> <proposal slides dir> [--plant]
The proposal slides dir holds the live proposal deck's slide files (rqs, s1-design, s2-design, s2-analysis, s3-requests).
"""
import glob
import html
import inspect
import json
import math
import os
import re
import sys

slides_dir, deck_json, H, SPG, PROPOSAL_DIR = sys.argv[1:6]
PLANT = '--plant' in sys.argv
sys.path.insert(0, H)
import build   # noqa: E402
import models  # noqa: E402
import spg     # noqa: E402

PLANTS = ['flip_left', 'no_yflip', 'c3_identity', 'c0_leak', 'c3_moves_points', 'classify_any_part']
CONDS = ['C0', 'C1', 'C2', 'C3']
WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine'}

# ---------------- sources ----------------
data = spg.load(SPG)
qual = spg.qualifying_indices(data)
sp = build.splits(qual)
edits = build.make_edits(sp)
test = [e for e in edits if e['set'] == 'test']
feas = [e for e in edits if e['set'] == 'feasibility']
sens = spg.sensitivity(data)
four = sum(set(spg.part_boxes(spg.decode(sk))) == set(spg.PART_NAMES.values()) for sk in data)
HOUSES = {i: build.house(data, i) for i in qual}
above = sum(build.relation(HOUSES[i]['parts']['roof'], HOUSES[i]['parts']['body']) == 'above' for i in qual)
RV = os.path.join(H, 'runs_validate')
S = {n: json.load(open(os.path.join(RV, n + '.summary.json'))) for n in
     ['deck_clean', 'perp_clean'] + [f'deck_{p}' for p in PLANTS]}
RD, RP = S['deck_clean']['rates'], S['perp_clean']['rates']


def jsonl(kind):
    f = sorted(glob.glob(os.path.join(RV, 'deck_clean', f'test_mock-{kind}_*.jsonl')))[-1]
    return [json.loads(line) for line in open(f)]


ORACLE = [r for r in jsonl('oracle') if r['cond'] == 'C0']
RANDOM = [r for r in jsonl('random') if r['cond'] == 'C0']
ofail = [r for r in ORACLE if r['class'] != 'success']
ohouses = {r['house'] for r in ofail}
failed = {p: [c[0] for c in S[f'deck_{p}']['checks'] if not c[1]] for p in PLANTS}


def pct(r):
    return round(100 * r, 1)


def screen(P):
    """The rough screen quoted in slide 8's notes (thresholds fixed on 7 Nov)."""
    w, d, b = P['window'], P['door'], P['body']
    sepx = max(w[0], d[0]) - min(w[2], d[2])
    sepy = max(w[1], d[1]) - min(w[3], d[3])
    return (min(w[2] - w[0], w[3] - w[1]) < 2 or min(d[2] - d[0], d[3] - d[1]) < 2
            or build.contains(d, build.centre(w)) or build.contains(w, build.centre(d)) or max(sepx, sepy) < 1
            or (w[2] - w[0]) * (w[3] - w[1]) > 0.4 * (b[2] - b[0]) * (b[3] - b[1]))


# ---------------- slide access ----------------
def strip(s):
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s))).strip()


def run_checks(SL, title):
    out = []

    def ck(name, ok, detail=''):
        out.append((name, bool(ok), str(detail)))

    def text(sid):
        return strip(re.sub(r'<aside>.*?</aside>', '', SL[sid], flags=re.S))

    def notes(sid):
        m = re.search(r'<aside>(.*?)</aside>', SL[sid], flags=re.S)
        return html.unescape(m.group(1)) if m else ''

    def rows(sid):
        return [[strip(c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', tr, flags=re.S)]
                for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', SL[sid], flags=re.S)]

    def row(sid, label):
        r = [x for x in rows(sid) if x and x[0] == label]
        return r[0] if len(r) == 1 else None

    def has(sid, s, where='text'):
        src = notes(sid) if where == 'notes' else text(sid)
        ck(f'{sid}: "{s[:70]}"', s in src)

    # dates
    stale = ['13 Nov', '13 November', '13–18', '13 to 18', '18 Nov', '18 November', '11 Nov', '11 November', '25 Nov']
    for sid, h in SL.items():
        bad = [d for d in stale if d in strip(h) or d in h]
        ck(f'{sid}: no stale date', not bad, bad)
    ck('deck.json: title says 9 Nov', '9 Nov' in title and not any(d in title for d in stale), title)
    has('cover', '9 November 2026')

    # structure: order = files, tracker label per slide, page numbers, stale labels
    ck('deck.json order = slide files', sorted(ORDER) == sorted(SL), (sorted(ORDER), sorted(SL)))
    part = {'problem': '1 Problem', 'method': '2 Method', 'demo': '2 Method', 'pipeline': '2 Method',
            'controls': '3 Results', 'finding-rule': '3 Results', 'finding-houses': '3 Results',
            'pilot': '4 Next steps', 'next-experiments': '4 Next steps', 'decisions': '4 Next steps'}
    for sid in ORDER:
        if sid in part:
            m = re.findall(r'<u><span style="color:#[0-9A-Fa-f]{6}">(.*?)</span></u>', SL[sid])
            ck(f'{sid}: tracker shows {part[sid]}', m == [part[sid]], m)
        elif sid in ('houses', 'faults', 'results-tbd'):
            ck(f'{sid}: eyebrow says Backup', re.search(r'uppercase;color:#[0-9A-Fa-f]{6}">Backup · ', SL[sid]) is not None)
        if sid != 'cover':
            m = re.findall(r'text-align:right">(\d+)</p>', SL[sid])
            ck(f'{sid}: page number = position {ORDER.index(sid) + 1}', m == [str(ORDER.index(sid) + 1)], m)
    for sid, h in SL.items():
        ck(f'{sid}: no stale "Finding n" label', not re.search(r'Finding [12]', strip(h)))

    # overview
    n_checks = len(S['deck_clean']['checks'])
    n_caught = sum(bool(failed[p]) for p in PLANTS)
    has('overview', f'{n_checks} checks pass, {n_caught} of {len(PLANTS)} planted faults caught')
    has('overview', f"the scoring rule passes {pct(RD['random']['C0']['success'])}% of random marks")
    has('overview', f'{len(ofail)} of {len(test)} edits cannot be scored cleanly')
    has('overview', f"Study 1: {len(test)} edits on {len(sp['test'])} SPG houses")
    has('overview', f'run C0 on {len(feas)} edits with a real model')
    has('overview', 'No real model has been run yet.')

    # problem: research questions as in the live proposal deck
    for rq in ['<b>RQ1</b> Grounding', '<b>RQ2</b> Relations', '<b>RQ3</b> Ambiguity', '<b>RQ4</b> Real requests']:
        ck(f'problem: "{rq}" as in proposal rqs slide', rq in SL['problem'] and rq in PROP['rqs'])

    # method
    has('method', f"{len(qual)} SPG houses with one door and one window: {len(sp['feasibility'])} for the feasibility check, {len(sp['test'])} test, {len(sp['spare'])} spare")
    has('method', f"{len(test) // len(sp['test'])} per test house, {len(test)} in all")
    for c, t in [('C0', 'Grid image + strokes as grid points, neutral tags (“stroke 1”)'),
                 ('C1', 'C0 + each stroke tagged with its part name'),
                 ('C2', 'C1 + a list of relations between named parts'),
                 ('C3', 'C1 with the names moved to other parts')]:
        ck(f'method: {c} definition as in proposal s1-design', t in strip(SL['method']) and t in strip(PROP['s1-design']))

    # next experiments: Study 1 from the harness, Studies 2-3 from the live proposal deck
    has('next-experiments', f'{len(feas)} SPG edits, C0 only')
    has('next-experiments', f"{len(test)} edits on {len(sp['test'])} houses")
    has('next-experiments', f'{len(test) * 4:,} per model')
    p2, p3 = strip(PROP['s2-design']), strip(PROP['s3-requests'])
    ck('proposal s2: 100 scenes, 400 edits, 1,600 calls', all(x in p2 for x in ['100 test scenes', '400 edits', '1,600 model calls per model']))
    has('next-experiments', '400 edits on 100 scenes')
    has('next-experiments', '1,600 per model')
    ck('proposal s3: 16 people, 320 requests, 1,280 calls', '16 JAIST students' in p3 and '320 requests × 4 = 1,280 calls' in p3)
    has('next-experiments', '320 requests from 16 people')
    has('next-experiments', '1,280, one model')
    ck('proposal s2-analysis: Study 2 check on 50 scene edits at 80%', 'C0 runs first on 50 other scene edits. At 80% or more' in strip(PROP['s2-analysis']))
    has('next-experiments', 'its own check on 50 scene edits')
    has('next-experiments', 'is C0 below the 80% stop line?')

    # demo (house #574)
    h = HOUSES[574]
    x0 = build.sketch_xml(h, 'C0', build.SEED + 574)
    m = re.search(r'<s2>\s*<points>(.*?)</points>\s*<t_values>(.*?)</t_values>', x0, flags=re.S)
    has('demo', f'<points>{m.group(1)}</points>')
    has('demo', f'<t_values>{m.group(2)}</t_values>')
    ck('demo: #574 in test split', 574 in sp['test'])
    has('demo', 'Test Edit on House #574')
    r = row('demo', 'C0')
    ck('demo: C0 row tag', r and r[1] == '<id>stroke 2</id>', r)
    r = row('demo', 'C1')
    ck('demo: C1 row tag = part of stroke 2', r and r[1] == f"<id>{h['strokes'][1]['part']}</id>", r)
    r = row('demo', 'C3')
    ck('demo: C3 row tag = deranged name', r and r[1].startswith(f"<id>{build.derangement(build.SEED + 574)[h['strokes'][1]['part']]}</id>"), r)
    rel = build.relations_text(h['parts']).split('; ')
    r = row('demo', 'C2')
    ck('demo: C2 row relations', r and r[1] == f'C1 plus <relations>{rel[0]}; … {rel[-1]}</relations>', r)
    e574 = [e for e in test if e['house'] == 574][0]
    has('demo', f"“Please add {e574['request']} to the existing sketch of house.”")
    ck('demo notes: "60 test edits" matches validate.py', 'test[:60]' in open(os.path.join(H, 'validate.py')).read())
    has('demo', 'on 60 test edits', 'notes')

    # pipeline
    has('pipeline', f'longer side spans {build.SPAN} cells')
    has('pipeline', f'Fixed seed: {len(test)} test edits, {len(feas)} check edits')
    ck('pipeline: at most 16 = simplify default', inspect.signature(build.simplify).parameters['max_pts'].default == 16)
    has('pipeline', 'Douglas–Peucker, at most 16')
    ck('pipeline: 7 px = STROKE_WIDTH', build.STROKE_WIDTH == 7)
    has('pipeline', '7 px strokes')
    ck('pipeline: top-k 1 = client default', inspect.signature(models.Anthropic.__init__).parameters['top_k'].default == 1)
    has('pipeline', 'temperature 0, top-k 1')

    # houses
    lab = {'0 (touch)': 0.0, '1% of sketch size': 0.01, '2%': 0.02, '5%': 0.05, '10%': 0.10}
    for k, t in lab.items():
        r = row('houses', k)
        ck(f'houses: tolerance row {k}', r and int(r[1]) == sens[t], (r, sens[t]))
    ck('houses: 800 houses in file', len(data) == 800)
    has('houses', f'Of {len(data)} SPG houses, {four} have all four parts.')
    has('houses', f'The roof is above the body in {above} of {len(qual)} houses')
    has('houses', f"{len(sp['feasibility'])} houses for the feasibility check, {len(sp['test'])} for the test, {len(sp['spare'])} spare")
    has('houses', f'I first fixed a 2% tolerance ({sens[0.02]})')
    has('houses', f'touching boxes give exactly {sens[0.0]}')
    has('houses', f'from {sens[0.0]} to {sens[0.10]}', 'notes')

    # controls
    lab = {'Oracle': 'oracle', 'Name follower': 'name_follower', 'Random': 'random', 'Other part': 'other_part',
           'Opposite': 'opposite', 'Garbage': 'garbage'}
    for k, kind in lab.items():
        r = row('controls', k)
        ok = r is not None and all(abs(float(r[2 + i]) - pct(RD[kind][c]['success'])) < 0.05 for i, c in enumerate(CONDS))
        ck(f'controls: row {k}', ok, (r, [pct(RD[kind][c]['success']) for c in CONDS]))
    nf = RD['name_follower']
    has('controls', f"gains {round(100 * (nf['C1']['success'] - nf['C0']['success']), 1)} points from C1")
    ck('controls: C3 = C0 level', abs(nf['C3']['success'] - nf['C0']['success']) < 1e-9)
    ck('controls: opposite 100% wrong direction', all(RD['opposite'][c]['wrong_direction'] == 1 for c in CONDS))
    ck('controls: garbage 100% no output', all(RD['garbage'][c]['no_output'] == 1 for c in CONDS))
    has('controls', f'on the {len(test)} test edits')

    # finding-rule
    for k, kind in {'Random (chance)': 'random', 'Other part (leak)': 'other_part', 'Oracle (ceiling)': 'oracle'}.items():
        r = row('finding-rule', k)
        ok = r is not None and abs(float(r[1]) - pct(RD[kind]['C0']['success'])) < 0.05 and abs(float(r[2]) - pct(RP[kind]['C0']['success'])) < 0.05
        ck(f'finding-rule: row {k}', ok, (r, pct(RD[kind]['C0']['success']), pct(RP[kind]['C0']['success'])))
    per = {rel: sum(x['class'] == 'success' for x in RANDOM if x['relation'] == rel) for rel in
           ['left of', 'right of', 'above', 'below', 'inside', 'between']}
    n_rel = sum(1 for x in RANDOM if x['relation'] == 'inside')
    d = [per[k] for k in ['left of', 'right of', 'above', 'below']]
    has('finding-rule', f'per direction {min(d)}–{max(d)} of {n_rel} succeed')
    ck('finding-rule: inside = between', per['inside'] == per['between'], per)
    has('finding-rule', f"inside and between {per['inside']} of {n_rel}")
    ck('finding-rule: "one time in four" (0.20-0.30)', 0.20 <= RD['other_part']['C0']['success'] <= 0.30)
    has('finding-rule', f'C0, {len(test)} test edits')

    # finding-houses
    has('finding-houses', f'Fails on {len(ofail)} of {len(test)} Edits')
    has('finding-houses', f'The {len(ofail)} failures fall on {len(ohouses)} test houses')
    for i in (55, 566, 161, 8):
        ck(f'finding-houses: #{i} is an oracle-failure test house', i in ohouses and i in sp['test'])
    P = {i: HOUSES[i]['parts'] for i in (55, 566, 161, 8)}
    w = P[566]['window']
    ck('#566: window under 2 cells long', max(w[2] - w[0], w[3] - w[1]) < 2, w)
    ck('#161: window centre inside door', build.contains(P[161]['door'], build.centre(P[161]['window'])))
    w, dd = P[8]['window'], P[8]['door']
    ck('#8: window touches door (gap < 1 cell)', max(max(w[0], dd[0]) - min(w[2], dd[2]), max(w[1], dd[1]) - min(w[3], dd[3])) < 1)
    w, b = P[55]['window'], P[55]['body']
    ck('#55: window box >= 40% of body box', (w[2] - w[0]) * (w[3] - w[1]) >= 0.4 * (b[2] - b[0]) * (b[3] - b[1]))
    nb = sum(r['relation'] == 'between' for r in ofail)
    n566 = sum(r['house'] == 566 for r in ofail)
    has('finding-houses', f'{WORDS[nb].capitalize()} of the {len(ofail)} are “between” edits, {WORDS[n566]} are on house #566', 'notes')
    has('finding-houses', f'up to {sum(screen(HOUSES[i]["parts"]) for i in qual)} of {len(qual)}', 'notes')

    # faults
    lab = {'Scorer swaps left and right': ('flip_left', 'oracle success >= 95%'),
           'Grid not flipped (y down)': ('no_yflip', 'roof above body'),
           'C3 leaves names in place': ('c3_identity', 'C0 and C3 at least 40 points below C1'),
           'C0 leaks part names': ('c0_leak', 'C0 and C3 at least 40 points below C1'),
           'C3 shifts stroke points by one cell': ('c3_moves_points', 'inputs differ only in tags'),
           'Wrong part scored as success': ('classify_any_part', 'random: success <= 35%')}
    for k, (p, chk) in lab.items():
        r = row('faults', k)
        ck(f'faults: row {k} count', r and int(r[1]) == len(failed[p]), (r, len(failed[p])))
        ck(f'faults: row {k} caught-by check failed', any(chk in f for f in failed[p]), failed[p])
    pr = S['deck_c3_identity']['rates']['name_follower']
    ck('faults: c3_identity -> C3 at C1 level', abs(pr['C3']['success'] - pr['C1']['success']) < 0.05, pr['C3'])
    pr = S['deck_c0_leak']['rates']['name_follower']
    ck('faults: c0_leak -> C0 at C1 level', abs(pr['C0']['success'] - pr['C1']['success']) < 0.05, pr['C0'])
    r = row('faults', 'C3 leaves names in place')
    ck('faults: c3_identity caught-by text', r and r[2] == 'Name follower’s C3 rises to its C1 level', r)
    r = row('faults', 'C0 leaks part names')
    ck('faults: c0_leak caught-by text', r and r[2] == 'Name follower’s C0 rises to its C1 level', r)
    ck('faults: both clean runs pass all', all(c[1] for c in S['deck_clean']['checks']) and all(c[1] for c in S['perp_clean']['checks'])
       and len(S['perp_clean']['checks']) == n_checks)
    has('faults', f'{n_checks} checks. The clean harness passes all {n_checks}')
    single = sorted(p for p in PLANTS if len(failed[p]) == 1)
    ck('faults: single-check plants = grid flip + point shift', single == ['c3_moves_points', 'no_yflip'], single)

    # pilot, results, decisions
    has('pilot', f'Run C0 on {len(feas)} edits')
    has('pilot', f'{len(feas)} calls; parse rate')
    has('pilot', f'Study 1, {len(test) * 4:,} calls per model')
    rd, rp, o, op = (RD['random']['C0']['success'], RP['random']['C0']['success'],
                     RD['oracle']['C0']['success'], RP['oracle']['C0']['success'])
    ck('oracle same under both rules', o == op)
    has('results-tbd', f'Chance: {pct(rd)}% (proposal rule) or {pct(rp)}% (stricter rule); oracle ceiling {pct(o)}%')
    denoms = re.findall(r'\[__ / (\d+)\]', text('results-tbd'))
    ck('results-tbd: every [__ / N] has N = feasibility edits', denoms and all(int(x) == len(feas) for x in denoms), denoms)
    has('results-tbd', f'plus or minus {round(196 * math.sqrt(0.8 * 0.2 / len(feas)))} points', 'notes')
    has('decisions', f'Chance falls from {pct(rd)}% to {pct(rp)}%, the oracle stays at {pct(o)}%')
    has('decisions', f"only {len(sp['spare'])} spares")
    return out


def load():
    SL = {os.path.basename(p)[:-5]: open(p, encoding='utf-8').read() for p in glob.glob(os.path.join(slides_dir, '*.html'))}
    d = json.load(open(deck_json))
    return SL, d['title'], d['order']


SL, title, ORDER = load()
PROP = {os.path.basename(p)[:-5]: open(p, encoding='utf-8').read()
        for p in glob.glob(os.path.join(PROPOSAL_DIR, '*.html'))}
if not PLANT:
    res = run_checks(SL, title)
    for n, ok, d in res:
        if not ok:
            print('FAIL', n, '|', d[:300])
    bad = [r for r in res if not r[1]]
    print(f"{'OK' if not bad else 'FAILED'}: {len(res) - len(bad)}/{len(res)} checks pass on {len(SL)} slides")
    sys.exit(1 if bad else 0)

faults = {
    'controls random C1 25.6 -> 26.5': ('controls', '<td style="text-align:right">25.6</td>', '<td style="text-align:right">26.5</td>'),
    'houses 146 -> 164': ('houses', '<td style="text-align:right">146</td>', '<td style="text-align:right">164</td>'),
    'faults c3_identity count 3 -> 2': ('faults', '<td>C3 leaves names in place</td><td style="text-align:right">3</td>',
                                        '<td>C3 leaves names in place</td><td style="text-align:right">2</td>'),
    'finding-houses 9 -> 8': ('finding-houses', 'Fails on 9 of 360', 'Fails on 8 of 360'),
    'demo point x20y16 -> x20y17': ('demo', "'x20y16'", "'x20y17'"),
    'cover date 9 -> 13 November': ('cover', '9 November 2026', '13 November 2026'),
    'overview 22.5 -> 23.5': ('overview', 'passes 22.5% of random marks', 'passes 23.5% of random marks'),
    'next-experiments 1,600 -> 1,060': ('next-experiments', '1,600 per model', '1,060 per model'),
    'controls page 7 -> 6': ('controls', 'text-align:right">7</p>', 'text-align:right">6</p>'),
    'pilot tracker -> 3 Results': ('pilot', '<u><span style="color:#1F5AA6">4 Next steps</span></u>', '<u><span style="color:#1F5AA6">3 Results</span></u>'),
    'method C2 definition changed': ('method', 'C1 + a list of relations between named parts', 'C1 + relations between named parts'),
}
caught = 0
for name, (sid, a, b) in faults.items():
    if SL[sid].count(a) != 1:
        print(f'PLANT NOT APPLIED: {name} (pattern found {SL[sid].count(a)} times)')
        continue
    SL2 = dict(SL)
    SL2[sid] = SL[sid].replace(a, b)
    bad = [n for n, ok, _ in run_checks(SL2, title) if not ok]
    caught += bool(bad)
    print(f"{'CAUGHT' if bad else 'MISSED'}: {name} -> {bad[:3]}")
print(f'{caught}/{len(faults)} planted faults caught')
sys.exit(0 if caught == len(faults) else 1)
