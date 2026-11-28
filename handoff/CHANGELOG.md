# Changelog

Add an entry for every change to code, configs or decisions: date, who, what, why, and the checks run after it.

## 2026-11-28 — Claude (OpenResearch agent): final report draft and reproducibility package (not pushed)

- Owner asked for the report and the reproducible code on GitHub, following the course instruction (report with code
  and run instructions; due 2 Dec 2026 via Slack).
- **Repository (local commits only; nothing pushed):** `README.md` (overview, results table generated from `results/`,
  run instructions), `results/` (aggregate analysis outputs and `extras.json`), `tools/report_extras.py` (post hoc
  numbers used in the report, recomputed from `runs/`), `tools/compare_results.py`, `scripts/` (`check_offline.sh`,
  `serve_ollama.sh`, `run_experiments.sh` adapted from the queues that ran, `reanalyze.sh`), `report/` (LaTeX draft,
  figure and table generator reading `results/`; dataset images excluded), status notes in `START_HERE.md` and
  `AGENTS.md`, SketchyScene extraction steps in `data/README.md`. No run, config, harness file or result changed.
- **Checks on fresh clones:** without data, 51 tests pass (11 skipped) and dataset steps skip cleanly; with the datasets,
  51 tests pass, the self-check catches all 6 planted faults, `harness/logs` reproduce byte for byte, and every dry run
  completes (about 2 min); `scripts/reanalyze.sh` on the original run logs reproduces all five analysis files and
  `extras.json` exactly; the report generator reproduces `tables.tex` byte for byte from `results/`.
- **New sensitivity check (post hoc, in the report's appendix):** with one Holm correction across all 12 confirmatory
  tests, H1, H1s and H2s stay below .05; G-A (JSON graph, houses) does not (p = .087).
- **Note:** the overlap-check range covers 19 input runs (18 distinct inputs; Stage 4 re-ran Study 2's S1); "18 inputs"
  in the slides refers to distinct inputs; the 12-24% range is unchanged.
- **Not done:** the report was not compiled here (no LaTeX engine on this machine; downloading one was not permitted);
  pushing waits for the owner (authorship of the 41 local commits, repository visibility, licence).

## 2026-11-24 (later) — Claude (OpenResearch agent): experimental-setup page in the storyline deck

- Owner: "I think it lacks the experimental setup; it should be the full page that is separate from the evaluation metrics
  (Strict placement accuracy). Create a page that combines the experimental setup and dataset."
- **Deck:** old slide 10 is now slide 10 (datasets, edits, the inputs of each experiment, calls, model, source of the structure,
  analysis; figure F15) and slide 11 (strict placement accuracy, with the inside and between rules and the error classes). 18 main
  slides, 30 in all; cues 13.3 min. The owner's slide 10 script is split between the two; the added sentences are marked in the
  README and the script file.
- **Now stated on slides, from the pre-registrations:** the five experiments use two edit sets; names and boxes come from dataset
  annotations; houses and scenes have different input formats, so effects are compared within a dataset only (also on the
  names slide). A11 now says that the GPU was shared with other jobs.
- **Checks:** every fact on the page recomputed from the datasets, configs and raw rows (`verify_setup_facts.py`, no differences);
  earlier checks rerun; pptx validation; all 30 slides rendered and viewed. No run, config, harness file or result changed.

## 2026-11-24 — Claude (OpenResearch agent): storyline deck from the owner's brief; corrections found while checking it

- Owner sent a slide-by-slide brief (titles, on-slide copy, speaker scripts, figure briefs, guardrails). It is saved word for
  word in the artifacts folder `phaseA-results/final/storyline/brief.md`.
- **Output** (same folder): `I665E_final_presentation.pptx` (+ `.pdf`), 17 main slides and appendix A1-A12; figures F01-F14
  and three appendix charts as SVG and PNG; `speaker_script.md`; README; check scripts and their outputs. No run, config,
  harness file or result changed.
- **Checks:** 153 values of the brief's reference sheet against the analysis files (2 differ, by the rounding of exact halves);
  8,640 calls recounted (no cache hits); H3 and five bootstrap CIs recomputed; typed numbers recomputed from raw rows;
  every number on the slides compared with the brief and the earlier deck; pptx validation; all 29 slides rendered and
  viewed, and the slides changed after that viewed again.

**Corrections to earlier records and decks**

- *Inspection claims.* "All slides rendered and inspected" was not true for every deck: about 10 of the 24 v2 slides, v3
  slide 13 and the last 10 slides of v4 had not been viewed.
- *Recomputation claim.* The independent recheck of 22 Nov covered the 11 paired comparisons. H3 and the CIs were first
  recomputed on 24 Nov (H3 p = .783; CIs match within bootstrap noise).
- *Overlap check.* 13-23% covered nine inputs; over all 18 inputs it is 12-24%. "Every main result keeps its direction" was too
  strong: H3 goes from -2.0 to +0.5 pp (`16_review_and_proposed_experiment.md`).
- *Scene count.* 104, not 105, test-split scenes qualify under the final rule (DECISIONS.md, 24 Nov).
- *Study 1 text lists.* 25 of 60 houses have a wrong "inside" statement; 24 of them come from the ordering error.
- *Wording.* Decks v1-v4, the academic deck and reports 12, 14, 15 and 18 say that relations are "not used", "not read" or
  "ignored". The tests show no reliable evidence of a benefit, not equivalence. "57.8% landed beside the wrong part" is also
  loose: of those 208 errors, 137 fit another part, 44 fit only the house body and 27 are between edits. The academic deck also
  left out the overlap and text-list limitations and one Graph-of-Mark dataset (VQAv1). The storyline deck replaces these decks.

## 2026-11-23 (later 5) — Claude (OpenResearch agent): academic version of the deck

- Owner asked for an academic slide deck (academic-pptx skill). The skill requires outline approval for decks over
  10 slides; the owner chose the 14-content-slide outline, Arial, and name and JAIST as the contact line.
- **Output:** `phaseA-results/final/academic/steer_by_words_academic.pptx` (+ `.pdf`), 28 slides:
  - 15 talk slides, with Conclusions last;
  - References;
  - appendix A1–A12.
- **Format:** action titles; body text at least 20 pt; one exhibit per results slide; figures redrawn at slide
  size (`make_academic_figures.py`); 10 x 5.625 in, three colors.
- **Timing:** time cues in the notes total 12.8 min.
- **Checks:** pptx validation passed; all slides rendered and inspected; font audit (Arial only); ghost-deck test.
  No numbers typed in: all are read from the analysis files.

## 2026-11-23 (later 4) — Claude (OpenResearch agent): final readiness check

- Stage 4's three tests recomputed independently: identical to `analysis.json` (diffs, pairs, p, Holm p).
- **Correction:** the two runs of identical S1 inputs were about 2 days apart (1.9-2.4 days per edit, from the call
  logs), not "three days". Fixed in `18_results_stage4.md`, decks v3 and v4, and the `F6_run_to_run` label.
- Typed-in numbers on the slides (houses, edits, scenes, versions, dates) audited against the records: no other errors.
- Deck v4: new backup slide comparing the set-up with Graph-of-Mark (quotes checked against the paper's text), and a
  pointer to it in the slide 10 notes. Main slides and timing unchanged. pptx validation passed; slides rendered.

## 2026-11-23 (later 3) — Claude (OpenResearch agent): 15-minute deck (v4)

- Owner: "No more than 15 mins for slides."
- `steer_by_words_final_v4.pptx` (+ `.pdf`): 15 main slides. Stage 3, Stage 4 and the scene demo moved to the backups;
  their results stay in the synthesis figure and the answers table. The course's important sections (background,
  problem, what's new, pipeline, method) are kept.
- A time cue opens every main slide's notes: 13.6 min planned in all; the notes read aloud take about 11.8 min at
  140 words per minute. The limitations and takeaways notes were shortened to fit.
- Checks: pptx validation passed; all slides rendered and inspected; no stray braces in slides or notes.

## 2026-11-23 (later 2) — Claude (OpenResearch agent): deadline recorded

- Owner: "25 Nov date is the deadline" (DECISIONS.md, D8 update). Results frozen at the five completed experiments.
- Deck v3 footer now reads "Steer by Words · Final presentation · I665E · 25 November 2026", as in the owner's
  Progress 2 deck. Rebuilt, validated, PDF re-exported.

## 2026-11-23 (later) — Claude (OpenResearch agent): final deck v3

- `steer_by_words_final_v3.pptx` (+ `.pdf`) in the artifacts folder `phaseA-results/final/`: v2 plus a Stage 4 slide,
  lean-graph rows in the synthesis figure, run-to-run variation (limitations card, backup slide), five experiments
  in the design table. 18 main slides, 8 backups. v1 and v2 are kept.
- Fixed in v1, v2 and v3: one speaker note printed a literal "{NOBJ[0]} to {NOBJ[1]}" (missing f-string prefix).
  All three decks scanned: no other stray braces outside the intended JSON examples.
- Checks: pptx validation passed; changed slides rendered and inspected; two wrapped titles shortened.

## 2026-11-23 — Claude (OpenResearch agent): Stage 4 complete and analysed

- **Run:** `02_lean_q8_0.json`, 1,600 / 1,600 rows, exit 0 (00:56 to 14:26 UTC 22 Nov). **Analysis:** `tools/analyze_lean.py`,
  run once on the complete file.
- **Results:** none of H-L1 (+4.0, Holm .68), H-L2 (+2.5, Holm .68), H-L3 (-4.8, Holm .25) supported.
- **Run-to-run variation:** identical S1 inputs gave a different success outcome on 21.0% of edits. Dated corrections
  appended to reports 09, 12, 14 and 15 (flip rates are at this noise floor). Report: `handoff/18_results_stage4.md`.

## 2026-11-22 (later 2) — Claude (OpenResearch agent): Stage 4 running; deck and references updated

- Stage 4 probe passed (DECISIONS.md); full run of 1,600 calls started 00:56 UTC in tmux `sbw-stage4`.
- Deck v2: limitations slide now states that the scoring rule accepts edits drawn on top of the target. References
  fixed in the deck and `paper.tex`: Qwen3-VL authors (Bai et al.), Graph-of-Mark as AAAI 2026.
- **Correction:** the share of successes with the centre inside the anchor box is 13-23% across the nine inputs, not
  16-23% (C3 is 12.7%). Fixed in `16_review_and_proposed_experiment.md`. `17_prereg_leangraph.md` quotes the old
  range in its background; it is left as committed.

## 2026-11-22 (later) — Claude (OpenResearch agent): Stage 4 pre-registered

- Owner approved the lean-graph experiment ("Yes"). Pre-registration: `handoff/17_prereg_leangraph.md`.
- New files only: `harness/lean.py`, `harness/run_lean.py`, `harness/tests/test_lean.py`, `config/stage4_lean/`
  (dry run, probe, full run), `tools/analyze_lean.py`. No protected file and no file that produced outputs changed.
- Checks: 51 tests pass; oracle dry run 400 / 400 in S1, L1, L2, L3 (plumbing only, not a result).

## 2026-11-22 — Claude (OpenResearch agent): review of related work and correctness

- `handoff/16_review_and_proposed_experiment.md`: independent recomputation (all 11 comparisons match; Study 2
  re-score 0 of 2,000 disagreements; 49 tests pass), reference check (11 of 12 verified; two entries to fix),
  comparison with Graph-of-Mark, four concerns, and one proposed experiment (lean graph with a length control).
- New read-only script `tools/recheck_independent.py`. No run, config, protected file or result changed.
- Post hoc, descriptive: 16-23% of scored successes have their centre inside the anchor box.

## 2026-11-21 (night) — Claude (OpenResearch agent): final deck v2 in the course's 7-part logic

- **Why:** the owner sent the course's suggested structure: Background, Problem, What's new, Pipeline,
  Method/Demo, Evaluation, Discussion. The owner also asked for the contributions and practitioner takeaways,
  appraised with the scientific-critical-thinking skill.
- **What:** `steer_by_words_final_v2.pptx` (+ `.pdf`), built by `build_final_deck_v2.py`. It has 17 main slides and
  7 backups, with a section roadmap on each slide. v1 is unchanged.
  - New slides: Background & motivation; What's new (4 contributions); Takeaways for practitioners (6 points, each
    tagged strong, moderate, method lesson or untested design idea).
  - The precision ablation moved to the backups.
  - New references backup slide. It includes Scientific Agent Skills (arXiv:2609.00065, checked against the arXiv
    record), as the skill asks.
- **New numbers, all read from files:**
  - From the scoring validation (`harness/runs_validate/*_clean.summary.json`): random marks pass 7.8% under perp
    and 22.5% under the one-axis rule.
  - On the limitations slide: under the one-axis (lenient) rule, the Study 1 names gain is +5.6 pp, Holm p = .099
    (`analysis.json` → `secondary.deck_rule`). This limitation was already in `09_results_phase_A.md` §5.
- **Checks:** pptx validation passed; all 24 slides rendered and inspected; two overlaps fixed.

## 2026-11-21 (evening) — Claude (OpenResearch agent): final presentation deck

- **What:** the final course deck, 15 main slides and 5 backups, as a local file (nothing uploaded). It covers all four
  experiments: Study 1, Stage 1, Study 2 and Stage 3. Location, outside this repo:
  `~/.local/share/openresearch/files/steer-by-words/phaseA-results/final/steer_by_words_final.pptx` (+ `.pdf`).
- **How:**
  - `build_final_deck.py`, `make_final_figures.py` and `make_examples_final.py` in that folder read every number from
    the four `analysis.json` files, the two pilot decisions and the run logs.
  - The examples were picked by fixed rules, written in the scripts. Scene: the first repeated edit by ID with S1 correct
    and S2 wrong copy; 9 such edits, 2 the other way. House: Progress 2 example A shown under V0, V1 and V2.
  - Harness used read-only; no protected file, config or run changed.
- **Content:**
  - No human-rater step, per D9.
  - Owner's Progress 2 wording kept.
  - Progress 2 errors corrected: −2.8 pp is the overall H2 (between edits: −5.0); 9 margin settings, not 8.
  - One SketchyScene drawing on slide 11, attributed (CC BY-NC-SA 3.0).
- **Checks:** pptx validation passed; all 20 slides rendered through LibreOffice and inspected; overlaps fixed.

## 2026-11-21 (later) — Claude (OpenResearch agent): Stage 3 complete and analysed

- **Run:** `02_visual_q8_0.json`, 1,080 / 1,080 rows, exit 0 (15:53 UTC 20 Nov to 00:49 UTC 21 Nov).
  **Analysis:** `tools/analyze_visualgraph.py`, run once on the complete file.
- **Results:** V0 45.6%, V1 46.4%, V2 50.0%.
  - V-A, V1 vs V0: +0.8 pts, Holm p = .85. Not supported.
  - V-B, V1 vs V2: -3.6 pts, Holm p = .47. Not supported.
- Report: `handoff/15_results_stage3.md`, with a synthesis of Stage 1, Study 2 and Stage 3. The GPU queue is empty.

## 2026-11-21 — Claude (OpenResearch agent): Study 2 complete and analysed

- **Run:** `04_study2_q8_0.json`, 2,000 / 2,000 rows, exit 0 (14:39 UTC 19 Nov to 15:51 UTC 20 Nov; GPU shared).
  **Analysis:** `tools/analyze_study2.py`, run once on the complete file.
- **Results:**
  - H1s supported: S1 vs S0 +15.5 pts, Holm p = 2.7e-8.
  - H2s not supported, opposite sign: S2 vs S1 -8.0 pts, Holm p = .009.
  - H3 not supported: -2.0, p = .78.
  - Names used: S1 vs S3 +17.0. Edge content not used: S2 vs S4 -3.0, p = .26.
- Report: `handoff/14_results_study2.md`. The Stage 3 queue starts automatically after the Study 2 queue.

## 2026-11-20 — Claude (OpenResearch agent): Stage 3 (visual graph) built and pre-registered

- **Owner approval** recorded (`DECISIONS.md`). Pre-registration: `handoff/13_prereg_visualgraph.md`.
- **New files. No protected file changed:**
  - `harness/visual_graph.py`: V0/V1/V2 canvases, validated edges, collision-free labels;
  - `harness/run_visual.py`: copy of run_graph.py routed to the visual conditions;
  - `tools/analyze_visualgraph.py`: Stage 1's tests, reused;
  - `harness/tests/test_visual_graph.py`: 3 tests;
  - `config/stage3_visual/`: dry run, probe, full run.
- **Checks:** 49/49 unit tests OK; dry run 12 edits PASS (3 distinct inputs per edit); 720/720 edge labels drawn
  without overlap.
- **Queue:** starts automatically after the Study 2 queue ends (probe, automatic check, then the full run).

## 2026-11-19 (night) — Claude (OpenResearch agent): Stage 1 complete and analysed

- **Run:** `02_graphcheck_q8_0.json`, 1,080 / 1,080 rows, exit 0, 03:31-13:01 UTC. **Analysis:**
  `tools/analyze_graphcheck.py`, run once on the complete file.
- **Results:** GN 46.1%, GE 39.2%, GR 36.7%.
  - G-A, GE vs GN: -6.9 pts [-11.7, -2.2], Holm p = .019. Not supported; significant in the opposite direction.
  - G-B, GE vs GR: +2.5 pts [-1.7, 6.7], p = .35. Not supported.
- Report: `handoff/12_results_stage1.md`. The Study 2 queue started its probe automatically at 13:01 UTC.

## 2026-11-19 (later) — Claude (OpenResearch agent): Study 2 built and pre-registered (no Study 2 output yet)

- **Pre-registration:** `handoff/11_prereg_study2.md`; design choices recorded in `DECISIONS.md`.
- **New files. No protected file changed:**
  - `harness/scenes.py`: loader, grid mapping, selection, edits, inputs S0-S4 and scorer;
  - `harness/run_scenes.py`: entry point that reuses run_config's backends and gate, with mocks for dry runs;
  - `tools/ss_extract.py`: SketchyScene masks to derived JSON (isolated environment with scipy);
  - `tools/pilot_decision_scenes.py`: Study 1's floor rule applied to scenes;
  - `tools/analyze_study2.py`: H1s, H2s, H3 and the checks;
  - `harness/tests/test_scenes.py`: 8 tests;
  - `config/study2/`: two dry runs, probe, pilot and confirmatory run.
- **Data:** derived instance boxes for all splits (sha256 pinned in the configs; not committed). 1,079 qualifying
  scenes: 50 pilot and 100 test.
- **Checks:**
  - 46/46 unit tests OK.
  - Oracle mock: 100% success, and the gate returns STOP_CEILING, as it must.
  - Name-follower mock: S1/S2/S4 at 100%, S0 at 5%, S3 at 2.5%. The analysis runs end to end.

## 2026-11-19 — Claude (OpenResearch agent): Stage 1 graph check prepared (no output yet)

- **Owner decisions** recorded (`DECISIONS.md`, 2026-11-19). Plan and pre-registration: `handoff/10_plan_stage2.md`.
- **Study 1 relation flaw** recorded as a limitation (`DECISIONS.md`); Study 1 is not changed.
- **New code. No protected file changed** (`build.py`, `score.py`, `spg.py`, `sketchagent_prompts.py`,
  `models.py`, `run.py` and `validate.py` are byte-identical):
  - `harness/graph_inputs.py`: GN/GE/GR inputs = C1 + a JSON `<graph>`, the corrected relation rule, and a
    validator;
  - `harness/run_graph.py`: entry point that reuses run_config's checks, backends and gate, and routes only the
    new conditions;
  - `harness/tests/test_graph_inputs.py`: 7 tests;
  - `tools/analyze_graphcheck.py`: pre-registered tests G-A, G-B;
  - `config/stage1_graph/`: dry run, probe and full run, q8_0, num_predict 4096.
- **Checks:** 38/38 unit tests OK. `validate_all.sh`: both clean runs exit 0, all 6 plants exit 1, logs unchanged.
  Mock dry run (12 edits) passes; inputs differ across GN/GE/GR for every edit; the analysis refuses partial data.

## 2026-11-17 — Claude (OpenResearch agent): Study 1 complete; analysis; results report

- **Study 1 q8_0** (`04_study1_q8_0.json`): 06:17:08–17:20:11 UTC 16 Nov (02:20 JST 17 Nov), exit 0, 1,440 rows,
  `test_ollama-qwen3-vl-8b-instruct-q8_0_20261116T061709Z.jsonl`; 11.05 h, mean 27.6 s/call, 111 truncations.
- **Study 1 q4_K_M** (`05_study1_q4_K_M.json`): 17:20:11–23:27:54 UTC (08:27 JST 17 Nov), exit 0, 1,440 rows,
  `test_ollama-qwen3-vl-8b-instruct-q4_K_M_20261116T172011Z.jsonl`; 6.13 h, 15.3 s/call, 50 truncations.
  Both runs were complete before the 12:00 JST cut-off.
- **Analysis** (13:42 JST, after the cut-off, because the monitoring session lapsed overnight; complete data only, run
  once): `analyze_study1.py --primary q8_0 --out runs/rtx5080/analysis <both files>` exit 0;
  `diagnose_outputs.py` per precision exit 0. H1 supported (+10.8 pts, Holm p = .00026); H2 not supported
  (−2.8 pts, Holm p = .34); manipulation check passed; q4_K_M +3.3 pts pooled vs q8_0 (95% CI 0.2–6.4), not
  equivalent within ±5. Full report: `handoff/09_results_phase_A.md` (replaces the 16 Nov G0-stop version).
- No harness, config, prompt, rule or threshold changed.

## 2026-11-16 (later) — Claude (OpenResearch agent): Phase A on the GB10, G0–G4

- **Owner decision** (16 Nov): run on the GB10, in parallel with the work already on it, without stopping it.
  Recorded in `DECISIONS.md`. Configs `config/rtx5080/` used unedited; outputs stay under `runs/rtx5080/`.
- **G0:** Ollama 0.40.16 (arm64 release, checksum verified) installed without sudo in `~/.local/opt/ollama-0.40.16`.
  It runs as a user process (tmux `sbw-ollama`) with `NUM_PARALLEL=1`, `MAX_LOADED_MODELS=1` and a private model
  store. Both Instruct tags pulled; the digests match the pinned values; `vision` is present and `thinking` absent;
  the templates are identical.
- **G1–G3:** `uv sync --locked`, `validate_all.sh` (both clean runs 0, all 6 plants 1, logs unchanged),
  `fingerprint.py` exit 0, 31 unit tests OK, dry run all PASS.
- **G4:** probes and determinism passed every stop condition: 100% GPU, thinking_chars 0, digests matched.
  `compare_runs` exit 2 for both precisions; the counts are recorded as the noise floor. The planning times in
  `08_plan_to_18Nov.md` §4 were replaced by measured ones.
- **Queue launched** (tmux `sbw-queue`, `~/sbw-ollama/queue_phaseA.sh`): pilot q8_0 → `pilot_decision.py` → pilot
  q4_K_M → Study 1 q8_0 → Study 1 q4_K_M. Study 1 starts only on GO; `run_config.py` also refuses without GO.
- **G6 (14:48 JST): pilot decision GO** (F1, F2, F3 pass; F3 through C1 only; no ceiling). Pilot q4_K_M started
  05:48 UTC; Study 1 follows automatically.
- **Pilot q4_K_M (descriptive)** finished 06:17 UTC (100 calls, 28.8 min), exit 0, file
  `feasibility_ollama-qwen3-vl-8b-instruct-q4_K_M_20261116T054822Z.jsonl`. **Study 1 q8_0 started 06:17:08 UTC**
  (15:17 JST); the gate accepted the GO file.
- No harness, config, prompt, rule or threshold changed.

## 2026-11-16 — Claude (OpenResearch agent): Phase A attempt stopped at G0

- **Step 1 (dataset), 12:40 JST:** cloned SPG into `data/SketchX-PRIS-Dataset`, checked out `19f3fe7e…`;
  `house.ndjson` sha256 = `32e5ef9b…a079a819a` (PASS). Not committed (`.gitignore`).
- **G0, 12:41 JST: FAIL.** The machine is an NVIDIA DGX Spark (GB10, aarch64, native Ubuntu 24.04.4), not the
  RTX 5080 under WSL2 that Phase A and `config/rtx5080/` are written for; Ollama is not installed; and another
  workload (a vLLM container, 21,963 MiB) is on the GPU. Measurements in `DECISIONS.md`, Phase A table.
- **Stopped** under the stop rule ("any gate failing"). Not done: Ollama install or service restart, model pulls,
  `uv sync`, G2, G3, G4, pilot, Study 1, analysis. No config, harness file, prompt, rule or threshold changed.
  No run directory exists. Report: `handoff/09_results_phase_A.md`.
- No code changed, so `validate_all.sh` was not re-run.

## 2026-11-14 — Claude: owner's decisions of 14 Nov; two-phase run plan (package v3)

- **Decisions recorded** (`DECISIONS.md`): perp is the primary rule (D2); Progress 2 on 18 Nov (D8); the precision
  design (D11) and floor rule (D5) delegated to Claude; D4, D6, D7 inside that design; D3 and D9 run on stated
  defaults. The owner first mentioned two GB10 servers, then: "There is no current GB10 now, just request for the
  task for the experiment running before we move to them." The plan therefore has two phases: Phase A now on the
  RTX 5080 (q8_0 primary, q4_K_M) and Phase B on the GB10s later (bf16 reference, q8_0, q4_K_M).
- **No experiment code changed.** `spg.py`, `build.py`, `sketchagent_prompts.py`, `models.py`, `score.py`, `run.py`,
  `validate.py` and `validate_all.sh` are byte-identical to 13 Nov (sha256 checked against the v2 manifest).
- `harness/run_config.py`: new optional keys `shard` (fixed, stratified house split between servers; run.py is
  wrapped, not edited) and `gate` (the run refuses to start unless the pilot decision file says GO under the same
  rule; required for real-model runs on the test set). Existing configs behave as before.
- New tools: `stats_util.py`, `pilot_decision.py` (floor rule D5), `compare_runs.py`, `analyze_study1.py`,
  `dryrun_queue.py`. New tests: `harness/tests/test_analysis.py` (13 tests).
- Configs: added `config/rtx5080/` (8) and `config/gb10/` (17). Removed `config/probe_ollama_g4.json` and
  `config/pilot_feasibility_C0_TEMPLATE.json` (superseded; never run). The Study 1 template now has rule perp and a
  gate placeholder.
- Docs: new `handoff/08_plan_to_18Nov.md`; `07_precision_ablation.md` rewritten (two phases, analysis as
  implemented, expected findings); START_HERE, 01, 03, 04, 05, 06, AGENTS.md and the ledger updated (P9, H25–H27,
  E15–E20, L9 re-read, L11, T8–T9, X1, X5, X6, U2, U6, U7).
- **Correction:** the "16% chance under perp" on the go/no-go edits (H14, quoted on 13 Nov) was one random draw.
  Averaged over 2,000 draws per edit it is 9.5%, and it rises with the drawn object's size [H25]. The floor rule
  therefore uses a size-matched chance baseline instead of a fixed 16%.
- Checks after the change: 31 of 31 unit tests; `check_handoff.py` 25 of 25 and 6 of 6 plants; fingerprints exit 0
  on the real SPG file; the template is refused; both queue dry runs pass against mock servers on the real houses.

## 2026-11-13 (later) — Claude: owner's decisions applied

- Recorded the owner's answers in `DECISIONS.md` (approved proposal; Qwen3-VL-8B Instruct only; precision ablation; dataset-based studies; no exclusion rule, raters or volunteers yet).
- **Fixed the model tag.** The Ollama tags page shows that `qwen3-vl:8b` has the same digest as `8b-thinking`. `config/probe_ollama_g4.json` now uses `qwen3-vl:8b-instruct-q8_0`, and the templates ask for an explicit Instruct tag.
- `ollama_backend.py`: `expected_digest` now also accepts the 12-character prefix shown by `ollama list`, with or without `sha256:`. A test covers the prefix form and rejects wrong or too-short digests. Experiment code is unchanged.
- Added `handoff/07_precision_ablation.md` (design draft), `config/study1_test_C0-C3_TEMPLATE.json`, and `tools/power/` (the earlier `power_A.py` and `power_A2.py`, plus the new `power_precision.py`).
- Updated the open decisions (`03_open_questions.md`: D2, D3, D5, D9, D11 recommendations), the ledger (P8, E4, E14, L8–L10, X5), `START_HERE.md` and the runbook.

## 2026-11-13 — Claude (cloud workspace): handoff package

- **No experiment code changed.** `spg.py`, `build.py`, `sketchagent_prompts.py`, `models.py`, `score.py`, `run.py`, `validate.py`, `validate_all.sh` and `README.md` are byte-identical to `steer_harness.zip` of 8 Nov (sha256 checked).
- `harness/checks/numcheck_progress.py` was replaced by its later 8 Nov version. That version was written for the restructured Progress 1 deck v11 and takes the proposal slides as a fifth argument. The zip held the earlier version, which fails on v11 (missing slide `status`). On 13 Nov it passes 178/178 on the packaged decks and catches 11/11 planted slide faults.
- Re-ran `harness/validate_all.sh` in a fresh copy: all 9 logs identical to 8 Nov. Copies of the logs and summaries are in `handoff/sources/rerun_2026-11-13/`.
- Added `harness/ollama_backend.py` (opt-in Ollama backend), `harness/run_config.py` (config-file entry point) and `harness/tests/` (18 tests against a mock server and synthetic houses, with mutation controls). All pass. Not run against a real Ollama.
- Added `tools/mock_ollama.py`, `tools/fingerprint.py` (gate G3; checked to exit 0 on a match, 1 on a data change, 2 on an image-only change), `tools/diagnose_outputs.py` (copied-example and parse diagnostics, with a control) and `tools/check_handoff.py` (re-checks the handoff's numbers).
- Added `config/selftest_mock_oracle.json` (reproduces the oracle 97.5% on real data), `config/probe_ollama_g4.json` (exercised end to end against the mock) and `config/pilot_feasibility_C0_TEMPLATE.json` (refused until filled).
- Added `pyproject.toml` and `uv.lock` (numpy 2.5.3, Pillow 12.3.0; Python ≥ 3.12), plus `requirements.txt`.
- New mock-only measurement: chance and ceiling on the 50 feasibility edits (ledger H14).

## 2026-11-08 — Claude: alignment with SketchAgent's chat edit (from harness/README.md)

- Canvas, stroke width, JPEG encoding and top_k brought in line with SketchAgent's chat edit. The 7 Nov version drew light interior grid lines, 3 px strokes and sent PNG.
- The API client now stops on non-transient errors. Added `--rule` and `--top-k` flags. The run config logs sampling and rule.
- Mock results unchanged (the mocks do not read the image).

## 2026-11-07 — Claude: harness built

- Qualifying rule re-implemented with TOL = 0 (the original script was lost; TOL = 0 reproduces 120). Seeded split and edits; C0–C3 inputs; scorer; mock controls; planted faults.
