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

# Data: SketchyScene-7k (Study 2), fetched 19 Nov 2026

Not included: the dataset licence (repository README) is **CC BY-NC-SA 3.0 with the 996 ICU clause**
(non-commercial; derived data under the same licence). The MIT `LICENSE` file in that repository covers code
only. Fetch it; never commit or redistribute it.

```bash
# from the repository root (no 7-zip binary needed)
mkdir -p data/SketchyScene && cd data/SketchyScene
curl -fsSL -o SketchyScene-7k.7z https://obj.umiacs.umd.edu/private_datasets/SketchyScene-7k.7z
sha256sum SketchyScene-7k.7z   # a2f76f7c3db92e5518ea6e518d62ec98e6c04564fba4c85c170f8045b068540b (786,718,895 bytes)
uv run --isolated --no-project --with py7zr python -I -c "import py7zr; py7zr.SevenZipFile('SketchyScene-7k.7z').extractall('.')"
```

- Layout: `SketchyScene-7k/{train,val,test}/{DRAWING_GT,CLASS_GT,INSTANCE_GT,reference_image}`, with 5,617 /
  535 / 1,113 scenes (checked 19 Nov). Drawings are `L0_sample<n>.png` (750 x 750, 1-bit). Masks are
  `sample_<n>_class.mat` (key `CLASS_GT`) and `sample_<n>_instance.mat` (key `INSTANCE_GT`), 750 x 750 uint8.
- Class ids are the line numbers of `colorMap_46.txt` (0 = background, 1 = airplane, …, 46 = others). Checked
  visually on test scenes 1 and 2 by drawing instance boxes with their names.
- Paper: C. Zou et al., "SketchyScene: Richly-Annotated Scene Sketches", ECCV 2018 (arXiv 1808.02473).
- Instance boxes for Study 2 and Stage 4 (derived data under the same licence; keep it under `data/`):

```bash
for s in train val test; do
  uv run --isolated --no-project --with scipy --with numpy python -I tools/ss_extract.py \
      data/SketchyScene/SketchyScene-7k $s data/SketchyScene/derived/${s}_objects.json
done
sha256sum data/SketchyScene/derived/*_objects.json   # must equal "derived_sha256" in config/study2/*.json
```
