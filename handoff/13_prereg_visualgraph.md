# Stage 3 pre-registration: the scene graph drawn on the image (20 Nov 2026)

Status: PRE-REGISTERED. Written and committed on 20 Nov 2026, before any Stage 3 output, by Claude (OpenResearch
agent). Owner approval, 20 Nov: "Yes and you can go for it." (DECISIONS.md).

## 1. Why

- Stage 1 (`12_results_stage1.md`) found that a text JSON scene graph did not help Qwen3-VL-8B-Instruct place
  edits:
  - nodes + true edges were 6.9 points worse than nodes only;
  - true vs inverted edges did not differ.
- Graph-of-Mark (Frisoni et al., 2026) reports gains of up to 11 points for open multimodal models when a scene
  graph is drawn on the image.
- Stage 3 asks the same two questions with the graph **drawn on the canvas** instead of written as text.

## 2. Design

- **Edits and model.** The same 360 SPG test edits and the same model and decoding as Stage 1: Qwen3-VL-8B-Instruct
  q8_0, greedy, num_ctx 16384, num_predict 4096, one request at a time.
- **What changes.** Every input is C1, with strokes tagged with part names (`build.build_input` unchanged). Only
  two things change:
  - the canvas image, which has the graph drawn on it;
  - one sentence before the request, identical in all three inputs: "The image marks the parts of the sketch
    with labelled coloured boxes; arrows, where shown, state how one part relates to another."

| Input | Drawn on the canvas |
|---|---|
| V0 | The four part boxes, coloured (roof red, body blue, window green, door orange), each labelled with its name |
| V1 | V0 + one arrow per pair of parts (6), subject centre -> object centre, labelled with the true predicate (corrected rule, `graph_inputs`) |
| V2 | V0 + the same pairs with every edge inverted (left<->right, above<->below, "A inside B" -> "B inside A"): all six false |

- **Drawing** (`harness/visual_graph.py`):
  - Boxes are 3 px outlines; part labels are filled tags at each box's top-left; DejaVu Sans fonts.
  - Edge labels are placed along the arrow, or offset beside it, so that no two labels overlap. Checked on all
    60 test houses: 720 labels, 0 overlapping.
  - Every edge is validated before drawing: true in V1, false in V2.
  - Known property: where parts nest (window inside body), arrows are short and the drawing is busy.
- **Configs** (`config/stage3_visual/`): a dry run, a 1-edit probe, and the full run of 360 edits x 3 inputs =
  1,080 calls.
  - Entry point: `harness/run_visual.py`.
  - Gate: Study 1's pilot GO file.
  - The full run starts after Study 2 finishes, so the two never share the GPU.

## 3. Tests (`tools/analyze_visualgraph.py`, reusing Stage 1's analysis unchanged)

- Exact two-sided McNemar on paired edits, Holm across the two. Supported if the adjusted p < .05 and the
  difference is above 0. 95% house-cluster bootstrap CIs.
- **V-A (drawn relations help, given drawn nodes):** V1 vs V0.
- **V-B (the model reads the drawn edges):** V1 vs V2.
- **Also reported:** flip rates V1 vs V2, both tests by edit type, the wrong-part rate V1 vs V0, truncation counts.
- **Descriptive only:** Stage 1's GN / GE / GR (same edits, same output limit, graph as text). They are not tested,
  because they are separate runs.
- Only the complete run is analysed; nothing is dropped; every row is reported.

## 4. Expected (INFERENCE, before output)

| # | Expectation | Confidence |
|---|---|---|
| 1 | V-A small or null; possibly negative, as with text (the drawing adds clutter over the sketch) | Low-moderate |
| 2 | V-B: if the model reads the arrow labels, V1 > V2. Graph-of-Mark's gains suggest this is possible, but its tasks were question answering, not drawing | Low |
| 3 | V0 at or above Stage 1's GN, since the part boxes are visible where the edit is drawn | Low |

## 5. Limits known in advance

- One model, one run, the perp rule, no human raters, the same 60 houses as Studies 1 and Stage 1.
- The drawn marks change the canvas the model draws on. Any effect mixes graph content with visual clutter.
  V0 vs V1 controls for the boxes, but not for the arrows themselves.
