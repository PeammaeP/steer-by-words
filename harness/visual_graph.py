"""Stage 3 visual-graph arm (added 20 Nov 2026; pre-registration handoff/13_prereg_visualgraph.md).

The scene graph is DRAWN on the canvas image (Set-of-Mark / Graph-of-Mark style) instead of written as text.
Every input is C1 (strokes tagged with part names; build.build_input unchanged) with two changes that are
identical across V0-V2 except for what is drawn: the canvas image, and one sentence before the edit request.

  V0  part boxes drawn in four colours, each labelled with its part name          (nodes only)
  V1  V0 + one arrow per pair of parts, subject -> object, labelled with the true predicate
  V2  V0 + the same pairs with every edge inverted (graph_inputs.inverted): all six false
Edges come from graph_inputs (corrected rule) and are validated before drawing (true in V1, false in V2).
"""
import io

from PIL import ImageDraw, ImageFont

import build
import graph_inputs as gi

VIS_CONDS = ('V0', 'V1', 'V2')
LABEL_STATS = {'labels': 0, 'overlapping': 0}   # diagnostics: edge labels that could not avoid overlap
FONT_PATH = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
COLOURS = {'roof': (214, 39, 40), 'body': (31, 119, 180), 'window': (44, 160, 44), 'door': (255, 127, 14)}
EDGE = (40, 40, 40)
NOTE = ('The image marks the parts of the sketch with labelled coloured boxes; '
        'arrows, where shown, state how one part relates to another.')


def _font(size):
    try:
        return ImageFont.truetype(FONT_PATH, size)
    except OSError:
        return ImageFont.load_default(size=size)


def _pbox(b):
    (xa, ya), (xb, yb) = build.px(b[0], b[3]), build.px(b[2], b[1])
    return [xa, ya, xb, yb]


def _label(d, xy, text, fill, fg, font, anchor='la', border=None):
    l, t, r, bt = d.textbbox(xy, text, font=font, anchor=anchor)
    d.rectangle([l - 2, t - 1, r + 2, bt + 1], fill=fill, outline=border)
    d.text(xy, text, fill=fg, font=font, anchor=anchor)


def _overlaps(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def edges_for(parts, cond):
    if cond == 'V0':
        return []
    g = gi.graph(parts, 'GE' if cond == 'V1' else 'GR')
    gi.validate(g, parts, expect_true=(cond == 'V1'))
    return g['edges']


def draw(h, cond):
    if cond not in VIS_CONDS:
        raise ValueError(cond)
    im = build.render(h, as_image=True).convert('RGB')
    d = ImageDraw.Draw(im)
    fnode, fedge = _font(13), _font(12)
    boxes = {p: _pbox(h['parts'][p]) for p in build.PARTS}
    for p in build.PARTS:
        d.rectangle(boxes[p], outline=COLOURS[p], width=3)
    placed = [d.textbbox((b[0] + 2, b[1] + 2), p, font=fnode) for p, b in boxes.items()]
    arrows = []
    for s, pred, o in edges_for(h['parts'], cond):
        bs, bo = boxes[s], boxes[o]
        a = ((bs[0] + bs[2]) / 2, (bs[1] + bs[3]) / 2)
        b = ((bo[0] + bo[2]) / 2, (bo[1] + bo[3]) / 2)
        d.line([a, b], fill=EDGE, width=2)
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = max((dx * dx + dy * dy) ** 0.5, 1e-6)
        ux, uy = dx / n, dy / n
        d.polygon([b, (b[0] - 14 * ux + 6 * uy, b[1] - 14 * uy - 6 * ux),
                   (b[0] - 14 * ux - 6 * uy, b[1] - 14 * uy + 6 * ux)], fill=EDGE)
        arrows.append((a, dx, dy, pred))
    LABEL_STATS['labels'] += len(arrows)
    for a, dx, dy, pred in arrows:                 # labels after all lines, placed without overlap
        n = max((dx * dx + dy * dy) ** 0.5, 1e-6)
        px_, py_ = -dy / n, dx / n                 # unit normal to the arrow
        tries = [(t, 0) for t in (0.5, 0.35, 0.65, 0.25, 0.75, 0.15, 0.85)]
        tries += [(t, off) for off in (16, -16, 30, -30, 44, -44) for t in (0.5, 0.35, 0.65)]
        first = None
        for t, off in tries:
            xy = (a[0] + t * dx + off * px_, a[1] + t * dy + off * py_)
            bb = d.textbbox(xy, pred, font=fedge, anchor='mm')
            bb = (bb[0] - 3, bb[1] - 2, bb[2] + 3, bb[3] + 2)
            first = first or (xy, bb)
            if not any(_overlaps(bb, q) for q in placed):
                break
        else:
            xy, bb = first
            LABEL_STATS['overlapping'] += 1
        placed.append(bb)
        _label(d, xy, pred, (255, 255, 255), EDGE, fedge, anchor='mm', border=EDGE)
    for p in build.PARTS:
        b = boxes[p]
        _label(d, (b[0] + 2, b[1] + 2), p, COLOURS[p], (255, 255, 255), fnode)
    return im


def jpeg(im):
    buf = io.BytesIO()
    im.save(buf, format='JPEG')
    return buf.getvalue()


def build_input(h, edit, cond):
    inp = build.build_input(h, edit, 'C1')
    content = inp['messages'][2]['content']
    content[0] = {**content[0], 'data': jpeg(draw(h, cond))}
    content[1] = {**content[1], 'text': NOTE + '\n' + content[1]['text']}
    return inp
