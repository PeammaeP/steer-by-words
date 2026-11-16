"""SPG house loader, part boxes, window/door clustering and the qualifying-house rule.

SPG format (Li et al., SketchX-PRIS): house.ndjson is one JSON line {"train_data": [...800 sketches]}.
Each sketch is a list of points [dx, dy, pen, group]: dx, dy are offsets (cumulative sum gives
absolute coordinates, y grows downward), pen == 1 ends a stroke, group indexes house.txt
(0 roof, 1 body, 2 windows, 3 door; 0-based).

Qualifying rule (re-implemented 7 Nov 2026; the deck's earlier script was lost):
  * every one of the four parts has at least one point;
  * the door strokes form exactly one cluster and the window strokes form exactly one cluster,
    where two strokes of the same part join a cluster when their boxes overlap or touch after each
    box is grown by TOL x the sketch's longer side.
I first fixed TOL = 0.02 (129 houses). TOL = 0 gives 120, the count the proposal deck reports, so
TOL = 0 is taken as the rule behind the published selection. No model output existed when this was
chosen, so the choice cannot have been tuned to results. `sensitivity()` reports how the count moves.
"""
import json
import numpy as np

PART_NAMES = {0: 'roof', 1: 'body', 2: 'window', 3: 'door'}   # house.txt says 'windows'; one window here
TOL = 0.0


def load(ndjson_path):
    return json.loads(open(ndjson_path).readline())['train_data']


def decode(sk):
    """Return list of strokes; each stroke = dict(points=Nx2 array, groups=N int array)."""
    a = np.asarray(sk, dtype=float)
    xy = np.cumsum(a[:, :2], axis=0)
    pen, grp = a[:, 2], a[:, 3].astype(int)
    strokes, start = [], 0
    for i in range(len(a)):
        if pen[i] == 1:
            strokes.append({'points': xy[start:i + 1], 'groups': grp[start:i + 1]})
            start = i + 1
    if start < len(a):
        strokes.append({'points': xy[start:], 'groups': grp[start:]})
    for s in strokes:
        vals, counts = np.unique(s['groups'], return_counts=True)
        s['part'] = PART_NAMES[int(vals[np.argmax(counts)])]      # majority label for the stroke tag
        s['mixed'] = len(vals) > 1
    return strokes


def box(points):
    p = np.asarray(points, dtype=float)
    return [float(p[:, 0].min()), float(p[:, 1].min()), float(p[:, 0].max()), float(p[:, 1].max())]


def extent(strokes):
    return box(np.vstack([s['points'] for s in strokes]))


def part_boxes(strokes):
    """Part box from the points carrying that part's label (point-level, not stroke-level)."""
    out = {}
    for gi, name in PART_NAMES.items():
        pts = [s['points'][s['groups'] == gi] for s in strokes]
        pts = [p for p in pts if len(p)]
        if pts:
            out[name] = box(np.vstack(pts))
    return out


def _grow(b, d):
    return [b[0] - d, b[1] - d, b[2] + d, b[3] + d]


def _overlap(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def clusters(strokes, part, tol=TOL):
    """Number of connected groups of this part's strokes (stroke boxes grown by tol x longer side)."""
    ext = extent(strokes)
    d = tol * max(ext[2] - ext[0], ext[3] - ext[1])
    bs = [_grow(box(s['points']), d) for s in strokes if s['part'] == part]
    parent = list(range(len(bs)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(len(bs)):
        for j in range(i + 1, len(bs)):
            if _overlap(bs[i], bs[j]):
                parent[find(i)] = find(j)
    return len({find(i) for i in range(len(bs))})


def qualifies(strokes, tol=TOL):
    pb = part_boxes(strokes)
    if set(pb) != set(PART_NAMES.values()):
        return False
    return clusters(strokes, 'door', tol) == 1 and clusters(strokes, 'window', tol) == 1


def qualifying_indices(data, tol=TOL):
    return [i for i, sk in enumerate(data) if qualifies(decode(sk), tol)]


def sensitivity(data, tols=(0.0, 0.01, 0.02, 0.05, 0.10)):
    return {t: len(qualifying_indices(data, t)) for t in tols}
