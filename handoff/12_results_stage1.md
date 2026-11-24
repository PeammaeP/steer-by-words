# Stage 1 results: graph check on SPG houses (19 Nov 2026)

Written 19 Nov 2026, 22:10 JST, by Claude (OpenResearch agent).
- Pre-registration: `10_plan_stage2.md` (commit `ceaa0ee`, before any output).
- Run: `runs/stage1_graph/q8_0/test_ollama-qwen3-vl-8b-instruct-q8_0_20261119T033102Z.jsonl`, 1,080 / 1,080
  rows, 03:31-13:01 UTC.
- Analysis: `tools/analyze_graphcheck.py` -> `runs/stage1_graph/analysis/analysis.json` (run once, complete
  data).
- Model: Qwen3-VL-8B-Instruct q8_0, greedy, num_predict 4096.

## 1. Direct answer

**For this model, a correct scene graph did not help, and the model does not use the content of the edges.**
(VERIFIED)
- **Adding six true relations to the node list lowered success** by 6.9 points.
- **Making every relation false changed success by only 2.5 points**, which is not distinguishable from zero.

The explicit structure acts like extra text that distracts. It does not act as information the model reasons
over. This holds even though the relations are now correct (the Study 1 flaw is fixed) and in a structured
JSON format.

## 2. Evidence

| Input | Success % (95% CI) | Correct | Wrong part | Wrong direction | No output |
|---|---|---|---|---|---|
| GN, nodes only | 46.1 [41.4, 51.1] | 166 | 153 | 18 | 23 |
| GE, nodes + true edges | 39.2 [34.2, 44.4] | 141 | 179 | 18 | 22 |
| GR, nodes + inverted edges | 36.7 [31.9, 41.4] | 132 | 183 | 20 | 25 |

| Pre-registered test | Rates (%) | Diff (pts, 95% CI) | Gain / loss pairs | McNemar p | Holm p | Supported |
|---|---|---|---|---|---|---|
| G-A, relations given the nodes: GE vs GN | 46.1 -> 39.2 | **-6.9 [-11.7, -2.2]** | 31 / 56 | 0.0097 | 0.019 | **No (significant in the opposite direction)** |
| G-B, edges used: GE vs GR | 36.7 -> 39.2 | **+2.5 [-1.7, 6.7]** | 41 / 32 | 0.349 | 0.349 | **No** |

- **Flips GE vs GR:** DR 20.3% [16.7, 23.9], NDR 11.4%, PR 8.9%; class divergence 30.3%. Outputs change when the
  edges flip, but not towards correct placements.
- **Wrong-part rate, GE vs GN:** 42.5% -> 49.7%, +7.2 points [2.2, 12.2], McNemar p = .011. The extra relations
  increase placements beside the wrong part.
- **By edit type:**
  - one-part (n = 300): G-A -8.0 [-13.3, -2.7], p = .0071; G-B +4.0 [-0.7, 9.0], p = .155;
  - between (n = 60): G-A -1.7 [-13.3, 10.0], p = 1.0; G-B -5.0 [-16.7, 6.7], p = .58.
- **Truncation** (calls stopped at 4,096 tokens): GN 26, GE 28, GR 34 of 360.
- **Descriptive only (not tested; different output limit):** Study 1 C1 37.5% and C2 34.7% at q8_0, with a
  3,000-token limit. GN differs from C1 by adding the node boxes and by the limit, at 46.1%.

## 3. Pre-registered expectations vs outcomes

| # | Expectation | Outcome | Verdict |
|---|---|---|---|
| 1 | G-A small or null | -6.9 pts, CI excludes 0 | **Contradicted**: relations hurt |
| 2 | G-B uncertain; if GE ~ GR, the model ignores the edges | +2.5 pts, p = .35 | Consistent with "ignores the edge content" |
| 3 | Fewer no-output failures than Study 1 | GN 23 vs Study 1 C1 21; truncations 26 vs 25 | **Contradicted** (no reduction) |

Reading, from the pre-registered table: the case "GE ~ GN ~ GR" was expected for a model that ignores the
graph. The actual pattern is GN > GE ~ GR. The edges are not used for their content, and adding them costs
accuracy.

## 4. Caveats

- One model, the perp rule, no human raters, one greedy run, the same 60 houses as Study 1.
- On identical reruns (Study 1, G4) q8_0 flipped 0/20 success outcomes. The 20% GE-GR flip rate is far above
  that, so changing the edge text does change outputs. It just doesn't help.
- The node boxes appear to help (GN 46.1% vs Study 1's C1 37.5%), but this comparison is descriptive and
  confounded by the output limit. A test would need C1 rerun at 4,096 tokens.
- "Does not use the edges" means no detectable use in placement success. Internal use cannot be ruled out.

## 5. What it means for Study 2

The finding sharpens H3: if the model ignores edge content even when it is correct, a relations gain on
repeated anchors (S2 vs S1) is unlikely. The S4 check will show whether that also holds in scenes. Study 2 runs
as pre-registered; nothing in its design changes because of this result.

## Correction, 23 Nov 2026

A re-run of identical inputs in Stage 4 (`18_results_stage4.md` §3) changed the success outcome on 21.0% of edits
(class on 31.5%). Flip rates between conditions in this report (DR, class divergence) are at or near that noise
floor, so they do not show that the manipulated content changes outcomes. The confirmatory paired tests are not
affected.

## Reading note (24 Nov 2026)

Where this report says that relation or edge content is "not used", "not read" or "ignored", read it as: no reliable
evidence that correct relations improved placement over inverted ones. A nonsignificant difference does not show
equivalence, and the placement metric cannot show what the model processes internally.
