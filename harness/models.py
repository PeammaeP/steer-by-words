"""Model backends. Each takes (inp, edit, house) and returns raw text.

Mock backends exist only to test the harness (failure controls). They are not results.
  oracle          - draws at a target built from the true part boxes (reads metadata, not the prompt)
  name_follower   - reads the prompt only: finds strokes whose <id> equals the anchor name and draws
                    next to them; with no matching name (C0) it draws at a random spot
  random          - draws at a uniform random spot inside the sketch's extent
  opposite        - draws far outside the sketch on the opposite side (expected: wrong_direction)
  other_part      - draws correctly but next to a different part (expected mostly: wrong_part)
  garbage         - returns text with no strokes (expected: no_output)
`anthropic` calls the Messages API over HTTPS (needs ANTHROPIC_API_KEY and an explicit --model-id).
"""
import base64
import hashlib
import json
import os
import random
import re
import time
import urllib.error
import urllib.request

import build


def _stroke_xml(b):
    """A closed 4-corner stroke drawing box b (grid cells), in SketchAgent's corner format."""
    x0, y0, x1, y1 = [int(round(v)) for v in b]
    x0, x1 = max(1, min(x0, 50)), max(1, min(x1, 50))
    y0, y1 = max(1, min(y0, 50)), max(1, min(y1, 50))
    pts = [(x0, y1), (x1, y1), (x1, y1), (x1, y0), (x1, y0), (x0, y0), (x0, y0), (x0, y1)]
    p = ', '.join(f"'x{x}y{y}'" for x, y in pts)
    return (f"<answer><concept>House</concept><strokes><s1><points>{p}</points>"
            f"<t_values>0.00,0.3,0.25,0.5,0.5,0.75,0.75,1.00</t_values><id>added object</id></s1></strokes></answer>")


def target(rel, A, Bx=None):
    """A small box placed to satisfy rel with respect to anchor box A (or between A and Bx)."""
    s = max(2.0, 0.5 * min(A[2] - A[0], A[3] - A[1]))
    cx, cy = (A[0] + A[2]) / 2, (A[1] + A[3]) / 2
    if rel == 'between':
        P, Q = A, Bx
        if max(P[0], Q[0]) > min(P[2], Q[2]):                       # horizontal gap
            lo, hi = sorted([P, Q], key=lambda b: b[0])
            gx = (lo[2] + hi[0]) / 2
            gy = (max(lo[1], hi[1]) + min(lo[3], hi[3])) / 2 if min(lo[3], hi[3]) > max(lo[1], hi[1]) else (lo[1] + hi[3]) / 2
            s = max(1.0, min(s, (hi[0] - lo[2]) / 2))
            return [gx - s / 2, gy - s / 2, gx + s / 2, gy + s / 2]
        lo, hi = sorted([P, Q], key=lambda b: b[1])
        gy = (lo[3] + hi[1]) / 2
        gx = (max(lo[0], hi[0]) + min(lo[2], hi[2])) / 2
        s = max(1.0, min(s, (hi[1] - lo[3]) / 2))
        return [gx - s / 2, gy - s / 2, gx + s / 2, gy + s / 2]
    off = {'left of': (-(A[2] - A[0]) / 2 - s / 2 - 0.5, 0), 'right of': ((A[2] - A[0]) / 2 + s / 2 + 0.5, 0),
           'above': (0, (A[3] - A[1]) / 2 + s / 2 + 0.5), 'below': (0, -(A[3] - A[1]) / 2 - s / 2 - 0.5),
           'inside': (0, 0)}[rel]
    if rel == 'inside':
        s = max(1.0, 0.4 * min(A[2] - A[0], A[3] - A[1]))
    x, y = cx + off[0], cy + off[1]
    return [x - s / 2, y - s / 2, x + s / 2, y + s / 2]


def _named_box(xml, name):
    pts = []
    for body in re.findall(r'<s\d+>(.*?)</s\d+>', xml, flags=re.S):
        tag = re.search(r'<id>(.*?)</id>', body, flags=re.S)
        if tag and tag.group(1).strip() == name:
            pts += [(int(x), int(y)) for x, y in re.findall(r"x(\d+)y(\d+)", re.search(r'<points>(.*?)</points>', body, flags=re.S).group(1))]
    if not pts:
        return None
    xs, ys = zip(*pts)
    return [min(xs), min(ys), max(xs), max(ys)]


def _random_box(h, rng):
    e = h['extent']
    x, y = rng.uniform(e[0], e[2]), rng.uniform(e[1], e[3])
    return [x - 1.5, y - 1.5, x + 1.5, y + 1.5]


def mock(kind):
    def run(inp, edit, h):
        rng = random.Random(f"{kind}|{edit['edit_id']}|{inp['cond']}")
        P = h['parts']
        rel = edit['relation']
        if kind == 'garbage':
            return '<thinking>I am not sure.</thinking><answer>I cannot draw that.</answer>'
        if kind == 'oracle':
            b = target(rel, P['door'], P['window']) if rel == 'between' else target(rel, P[edit['anchor']])
        elif kind == 'name_follower':
            xml = inp['sketch_xml']
            if rel == 'between':
                d, w = _named_box(xml, 'door'), _named_box(xml, 'window')
                b = target(rel, d, w) if d and w else _random_box(h, rng)
            else:
                a = _named_box(xml, edit['anchor'])
                b = target(rel, a) if a else _random_box(h, rng)
        elif kind == 'random':
            b = _random_box(h, rng)
        elif kind == 'opposite':
            e = h['extent']
            far = {'left of': [47, 24, 49, 26], 'right of': [2, 24, 4, 26], 'above': [24, 2, 26, 4],
                   'below': [24, 47, 26, 49], 'inside': [47, 47, 49, 49], 'between': [47, 47, 49, 49]}[rel]
            b = far if (far[0] > e[2] or far[2] < e[0] or far[1] > e[3] or far[3] < e[1]) else [49, 49, 50, 50]
        elif kind == 'other_part':
            other = 'roof' if rel == 'between' else ('window' if edit['anchor'] == 'door' else 'door')
            b = target('above' if rel == 'between' else rel, P[other])
        else:
            raise ValueError(kind)
        return _stroke_xml(b)
    return run


class Anthropic:
    """Messages API over HTTPS with a disk cache keyed by the full request. NOT YET RUN: no key in the
    build workspace. Sampling as SketchAgent's deterministic mode: temperature 0 and top_k 1 (top_k=0 omits it).
    Retries only transient failures (429, 5xx, 529, network); any other HTTP error stops the run at once."""
    URL = 'https://api.anthropic.com/v1/messages'
    RETRY = {408, 429, 500, 502, 503, 504, 529}

    def __init__(self, model_id, cache_dir, max_tokens=3000, top_k=1):
        self.key = os.environ.get('ANTHROPIC_API_KEY')
        if not self.key:
            raise SystemExit('ANTHROPIC_API_KEY is not set: the real model cannot be called.')
        self.model_id, self.cache_dir, self.max_tokens, self.top_k = model_id, cache_dir, max_tokens, top_k
        os.makedirs(cache_dir, exist_ok=True)

    def payload(self, inp):
        msgs = []
        for m in inp['messages']:
            content = []
            for c in m['content']:
                if c['type'] == 'image':
                    content.append({'type': 'image', 'source': {'type': 'base64', 'media_type': c['media_type'],
                                                                'data': base64.b64encode(c['data']).decode()}})
                else:
                    content.append({'type': 'text', 'text': c['text']})
            msgs.append({'role': m['role'], 'content': content})
        p = {'model': self.model_id, 'max_tokens': self.max_tokens, 'temperature': 0.0,
             'system': inp['system'], 'messages': msgs, 'stop_sequences': ['</answer>']}
        if self.top_k:
            p['top_k'] = self.top_k
        return p

    def __call__(self, inp, edit, h):
        body = json.dumps(self.payload(inp)).encode()
        path = os.path.join(self.cache_dir, hashlib.sha256(body).hexdigest() + '.json')
        if os.path.exists(path):
            return json.load(open(path))['text']
        for attempt in range(5):
            try:
                req = urllib.request.Request(self.URL, data=body, headers={
                    'x-api-key': self.key, 'anthropic-version': '2023-06-01', 'content-type': 'application/json'})
                t0 = time.time()
                r = json.load(urllib.request.urlopen(req, timeout=300))
                text = ''.join(b.get('text', '') for b in r.get('content', []))
                if r.get('stop_reason') == 'stop_sequence':
                    text += '</answer>'
                json.dump({'text': text, 'response': r, 'seconds': time.time() - t0}, open(path, 'w'))
                return text
            except urllib.error.HTTPError as ex:
                detail = ex.read().decode(errors='replace')[:2000]
                if ex.code not in self.RETRY or attempt == 4:
                    raise SystemExit(f'API error {ex.code} on {edit["edit_id"]} {inp["cond"]}: {detail}')
            except (urllib.error.URLError, TimeoutError) as ex:
                if attempt == 4:
                    raise SystemExit(f'Network error on {edit["edit_id"]} {inp["cond"]}: {ex}')
            time.sleep(2 ** attempt * 5)
