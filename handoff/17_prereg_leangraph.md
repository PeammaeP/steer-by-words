# Stage 4 pre-registration: a lean graph with a length control (22 Nov 2026)

Status: PRE-REGISTERED. Written and committed on 22 Nov 2026, before any Stage 4 output, by Claude (OpenResearch
agent). Owner approval, 22 Nov: "Yes" to the proposal in `16_review_and_proposed_experiment.md` §5 (DECISIONS.md).

## 1. Why

- Study 2 gave the model one relation for every pair of objects (15-66 edges). Success fell by 8.0 points, and true
  relations scored like inverted ones.
- Graph-of-Mark (Frisoni et al., 2026) reports that gains peak "with 3-10 entities and 4-16 relations" and that
  "surplus annotations introduce noise". Study 2's graphs were mostly larger than that.
- Two explanations of the Study 2 drop are not separated: the relations mislead, or the extra text makes the named
  object less prominent.

## 2. Design

- **Edits and model.** The same 400 Study 2 test edits (100 scenes; 200 unique-anchor, 200 repeated-anchor), the same
  model and decoding: Qwen3-VL-8B-Instruct q8_0, greedy, num_ctx 16384, num_predict 4096, one request at a time.
- **What changes.** Only the `<objects>` JSON in the assistant turn. Image, system prompt and request are identical.

| Input | `<objects>` content |
|---|---|
| S1 | Names + boxes. Identical to Study 2's S1; run again here so every contrast is within one run. |
| L1 | S1 + `"edges"`: only the true relations the request needs (below). |
| L2 | L1 with every edge inverted (all false). |
| L3 | S1 + `"pairs"`: every pair of Study 2's S2 graph, same order and names, predicate replaced by "and". |

- **Lean edges (L1).** Taken from S2's true edges, unchanged in wording and orientation.
  - Repeated anchor: one edge between each object of the anchor's category and the reference object named in the
    request. 2-6 edges (median 2).
  - Unique anchor: one edge between the anchor and each other object. 5-11 edges (median 10).
- **L3** states no relation. Its `<objects>` block is 93% of S2's length in characters (mean 2,067 vs 2,224).
- **Checks before any output:** all 400 edits build under all four inputs; L1 edges all true and L2 edges all false
  under the corrected rule; only the `<objects>` block differs from S1 (`harness/tests/test_lean.py`; 51 tests pass).
  Oracle dry run: 400 / 400 in every input (plumbing only, not a result).
- **Files.** `harness/lean.py`, `harness/run_lean.py` (wraps `run_scenes.main` in memory; no protected file and
  no Study 2 file is edited), `config/stage4_lean/`, `tools/analyze_lean.py`.
- **Gate.** The Study 2 pilot decision (GO): same model, same edit set, same S1 input.
- **Size.** 400 edits x 4 inputs = 1,600 calls.

## 3. Hypotheses and tests (fixed now)

Exact two-sided McNemar on paired edits; Holm across the three; 95% CIs from a scene-cluster bootstrap (10,000
draws). A hypothesis is supported if its adjusted p < .05 and the sign is as stated.

| ID | Hypothesis | Contrast | Edits |
|---|---|---|---|
| H-L1 | Lean relations help where the request needs them | L1 > S1 | 200 repeated-anchor |
| H-L2 | The lean relations' content is used | L1 > L2 | 200 repeated-anchor |
| H-L3 | Length alone costs accuracy | L3 < S1 | all 400 |

**Secondary, reported in full and not corrected:**
- the three contrasts on all edits and by anchor kind;
- the wrong-instance rate, L1 vs S1, on repeated edits;
- every contrast under the stricter rule "success and the added box's centre outside the anchor box" (16-23% of
  earlier successes had the centre inside it; see `16_review_and_proposed_experiment.md`);
- L3 vs Study 2's S2 (separate runs, descriptive);
- S1 here vs Study 2's S1: how many of the 400 answers and classes are identical (run-to-run agreement);
- class tables and truncation counts.

## 4. Expectations (stated before the run)

1. H-L1: unsure. If the Study 2 null was about graph size, L1 beats S1 on repeated anchors.
2. H-L2: if L1 helps, it should also beat L2. If L1 = L2, the content is not used even when lean.
3. H-L3: L3 below S1, by an amount similar to S2's drop (-8.0), if the cost is length or distraction.

## 5. What each outcome means

- H-L1 and H-L2 supported: relations are usable when lean; the earlier null is about graph size.
- Neither supported: the content is not used even when lean; the main claim is stronger.
- H-L3 supported: the cost of the JSON graph is at least partly length or distraction, not the relations.

## 6. Rules

Unchanged from the brief: only committed configs; nothing edited after an output; perp is the primary rule; no
dropped edits, scenes or runs; analysis once, on complete data; no interim tests; one request at a time; other
users' GPU work is never interrupted.
