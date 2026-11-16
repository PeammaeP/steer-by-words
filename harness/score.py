"""Output parser, edit-success rule and failure classes (grid coordinates, y up).

Rule from the proposal deck (s1-scoring):
  one-part edit  - the added strokes' box centre lies beyond the anchor's box centre by margin M (cells)
                   in the requested direction, and the gap to the anchor is at most K x the anchor's
                   width (left/right) or height (above/below);
  inside         - the centre lies within the anchor's box;
  between        - the centre lies in the gap between the two parts' facing edges, within their
                   combined extent on the other axis.
PERP (off by default) is a candidate stricter rule found necessary by the mock controls: for
left/right the added box must also overlap the anchor's vertical span, for above/below its horizontal span.
M and K are PROVISIONAL (M = 0, K = 1) until they are fitted to two raters on the 50 feasibility edits.
Failure classes: wrong_part (the requested relation holds for another named part, or another pair for
'between'), wrong_direction (it holds for no named part), no_output (nothing parseable was drawn).
"""
import re
from itertools import combinations

M, K = 0.0, 1.0
PERP = False   # candidate stricter rule (not the deck's): also require overlap on the other axis
PARTS = ['roof', 'body', 'window', 'door']
CELL_RE = re.compile(r"x\s*(\d+)\s*y\s*(\d+)")


def parse(text, existing_cells=()):
    """Return list of strokes (lists of (x, y) cells) from the last <strokes> block of the answer.
    Strokes identical to an existing stroke are dropped (a model may copy the sketch back)."""
    if not text:
        return []
    blocks = re.findall(r'<strokes>(.*?)</strokes>', text, flags=re.S)
    if not blocks:
        m = re.search(r'<strokes>(.*)', text, flags=re.S)          # stop sequence may cut the closing tag
        blocks = [m.group(1)] if m else []
    if not blocks:
        return []
    out = []
    old = {tuple(map(tuple, c)) for c in existing_cells}
    for pts in re.findall(r'<points>(.*?)</points>', blocks[-1], flags=re.S):
        cells = [(min(max(int(x), 1), 50), min(max(int(y), 1), 50)) for x, y in CELL_RE.findall(pts)]
        if cells and tuple(cells) not in old:
            out.append(cells)
    return out


def box_of(strokes):
    xs = [x for s in strokes for x, _ in s]
    ys = [y for s in strokes for _, y in s]
    return [min(xs), min(ys), max(xs), max(ys)]


def c(b):
    return ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)


def holds(rel, B, A, m=None, k=None):
    """Does added box B stand in relation rel to anchor box A?"""
    m = M if m is None else m
    k = K if k is None else k
    (bx, by), (ax, ay) = c(B), c(A)
    w, h = A[2] - A[0], A[3] - A[1]
    if PERP and rel in ('left of', 'right of') and (B[3] < A[1] or B[1] > A[3]):
        return False
    if PERP and rel in ('above', 'below') and (B[2] < A[0] or B[0] > A[2]):
        return False
    if rel == 'left of':
        return bx < ax - m and A[0] - B[2] <= k * w
    if rel == 'right of':
        return bx > ax + m and B[0] - A[2] <= k * w
    if rel == 'above':
        return by > ay + m and B[1] - A[3] <= k * h
    if rel == 'below':
        return by < ay - m and A[1] - B[3] <= k * h
    if rel == 'inside':
        return A[0] <= bx <= A[2] and A[1] <= by <= A[3]
    raise ValueError(rel)


def between(B, P, Q):
    """Centre of B in the gap between P and Q's facing edges, within their combined extent."""
    bx, by = c(B)
    for ax0, ax1 in ((0, 1), (1, 0)):            # try horizontal separation, then vertical
        lo, hi = sorted([P, Q], key=lambda b: b[ax0])
        g0, g1 = lo[ax0 + 2], hi[ax0]
        if g1 > g0:                              # boxes separated on this axis
            v = bx if ax0 == 0 else by
            u = by if ax0 == 0 else bx
            return g0 <= v <= g1 and min(P[ax1], Q[ax1]) <= u <= max(P[ax1 + 2], Q[ax1 + 2])
    return None                                  # boxes overlap on both axes: edit ill-posed


def classify(edit, parts, strokes):
    if not strokes:
        return 'no_output'
    B = box_of(strokes)
    if edit['relation'] == 'between':
        if between(B, parts['door'], parts['window']):
            return 'success'
        others = [p for p in combinations(PARTS, 2) if set(p) != {'door', 'window'}]
        return 'wrong_part' if any(between(B, parts[a], parts[b]) for a, b in others) else 'wrong_direction'
    if holds(edit['relation'], B, parts[edit['anchor']]):
        return 'success'
    others = [p for p in PARTS if p != edit['anchor']]
    return 'wrong_part' if any(holds(edit['relation'], B, parts[p]) for p in others) else 'wrong_direction'
