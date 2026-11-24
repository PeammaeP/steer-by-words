# Stage 3 results: the scene graph drawn on the image (21 Nov 2026)

Written 21 Nov 2026, 10:00 JST, by Claude (OpenResearch agent).
- Pre-registration: `13_prereg_visualgraph.md` (commit `178c4e4`, before any output).
- Run: `runs/stage3_visual/q8_0/test_ollama-qwen3-vl-8b-instruct-q8_0_20261120T155310Z.jsonl`, 1,080 / 1,080
  rows, 15:53 UTC 20 Nov to 00:49 UTC 21 Nov.
- Analysis: `tools/analyze_visualgraph.py` -> `runs/stage3_visual/analysis/analysis.json` (run once, complete
  data).
- Model: Qwen3-VL-8B-Instruct q8_0, greedy, num_predict 4096. The same 360 SPG test edits as Study 1 and Stage 1.

## 1. Direct answer

**Drawing the scene graph on the canvas made no detectable difference, and the model does not use the drawn
relations.** (VERIFIED)
- Adding six labelled relation arrows to the drawn part boxes changed success by +0.8 points.
- Making all six arrows false changed it by -3.6 points in the other direction (true arrows scored slightly
  lower). Neither difference is significant.

Unlike the text graph in Stage 1, the drawn graph did not lower accuracy. It did not help either.

## 2. Evidence

| Input | Success % (95% CI) | Correct | Wrong part | Wrong direction | No output |
|---|---|---|---|---|---|
| V0, part boxes drawn | 45.6 [40.8, 50.3] | 164 | 144 | 35 | 17 |
| V1, + true relation arrows | 46.4 [40.8, 51.9] | 167 | 140 | 32 | 21 |
| V2, + inverted relation arrows | 50.0 [44.7, 55.6] | 180 | 125 | 26 | 29 |

| Pre-registered test | Rates (%) | Diff (pts, 95% CI) | Gain / loss pairs | McNemar p | Holm p | Supported |
|---|---|---|---|---|---|---|
| V-A, drawn relations given drawn nodes: V1 vs V0 | 45.6 -> 46.4 | **+0.8 [-5.8, 7.5]** | 57 / 54 | 0.850 | 0.850 | **No** |
| V-B, drawn edges read: V1 vs V2 | 50.0 -> 46.4 | **-3.6 [-9.2, 1.9]** | 45 / 58 | 0.237 | 0.474 | **No** |

- **Flips V1 vs V2:** DR 28.6% [23.9, 33.9], NDR 12.5%, PR 16.1%; class divergence 38.1%. The arrow labels change
  outcomes, but not towards correct placements.
- **Wrong-part rate, V1 vs V0:** 40.0% -> 38.9%, -1.1 points [-6.7, 4.2], p = .76.
- **By edit type:**
  - one-part (n = 300): V-A 0.0 [-7.3, 7.7]; V-B -3.0 [-9.0, 3.3], p = .37;
  - between (n = 60): V-A +5.0 [-8.3, 18.3], p = .61; V-B -6.7 [-21.7, 8.3], p = .52.
- **Truncation** (stopped at 4,096 tokens): V0 18, V1 24, V2 34 of 360.
- **Descriptive only (separate runs, not tested), same edits and output limit with the graph given as text
  (Stage 1):** GN 46.1%, GE 39.2%, GR 36.7%.
  - The drawn nodes (V0, 45.6%) match the text nodes (GN).
  - The drawn relations (V1, 46.4%) did not cost accuracy the way the text relations did (GE, 39.2%).

## 3. Pre-registered expectations vs outcomes

| # | Expectation | Outcome | Verdict |
|---|---|---|---|
| 1 | V-A small or null, possibly negative (clutter) | +0.8, CI -5.8 to 7.5 | **Confirmed** (null; not negative) |
| 2 | V-B: if the model reads the arrow labels, V1 > V2 | V1 3.6 pts below V2, n.s. | **Not observed**: no evidence the drawn labels are used |
| 3 | V0 at or above Stage 1's GN | 45.6 vs 46.1 | About equal (not above) |

## 4. Caveats

- One model, one greedy run, the perp rule, no human raters, the same 60 houses as before.
- The marks change the canvas the model draws on. V0 vs V1 controls for the boxes, not for the arrows'
  clutter.
- The arrow labels were all placed without overlap, but they are small (12 pt on a 612-px canvas). The model may
  not read them reliably; this run cannot separate "cannot read" from "reads but ignores".
- The Stage 1 comparison is descriptive: separate runs, though with the same edits, model and output limit.

## 5. Synthesis across the follow-ups

The model never used the content of explicit pairwise spatial relations to place an edit, in three settings:

| Setting | Relations given as | True vs no relations | True vs false relations |
|---|---|---|---|
| Stage 1 (SPG houses) | JSON text | -6.9 pts (hurts) | +2.5, n.s. |
| Study 2 (SketchyScene) | JSON text | -8.0 pts (hurts) | -3.0, n.s. |
| Stage 3 (SPG houses) | Drawn arrows | +0.8, n.s. | -3.6, n.s. |

The names, by contrast, are used: +10.8 points in Study 1 and +15.5 in Study 2, and shuffling them removes the
gain. For Qwen3-VL-8B-Instruct, used zero-shot in this SketchAgent setting, naming the parts is what helps.

## Correction, 23 Nov 2026

A re-run of identical inputs in Stage 4 (`18_results_stage4.md` §3) changed the success outcome on 21.0% of edits
(class on 31.5%). Flip rates between conditions in this report (DR, class divergence) are at or near that noise
floor, so they do not show that the manipulated content changes outcomes. The confirmatory paired tests are not
affected.

## Reading note (24 Nov 2026)

Where this report says that relation or edge content is "not used", "not read" or "ignored", read it as: no reliable
evidence that correct relations improved placement over inverted ones. A nonsignificant difference does not show
equivalence, and the placement metric cannot show what the model processes internally.
