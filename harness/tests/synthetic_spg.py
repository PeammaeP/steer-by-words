"""Writes a small synthetic SPG-format house file so the backend tests run without the real dataset.

Format as spg.py expects: one JSON line {"train_data": [sketch, ...]}; each sketch is a list of
[dx, dy, pen, group] (offsets; cumulative sum = absolute point; y grows downward; pen 1 ends a stroke;
group 0 roof, 1 body, 2 window, 3 door). Every synthetic house qualifies (one door, one window).
These houses are test fixtures only; they are not SPG data and no result may be computed on them.
"""
import json
import random


def _house(rng):
    j = lambda v: v + rng.uniform(-4, 4)                       # noqa: E731
    body = [(50, 100), (150, 100), (150, 200), (50, 200), (50, 100)]
    roof = [(50, 100), (100, 40), (150, 100)]
    window = [(65, 120), (90, 120), (90, 145), (65, 145), (65, 120)]
    door = [(110, 150), (135, 150), (135, 200), (110, 200)]
    strokes = [(body, 1), (roof, 0), (window, 2), (door, 3)]
    pts = []
    for poly, g in strokes:
        for k, (x, y) in enumerate(poly):
            pts.append([j(x), j(y), 1 if k == len(poly) - 1 else 0, g])
    out, px, py = [], 0.0, 0.0
    for x, y, pen, g in pts:                                  # absolute -> offsets
        out.append([round(x - px, 3), round(y - py, 3), pen, g])
        px, py = x, y
    return out


def write(path, n=120, seed=7):
    rng = random.Random(seed)
    with open(path, 'w') as f:
        f.write(json.dumps({'train_data': [_house(rng) for _ in range(n)]}) + '\n')
    return path
