# Data: SPG (SketchX-PRIS), house category

Not included in this package: the dataset repository states no licence, so it is fetched, not redistributed.

```bash
# from the repository root
git clone https://github.com/KeLi-SketchX/SketchX-PRIS-Dataset.git data/SketchX-PRIS-Dataset
git -C data/SketchX-PRIS-Dataset checkout 19f3fe7ef86af47804b0d5c189936823244a7d1e
sha256sum "data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson"
# must print 32e5ef9b29590175cee6df16a089a0b0b9c2c4e1429e5bd7a5202c3a079a819a
```

- Commit used for every number in the handoff: `19f3fe7` ("Update README.md", 10 Apr 2019). The clone is about 216 MB.
- `house.ndjson` is one JSON line `{"train_data": [...]}` with 800 sketches. Each point is
  `[dx, dy, pen, group]`; groups 0 roof, 1 body, 2 windows, 3 door (see `harness/spg.py`).
- Paper: K. Li et al., "Toward Deep Universal Sketch Perceptual Grouper", IEEE TIP 2019.
- Licence: none stated in the repository README; no LICENSE file in the clone (checked 26 Oct and 13 Nov 2026).
  Ask the user before redistributing or publishing derived data.
