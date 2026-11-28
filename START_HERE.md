# START HERE — Steer by Words (handoff, updated 14 Nov 2026 after the owner's decisions)

> **Status, 28 Nov 2026.** This is the handoff written on 14 Nov, before any model run. All five experiments have since
> run and been analysed; see `README.md` for the current state, `results/` for the numbers and `handoff/` 09–18 for
> the reports. The rules below still apply.

Read this file first. It is short on purpose. Details are in `handoff/`. Written by Claude (Anthropic) in the
Claude cloud workspace for the next agent (OpenResearch on Ubuntu WSL2, Ollama, Qwen3-VL-8B, RTX 5080 16 GB; later
two GB10 servers). Nothing in this package has been run on those machines.

## 1. The project in seven lines

- Owner: Peam, Master's student in Information Science, JAIST. Course: I665E Human–AI Interaction Exercise II, theme "AI for Drawing" (Prof. Xie). The professor approved the proposal.
- Question: an AI co-sketcher (SketchAgent's text format) is asked "add a flower left of the door". Do **part names** in its input (C1), or **names + relations** (C2), make the edit land by the right part, compared with neutral tags "stroke 1" (C0)? **Shuffled names** (C3) check that the names are used.
- Model under study: **Qwen3-VL-8B Instruct only** (no commercial model, by the owner's choice), plus a **precision ablation** in two phases: now on the RTX 5080 (q8_0 primary, q4_K_M), later on two GB10 servers (bf16 reference, q8_0, q4_K_M). See `handoff/07_precision_ablation.md`.
- Scoring rule: **perp** (decided 14 Nov); the proposal's rule is reported as secondary.
- **Next deadline: Progress 2 on Wednesday 18 Nov 2026.** Plan, queue and day plan: `handoff/08_plan_to_18Nov.md`.
- Study 1 (harness built): 360 template edits on 60 freehand SPG houses, each under C0–C3. Study 2 (planned): SketchyScene scenes. Study 3 (online form) waits for volunteers. No app is built (professor, 4 Nov).
- The owner's wider theme: when does explicit relational structure improve a model's behaviour?

## 2. Where things stand

Status words: VERIFIED (checked by running code or reading the source), MOCK-ONLY (numbers from mock models; they test the harness, not any AI), PLANNED, HYPOTHESIS, INFERENCE, UNKNOWN. Full list: `handoff/02_evidence_ledger.md`.

1. **No real model has ever been called. There are zero model results.** (VERIFIED)
2. The Study 1 harness runs end to end. 13 of 13 checks pass under both scoring rules, and 6 of 6 planted faults are caught. A re-run on 13 Nov reproduced the 8 Nov logs byte for byte. (VERIFIED)
3. The proposal's scoring rule is too lenient. Random marks pass 22.5% and a correct edit beside the wrong part passes 24.2% (C0, 360 test edits). The stricter "perp" rule gives 7.8% and 2.8%, and the oracle scores 97.5% under both. (MOCK-ONLY)
4. On the 50 go/no-go edits one random draw gave: random 36% under the proposal rule, 16% under perp; oracle 94%. Averaged over 2,000 draws per edit, random marks pass 25.6% and 9.5%; under perp the chance level rises with the drawn object's size (9.3% for 3 × 3 cells, 19.7% for 15 × 15). (MOCK-ONLY [H14, H25])
5. Even the oracle fails 9 of 360 test edits, on 7 houses with tiny, mislabelled or touching parts. (MOCK-ONLY)
6. **The plain `qwen3-vl:8b` tag is the Thinking model.** Use only `qwen3-vl:8b-instruct-q8_0`, `-q4_K_M` or `-bf16` (digests pinned in every config). bf16 (18 GB) does not fit the RTX 5080's 16 GB; it runs on the GB10s. (VERIFIED, Ollama tags page, 13–14 Nov)
7. Ready to run (14 Nov): the two queues `config/rtx5080/` (Phase A, 8 configs) and `config/gb10/` (Phase B, 17 configs), the floor rule `tools/pilot_decision.py`, the gate that stops Study 1 without a GO, and the pre-registered analysis `tools/analyze_study1.py`. 31 of 31 unit tests pass and dry runs of both queues pass end to end, all against mock servers only. (VERIFIED, mock only)
8. Planning power: with 360 edits, a precision effect on the names benefit is detectable only if it is large; the interaction is exploratory. (INFERENCE, computed)
9. Defaults in use, not the owner's decisions: no house excluded (D3) and no raters (D9). Still open: final talk and report dates; when the GB10s arrive. See `handoff/03_open_questions.md`.

## 3. Rules you must not break

1. Never report a mock number as a model result. Never invent numbers, results, citations or decisions. Give every claim a status word.
2. Run only the committed configs in `config/rtx5080/` and `config/gb10/`. Once a config has produced outputs, never edit it. If something must change (for example num_ctx after G4), make new configs for **every** precision and phase, and record why in `handoff/DECISIONS.md`.
3. Do not change `build.py`, `score.py`, `spg.py`, `sketchagent_prompts.py`, `models.py` or `run.py` unless the user agrees. Write the reason in `handoff/CHANGELOG.md`, then run `validate_all.sh` again: both clean runs must exit 0 and all 6 plants must exit 1.
4. C0–C3 must stay identical except for the `<id>` tags and the C2 relations block. Inputs must also be identical across precisions (same `input_sha`; the analysis refuses otherwise).
5. Report every run, including failed and null ones. Never drop edits, houses or runs after seeing outputs. Analyse only complete runs; no interim tests.
6. Every open decision belongs to the user. Ask; do not decide.
7. Never upload, submit or share course material for the user.
8. Never commit the dataset, caches, run outputs or secrets (`.gitignore` covers them).
9. If a gate fails, stop and report it. Do not work around it. A no-go pilot is a finding.
10. One request at a time (`OLLAMA_NUM_PARALLEL=1`); no agent session on the GPU during a run.
11. Claim only what was measured: where the added object lands and which error occurs, for this model. Do not claim "understanding" or "graph reasoning".

## 4. First tasks (Phase A, RTX 5080), in order. Each has a pass condition.

Full commands are in `handoff/04_migration_runbook.md`; times and the day plan are in `handoff/08_plan_to_18Nov.md`. Run everything from the repository root with `uv run --locked` in front of each Python command.

- **G0 Environment.** `nvidia-smi` inside WSL shows the RTX 5080. `ollama --version` is 0.12.7 or newer; record it (pinned for the study). `ollama pull qwen3-vl:8b-instruct-q8_0` and `-q4_K_M` succeed; `ollama show` lists `vision` for both and not `thinking`.
- **G1 Repo and data.** `git init` and the first commit. Fetch SPG as in `data/README.md`; the sha256 must equal `32e5ef9b…a819a`. `uv sync --locked`.
- **G2 Harness reproduces.** `./harness/validate_all.sh "$(pwd)/data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson"`: both clean runs exit 0, all 6 plants exit 1, and `git status --short harness/logs` prints nothing (absolute path: the script changes directory).
- **G3 Fingerprints and dry run.** `python3 -I tools/fingerprint.py "data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson"`: exit 0 passes, exit 2 (image only) is recorded and you continue, exit 1 stops. `python3 -I -m unittest discover -s harness/tests` (31 tests, OK). `python3 -I tools/dryrun_queue.py config/rtx5080 /tmp/sbw_dryrun` (every step PASS).
- **G4 Backend.** Run `config/rtx5080/00_probe_*` and both `01_determinism_*` configs twice. Record digest, prompt_eval_count, done_reason, thinking_chars (must be 0), seconds per call, `ollama ps` (must be 100% GPU), and `tools/compare_runs.py` on the two determinism runs. The probe is not a result.
- **G5 Decisions.** Already recorded on 14 Nov (`handoff/DECISIONS.md`). Ask only what is still open.
- **G6 Pilot.** `02_pilot_q8_0.json`, then `tools/pilot_decision.py` writes the gate file. Then `03_pilot_q4_K_M.json`. Study 1 (`04_study1_q8_0.json`, `05_study1_q4_K_M.json`) starts only on GO, and `tools/analyze_study1.py --primary q8_0` runs only on complete data.

Phase B (two GB10 servers) waits until they exist: `handoff/08_plan_to_18Nov.md` §7.

## 5. Ask the user (still open)

1. Dates of the final talk and the report (D8, rest).
2. When the GB10 servers will be available, and which systems they are.
3. Whether to override any default (D3 no exclusion; D9 no raters) or any part of the delegated design before the pilot.
4. If the pilot is not GO: what to present, and whether a larger Qwen3-VL model may be tested on the GB10s.

## 6. Reading order

1. `handoff/08_plan_to_18Nov.md`: what to run, in what order, until 18 Nov; the floor rule.
2. `handoff/04_migration_runbook.md`: setup and gates.
3. `handoff/07_precision_ablation.md`: the design, analysis and expected findings.
4. `handoff/03_open_questions.md`: decisions settled, defaults, open.
5. `handoff/01_project.md`: design, history and decisions.
6. `handoff/02_evidence_ledger.md`: every claim with its status and source.
7. `handoff/05_code_map.md`: files and invariants.
8. `handoff/06_literature.md`: papers and what was checked.

Original documents and deck texts are in `handoff/sources/`.
