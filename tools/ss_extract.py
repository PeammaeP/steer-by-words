"""Extract SketchyScene instance boxes to JSON (Study 2). Added 19 Nov 2026.

    uv run --isolated --no-project --with scipy --with numpy python -I tools/ss_extract.py \
        data/SketchyScene/SketchyScene-7k test data/SketchyScene/derived/test_objects.json

Reads CLASS_GT / INSTANCE_GT (.mat) of one split and writes, per scene, every instance's category (majority
class of its pixels, class ids = line numbers of colorMap_46.txt) and its pixel bounding box [u0, v0, u1, v1]
(u right, v down, inclusive). The output is derived from SketchyScene (CC BY-NC-SA 3.0): keep it under data/,
never commit or share it. Its sha256 is pinned in the Study 2 configs.
"""
import json
import os
import sys

import numpy as np
import scipy.io as sio


def main(ss_dir, split, out):
    names = [l.split('\t')[0].split(' [')[0].strip() for l in open(os.path.join(ss_dir, 'colorMap_46.txt')) if l.strip()]
    scenes = {}
    for f in sorted(os.listdir(os.path.join(ss_dir, split, 'INSTANCE_GT'))):
        n = int(f.split('_')[1])
        C = sio.loadmat(os.path.join(ss_dir, split, 'CLASS_GT', f'sample_{n}_class.mat'))['CLASS_GT']
        I = sio.loadmat(os.path.join(ss_dir, split, 'INSTANCE_GT', f))['INSTANCE_GT']
        objs = []
        for k in np.unique(I):
            if k == 0:
                continue
            m = I == k
            cls = int(np.bincount(C[m]).argmax())
            if cls == 0:
                continue
            ys, xs = np.nonzero(m)
            objs.append({'inst': int(k), 'cat': names[cls - 1],
                         'px': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], 'pixels': int(m.sum())})
        scenes[str(n)] = objs
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, 'w') as fh:
        json.dump({'split': split, 'n_scenes': len(scenes), 'classes': names, 'scenes': scenes}, fh)
    print(out, len(scenes), 'scenes')


if __name__ == '__main__':
    main(*sys.argv[1:4])
