"""Study 2 (SketchyScene scenes): loader, selection, edits, inputs S0-S4 and scorer. Added 19 Nov 2026.

Design and pre-registration: handoff/11_prereg_study2.md (committed before any Study 2 output).
Owner decisions (DECISIONS.md, 19 Nov): objects are given as boxes (no vectorization); output limit 4,096
tokens; q8_0 only. This module reuses the house harness read-only (build.grid_image, build.px, score.parse,
score.holds, graph_inputs.relation) and changes nothing in it.

Scene -> grid. A SketchyScene drawing is 750 x 750 px. It is drawn into the 50 x 50 cell area of SketchAgent's
canvas (the same canvas, labels and stroke format as Study 1; 600 x 600 px, scale 0.8), so one cell is 15
scene pixels. Grid coordinates follow build.px (y up): x = (6 + 0.8 u) / 12, y = (606 - 0.8 v) / 12.

Inputs (only the <objects> block in the assistant turn changes; image, system prompt and request are identical):
  S0  neutral ids:  {"nodes": [{"id": "obj_1", "box": [x0, y0, x1, y1]}, ...]}
  S1  names:        ids "tree#1", "tree#2", "house#1" (instance numbers within a category, left to right)
  S2  graph:        S1 + "edges": one true [subject, predicate, object] per pair (graph_inputs.relation)
  S3  shuffled:     S1 with category names deranged among the nodes (every node gets another category)
  S4  inverted:     S2 with every edge inverted (all false), the graph-use control
"""
import collections
import hashlib
import io
import json
import os
import random

import numpy as np
from PIL import Image, ImageChops

import build
import graph_inputs as gi
import score
from sketchagent_prompts import gt_example, sketch_first_prompt, system_prompt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SS_DIR = os.path.join(ROOT, 'data', 'SketchyScene', 'SketchyScene-7k')
SEED = 20261119
SPLITS = ('train', 'val', 'test')   # pooled: no model is trained here, so the split has no role
CONDS = ('S0', 'S1', 'S2', 'S3', 'S4')
N_MIN, N_MAX = 4, 12
N_PILOT, N_TEST = 50, 100
DIRS = ('left of', 'right of', 'above', 'below')
OBJECTS = ('flower', 'star', 'ball', 'cloud', 'bird')
ANCHOR_MIN, ANCHOR_MAX_AREA, ROOM = 3.0, 400.0, 6.0      # cells; anchor box sides >= 3, area <= 400, room >= 6

EDIT_PROMPT = ('Please add {add_object} to the existing sketch of the scene.\n'
               'Think before you answer in <thinking> tags. Then give only the strokes you add, '
               'in <answer> tags, in the <strokes> format described above.')
SCENE_NOTE = ('The existing scene sketch is shown in the image. Its objects are listed below with their '
              'bounding boxes in grid cells [x_min, y_min, x_max, y_max].')


# ---------------------------------------------------------------- data
DERIVED = os.path.join(ROOT, 'data', 'SketchyScene', 'derived')
RENAME = {'people': 'person'}        # display name used in ids and requests ("the person", not "the people")
NOT_ANCHOR = {'others'}              # the catch-all class is never an anchor or a reference
_DATA = {}


def objects_file(split, derived=DERIVED):
    """Instance boxes extracted by tools/ss_extract.py (derived data; sha256 pinned in the configs)."""
    path = os.path.join(derived, f'{split}_objects.json')
    if path not in _DATA:
        with open(path) as f:
            _DATA[path] = json.load(f)
    return _DATA[path]


def to_grid(u0, v0, u1, v1):
    """Scene pixel box (u right, v down) -> grid box [x0, y0, x1, y1] with y up."""
    return [round((6 + 0.8 * u0) / 12, 2), round((606 - 0.8 * v1) / 12, 2),
            round((6 + 0.8 * u1) / 12, 2), round((606 - 0.8 * v0) / 12, 2)]


def load_scene(key, derived=DERIVED, ss_dir=SS_DIR):
    """key = 'split:n', e.g. 'test:258'."""
    split, n = key.split(':')
    d = objects_file(split, derived)
    objs = [{'inst': o['inst'], 'cat': RENAME.get(o['cat'], o['cat']), 'box': to_grid(*o['px'])}
            for o in d['scenes'][n]]
    objs.sort(key=lambda o: (o['box'][0], -o['box'][3], o['inst']))
    cnt = collections.Counter()
    for o in objs:
        cnt[o['cat']] += 1
        o['id'] = f"{o['cat']}#{cnt[o['cat']]}"
    for i, o in enumerate(objs, 1):
        o['neutral'] = f'obj_{i}'
    boxes = np.array([o['box'] for o in objs]) if objs else np.zeros((0, 4))
    ext = ([float(boxes[:, 0].min()), float(boxes[:, 1].min()), float(boxes[:, 2].max()), float(boxes[:, 3].max())]
           if objs else None)
    return {'key': key, 'objects': objs, 'extent': ext,
            'drawing': os.path.join(ss_dir, split, 'DRAWING_GT', f'L0_sample{n}.png')}


# ---------------------------------------------------------------- selection and edits
def eligible_anchor(o):
    b = o['box']
    w, h = b[2] - b[0], b[3] - b[1]
    return o['cat'] not in NOT_ANCHOR and w >= ANCHOR_MIN and h >= ANCHOR_MIN and w * h <= ANCHOR_MAX_AREA


def room(rel, b):
    return {'left of': b[0] - 0.5, 'right of': 50.5 - b[2], 'above': 50.5 - b[3], 'below': b[1] - 0.5}[rel] >= ROOM


def unique_candidates(sc):
    cnt = collections.Counter(o['cat'] for o in sc['objects'])
    return [o for o in sc['objects'] if cnt[o['cat']] == 1 and eligible_anchor(o)]


def repeated_candidates(sc):
    """(target, reference, predicate) where the predicate of target to reference holds for no other
    instance of the target's category: the request names the target uniquely."""
    objs = sc['objects']
    cnt = collections.Counter(o['cat'] for o in objs)
    refs = [o for o in objs if cnt[o['cat']] == 1 and o['cat'] not in NOT_ANCHOR]
    out = []
    for t in objs:
        if cnt[t['cat']] < 2 or not eligible_anchor(t):
            continue
        others = [o for o in objs if o['cat'] == t['cat'] and o is not t]
        for r in refs:
            p = gi.relation(t['box'], r['box'])
            if p in DIRS and all(gi.relation(o['box'], r['box']) != p for o in others):
                out.append((t, r, p))
    return out


def all_keys(derived=DERIVED):
    return [f'{sp}:{n}' for sp in SPLITS for n in sorted(objects_file(sp, derived)['scenes'], key=int)]


def qualifies(sc):
    return (N_MIN <= len(sc['objects']) <= N_MAX and len(unique_candidates(sc)) >= 2
            and len({t['id'] for t, _, _ in repeated_candidates(sc)}) >= 2)


def select(derived=DERIVED):
    """Pre-registered scene selection over all splits: N_MIN..N_MAX objects, >= 2 unique-anchor candidates and
    >= 2 repeated-anchor candidates with distinct targets; seeded order; first N_PILOT pilot, next N_TEST test."""
    ok = [k for k in all_keys(derived) if qualifies(load_scene(k, derived))]
    order = sorted(ok, key=lambda k: hashlib.sha256(f'{SEED}|scene|{k}'.encode()).hexdigest())
    return {'qualifying': len(ok), 'pilot': order[:N_PILOT], 'test': order[N_PILOT:N_PILOT + N_TEST],
            'spare': order[N_PILOT + N_TEST:]}


def _pick_rel(rng, b):
    rels = [r for r in DIRS if room(r, b)]
    return rng.choice(rels) if rels else None


def _pick_obj(rng, sc):
    present = {o['cat'] for o in sc['objects']}
    pool = [o for o in OBJECTS if o not in present]
    return rng.choice(pool) if pool else None


def make_edits(sc, kind_counts):
    """kind_counts: {'unique': a, 'repeated': b}. Seeded per scene; distinct anchors within a kind."""
    rng = random.Random(f'{SEED}|edits|{sc["key"]}')
    edits = []
    uc = unique_candidates(sc)
    rng.shuffle(uc)
    for o in uc:
        if sum(e['kind'] == 'unique' for e in edits) == kind_counts.get('unique', 0):
            break
        rel, obj = _pick_rel(rng, o['box']), _pick_obj(rng, sc)
        if rel and obj:
            edits.append({'kind': 'unique', 'anchor_id': o['id'], 'anchor_cat': o['cat'], 'relation': rel,
                          'object': obj, 'request': f"a {obj} {rel} the {o['cat']}"})
    rc = repeated_candidates(sc)
    rng.shuffle(rc)
    used = set()
    for t, r, p in rc:
        if sum(e['kind'] == 'repeated' for e in edits) == kind_counts.get('repeated', 0):
            break
        if t['id'] in used:
            continue
        rel, obj = _pick_rel(rng, t['box']), _pick_obj(rng, sc)
        if rel and obj:
            used.add(t['id'])
            edits.append({'kind': 'repeated', 'anchor_id': t['id'], 'anchor_cat': t['cat'], 'relation': rel,
                          'object': obj, 'ref_id': r['id'], 'ref_pred': p,
                          'request': f"a {obj} {rel} the {t['cat']} that is {p} the {r['cat']}"})
    tag = sc['key'].replace(':', '')
    for i, e in enumerate(edits):
        e.update({'scene': sc['key'], 'edit_id': f"{tag}-{e['kind'][0]}{i}"})
    return edits


def plan(derived=DERIVED):
    """All scenes and edits of Study 2: pilot = 1 edit per scene (unique / repeated alternating in the seeded
    order); test = 2 unique + 2 repeated per scene. Scenes that cannot supply their edits are reported."""
    sel = select(derived)
    out = {'selection': sel, 'pilot': [], 'test': [], 'short': []}
    for i, k in enumerate(sel['pilot']):
        kind = 'unique' if i % 2 == 0 else 'repeated'
        es = make_edits(load_scene(k, derived), {kind: 1})
        out['pilot'] += [dict(e, set='pilot') for e in es]
        if len(es) != 1:
            out['short'].append(k)
    for k in sel['test']:
        es = make_edits(load_scene(k, derived), {'unique': 2, 'repeated': 2})
        out['test'] += [dict(e, set='test') for e in es]
        if len(es) != 4:
            out['short'].append(k)
    return out


# ---------------------------------------------------------------- graph and inputs
def _int_box(b):
    return [int(round(v)) for v in b]


def deranged_names(sc):
    """Category labels permuted among the nodes so that no node keeps its own category (seeded); if a
    category holds more than half of the nodes, as many nodes as possible are renamed."""
    objs = sc['objects']
    rng = random.Random(f'{SEED}|derange|{sc["key"]}')
    cats = [o['cat'] for o in objs]
    best = None
    for _ in range(2000):
        perm = cats[:]
        rng.shuffle(perm)
        bad = sum(a == b for a, b in zip(perm, cats))
        if best is None or bad < best[0]:
            best = (bad, perm)
        if bad == 0:
            break
    cnt = collections.Counter()
    ids = []
    for c in best[1]:
        cnt[c] += 1
        ids.append(f'{c}#{cnt[c]}')
    return ids, best[0]


def graph(sc, cond):
    objs = sc['objects']
    if cond == 'S0':
        ids = [o['neutral'] for o in objs]
    elif cond == 'S3':
        ids = deranged_names(sc)[0]
    else:
        ids = [o['id'] for o in objs]
    g = {'nodes': [{'id': i, 'box': _int_box(o['box'])} for i, o in zip(ids, objs)]}
    if cond in ('S2', 'S4'):
        edges = []
        for a in range(len(objs)):
            for b in range(a + 1, len(objs)):
                r = gi.relation(objs[a]['box'], objs[b]['box'])
                edges.append([ids[b], 'inside', ids[a]] if r == 'contains' else [ids[a], r, ids[b]])
        g['edges'] = gi.inverted(edges) if cond == 'S4' else edges
    return g


def validate_graph(sc, g, cond):
    """Every edge true (S2) or false (S4) of the object boxes; each pair exactly once."""
    if 'edges' not in g:
        return True
    by_id = {n['id']: o for n, o in zip(g['nodes'], sc['objects'])}
    pairs = set()
    for s, p, o in g['edges']:
        key = frozenset((s, o))
        if s == o or key in pairs:
            raise AssertionError(f'bad or repeated edge {(s, p, o)}')
        pairs.add(key)
        true = gi.relation(by_id[s]['box'], by_id[o]['box']) == p
        if true != (cond == 'S2'):
            raise AssertionError(f'{cond}: edge {(s, p, o)} is {"true" if true else "false"}')
    n = len(sc['objects'])
    if len(pairs) != n * (n - 1) // 2:
        raise AssertionError('not every pair has exactly one edge')
    return True


def render(sc):
    """The scene drawing on SketchAgent's canvas (Study 1's grid image), as JPEG bytes."""
    canvas = build.grid_image().convert('L')
    d = Image.open(sc['drawing']).convert('L').resize((600, 600), Image.LANCZOS)
    region = canvas.crop((build.CELL, 0, build.CELL + 600, 600))
    canvas.paste(ImageChops.darker(region, d), (build.CELL, 0))
    buf = io.BytesIO()
    canvas.convert('RGB').save(buf, format='JPEG')
    return buf.getvalue()


_render_cache = {}


def build_input(sc, edit, cond):
    g = graph(sc, cond)
    validate_graph(sc, g, cond)
    block = '<objects>' + json.dumps(g, separators=(', ', ': ')) + '</objects>'
    first = sketch_first_prompt.format(concept='scene', gt_sketches_str=gt_example)
    if sc['key'] not in _render_cache:
        _render_cache[sc['key']] = render(sc)
    msgs = [{'role': 'user', 'content': [{'type': 'text', 'text': first}]},
            {'role': 'assistant', 'content': [{'type': 'text',
                                               'text': f'<answer>\n<concept>Scene</concept>\n{SCENE_NOTE}\n{block}\n</answer>'}]},
            {'role': 'user', 'content': [{'type': 'image', 'media_type': 'image/jpeg', 'data': _render_cache[sc['key']]},
                                          {'type': 'text', 'text': EDIT_PROMPT.format(add_object=edit['request'])}]}]
    return {'system': system_prompt.format(res=build.RES), 'messages': msgs, 'sketch_xml': block, 'cond': cond}


# ---------------------------------------------------------------- scoring
CLASSES = ('success', 'wrong_instance', 'wrong_object', 'wrong_direction', 'no_output')


def classify(edit, objects, strokes):
    """perp rule on instance boxes. Failure classes: wrong_instance (the relation holds for another object
    of the anchor's category), wrong_object (for an object of another category), wrong_direction (for none),
    no_output (nothing parseable)."""
    if not strokes:
        return 'no_output'
    old = score.PERP
    score.PERP = True
    try:
        B = score.box_of(strokes)
        anchor = next(o for o in objects if o['id'] == edit['anchor_id'])
        if score.holds(edit['relation'], B, anchor['box']):
            return 'success'
        if any(score.holds(edit['relation'], B, o['box']) for o in objects if o is not anchor and o['cat'] == anchor['cat']):
            return 'wrong_instance'
        if any(score.holds(edit['relation'], B, o['box']) for o in objects if o['cat'] != anchor['cat']):
            return 'wrong_object'
        return 'wrong_direction'
    finally:
        score.PERP = old


def input_hash(inp):
    return build.input_hash(inp)
