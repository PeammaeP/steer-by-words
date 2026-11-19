"""Stage 1 graph check (added 19 Nov 2026): scene-graph inputs for SPG houses, built ON TOP of C1.

Design and pre-registration: handoff/10_plan_stage2.md. This module does not change any Study 1 input:
build.py, run.py and the other protected files are untouched; run_graph.py routes only the new conditions here.

A scene graph in the sense of Chang et al. (TPAMI 2021): SG = (O, R, E), object nodes with a category, and
relations as <subject - predicate - object> triplets. Here the objects are the four SPG parts (each unique in a
house, so the node id is the part name) with their integer grid boxes, and the predicates are spatial.

Conditions (each is C1 -- strokes tagged with part names -- plus one <graph> block after </strokes>):
  GN  nodes only:                 {"nodes": [...]}
  GE  nodes + true edges:         {"nodes": [...], "edges": [[s, p, o], ...]}
  GR  nodes + inverted edges:     every predicate replaced by its inverse (left<->right, above<->below,
                                  "A inside B" -> "B inside A"), so every edge is false; the graph-use control.

Relation rule (fixes the Study 1 ordering artifact, see DECISIONS.md 2026-11-19): "inside" if one box holds
the other's centre -- when each box holds the other's centre, the box with the smaller area is inside the larger
-- else the dominant direction of the first part's centre from the second's (ties go to left/right, as in build.py).
"""
import json

import build

GRAPH_CONDS = ('GN', 'GE', 'GR')
INVERSE = {'left of': 'right of', 'right of': 'left of', 'above': 'below', 'below': 'above'}


def area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def relation(a, b):
    """Relation of box a to box b: 'inside', 'contains', or a direction of a's centre from b's centre."""
    ca, cb = build.centre(a), build.centre(b)
    a_in_b, b_in_a = build.contains(b, ca), build.contains(a, cb)
    if a_in_b and b_in_a:
        return 'inside' if area(a) <= area(b) else 'contains'
    if a_in_b:
        return 'inside'
    if b_in_a:
        return 'contains'
    dx, dy = ca[0] - cb[0], ca[1] - cb[1]
    if abs(dx) >= abs(dy):
        return 'right of' if dx > 0 else 'left of'
    return 'above' if dy > 0 else 'below'


def nodes(parts):
    return [{'id': p, 'box': [int(round(v)) for v in parts[p]]} for p in build.PARTS]


def true_edges(parts):
    """One edge per unordered pair of parts, in build.PARTS order, as [subject, predicate, object]."""
    out = []
    for i, a in enumerate(build.PARTS):
        for b in build.PARTS[i + 1:]:
            r = relation(parts[a], parts[b])
            out.append([b, 'inside', a] if r == 'contains' else [a, r, b])
    return out


def inverted(edges):
    """Every edge made false: directions flipped; 'A inside B' becomes 'B inside A'."""
    return [[o, 'inside', s] if p == 'inside' else [s, INVERSE[p], o] for s, p, o in edges]


def graph(parts, cond):
    if cond not in GRAPH_CONDS:
        raise ValueError(cond)
    g = {'nodes': nodes(parts)}
    if cond == 'GE':
        g['edges'] = true_edges(parts)
    elif cond == 'GR':
        g['edges'] = inverted(true_edges(parts))
    return g


def graph_block(parts, cond):
    return '<graph>' + json.dumps(graph(parts, cond), separators=(', ', ': ')) + '</graph>'


def validate(g, parts, expect_true):
    """Raise if the graph is malformed, or if any edge is not true (GE) / not false (GR) of the boxes."""
    ids = [n['id'] for n in g['nodes']]
    if ids != list(build.PARTS):
        raise AssertionError(f'nodes {ids} != {build.PARTS}')
    for n in g['nodes']:
        b = n['box']
        if not (len(b) == 4 and b[0] <= b[2] and b[1] <= b[3]):
            raise AssertionError(f'bad box {n}')
    if 'edges' not in g:
        return True
    pairs = set()
    for s, p, o in g['edges']:
        if s == o or s not in ids or o not in ids:
            raise AssertionError(f'bad edge {(s, p, o)}')
        key = frozenset((s, o))
        if key in pairs:
            raise AssertionError(f'two edges for the pair {sorted(key)}')
        pairs.add(key)
        if p not in ('inside', 'left of', 'right of', 'above', 'below'):
            raise AssertionError(f'unknown predicate in {(s, p, o)}')
        r = relation(parts[s], parts[o])
        true = r == p                      # 'inside' is true only if s is inside o by the rule above
        if true != expect_true:
            raise AssertionError(f'edge {(s, p, o)} is {"true" if true else "false"}; relation is {r!r}')
    if len(pairs) != len(ids) * (len(ids) - 1) // 2:
        raise AssertionError('not every pair has exactly one edge')
    return True


def build_input(h, edit, cond):
    """C1 input with the <graph> block appended after </strokes> (where C2 puts <relations>)."""
    inp = build.build_input(h, edit, 'C1')
    g = graph(h['parts'], cond)
    validate(g, h['parts'], expect_true=(cond != 'GR'))
    xml = inp['sketch_xml'] + '\n' + graph_block(h['parts'], cond)
    inp['messages'][1]['content'][0]['text'] = f'<answer>\n{xml}\n</answer>'
    inp['sketch_xml'] = xml
    return inp
