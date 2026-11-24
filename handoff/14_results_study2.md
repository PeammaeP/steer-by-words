# Study 2 results: SketchyScene scenes (21 Nov 2026)

Written 21 Nov 2026, 01:00 JST, by Claude (OpenResearch agent).
- Pre-registration: `11_prereg_study2.md` (commit `33d0a86`, before any Study 2 output).
- Run: `runs/study2/test/study2_test_ollama-qwen3-vl-8b-instruct-q8_0_20261119T143953Z.jsonl`, 2,000 / 2,000
  rows, 14:39 UTC 19 Nov to 15:51 UTC 20 Nov (the GPU was shared with other users' jobs).
- Analysis: `tools/analyze_study2.py` -> `runs/study2/analysis/analysis.json` (run once, complete data).
- Pilot gate: GO (`DECISIONS.md`, 2026-11-19 23:40).

## 1. Direct answer

For Qwen3-VL-8B-Instruct, on 400 edits in 100 SketchyScene scenes (median 11 objects):
- **Object names help.** S1 vs S0: +15.5 points (95% CI 10.0 to 20.8, Holm p = 2.7e-8). H1s is supported.
  (VERIFIED)
- **A correct scene graph on top of the names hurts.** S2 vs S1: -8.0 points (95% CI -13.2 to -2.8, Holm p =
  .009). H2s is not supported; the effect is in the opposite direction. (VERIFIED)
- **The graph does not help more when the anchor's category repeats.** H3: -2.0 points (95% CI -12.5 to 8.5,
  p = .78). Not supported. On repeated-anchor edits the graph raised wrong-instance errors. (VERIFIED)
- **The model uses the names but not the content of the edges.** Shuffled names cost 17 points. True vs
  inverted edges: -3.0 points, not significant; the inverted graph scored slightly higher. (VERIFIED)

This reproduces Stage 1's finding on the SPG houses, in a different dataset with more objects: the explicit
relations act as distracting text, not as information the model uses.

## 2. Evidence

| Input | Success % (95% CI) | Unique (n = 200) | Repeated (n = 200) | Success | Wrong instance | Wrong object | Wrong direction | No output |
|---|---|---|---|---|---|---|---|---|
| S0, neutral ids | 28.2 [23.8, 33.0] | 33.0 | 23.5 | 113 | 30 | 165 | 76 | 16 |
| S1, names | 43.8 [38.5, 49.0] | 53.5 | 34.0 | 175 | 18 | 123 | 56 | 28 |
| S2, names + true graph | 35.8 [31.5, 40.0] | 46.5 | 25.0 | 143 | 33 | 135 | 57 | 32 |
| S3, shuffled names | 26.8 [22.8, 30.8] | 31.5 | 22.0 | 107 | 28 | 188 | 60 | 17 |
| S4, names + inverted graph | 38.8 [34.0, 43.5] | 50.5 | 27.0 | 155 | 26 | 142 | 51 | 26 |

| Pre-registered test | Estimate (pts, 95% CI) | Gain / loss pairs | p | Holm p | Supported |
|---|---|---|---|---|---|
| H1s: S1 vs S0 | **+15.5 [10.0, 20.8]** | 90 / 28 | 8.9e-9 (McNemar) | 2.7e-8 | **Yes** |
| H2s: S2 vs S1 | **-8.0 [-13.2, -2.8]** | 44 / 76 | 0.0045 (McNemar) | 0.0089 | **No (opposite sign)** |
| H3: (S2 - S1) repeated minus unique | **-2.0 [-12.5, 8.5]** | (gain -9.0 vs -7.0) | 0.78 (permutation) | 0.78 | **No** |
| Check, names used: S1 vs S3 | +17.0 [12.0, 22.0] | 95 / 27 | 4.6e-10 | - | Names used |
| Check, graph used: S2 vs S4 | -3.0 [-7.2, 1.2] | 42 / 54 | 0.26 | - | No evidence that edge content is used |

- **Flips S2 vs S4:** DR 24.0% [19.8, 28.0], NDR 10.5%, PR 13.5%; class divergence 39.0%. Inverting the edges
  changes about a quarter of outcomes, with no gain for the true graph.
- **By edit type:**
  - unique: H1s +20.5 [12.5, 29.0], p < .001; H2s -7.0 [-15.0, 1.0], p = .11;
  - repeated: H1s +10.5 [4.5, 16.5], p = .0019; H2s -9.0 [-15.5, -2.5], p = .020.
- **Wrong-instance rate on repeated-anchor edits, S1 -> S2:** 9.0% -> 16.5%, +7.5 [2.5, 12.5], p = .011. The
  graph makes the model pick the wrong copy of the object more often: the opposite of RQ3's hope.
- **Truncation** (stopped at 4,096 tokens): S0 21, S1 34, S2 44, S3 33, S4 33 of 400. The graph inputs produce
  longer outputs. Every no-output failure is such a cut-off, so part of S2's deficit is truncation (S2 has 32
  no-outputs vs S1's 28). Its wrong-instance and wrong-object counts also rise, so truncation does not explain
  it all.

## 3. Pre-registered expectations vs outcomes

| # | Expectation | Outcome | Verdict |
|---|---|---|---|
| 1 | Pilot passes format and copying; S0 may be near chance | GO; S0 17/50 vs chance 7.0, p = .0002 | Passed; S0 above chance (**contradicted** in part) |
| 2 | H1s holds, gain larger than Study 1's | +15.5 vs Study 1's +10.8 | **Confirmed** |
| 3 | H2s small or null | -8.0, CI excludes 0 | **Contradicted**: the graph hurts |
| 4 | H3 uncertain; a gain would mean the model uses explicit edges | -2.0, p = .78; graph raises wrong-instance errors | No support for H3 |
| 5 | S3 well below S1 | -17.0 | **Confirmed** |
| 6 | S4 vs S2: few outputs change if the model ignores the edges | 24% change, no direction (S4 slightly higher) | Edge content not used; edge text still perturbs outputs |

## 4. Caveats

- One model, one greedy run, q8_0. The perp rule on instance boxes; no human raters yet.
- The inputs give objects as boxes on a composed (clip-art-like) scene, so effect sizes are not comparable with
  Study 1's tagged strokes.
- The geometric relation rule writes "A inside B" when A's centre lies in B's box. 13 of the 457 "inside" edges
  in the test graphs have a larger subject box (`DECISIONS.md`, 2026-11-20). They are true under the rule but can
  read oddly.
- The graph inputs are longer (up to about 1,000 extra tokens for 12 objects). "Extra text distracts" and "the
  relations themselves mislead" are not separated, except that true and inverted edges score alike. That points
  to length or format rather than content.
- The GPU was shared with other users' jobs throughout. That affects speed only; requests ran one at a time.

## 5. What it means

Across two datasets (60 SPG houses; 100 SketchyScene scenes) and two text formats (Stage 1 JSON on houses;
Study 2 JSON on scenes), naming the objects helps this model place edits, while adding correct pairwise spatial
relations as text hurts, and the model does not use their content. The ambiguity case (repeated objects), where
relations should matter most, shows no gain either. Stage 3 (the graph drawn on the image) runs next and asks
whether the drawn form fares differently.

## Correction, 23 Nov 2026

A re-run of identical inputs in Stage 4 (`18_results_stage4.md` §3) changed the success outcome on 21.0% of edits
(class on 31.5%). Flip rates between conditions in this report (DR, class divergence) are at or near that noise
floor, so they do not show that the manipulated content changes outcomes. The confirmatory paired tests are not
affected.

## Reading note (24 Nov 2026)

Where this report says that relation or edge content is "not used", "not read" or "ignored", read it as: no reliable
evidence that correct relations improved placement over inverted ones. A nonsignificant difference does not show
equivalence, and the placement metric cannot show what the model processes internally.
