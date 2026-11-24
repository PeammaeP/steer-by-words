# Stage 4 results: a lean graph with a length control (23 Nov 2026)

Written 23 Nov 2026 by Claude (OpenResearch agent).
- Pre-registration: `17_prereg_leangraph.md` (commit `a2a471c`, before any output).
- Run: `runs/stage4_lean/test/study2_test_ollama-qwen3-vl-8b-instruct-q8_0_20261122T005601Z.jsonl`, 1,600 / 1,600 rows,
  exit 0, 00:56 to 14:26 UTC 22 Nov.
- Analysis: `tools/analyze_lean.py` -> `runs/stage4_lean/analysis/analysis.json`, run once on the complete file.
- Model: Qwen3-VL-8B-Instruct q8_0, greedy, num_predict 4096. The 400 Study 2 test edits.

## 1. Direct answer

**None of the three hypotheses is supported.** (VERIFIED)
- A lean graph, holding only the relations the request needs, did not detectably help on repeated-anchor edits:
  +4.0 pp, Holm p = .68.
- True lean relations did not beat inverted ones: +2.5 pp, Holm p = .68. On all 400 edits they score exactly the
  same (173 vs 173).
- Filler of graph length with no relations lowered success by 4.8 pp, in the predicted direction but not
  significant (Holm p = .25).

**A second finding matters more for the whole project:** running the identical S1 inputs again gave a different
success outcome on 21% of edits (§3).

## 2. Evidence

| Input | Success % (95% CI) | Unique | Repeated | Wrong copy | Wrong object | Wrong dir. | No output |
|---|---|---|---|---|---|---|---|
| S1 names (re-run) | 41.8 [37.0, 46.5] | 52.0 | 31.5 | 28 | 125 | 54 | 26 |
| L1 + lean true edges | 43.2 [38.5, 48.2] | 51.0 | 35.5 | 30 | 132 | 48 | 17 |
| L2 + lean inverted edges | 43.2 [38.8, 47.8] | 53.5 | 33.0 | 35 | 129 | 47 | 16 |
| L3 + graph-length filler | 37.0 [32.2, 41.8] | 46.5 | 27.5 | 28 | 151 | 56 | 17 |

| Pre-registered test | Diff (pp, 95% CI) | Gain / loss pairs | McNemar p | Holm p | Supported |
|---|---|---|---|---|---|
| H-L1: L1 vs S1, repeated anchors (n = 200) | +4.0 [-3.0, 11.0] | 31 / 23 | .34 | .68 | No |
| H-L2: L1 vs L2, repeated anchors (n = 200) | +2.5 [-4.0, 9.0] | 28 / 23 | .58 | .68 | No |
| H-L3: L3 vs S1, all edits (n = 400) | -4.8 [-9.8, 0.2] | 45 / 64 | .084 | .25 | No (direction as predicted) |

**Secondary (not corrected):**
- All edits: L1 vs S1 +1.5 [-4.0, 6.8]; L1 vs L2 0.0 [-5.2, 5.2].
- Wrong-copy rate on repeated edits, L1 vs S1: 14.0% -> 15.0%, +1.0 [-4.5, 6.0]. The lean graph did not raise
  wrong-copy errors the way the full graph did in Study 2.
- Stricter rule (success and centre outside the anchor box): L1 vs S1 -0.2; L1 vs L2 -1.5; L3 vs S1
  **-7.5 [-12.0, -3.2], p = .005**. Under this rule the length control does lower accuracy.
- L3 here vs Study 2's S2 (separate runs, descriptive): 37.0% vs 35.8%. Graph-length filler with no relations
  scores like the full true graph.
- Truncation at 4,096 tokens: S1 39, L1 30, L2 23, L3 21 of 400. L3's lower success is not from cut-offs.

## 3. Run-to-run variation (new; affects earlier interpretations)

S1 here and S1 in Study 2 have identical inputs (input hash equal for 400 / 400), model digest, server version and
decoding settings. The two runs of each edit were about 2 days apart (1.9-2.4 days; corrected on 23 Nov from "three days").

| Measure | Value |
|---|---|
| Identical raw answer | 34 / 400 (8.5%) |
| Same outcome class | 274 / 400 (68.5%) |
| Success differs | 84 / 400 (**21.0%**): 38 gained, 46 lost |
| Success rate | 41.8% vs 43.8%, -2.0 pp, McNemar p = .45 |

- Greedy decoding through Ollama on the shared GB10 is **not reproducible at the level of single edits**. The G4
  gate (20 calls, back to back) had shown 0 success flips for q8_0; that sample was too small and too close in
  time to show this.
- Aggregate rates are stable (2.0 pp apart). Paired tests within one run, where all inputs of an edit are run
  back to back, remain valid: the noise adds discordant pairs to both sides and lowers power, without bias.
- **Correction to earlier reports.** The "flip rates" between true and inverted relations were read as evidence
  that the relations change outcomes. They are at the noise floor:

  | Comparison | Success flips | Class divergence |
  |---|---|---|
  | Identical inputs, two runs (S1) | 21.0% | 31.5% |
  | Stage 1 GE vs GR | 20.3% | 30.3% |
  | Study 2 S2 vs S4 | 24.0% | 39.0% |
  | Stage 3 V1 vs V2 | 28.6% | 38.1% |
  | Stage 4 L1 vs L2 | 24.5% | 34.8% |

  So these flips give no evidence that relation content affects outcomes. The Study 1 precision DR (25.8%) is
  also mostly within this range.
- Single examples are single draws: of the 9 Study 2 edits where names were right and the graph picked the wrong
  copy, 5 were right again under names in this run. The slide-11 example (train1362-r2) was.

## 4. Pre-registered expectations vs outcomes

| # | Expectation | Outcome | Verdict |
|---|---|---|---|
| 1 | H-L1 unsure; L1 > S1 on repeated if the Study 2 null was about size | +4.0, n.s. | Not observed |
| 2 | L1 > L2 if L1 helps; L1 = L2 means content not used even when lean | +2.5 repeated, 0.0 all | **Content not used even when lean** |
| 3 | L3 below S1, similar to S2's -8.0 | -4.8, n.s. (strict rule -7.5, p = .005, secondary) | Direction as predicted; not confirmed |

## 5. What it means

- Per the pre-registered reading (§5 of `17_prereg_leangraph.md`): neither H-L1 nor H-L2 is supported, so **the
  model does not use relation content even when the graph is lean**. This strengthens the main claim.
- A lean graph avoided the drop the full graph caused (43.2% vs S1 41.8%, against S2's 35.8% in Study 2), and
  length-matched filler without relations scored like the full graph. Read together (descriptive, partly across
  runs): the full graph's cost looks like a cost of long, cluttered input, not of the relations.

## 6. Caveats

- One model; perp rule; the H-L3 effect is borderline and depends on the rule (secondary).
- L3 matches S2's length at 93% of characters, not exactly.
- Cross-run comparisons (L3 vs Study 2's S2) carry the run-to-run noise in §3.

## Reading note (24 Nov 2026)

Where this report says that relation or edge content is "not used", "not read" or "ignored", read it as: no reliable
evidence that correct relations improved placement over inverted ones. A nonsignificant difference does not show
equivalence, and the placement metric cannot show what the model processes internally.
