"""Exploratory diagnostics on the raw outputs of a run (does NOT change the primary classification).

    python3 -I tools/diagnose_outputs.py runs/<dir>/<tag>.jsonl [more.jsonl ...]

Why: in SketchAgent's own tests an open ~11B backbone (Llama-3.2-11B-Vision) "frequently replicat[ed] the
in-context example of a house provided in the user prompt" (Vinker et al., arXiv 2411.17673v1,
supplementary, Fig. 26). Our edits are on houses and the prompt carries that same house example, so a
copied example would be scored as an "added object" and could land anywhere. This script counts it.

Per condition it reports: class counts; outputs with no <strokes> block; outputs that copy the in-context
example (>= 80% of output points are example points, and >= 8 points); strokes the parser dropped because
they repeat a stroke of the input sketch (re-drawing the input); answers with <thinking> text.
These flags are diagnostics to report next to the primary result, not a new scoring rule.
"""
import collections
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'harness'))
import score                                    # noqa: E402
from sketchagent_prompts import gt_example      # noqa: E402

EXAMPLE_CELLS = {(int(x), int(y)) for x, y in score.CELL_RE.findall(gt_example)}


def copied_example(strokes, min_points=8, frac=0.8):
    pts = [p for s in strokes for p in s]
    return len(pts) >= min_points and sum(p in EXAMPLE_CELLS for p in pts) / len(pts) >= frac


def diagnose(rows):
    by = collections.defaultdict(collections.Counter)
    n_added = collections.defaultdict(list)
    for r in rows:
        c = by[r['cond']]
        c['n'] += 1
        c['class:' + r['class']] += 1
        raw = r.get('raw') or ''
        if '<strokes>' not in raw:
            c['no_strokes_block'] += 1
        all_strokes = score.parse(raw)                       # without dropping repeats of the input
        kept = r.get('added') or []
        c['dropped_repeats_of_input'] += max(0, len(all_strokes) - len(kept))
        if copied_example(all_strokes):
            c['copied_example'] += 1
        if re.search(r'<thinking>.*?</thinking>', raw, flags=re.S):
            c['has_thinking_text'] += 1
        n_added[r['cond']].append(len(kept))
    out = {}
    for cond in sorted(by):
        d = dict(by[cond])
        d['median_added_strokes'] = statistics.median(n_added[cond]) if n_added[cond] else None
        out[cond] = d
    return out


if __name__ == '__main__':
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    rows = []
    for p in sys.argv[1:]:
        with open(p) as f:
            rows += [json.loads(line) for line in f if line.strip()]
    print(json.dumps(diagnose(rows), indent=1))
