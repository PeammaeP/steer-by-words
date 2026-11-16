"""Grid conversion, scene graph, seeded edits and the four inputs (C0-C3).

Grid: SketchAgent's 50 x 50 cells, 'xNyM', x1y1 bottom-left, y grows upward (prompts.py, utils.py).
SPG y grows downward, so y is flipped. The sketch's longer side is scaled to SPAN cells and the
sketch is centred on the grid. Boxes used for scoring stay continuous (unrounded) grid coordinates.
"""
import hashlib
import json
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import spg
from sketchagent_prompts import system_prompt, sketch_first_prompt, gt_example

RES, CELL, SPAN = 50, 12, 40
SEED = 20261104
OBJECTS = ['flower', 'star', 'ball', 'cloud', 'bird']
ONE_PART = ['left of', 'right of', 'above', 'below', 'inside']
PARTS = ['roof', 'body', 'window', 'door']


# ---------- grid ----------
def to_grid_fn(ext):
    x0, y0, x1, y1 = ext
    s = SPAN / max(x1 - x0, y1 - y0, 1e-9)
    xc, yc, gc = (x0 + x1) / 2, (y0 + y1) / 2, (RES + 1) / 2
    return lambda p: np.column_stack([gc + (p[:, 0] - xc) * s, gc - (p[:, 1] - yc) * s])


def gbox(pts):
    """Box in grid coordinates: [x0, y0, x1, y1] with y0 the lower edge."""
    return [float(pts[:, 0].min()), float(pts[:, 1].min()), float(pts[:, 0].max()), float(pts[:, 1].max())]


def _rdp(p, eps):
    if len(p) < 3:
        return p
    a, b = p[0], p[-1]
    ab = b - a
    n = np.hypot(*ab)
    v = p - a
    d = np.abs(ab[0] * v[:, 1] - ab[1] * v[:, 0]) / n if n > 0 else np.hypot(v[:, 0], v[:, 1])
    i = int(np.argmax(d))
    if d[i] > eps:
        return np.vstack([_rdp(p[:i + 1], eps)[:-1], _rdp(p[i:], eps)])
    return np.vstack([a, b])


def simplify(p, max_pts=16):
    """Douglas-Peucker in grid units, rounded to cells, duplicates dropped, at most max_pts points."""
    eps = 0.75
    while True:
        q = np.clip(np.rint(_rdp(p, eps)), 1, RES).astype(int)
        keep = [0] + [i for i in range(1, len(q)) if (q[i] != q[i - 1]).any()]
        q = q[keep]
        if len(q) <= max_pts:
            return q
        eps *= 1.5


def t_values(q):
    if len(q) == 1:
        return [0.0]
    seg = np.hypot(*np.diff(q, axis=0).T)
    c = np.concatenate([[0], np.cumsum(seg)])
    return [round(float(v), 2) for v in (c / c[-1] if c[-1] > 0 else np.linspace(0, 1, len(q)))]


def house(data, idx):
    """Everything about one house in grid coordinates."""
    strokes = spg.decode(data[idx])
    f = to_grid_fn(spg.extent(strokes))
    out = []
    for s in strokes:
        g = f(s['points'])
        q = simplify(g)
        out.append({'part': s['part'], 'poly': g, 'cells': q.tolist(), 't': t_values(q)})
    parts = {}
    for gi, name in spg.PART_NAMES.items():
        pts = [f(s['points'][s['groups'] == gi]) for s in strokes if (s['groups'] == gi).any()]
        parts[name] = gbox(np.vstack(pts))
    allp = np.vstack([s['poly'] for s in out])
    return {'idx': idx, 'strokes': out, 'parts': parts, 'extent': gbox(allp)}


# ---------- scene graph ----------
def centre(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def contains(b, p):
    return b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3]


def relation(a, b):
    """Relation of part a to part b (grid boxes, y up): 'inside' if one box holds the other's centre,
    else the dominant direction of a's centre from b's centre."""
    ca, cb = centre(a), centre(b)
    if contains(b, ca):
        return 'inside'
    if contains(a, cb):
        return 'contains'
    dx, dy = ca[0] - cb[0], ca[1] - cb[1]
    if abs(dx) >= abs(dy):
        return 'right of' if dx > 0 else 'left of'
    return 'above' if dy > 0 else 'below'


def relations_text(parts):
    rows = []
    for i, a in enumerate(PARTS):
        for b in PARTS[i + 1:]:
            r = relation(parts[a], parts[b])
            rows.append(f'{b} inside {a}' if r == 'contains' else f'{a} {r} {b}')
    return '; '.join(rows)


# ---------- edits ----------
def splits(qual, seed=SEED):
    q = sorted(qual)
    random.Random(seed).shuffle(q)
    return {'feasibility': q[:50], 'test': q[50:110], 'spare': q[110:]}


def edit_text(obj, rel, anchor):
    if rel == 'between':
        return f'a {obj} between the door and the window'
    return f'a {obj} {rel} the {anchor}'


def make_edits(sp, seed=SEED):
    rng = random.Random(seed + 1)
    edits = []
    test = list(sp['test'])
    anchors = ['door'] * (len(test) // 2) + ['window'] * (len(test) - len(test) // 2)
    rng.shuffle(anchors)
    for h, anc in zip(test, anchors):
        for rel in ONE_PART + ['between']:
            obj = rng.choice(OBJECTS)
            edits.append({'set': 'test', 'house': h, 'relation': rel,
                          'anchor': 'door+window' if rel == 'between' else anc, 'object': obj})
    for h in sp['feasibility']:
        rel = rng.choice(ONE_PART + ['between'])
        anc = rng.choice(['door', 'window'])
        edits.append({'set': 'feasibility', 'house': h, 'relation': rel,
                      'anchor': 'door+window' if rel == 'between' else anc, 'object': rng.choice(OBJECTS)})
    for k, e in enumerate(edits):
        e['edit_id'] = f"{e['set'][0]}{k:04d}-h{e['house']}"
        e['request'] = edit_text(e['object'], e['relation'], e['anchor'])
    return edits


# ---------- inputs ----------
def derangement(seed):
    rng = random.Random(seed)
    while True:
        p = PARTS[:]
        rng.shuffle(p)
        if all(a != b for a, b in zip(PARTS, p)):
            return dict(zip(PARTS, p))


def sketch_xml(h, cond, house_seed):
    perm = derangement(house_seed) if cond == 'C3' else None
    lines = ['<concept>House</concept>', '<strokes>']
    for k, s in enumerate(h['strokes'], 1):
        tag = f'stroke {k}' if cond == 'C0' else (perm[s['part']] if perm else s['part'])
        pts = ', '.join(f"'x{x}y{y}'" for x, y in s['cells'])
        lines += [f'    <s{k}>', f'        <points>{pts}</points>',
                  f"        <t_values>{','.join(f'{v:.2f}' for v in s['t'])}</t_values>",
                  f'        <id>{tag}</id>', f'    </s{k}>']
    lines.append('</strokes>')
    if cond == 'C2':
        lines.append(f"<relations>{relations_text(h['parts'])}</relations>")
    return '\n'.join(lines)


EDIT_PROMPT = ('Please add {add_object} to the existing sketch of house.\n'
               'Think before you answer in <thinking> tags. Then give only the strokes you add, '
               'in <answer> tags, in the same format as the sketch above.')


def build_input(h, edit, cond):
    """Returns the model-agnostic request: system text, message list (image as JPEG bytes).
    Layout as SketchAgent's chat edit (chat_interface.py, edit_sketch_in_chat_add): the generation turn
    (sketch_first_prompt, no image), the sketch as the assistant's turn, then image + edit request."""
    xml = sketch_xml(h, cond, house_seed=SEED + h['idx'])
    first = sketch_first_prompt.format(concept='house', gt_sketches_str=gt_example)
    msgs = [{'role': 'user', 'content': [{'type': 'text', 'text': first}]},
            {'role': 'assistant', 'content': [{'type': 'text', 'text': f'<answer>\n{xml}\n</answer>'}]},
            {'role': 'user', 'content': [{'type': 'image', 'media_type': 'image/jpeg', 'data': render(h)},
                                          {'type': 'text', 'text': EDIT_PROMPT.format(add_object=edit['request'])}]}]
    return {'system': system_prompt.format(res=RES), 'messages': msgs, 'sketch_xml': xml}


def input_hash(inp):
    m = [[c.get('text') or hashlib.sha256(c['data']).hexdigest() for c in x['content']] for x in inp['messages']]
    return hashlib.sha256(json.dumps([inp['system'], m]).encode()).hexdigest()[:16]


# ---------- rendering: SketchAgent's canvas (utils.create_grid_image, stroke width 7, JPEG) ----------
STROKE_WIDTH = 7          # SketchAgent chat_interface.py / chat_and_edit.py: args.stroke_width = 7.0


def px(x, y):
    """Cell centre in pixels, as SketchAgent's utils.cells_to_pixels (continuous x, y allowed)."""
    return CELL * x + CELL / 2, (RES + 1) * CELL - CELL - CELL * y + CELL / 2


_grid_cache = {}


def grid_image():
    """SketchAgent's create_grid_image: axis labels in a left column and a bottom row, outlined label
    cells, two axis lines, no interior grid lines. Arial if present, else PIL's default font (as SketchAgent)."""
    if 'g' not in _grid_cache:
        W = (RES + 1) * CELL
        im = Image.new('RGB', (W, W), 'white')
        d = ImageDraw.Draw(im)
        try:
            f = ImageFont.truetype('arial.ttf', CELL * 0.85)
        except IOError:
            f = ImageFont.load_default()
        for j in range(RES):
            t = str(j + 1)
            b = d.textbbox((0, 0), t, font=f)
            d.text(((j + 1) * CELL + (CELL - (b[2] - b[0])) / 2, W - CELL), t, fill='black', font=f)
        for i in range(RES):
            t = str(RES - i)
            b = d.textbbox((0, 0), t, font=f)
            th = b[3] - b[1]
            d.text(((CELL - (b[2] - b[0])) / 2, i * CELL + (CELL - th) / 2 - 0.2 * th), t, fill='black', font=f)
        d.line([(CELL, 0), (CELL, W)], fill='black')
        d.line([(0, W - CELL), (W, W - CELL)], fill='black')
        for i in range(RES):
            d.rectangle([(0, i * CELL), (CELL, (i + 1) * CELL)], outline='black')
        for j in range(RES):
            d.rectangle([(j * CELL, RES * CELL), ((j + 1) * CELL, (RES + 1) * CELL)], outline='black')
        _grid_cache['g'] = im
    return _grid_cache['g'].copy()


def render(h, extra=None, as_image=False):
    """The original SPG polylines drawn on SketchAgent's canvas at its stroke width. Deliberate difference:
    SketchAgent draws Bezier fits of the stroke points; the image here shows the real sketch.
    Returned as JPEG bytes, encoded as SketchAgent's utils.image_to_str does (PIL default quality)."""
    im = grid_image()
    d = ImageDraw.Draw(im)
    for s in h['strokes']:
        d.line([px(x, y) for x, y in s['poly']], fill='black', width=STROKE_WIDTH, joint='curve')
    for b, col in (extra or []):
        (xa, ya), (xb, yb) = px(b[0], b[3]), px(b[2], b[1])
        d.rectangle([xa, ya, xb, yb], outline=col, width=3)
    if as_image:
        return im
    import io
    buf = io.BytesIO()
    im.save(buf, format='JPEG')
    return buf.getvalue()
