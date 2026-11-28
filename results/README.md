# Stored results

Aggregate outputs of the analyses, copied on 28 Nov 2026 from `runs/*/analysis/` (which is not committed). They contain
rates, paired differences, confidence intervals and test results only: no dataset content and no model outputs.

| Folder / file | Experiment | Produced by | From the complete run |
|---|---|---|---|
| `study1/` | Study 1, SPG houses, inputs C0–C3 at 8 bit (primary) and 4 bit | `tools/analyze_study1.py --primary q8_0` | 1,440 + 1,440 calls, 16–17 Nov 2026 |
| `stage1/` | Stage 1, JSON scene graph on the same houses (GN, GE, GR) | `tools/analyze_graphcheck.py` | 1,080 calls, 19 Nov |
| `study2/` | Study 2, SketchyScene scenes (S0–S4) | `tools/analyze_study2.py` | 2,000 calls, 19–20 Nov |
| `stage3/` | Stage 3, graph drawn on the canvas (V0, V1, V2) | `tools/analyze_visualgraph.py` | 1,080 calls, 20–21 Nov |
| `stage4/` | Stage 4, compact graph and length-matched filler (S1, L1, L2, L3) | `tools/analyze_lean.py` | 1,600 calls, 22 Nov |
| `*/pilot_decision.json` | Go/no-go pilot gates of Study 1 and Study 2 (both GO) | `tools/pilot_decision.py`, `tools/pilot_decision_scenes.py` | 50 pilot edits each |
| `extras.json` | Descriptive and post hoc numbers used in the report (call counts, run-to-run agreement, the overlap check, the Study 1 text-list flaw, random-mark chance levels, prompt lengths, selection counts) | `tools/report_extras.py` | all runs above |

Each analysis was run once, on the complete run file, as pre-registered (`handoff/`). The bootstrap and permutation
seeds are fixed, so `scripts/reanalyze.sh` recomputes identical numbers from the run logs and compares them with these
files (only timestamps and file paths differ).

Units: rates and differences are proportions (0.375 = 37.5%; a difference of 0.108 = 10.8 percentage points), except in
`extras.json`, whose keys end in `_pct` or `_pp` when they are percentages or percentage points.
