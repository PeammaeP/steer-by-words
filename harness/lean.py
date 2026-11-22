"""Stage 4 lean-graph arm (added 22 Nov 2026; pre-registration handoff/17_prereg_leangraph.md).

Each input is Study 2's S1 (names + boxes; scenes.build_input unchanged) with the <objects> JSON replaced:
  L1  S1 + "edges": only the true relations the request needs.
        repeated anchor: one edge between each object of the anchor's category and the reference object;
        unique anchor:   one edge between the anchor and each other object.
  L2  L1 with every edge inverted (graph_inputs.inverted): all false. The content-use control.
  L3  S1 + "pairs": every pair of S2's graph with the predicate replaced by "and" (no relation stated).
        Same pairs, order and names as S2, so the length matches S2. The length control.
Edges use the corrected rule (graph_inputs.relation) and S2's subject/object orientation.
"""
import json

import graph_inputs as gi
import scenes

CONDS = ('L1', 'L2', 'L3')
FILLER = 'and'
_orig_build = scenes.build_input


def lean_edges(sc, edit):
    full = scenes.graph(sc, 'S2')['edges']
    by_id = {o['id']: o for o in sc['objects']}
    if edit['kind'] == 'repeated':
        same = {o['id'] for o in sc['objects'] if o['cat'] == edit['anchor_cat']}
        keep = [e for e in full if (e[0] in same and e[2] == edit['ref_id']) or (e[2] in same and e[0] == edit['ref_id'])]
        want = len(same) - (edit['ref_id'] in same)
    else:
        keep = [e for e in full if edit['anchor_id'] in (e[0], e[2])]
        want = len(by_id) - 1
    if len(keep) != want:
        raise AssertionError(f"{edit['edit_id']}: {len(keep)} lean edges, expected {want}")
    return keep


def graph(sc, edit, cond):
    g = scenes.graph(sc, 'S1')
    if cond in ('L1', 'L2'):
        e = lean_edges(sc, edit)
        g['edges'] = gi.inverted(e) if cond == 'L2' else e
    elif cond == 'L3':
        g['pairs'] = [[s, FILLER, o] for s, _, o in scenes.graph(sc, 'S2')['edges']]
    else:
        raise ValueError(cond)
    return g


def validate(sc, g, cond):
    by_id = {o['id']: o for o in sc['objects']}
    for s, p, o in g.get('edges', []):
        true = gi.relation(by_id[s]['box'], by_id[o]['box']) == p
        if true != (cond == 'L1'):
            raise AssertionError(f'{cond}: edge {(s, p, o)} is {"true" if true else "false"}')
    if cond == 'L3' and (any(p != FILLER for _, p, _ in g['pairs']) or 'edges' in g):
        raise AssertionError('L3 states a relation')
    return True


def build_input(sc, edit, cond):
    """Drop-in for scenes.build_input: L1-L3 here, every Study 2 condition unchanged."""
    if cond not in CONDS:
        return _orig_build(sc, edit, cond)
    inp = _orig_build(sc, edit, 'S1')
    g = graph(sc, edit, cond)
    validate(sc, g, cond)
    old = inp['sketch_xml']
    new = '<objects>' + json.dumps(g, separators=(', ', ': ')) + '</objects>'
    txt = inp['messages'][1]['content'][0]['text']
    if txt.count(old) != 1:
        raise AssertionError('objects block not found exactly once')
    inp['messages'][1]['content'][0]['text'] = txt.replace(old, new)
    inp.update(sketch_xml=new, cond=cond)
    return inp
