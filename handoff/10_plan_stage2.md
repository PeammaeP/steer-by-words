# Stage 2 plan and Stage 1 pre-registration (19 Nov 2026)

Status: PLANNED. Written 19 Nov 2026, before any Stage 1 output exists, by Claude (OpenResearch agent).
Owner decisions of 19 Nov are in `DECISIONS.md`. Nothing here changes Study 1: its configs, inputs, outputs
and analysis stay as they ran.

## 0. Why this stage

Two questions remain after Study 1 (`09_results_phase_A.md`):

1. **Is the relations input a real scene graph, and does the model use it?** Chang et al. (TPAMI 2021)
   define a scene graph as SG = (O, R, E): object nodes (category, attributes), and relations as
   <subject - predicate - object> triplets between instances. Study 1's C2 has triplets, but no node ids
   or node boxes. It was also flawed (Stage 0): in 25 of the 60 test houses, at least one triplet was
   physically wrong ("body inside door").
2. **Do names and relations help in complex scenes with repeated objects?** That is RQ2 again, plus RQ3.
   The professor's direction is to test complex scenes (SketchyScene).

## Stage 0. Study 1 relation flaw (recorded, not changed)

- **Cause.** `build.relation()` tests "a's centre in b's box" before "b's centre in a's box", and pairs are
  listed in the order roof, body, window, door. When each box holds the other's centre, "body inside door"
  is written instead of "door inside body".
- **Extent.** On the 60 test houses (360 edits), 25 houses have at least one wrong statement: body inside
  door 18, body inside window 6, window inside door 1, body inside roof 1. In 24 of the 25, both centres lie
  in the other box.
- **Post hoc, descriptive only (no test).** In the 35 houses without a wrong statement, C2 - C1 is -1.9
  points at q8_0 (C1 34.8%, C2 32.9%, n = 210 edits per input). The H2 null is therefore not explained by the
  flaw alone.
- **Handling.** Study 1 stays as pre-registered. The flaw is a reported limitation. The fix is used from
  Stage 1 on (`harness/graph_inputs.py`).

## Stage 1. Graph check on SPG houses (pre-registered here)

**Question.** With a correct scene graph in a structured format, do relations help beyond the nodes, and
does the model read the edges at all?

**Inputs.** Each is C1 (strokes tagged with part names), plus one `<graph>` JSON block after `</strokes>`.
Nothing else changes; a unit test checks this.

| Input | `<graph>` content |
|---|---|
| GN | `{"nodes": [{"id": "roof", "box": [x0, y0, x1, y1]}, ...]}`: the four parts, integer grid boxes |
| GE | GN + `"edges": [[s, p, o], ...]`: one true edge per pair of parts (6), predicates inside / left of / right of / above / below, corrected rule |
| GR | GN + every edge inverted (left<->right, above<->below, "A inside B" -> "B inside A"): all six false |

- **Corrected relation rule.** "Inside" if one box holds the other's centre. When each box holds the other's
  centre, the smaller box (by area) is inside the larger. Otherwise, the dominant direction of the first
  part's centre from the second's.
- **Validation before any run.** `graph_inputs.validate()` recomputes every edge from the boxes: in GE all
  must be true, in GR all must be false, and each pair appears exactly once. It runs on every input that is
  built, and the unit tests run it on all 60 test houses.

**Run.**
- Configs in `config/stage1_graph/`: a dry run, a 1-edit probe, and the full run of 360 test edits x 3
  inputs = 1,080 calls.
- Model and decoding as Study 1: Qwen3-VL-8B-Instruct q8_0, digest pinned, greedy, one request at a time,
  num_ctx 16384. The exception is the output limit, raised to 4,096 tokens (owner decision 19 Nov).
- Entry point `harness/run_graph.py`.
- Gate: Study 1's pilot GO file (same model, same format).
- Planning time: about 8.5 h at Study 1's 27.6 s per call (INFERENCE; longer outputs may take longer).

**Pre-registered tests** (`tools/analyze_graphcheck.py`). Exact two-sided McNemar on paired edits, Holm
across the two. Supported if the adjusted p < .05 and the difference is above 0. 95% CIs from a house-cluster
bootstrap (10,000 draws).

- **G-A (relations, given the nodes):** GE vs GN.
- **G-B (the model uses the edges):** GE vs GR.
- **Also reported:** flip rates GE vs GR (DR, NDR, PR, class divergence); both tests by edit type (one-part,
  n = 300; between, n = 60); the wrong-part rate GE vs GN; truncation counts per input.
- **Descriptive only:** Study 1's C1 and C2 rates at q8_0, for context. They are not tested, because the
  output limit differs (3,000 vs 4,096).
- Only the complete run is analysed. Nothing is dropped. All rows are reported, including nulls.

**Expected (INFERENCE, written before output).**

| # | Expectation | Basis | Confidence |
|---|---|---|---|
| 1 | G-A small or null | Study 1's H2 null; the edges are computable from the boxes the model already gets | Moderate |
| 2 | G-B uncertain. If GE ~ GR and few outputs change, the model ignores the edges | Graph-swap results: models can ignore structure that duplicates other input (arXiv 2611.02056) | Low |
| 3 | Fewer "no output" failures than Study 1 | Output limit raised to 4,096 | Moderate |

**Reading the results.**

| Result | Reading |
|---|---|
| GE > GN and GE > GR | Correct relations help, and the model uses the edges |
| GE ~ GN, but GE > GR | The edges are read, but true ones add nothing beyond the nodes; false ones hurt |
| GE ~ GN ~ GR, outputs barely change | The model ignores the graph |

## Stage 2. Study 2 on SketchyScene (outline; its own pre-registration comes before its pilot)

- **Data.**
  - SketchyScene (Zou et al., ECCV 2018): 7,264 scene templates, 45 categories, pixel-level instance masks
    (`.mat`). No labelled strokes, so objects are given as boxes (owner decision 19 Nov).
  - Licence (README): CC BY-NC-SA 3.0 with a 996 ICU clause. Coursework only; never committed or
    redistributed.
- **Selection** (fixed seed): scenes with 4-12 objects, at least one category appearing twice or more, and
  anchors not heavily occluded. 50 pilot and 100 test scenes; the counts are recorded before any edits.
- **Edits (400).** 200 with a unique anchor; 200 with a repeated anchor named by a relation ("the tree
  left of the house").
- **Inputs** (the image and the object boxes are the same in all):

| Input | Content |
|---|---|
| S0 | Objects as `obj_1..obj_n` with boxes |
| S1 | + names with instance ids (`tree#1`, `tree#2`) |
| S2 | S1 + the JSON graph |
| S3 | Shuffled names |
| S4 | S2 with inverted edges |

- **Scoring.** The perp rule on instance boxes, plus a new class, **wrong instance**.
- **Run.** q8_0 only, output limit 4,096. Pilot gate on 50 scene edits (floor rule as in Study 1), then
  2,000 calls.
- **Tests.**
  - H1s: S1 vs S0. H2s: S2 vs S1.
  - H3: (S2 - S1) larger for repeated than for unique anchors.
  - Checks: S3 vs S1 (are names used?); S4 vs S2 plus flip rate (is the graph used?).
- **Afterwards.** A rater check of the scoring on about 100 outputs.

Parked, not cancelled: bf16 (Phase B) and the token re-run of Study 1's truncated calls.
