# Review: related work, correctness, and one proposed experiment (22 Nov 2026)

Written 22 Nov 2026 by Claude (OpenResearch agent), at the owner's request, following the
scientific-critical-thinking skill. Nothing here changes a run, a config or a result. The proposed experiment
is a proposal: the decision belongs to Peam.

## 1. Correctness checks run today

| Check | Result |
|---|---|
| Rates, paired differences and exact McNemar recomputed from the raw rows with a separate script (`tools/recheck_independent.py`, no harness import) | All 11 comparisons match `analysis.json` to the last digit |
| Study 2 re-scored with a separate implementation of the perp rule | 2,000 rows, 0 disagreements |
| Completeness | Every edit has every input: 360 x 4, 360 x 3, 400 x 5, 360 x 3 |
| Test suite | 49 tests pass |
| References in `paper.tex` plus SketchyScene, checked against arXiv / OpenAlex | 11 of 12 verified; see 2 |

## 2. Reference corrections

- **Qwen3-VL technical report (arXiv:2511.21631):** the entry lists "Qwen Team" as author; the record has named
  authors. Replace with the real author list.
- **Graph-of-Mark (arXiv:2603.06663):** the record now carries an AAAI DOI (10.1609/aaai.v40i36.40329). Cite the
  published version.
- **SketchAgent:** arXiv 2024, CVPR 2025. The entry is correct.

## 3. Related work: what agrees and what conflicts

- **Graph-of-Mark (Frisoni et al.)** is the closest work, and its headline conflicts with Stage 3. It reports that
  drawn scene graphs improve zero-shot accuracy "up to 11 percentage points" on VQA and localization. Three of its
  details fit our data:
  - Visual graphs beat textual ones. Ours: drawn +0.8, JSON -6.9 and -8.0.
  - Qwen-2.5-VL "manifests adverse sensitivity to SoM, frequently failing to reference the correct object regions".
  - Gains peak "with 3-10 entities and 4-16 relations", and beyond that "surplus annotations introduce noise".
    Study 2 gave 15-66 edges, mostly beyond that range. The houses gave 6 edges, inside it, and still showed no gain.
  - Differences that may explain the conflict: their tasks are question answering and referring expressions on
    photos, ours is drawing on sketches; a different Qwen generation; their graphs come from a detector pipeline.
- **Not yet cited, worth adding** (read as reports only, not full text, so no claims are taken from them here):
  - Kaesberg et al., "Is Visual Prompting All You Need?" (arXiv:2608.21170): visual scaffolds and whether models fail
    to see or to plan.
  - Ma et al., "Thinking with Blueprints" (arXiv:2601.01984): structured object representations for spatial reasoning.
  - Liu et al., "SEER" (arXiv:2608.03631): answering "from the wrong instance", which is our wrong-copy error.
  - Batra et al., "SpatialThinker" (arXiv:2511.07403): scene-graph reasoning with training, the case we did not test.

## 4. Concerns

**Important**
1. **The perp rule accepts edits drawn on top of the anchor.** It requires the centre to be past the anchor's
   centre, but not that the box be outside the anchor. Post hoc count: 13-23% of the scored successes have their
   centre inside the anchor box (range 13-23% over the nine inputs; Study 2: S0 18/113, S1 28/175, S2 31/143; Study 1: C0 14/78, C1 21/98, C3 10/79 one-part
   successes). The share is similar across inputs, and with those removed the direction of every main result holds
   (descriptive: names +8.9 pp houses, +13.0 pp scenes; graph -8.8 pp scenes). Absolute success rates are inflated
   by about a fifth.
   **Correction, 24 Nov 2026.** The text above covers nine inputs only. Over all 18 inputs of the five experiments
   the share is 12.4-24.3%. With those successes removed every confirmatory contrast keeps its direction except
   H3, which is near zero either way (-2.0 -> +0.5 pp). Stage 1 graph -6.9 -> -9.2; Stage 4 H-L1 +4.0 -> +2.0,
   H-L2 +2.5 -> +2.5, H-L3 -4.8 -> -7.5. The non-confirmatory all-edits L1 - S1 also changes sign (+1.5 -> -0.2).
   "Every main result" was therefore too strong.
2. **The scene graphs are larger than the range where the closest prior work finds a benefit** (see 3). "Relations
   never helped" is tested for all-pairs graphs only.
3. **Two explanations for the JSON drop are not separated:** the content misleads, or the extra text makes the
   named object less prominent. The losses are misplacements (+26 wrong part in Stage 1; +27 wrong object or copy
   in Study 2), not format failures.
4. **One model, one greedy run.** No estimate of run-to-run or prompt-wording variance on the main contrasts.

**Minor**
- McNemar treats edits as independent; the cluster bootstrap CIs do not. Report CIs first.
- The wrong-copy test and the checks are not Holm-corrected. They are labelled secondary.
- Under the lenient one-axis rule the Study 1 names gain is +5.6 pp, Holm p = .099 (already in report 09).

## 5. Proposed experiment: a lean graph with a length control ("Stage 4")

**Question.** Does a small graph that holds only the relations needed for the request help, and is the JSON drop
caused by content or by length?

| Input | Content | Tests |
|---|---|---|
| S1 | names (existing rows, same inputs) | baseline |
| L1 | names + true edges that touch the anchor's category and the reference object only | L1 - S1: does a lean graph help? |
| L2 | L1 with every edge inverted | L1 - L2: is the content used? |
| L3 | names + filler of the same token length as S2's graph, with no relations | S2 - L3: content vs length |

- **Data:** the same 400 Study 2 edits. Primary subset: the 200 repeated-anchor edits, where relations are needed.
- **Hypotheses, fixed before any output:** H-L1: L1 > S1 on repeated anchors. H-L2: L1 > L2. H-L3: L3 < S1 (length
  alone costs accuracy). Exact McNemar, Holm over the three, cluster bootstrap CIs by scene.
- **Scoring:** perp as primary, unchanged. Add, as a pre-registered secondary rule, "centre outside the anchor box".
- **Cost:** 1,200 new calls at q8_0, about 15 hours at Study 2's pace on the shared GPU.
- **What each outcome means:**
  - L1 helps and L2 does not: relations are usable when lean, and the earlier null is about graph size.
  - L1 = L2 = S1: content is not used even when lean. This strengthens the main claim.
  - L3 drops like S2: the JSON cost is length or distraction, not relations.

## 6. Overall

The computations are correct and reproducible. "Names help" is well supported for this model. "Relations do not
help" is supported for all-pairs graphs; the lean-graph test above is the cheapest way to find out whether it holds
in the range where prior work reports gains.
