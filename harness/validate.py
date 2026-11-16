"""Harness validation with mock models: each check must pass on the clean harness and fail on a planted fault.

python3 -I validate.py <house.ndjson> [--rule deck|perp] [--plant NAME]
Exit code 0 only if every check passes. Plants: flip_left, no_yflip, c3_identity, c0_leak, c3_moves_points,
classify_any_part. Each plant must make at least one check fail (run with --all-plants).
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build   # noqa: E402
import models  # noqa: E402
import run     # noqa: E402
import score   # noqa: E402
import spg     # noqa: E402

CONDS = ['C0', 'C1', 'C2', 'C3']


def plant(name):
    if name == 'flip_left':
        orig = score.holds
        score.holds = lambda rel, B, A, m=None, k=None: orig({'left of': 'right of', 'right of': 'left of'}.get(rel, rel), B, A, m, k)
    elif name == 'no_yflip':
        orig = build.to_grid_fn
        def f(ext):
            g = orig(ext)
            return lambda p: (lambda q: __import__('numpy').column_stack([q[:, 0], (build.RES + 1) - q[:, 1]]))(g(p))
        build.to_grid_fn = f
    elif name == 'c3_identity':
        build.derangement = lambda seed: {p: p for p in build.PARTS}
    elif name == 'c0_leak':
        orig = build.sketch_xml
        build.sketch_xml = lambda h, cond, house_seed: orig(h, 'C1' if cond == 'C0' else cond, house_seed)
    elif name == 'c3_moves_points':
        orig = build.sketch_xml
        build.sketch_xml = lambda h, cond, house_seed: (re.sub(r"'x(\d+)y", lambda m: f"'x{min(50, int(m.group(1)) + 1)}y", orig(h, cond, house_seed))
                                                        if cond == 'C3' else orig(h, cond, house_seed))
    elif name == 'classify_any_part':
        orig = score.classify
        def cl(edit, parts, strokes):
            r = orig(edit, parts, strokes)
            return 'success' if r == 'wrong_part' else r
        score.classify = cl
    elif name:
        raise SystemExit(f'unknown plant {name}')


def rates(spg_path, kind, out):
    tag, tally, n = run.run(spg_path, 'test', CONDS, models.mock(kind), f'mock:{kind}', out)
    return {c: {k: tally[(c, k)] / n for k in ['success', 'wrong_part', 'wrong_direction', 'no_output']} for c in CONDS}, tag


def main(spg_path, out):
    data, qual, sp, edits = run.prepare(spg_path)
    checks = []

    def check(name, ok, detail):
        checks.append((name, bool(ok), detail))

    # 1. data and split
    check('qualifying houses = 120 (deck count)', len(qual) == 120, f'{len(qual)}')
    check('split 50 / 60 / 10', [len(sp[k]) for k in ('feasibility', 'test', 'spare')] == [50, 60, 10],
          [len(sp[k]) for k in ('feasibility', 'test', 'spare')])
    test = [e for e in edits if e['set'] == 'test']
    check('360 test edits, 30 door / 30 window houses', len(test) == 360 and
          collections.Counter(e['anchor'] for e in test if e['relation'] == 'left of') == {'door': 30, 'window': 30},
          f"{len(test)}, {dict(collections.Counter(e['anchor'] for e in test if e['relation'] == 'left of'))}")
    # 2. y orientation: the roof should sit above the body in nearly every house (grid y grows upward)
    above = sum(build.relation(build.house(data, i)['parts']['roof'], build.house(data, i)['parts']['body']) == 'above' for i in qual)
    check('roof above body in >= 90% of houses', above / len(qual) >= 0.9, f'{above}/{len(qual)}')
    # 3. only the tags change across C0-C3
    bad = 0
    for e in test[:60]:
        h = build.house(data, e['house'])
        inps = {c: build.build_input(h, e, c) for c in CONDS}
        strip = lambda x: re.sub(r'\n<relations>.*?</relations>', '', re.sub(r'<id>.*?</id>', '', x))
        same_pts = len({strip(inps[c]['sketch_xml']) for c in CONDS}) == 1
        same_req = len({inps[c]['messages'][2]['content'][1]['text'] for c in CONDS}) == 1
        same_img = len({inps[c]['messages'][2]['content'][0]['data'] for c in CONDS}) == 1
        rel_only_c2 = all(('<relations>' in inps[c]['sketch_xml']) == (c == 'C2') for c in CONDS)
        names_c0 = not re.search(r'<id>(roof|body|window|door)</id>', inps['C0']['sketch_xml'])
        c3_all_moved = all(a != b for a, b in zip(re.findall(r'<id>(.*?)</id>', inps['C1']['sketch_xml']),
                                                  re.findall(r'<id>(.*?)</id>', inps['C3']['sketch_xml'])))
        bad += not (same_pts and same_req and same_img and rel_only_c2 and names_c0 and c3_all_moved)
    check('inputs differ only in tags / relations block (60 edits)', bad == 0, f'{bad} edits differ elsewhere')
    # 4. mock controls
    R = {}
    for kind in ['oracle', 'name_follower', 'random', 'opposite', 'other_part', 'garbage']:
        R[kind], _ = rates(spg_path, kind, out)
    check('oracle success >= 95% in every input', min(R['oracle'][c]['success'] for c in CONDS) >= 0.95,
          {c: round(R['oracle'][c]['success'], 3) for c in CONDS})
    check('garbage -> 100% no_output', all(R['garbage'][c]['no_output'] == 1 for c in CONDS), R['garbage']['C0'])
    check('opposite -> 0% success, 100% wrong_direction',
          all(R['opposite'][c]['success'] == 0 and R['opposite'][c]['wrong_direction'] == 1 for c in CONDS), R['opposite']['C0'])
    nf = R['name_follower']
    check('name_follower: C1, C2 >= 95%', min(nf['C1']['success'], nf['C2']['success']) >= 0.95,
          {c: round(nf[c]['success'], 3) for c in CONDS})
    check('name_follower: C0 and C3 at least 40 points below C1',
          nf['C1']['success'] - max(nf['C0']['success'], nf['C3']['success']) >= 0.40, {c: round(nf[c]['success'], 3) for c in CONDS})
    check('name_follower: C3 wrong_part above C0 wrong_part', nf['C3']['wrong_part'] > nf['C0']['wrong_part'],
          (round(nf['C3']['wrong_part'], 3), round(nf['C0']['wrong_part'], 3)))
    check('random: success <= 35% (chance floor)', R['random']['C0']['success'] <= 0.35, round(R['random']['C0']['success'], 3))
    check('other_part: wrong_part is the largest class', max(R['other_part']['C0'], key=R['other_part']['C0'].get) == 'wrong_part',
          {k: round(v, 3) for k, v in R['other_part']['C0'].items()})
    return checks, R


if __name__ == '__main__':
    args = sys.argv[1:]
    spg_path = args[0]
    rule = args[args.index('--rule') + 1] if '--rule' in args else 'deck'
    score.PERP = rule == 'perp'
    name = args[args.index('--plant') + 1] if '--plant' in args else None
    plant(name)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runs_validate', f"{rule}_{name or 'clean'}")
    checks, R = main(spg_path, out)
    for n, ok, d in checks:
        print(('PASS ' if ok else 'FAIL ') + n + '  | ' + str(d))
    json.dump({'rule': rule, 'plant': name, 'checks': [[n, ok, str(d)] for n, ok, d in checks], 'rates': R},
              open(out + '.summary.json', 'w'), indent=1)
    failed = [n for n, ok, _ in checks if not ok]
    print(f"{'OK' if not failed else 'FAILED'}: {len(checks) - len(failed)}/{len(checks)} checks pass (rule={rule}, plant={name})")
    sys.exit(1 if failed else 0)
