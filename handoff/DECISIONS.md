# Decisions and measurements log

Fill this in as the user answers and the gates run. One entry per item: date, decision or measurement, the user's
words (or the command and output), and who recorded it. Never edit an entry; add a new one that supersedes it.
IDs refer to `03_open_questions.md`.

## Decisions (from the user)

| Date | ID | Decision (user's words, then the reading used) | Recorded by |
|---|---|---|---|
| 2026-11-13 | Professor | "Professor told that it was the great proposal, you can do it at all." Read as: the 4 Nov proposal is approved; proceed. | Claude |
| 2026-11-13 | D0 | "I will use it for the VLM-instruct for the experiment". With the migration request ("OpenResearch … with Qwen3-VL-8B via Ollama"), Qwen3-VL-8B is both the model under study (Instruct) and the agent's model, so option (c). | Claude |
| 2026-11-13 | D1 | "I will not go to the commercial model since I don't want to waste my money/budget". Qwen3-VL-8B **Instruct** is the only model under study. Use explicit `-instruct-` tags (the plain `8b` tag is Thinking). | Claude |
| 2026-11-13 | D11 | "instead we can study about their inference as a findings e.g. quantization and bits effect instead (ablation studies)". A precision ablation is added (design draft in `07_precision_ablation.md`); its levels, primary precision and confirmatory/exploratory status are still open. | Claude |
| 2026-11-13 | Studies | "We can continue for the latest proposal (dataset-based experiments)". Studies 1–2 (SPG, SketchyScene) continue. Study 3 waits: "I have no survey and question to other people for the volunteer yet." | Claude |
| 2026-11-13 | D3 | "I don't know which neither houses to exclude". **Not decided.** Recommendation in `03_open_questions.md`. | Claude |
| 2026-11-13 | D9 (raters) | "…nor who the two raters are". **No raters yet.** Recommendation in `03_open_questions.md`. | Claude |
| 2026-11-14 | D2 | "The stricter one seems great for me." **perp** is the primary scoring rule; the proposal ("deck") rule is secondary, re-scored from the same outputs. | Claude |
| 2026-11-14 | D8 | "The next presentation will occur on the 18 Nov 2026". Progress 2 is on **Wednesday 18 Nov 2026**. The final talk and report dates are still unknown. | Claude |
| 2026-11-14 | D11 | "You can design the experiment plan and what are the expected findings based on the research because I have 1 NVIDIA GB10 in two servers (2 in total but separate the server)". Then, at 01:00: "There is no current GB10 now, just request for the task for the experiment running before we move to them." **Delegated to Claude.** Reading used: the GB10s are requested but not available; experiments run first on the RTX 5080. Design (`07_precision_ablation.md`, `08_plan_to_18Nov.md`): Phase A on the RTX 5080 with **q8_0 primary** (confirmatory Study 1) and q4_K_M; Phase B on the two GB10s with bf16 as the full-precision reference plus q8_0 and q4_K_M, houses split between the servers. The owner may override it before the pilot. | Claude |
| 2026-11-14 | D5 | "I don't know at all, you can design and summarize to me". **Delegated to Claude.** Floor rule: parse ≥ 90% and copied example ≤ 10% in C0 and C1; C0 or C1 beats a size-matched random-placement baseline (one-sided exact p < .025); ceiling C0 ≥ 80% stops (proposal). Implemented in `tools/pilot_decision.py`; summary in `08_plan_to_18Nov.md` §3. | Claude |
| 2026-11-14 | D4, D6, D7 | Covered by the delegated design (D11), not asked separately: greedy decoding (temperature 0, top_k 1) is primary; copied-example outputs are scored as they fall and reported as a diagnostic; num_ctx 16384, KV cache f16, one request at a time (`OLLAMA_NUM_PARALLEL=1`), 100% GPU. The owner may override them before the pilot. | Claude |
| 2026-11-14 | D3 (default) | Not decided by the owner (13 Nov: "I don't know which neither houses to exclude"). **Default used:** no house is excluded; a sensitivity analysis without the oracle-failure edits is pre-registered (`tools/analyze_study1.py`). The owner may override it before Study 1 starts. | Claude |
| 2026-11-14 | D9 (default) | No raters (13 Nov). **Default used:** m = 0 and k = 1 stay fixed; an m/k sensitivity grid is pre-registered; agreement between the rule and human judges is reported as a limitation until a rater is available. | Claude |

## Gate measurements (not results)

### Phase A: RTX 5080 (WSL2), `config/rtx5080/`

| Date | Gate | Measurement | Value |
|---|---|---|---|
| | G0 | GPU in WSL (nvidia-smi), Ollama version (pinned) | |
| | G1 | SPG sha256 | |
| | G2 | validate_all.sh exits; `git status --short harness/logs` | |
| | G3 | fingerprint.py exit code (and differing keys, if any) | |
| | G3b | unit tests (31 expected); `tools/dryrun_queue.py config/rtx5080` all PASS | |
| | G4 | per precision: tag, digest, capabilities (`vision` present, `thinking` absent) | |
| | G4 | prompt_eval_count C0 / C2; eval_count; done_reason; thinking_chars; seconds per call | |
| | G4 | `ollama ps` (size, processor) at num_ctx 16384, per precision (must be 100% GPU) | |
| | G4 | determinism: `compare_runs.py` exit code for the two runs of each `01_determinism_*` config | |
| | G4 | `ollama show --template` identical for the q8_0 and q4_K_M tags? | |
| | G6 | pilot decision (`runs/rtx5080/pilot/pilot_decision.json`): decision and the checks | |

### Phase B: two GB10 servers, `config/gb10/` (when available)

| Date | Gate | Measurement | Value |
|---|---|---|---|
| | G0 | per server: system (DGX Spark or other GB10), `nvidia-smi`, `free -g`, Ollama version (same pinned version on both) | |
| | G1–G3 | per server: SPG sha256; validate_all.sh; fingerprint.py exit code (exit 2 = images differ from x86) | |
| | G4 | per server and precision: digest, `ollama ps`, seconds per call | |
| | G4 | calibration: `compare_runs.py` exit codes (A vs A, A vs B, and Phase A q4_K_M vs Phase B q4_K_M) | |
| | G6 | pilot decision (`runs/gb10/pilot/pilot_decision.json`) | |
