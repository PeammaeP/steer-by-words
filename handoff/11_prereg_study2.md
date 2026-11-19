# Study 2 pre-registration: SketchyScene scenes (19 Nov 2026)

Status: PRE-REGISTERED. Written and committed on 19 Nov 2026, before any Study 2 model output, by Claude
(OpenResearch agent), within the plan the owner approved (`10_plan_stage2.md`; DECISIONS 2026-11-19: box-based
objects, output limit 4,096, q8_0 only). The design choices below the plan's level were made under the
delegation of D11 ("you can design"). The owner may override any of them before the pilot runs; after the
pilot, nothing here changes.

## 1. Questions

- **RQ1 in scenes (H1s).** Do object names, with instance ids, raise correct placement over neutral ids?
- **RQ2 in scenes (H2s).** Does a scene graph (true relations between all objects) add value beyond the names?
- **RQ3 (H3).** Is the relations gain larger when the anchor's category occurs more than once, so that only a
  relation identifies it ("the tree that is left of the house")?
- **Checks.** Are the names used (S1 vs S3)? Is the graph used (S2 vs S4, plus flip rates)?

## 2. Data and selection

- **Source.** SketchyScene-7k (Zou et al., ECCV 2018). Fetch steps, archive sha256 and licence (CC BY-NC-SA 3.0
  with the 996 ICU clause) are in `data/README.md`. Instance boxes are extracted with `tools/ss_extract.py`. The
  sha256 of each derived file is pinned in every config. All three splits are pooled (7,265 scenes): no model is
  trained here, so the split has no role.
- **Scene to grid.** Each 750 x 750 drawing is drawn into the 50 x 50 cell area of Study 1's SketchAgent canvas
  (scale 0.8; one cell = 15 scene pixels). Boxes are in grid cells, with y up.
- **Naming.** Category names come from `colorMap_46.txt`, with "people" shown as "person". The catch-all class
  "others" is never an anchor or a reference.
- **A scene qualifies if** (`scenes.qualifies`):
  - it has 4-12 objects;
  - it has at least 2 eligible unique-category anchors;
  - it has at least 2 distinct eligible repeated-category targets that can be named by a relation.

  An anchor is eligible if its box sides are at least 3 cells, its area is at most 400 cells, and it is not
  "others". A repeated target is nameable if some unique-category reference object R gives a direction p (by
  the corrected relation rule) that holds for the target and for no other instance of its category.
- **Counts** (computed 19 Nov, before any output): **1,079 scenes qualify**. A seeded order (SEED 20261119)
  takes the first 50 as pilot scenes and the next 100 as test scenes. The test scenes are 81 train, 7 val and
  12 test; median 11 objects.

## 3. Edits

- **Test set.** Each test scene gets 2 unique-anchor and 2 repeated-anchor edits: 400 edits, 200 of each kind.
  Each pilot scene gets 1 edit, alternating kinds: 50 edits, 25 of each.
- **Unique-anchor request:** "a {object} {relation} the {category}".
- **Repeated-anchor request:** "a {object} {relation} the {category} that is {p} the {reference}".
- **Relation:** one of left of / right of / above / below, chosen (seeded) among those leaving at least 6 cells
  of room.
- **Object to add:** from flower / star / ball / cloud / bird, excluding any category already in the scene.

## 4. Inputs (only the `<objects>` block differs)

- **Shared by all five inputs:**
  - Study 1's SketchAgent system prompt and first prompt (concept "scene", the same house example);
  - the scene image on the grid canvas;
  - the request: "Please add {request} to the existing sketch of the scene." plus Study 1's instruction to
    think, then give only the added strokes.
- **The assistant turn** holds a one-line note and the `<objects>` JSON block:

| Input | `<objects>` content |
|---|---|
| S0 | Nodes with neutral ids `obj_1..obj_n` and their boxes |
| S1 | Nodes with names and instance ids, numbered left to right (`tree#1`, `tree#2`) |
| S2 | S1 + one true edge per pair of objects (corrected rule; validated before every call) |
| S3 | S1 with category names deranged among the nodes (no node keeps its category, when possible) |
| S4 | S2 with every edge inverted (all false; validated) |

## 5. Model, decoding and scoring

- **Model and decoding.** Qwen3-VL-8B-Instruct q8_0 (digest `cc61569a6185`), Ollama 0.40.16, greedy (temperature
  0, top_k 1, seed 20261104), num_ctx 16384, **num_predict 4096**, one request at a time.
- **Scoring:** the perp rule (Study 1, Eq. 1; m = 0, k = 1) applied to the requested instance's box. Classes:
  - **success**;
  - **wrong_instance:** the relation holds for another object of the same category;
  - **wrong_object:** it holds for an object of another category;
  - **wrong_direction:** it holds for no object;
  - **no_output:** nothing parseable.

## 6. Gates and runs

- **Probe** (`config/study2/02_probe_q8_0.json`, 1 edit x 5 inputs). Checks: digest, done_reason,
  thinking_chars = 0, prompt below 0.9 x num_ctx, 100% GPU. Not a result.
- **Pilot gate** (`03_pilot_q8_0.json`, 50 pilot edits x S0, S1) then `tools/pilot_decision_scenes.py`. It
  applies Study 1's floor rule unchanged:
  - parse rate at least 90% in both inputs;
  - copied example at most 10%;
  - S0 or S1 above a size-matched random-placement null at one-sided p < .025;
  - ceiling: S0 at 80% or more stops the study.

  **If the decision is not GO, Study 2 stops** and the pilot is reported as the finding.
- **Study 2** (`04_study2_q8_0.json`, 400 edits x 5 inputs = 2,000 calls). It refuses to start without a GO
  gate file. Planning time is about 18-22 h at Stage 1's measured 31-38 s per call (INFERENCE).

## 7. Analysis (`tools/analyze_study2.py`)

- **Confirmatory, Holm across the three tests.** Supported if the adjusted p < .05 and the estimate is above 0.
  - **H1s:** S1 vs S0, exact McNemar on paired edits.
  - **H2s:** S2 vs S1, exact McNemar.
  - **H3:** the mean S2 - S1 gain on repeated-anchor edits minus that on unique-anchor edits. p from 20,000
    permutations of the edit-type labels within each scene (two-sided).
- **Checks:** S1 vs S3; S2 vs S4, plus flip rates (DR, NDR, PR, class divergence).
- **Secondary:** H1s and H2s within each edit type; the wrong-instance rate S2 vs S1 on repeated edits; class
  tables; truncation counts.
- **CIs:** 95%, from a scene-cluster bootstrap (10,000 draws).
- **Rules:** only the complete run is analysed; nothing is dropped; every row is reported.

## 8. Expected findings (INFERENCE, written before any output)

| # | Expectation | Confidence |
|---|---|---|
| 1 | The pilot passes format and copying; S0 may be near chance | Low-moderate |
| 2 | H1s holds, with a larger gain than in Study 1, because S1 gives each named object's box | Moderate |
| 3 | H2s small or null overall | Moderate |
| 4 | H3 uncertain: S1 already gives the boxes, from which "left of the house" can be computed; a relations gain on repeated anchors would mean the model uses explicit edges rather than coordinates | Low |
| 5 | S3 well below S1 (wrong names mislead) | Moderate-high |
| 6 | S4 vs S2: only a few outputs change if the model ignores edges, as in Stage 1 if G-B is null | Low |

## 9. Limitations known in advance

- One model and an automatic rule, as in Study 1. The rater check of the scene rule is planned for afterwards.
- Study 2 inputs are object boxes rather than tagged strokes, so its effect sizes are not comparable with
  Study 1's.
- SketchyScene scenes are composed from clip-art-like components, not freehand scenes drawn by one person.
