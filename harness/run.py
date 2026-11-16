"""Run edits through a backend under C0-C3 and log every request and score to JSONL.

python3 -I run.py --spg <house.ndjson> --set feasibility --conds C0 --model mock:oracle --out runs/
python3 -I run.py --spg <house.ndjson> --set test --conds C0,C1,C2,C3 --model anthropic --model-id <pinned id> --out runs/
"""
import argparse
import collections
import datetime
import hashlib
import json
import os
import platform
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build   # noqa: E402
import models  # noqa: E402
import score   # noqa: E402
import spg     # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()[:16]


def prepare(spg_path):
    data = spg.load(spg_path)
    qual = spg.qualifying_indices(data)
    sp = build.splits(qual)
    edits = build.make_edits(sp)
    return data, qual, sp, edits


def run(spg_path, which, conds, backend, model_name, out_dir, limit=None, sampling=None):
    data, qual, sp, edits = prepare(spg_path)
    edits = [e for e in edits if e['set'] == which][:limit]
    houses = {}
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    os.makedirs(out_dir, exist_ok=True)
    tag = f"{which}_{model_name.replace(':', '-').replace('/', '-')}_{stamp}"
    cfg = {'run': tag, 'utc': stamp, 'model': model_name, 'set': which, 'conds': conds,
           'n_edits': len(edits), 'n_qualifying': len(qual), 'seed': build.SEED, 'tol': spg.TOL,
           'sampling': sampling, 'perp_rule': score.PERP,
           'M': score.M, 'K': score.K, 'M_K_status': 'provisional (not yet fitted to raters)',
           'spg_sha256_16': sha(spg_path),
           'harness_sha256_16': {f: sha(os.path.join(HERE, f)) for f in sorted(os.listdir(HERE)) if f.endswith('.py')},
           'python': platform.python_version(), 'host': platform.platform()}
    json.dump(cfg, open(os.path.join(out_dir, tag + '.config.json'), 'w'), indent=1)
    tally = collections.Counter()
    with open(os.path.join(out_dir, tag + '.jsonl'), 'w') as f:
        for e in edits:
            h = houses.setdefault(e['house'], build.house(data, e['house']))
            for cond in conds:
                inp = build.build_input(h, e, cond)
                inp['cond'] = cond
                raw = backend(inp, e, h)
                strokes = score.parse(raw, [s['cells'] for s in h['strokes']])
                cls = score.classify(e, h['parts'], strokes)
                tally[(cond, cls)] += 1
                f.write(json.dumps({**e, 'cond': cond, 'input_sha': build.input_hash(inp), 'raw': raw,
                                    'added': strokes, 'added_box': score.box_of(strokes) if strokes else None,
                                    'parts': h['parts'], 'class': cls}) + '\n')
    return tag, tally, len(edits)


def table(tally, n, conds):
    classes = ['success', 'wrong_part', 'wrong_direction', 'no_output']
    rows = ['cond  ' + '  '.join(f'{c:>15}' for c in classes)]
    for cond in conds:
        rows.append(f'{cond:5} ' + '  '.join(f'{tally[(cond, c)]:>4} ({100 * tally[(cond, c)] / n:5.1f}%)' for c in classes))
    return '\n'.join(rows)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--spg', required=True)
    ap.add_argument('--set', default='feasibility', choices=['feasibility', 'test'])
    ap.add_argument('--conds', default='C0')
    ap.add_argument('--model', default='mock:oracle')
    ap.add_argument('--model-id')
    ap.add_argument('--out', default=os.path.join(HERE, 'runs'))
    ap.add_argument('--limit', type=int)
    ap.add_argument('--top-k', type=int, default=1, help='1 = SketchAgent deterministic mode; 0 omits top_k')
    ap.add_argument('--rule', default='deck', choices=['deck', 'perp'], help='scoring rule: proposal (deck) or stricter (perp)')
    a = ap.parse_args()
    conds = a.conds.split(',')
    score.PERP = a.rule == 'perp'
    sampling = None
    if a.model.startswith('mock:'):
        backend, name = models.mock(a.model[5:]), a.model
    elif a.model == 'anthropic':
        if not a.model_id:
            raise SystemExit('--model-id is required (a pinned model ID).')
        backend, name = models.Anthropic(a.model_id, os.path.join(a.out, 'cache'), top_k=a.top_k), a.model_id
        sampling = {'temperature': 0.0, 'top_k': a.top_k or None}
    else:
        raise SystemExit('unknown --model')
    tag, tally, n = run(a.spg, a.set, conds, backend, name, a.out, a.limit, sampling)
    print(tag, f'edits={n}')
    print(table(tally, n, conds))
