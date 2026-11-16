"""Reproducibility check for the Study 1 harness (gate G3 in START_HERE.md).

    python3 -I tools/fingerprint.py "data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson"
    python3 -I tools/fingerprint.py <house.ndjson> --write my_fingerprints.json   (record, do not compare)

Recomputes fingerprints of the dataset, the 120-house selection, the split, the edits, the request text
and the canvas image, and compares them with handoff/fingerprints.json (computed in the Claude cloud
workspace on 13 Nov 2026 with Python 3.13.16, numpy 2.5.3, Pillow 12.3.0, no arial.ttf).

Exit 0  everything matches.
Exit 1  a data / split / edit / request-text fingerprint differs: STOP. This is not the same experiment.
Exit 2  only canvas-image fingerprints differ (Pillow, libjpeg or font differences). Record it. The image
        is still identical across C0-C3, so comparisons between inputs stay valid, but the image the
        model sees is not byte-identical to the reference.
"""
import hashlib
import io
import json
import os
import platform
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'harness'))
import build  # noqa: E402
import run    # noqa: E402
import spg    # noqa: E402

REF = os.path.join(ROOT, 'handoff', 'fingerprints.json')
EDIT_ID = 't0270-h574'          # the demo edit on Progress 1 slide 5: "a star left of the window"


def h16(b):
    return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()[:16]


def compute(spg_path):
    with open(spg_path, 'rb') as f:
        raw = f.read()
    data, qual, sp, edits = run.prepare(spg_path)
    four = sum(set(spg.part_boxes(spg.decode(sk))) == set(spg.PART_NAMES.values()) for sk in data)
    houses = {i: build.house(data, i) for i in qual}
    above = sum(build.relation(houses[i]['parts']['roof'], houses[i]['parts']['body']) == 'above' for i in qual)
    e = [x for x in edits if x['edit_id'] == EDIT_ID][0]
    h = houses[574]
    text, inputs = {}, {}
    for c in ['C0', 'C1', 'C2', 'C3']:
        inp = build.build_input(h, e, c)
        texts = [inp['system']] + [p['text'] for m in inp['messages'] for p in m['content'] if p['type'] == 'text']
        text[c] = {'sketch_xml': h16(inp['sketch_xml']), 'request_text': h16('\x00'.join(texts))}
        inputs[c] = build.input_hash(inp)
    jpg = build.render(h)
    buf = io.BytesIO()
    build.grid_image().save(buf, format='PNG')
    try:
        from PIL import ImageFont
        ImageFont.truetype('arial.ttf', 10)
        arial = True
    except IOError:
        arial = False
    import numpy
    import PIL
    return {
        'data': {'spg_sha256': hashlib.sha256(raw).hexdigest(), 'n_sketches': len(data), 'n_four_parts': four,
                 'n_qualifying': len(qual), 'qualifying_sha16': h16(json.dumps(sorted(qual))),
                 'split_sha16': h16(json.dumps(sp, sort_keys=True)), 'edits_sha16': h16(json.dumps(edits, sort_keys=True)),
                 'sensitivity': {str(k): v for k, v in spg.sensitivity(data).items()}, 'roof_above_body': above,
                 'demo_edit': e},
        'text': text,
        'image': {'render_574_jpeg_sha16': h16(jpg), 'render_574_jpeg_bytes': len(jpg),
                  'grid_png_sha16': h16(buf.getvalue()), 'input_hash': inputs},
        'env': {'python': platform.python_version(), 'numpy': numpy.__version__, 'Pillow': PIL.__version__,
                'arial_ttf_found': arial, 'platform': platform.platform()},
    }


def diff(ref, got, prefix=''):
    out = []
    for k in sorted(set(ref) | set(got)):
        a, b = ref.get(k), got.get(k)
        if isinstance(a, dict) and isinstance(b, dict):
            out += diff(a, b, prefix + k + '.')
        elif a != b:
            out.append((prefix + k, a, b))
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    got = compute(args[0])
    if '--write' in args:
        with open(args[args.index('--write') + 1], 'w') as f:
            json.dump(got, f, indent=1)
        print('written')
        sys.exit(0)
    with open(REF) as f:
        ref = json.load(f)
    bad_core = diff(ref['data'], got['data'], 'data.') + diff(ref['text'], got['text'], 'text.')
    bad_img = diff(ref['image'], got['image'], 'image.')
    for name, a, b in bad_core + bad_img:
        print(f'DIFF {name}: reference={a!r} here={b!r}')
    print('env here:', json.dumps(got['env']))
    print('env reference:', json.dumps(ref['env']))
    if bad_core:
        print('RESULT: data/text fingerprints differ -> STOP (exit 1)')
        sys.exit(1)
    if bad_img:
        print('RESULT: only image fingerprints differ -> record in notes (exit 2)')
        sys.exit(2)
    print('RESULT: all fingerprints match (exit 0)')
