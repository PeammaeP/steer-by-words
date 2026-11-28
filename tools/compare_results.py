"""Compare freshly computed analysis files with the stored ones in results/. Added 28 Nov 2026.

    uv run --locked python -I tools/compare_results.py results runs/reanalysis

Walks both JSON trees and compares every number (absolute tolerance 1e-9) and every string, list and key, except
fields that legitimately change between runs of the analysis: timestamps ("utc"), the tool's version label ("tool"),
and file paths. Exit 0 = everything matches; exit 1 = differences are listed.
"""
import json
import math
import os
import sys

PAIRS = [('study1/analysis.json', 'study1/analysis.json'), ('stage1/analysis.json', 'stage1/analysis.json'),
         ('study2/analysis.json', 'study2/analysis.json'), ('stage3/analysis.json', 'stage3/analysis.json'),
         ('stage4/analysis.json', 'stage4/analysis.json'), ('extras.json', 'extras.json')]
SKIP_KEYS = {'utc', 'tool', 'files', 'file'}


def diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in SKIP_KEYS:
                continue
            if k not in a or k not in b:
                out.append(f'{path}/{k}: only in {"stored" if k in a else "fresh"}')
            else:
                diff(a[k], b[k], f'{path}/{k}', out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f'{path}: list length {len(a)} vs {len(b)}')
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f'{path}[{i}]', out)
    elif isinstance(a, bool) or isinstance(b, bool) or not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        if a != b:
            out.append(f'{path}: {a!r} vs {b!r}')
    elif not (math.isclose(a, b, rel_tol=0, abs_tol=1e-9) or (math.isnan(a) and math.isnan(b))):
        out.append(f'{path}: {a!r} vs {b!r}')


def main(stored, fresh):
    bad = 0
    for s, f in PAIRS:
        ps, pf = os.path.join(stored, s), os.path.join(fresh, f)
        if not os.path.exists(pf):
            print(f'MISSING  {pf}')
            bad += 1
            continue
        out = []
        diff(json.load(open(ps)), json.load(open(pf)), s, out)
        print(f'{"SAME    " if not out else "DIFFERS "} {s}' + ('' if not out else f' ({len(out)} differences)'))
        for line in out[:20]:
            print('    ', line)
        bad += bool(out)
    return 1 if bad else 0


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: python -I tools/compare_results.py <stored results dir> <fresh results dir>')
    sys.exit(main(sys.argv[1], sys.argv[2]))
