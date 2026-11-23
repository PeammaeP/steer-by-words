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
| 2026-11-23 | D8 update: final deadline | Owner: "25 Nov date is the deadline". The final presentation is due **Wednesday 25 Nov 2026**. Results are frozen at the five completed experiments; no new runs before the deadline. The report date (planned 2 Dec) is not confirmed. | Claude |
| 2026-11-14 | D11 | "You can design the experiment plan and what are the expected findings based on the research because I have 1 NVIDIA GB10 in two servers (2 in total but separate the server)". Then, at 01:00: "There is no current GB10 now, just request for the task for the experiment running before we move to them." **Delegated to Claude.** Reading used: the GB10s are requested but not available; experiments run first on the RTX 5080. Design (`07_precision_ablation.md`, `08_plan_to_18Nov.md`): Phase A on the RTX 5080 with **q8_0 primary** (confirmatory Study 1) and q4_K_M; Phase B on the two GB10s with bf16 as the full-precision reference plus q8_0 and q4_K_M, houses split between the servers. The owner may override it before the pilot. | Claude |
| 2026-11-14 | D5 | "I don't know at all, you can design and summarize to me". **Delegated to Claude.** Floor rule: parse ≥ 90% and copied example ≤ 10% in C0 and C1; C0 or C1 beats a size-matched random-placement baseline (one-sided exact p < .025); ceiling C0 ≥ 80% stops (proposal). Implemented in `tools/pilot_decision.py`; summary in `08_plan_to_18Nov.md` §3. | Claude |
| 2026-11-14 | D4, D6, D7 | Covered by the delegated design (D11), not asked separately: greedy decoding (temperature 0, top_k 1) is primary; copied-example outputs are scored as they fall and reported as a diagnostic; num_ctx 16384, KV cache f16, one request at a time (`OLLAMA_NUM_PARALLEL=1`), 100% GPU. The owner may override them before the pilot. | Claude |
| 2026-11-14 | D3 (default) | Not decided by the owner (13 Nov: "I don't know which neither houses to exclude"). **Default used:** no house is excluded; a sensitivity analysis without the oracle-failure edits is pre-registered (`tools/analyze_study1.py`). The owner may override it before Study 1 starts. | Claude |
| 2026-11-16 | Hardware (Phase A) | After the G0 failure of 16 Nov: "1) You can run via the GB10 2) When running in parallel with other scheduled work, do not interrupt or cancel them 3) Running the experiments now whether the GPU is busy or not". **Reading used (Claude):** run the Phase A queue as committed (`config/rtx5080/`, unedited; outputs stay under `runs/rtx5080/`) on this GB10 host (`spark-9752`, DGX Spark, aarch64), alongside the vLLM/Ray work already on the GPU, never stopping it. The "RTX 5080" in those config names and paths therefore means "Phase A queue", not the hardware. The "nothing else on the GPU" condition of G0 is waived by the owner; `OLLAMA_NUM_PARALLEL=1` still holds inside our server. No sudo on this host, so Ollama runs as a user process. Consequence: the Phase B cross-hardware check (RTX 5080 vs GB10) is no longer available from these runs. | Claude |
| 2026-11-19 | Stage 2 plan | Owner's answers to the four questions in the plan: "1) Yes 2) Yes 3) Raise it 4) Yes". Reading used: (1) run the Stage 1 graph check on SPG houses first; (2) Study 2 gives SketchyScene objects as boxes (no vectorization); (3) the output limit for new runs is raised from 3,000 to 4,096 tokens (Study 1 configs unchanged); (4) Study 2 runs at q8_0 only. Pre-registration: `10_plan_stage2.md`. | Claude |
| 2026-11-19 | Study 1 relation flaw (recorded, not changed) | `build.relation()` checks "a's centre in b" before "b's centre in a"; with pair order roof, body, window, door this writes "body inside door" when each box holds the other's centre. 25 of 60 test houses have at least one such statement in C2 (24 of 25 from mutual containment). Post hoc, descriptive only: in the 35 clean houses C2-C1 = -1.9 pts at q8_0. Study 1 stays as pre-registered; this is a reported limitation; the corrected rule is used from Stage 1 on (`harness/graph_inputs.py`). | Claude |
| 2026-11-19 | Study 2 design (delegated, D11) | Owner, leaving the computer: "You can run for the long-horizon tasks about the experiment". Design choices below the approved plan, made by Claude before any Study 2 output (`11_prereg_study2.md`): all three SketchyScene splits pooled (only 105 test-split scenes met the full rule; 1,079 pooled), "people" shown as "person", eligibility and room thresholds, pilot 50 edits (S0/S1), test 400 edits (2 unique + 2 repeated per scene), H3 by within-scene permutation. The owner may override them before the pilot; nothing changes after it. | Claude |
| 2026-11-20 | Stage 3 visual graph | Asked whether to add a pre-registered arm with the graph drawn on the image (Graph-of-Mark style), the owner answered: "Yes and you can go for it." Design in `13_prereg_visualgraph.md` (V0 drawn nodes, V1 + true edges, V2 + inverted edges; the same 360 SPG test edits; q8_0, 4,096 tokens); it runs after Study 2 finishes. | Claude |
| 2026-11-20 | Observation, relation rule (no change) | The corrected rule writes "A inside B" when A's centre lies in B's box. For overlapping objects this can make a larger box "inside" a smaller one: Study 2 test graphs have 13 of 457 "inside" edges with the subject's box larger (e.g. train:3963 "road#1 inside car#1": the road's centre lies on the car); Stage 1 has 1 of 129. These edges are true under the pre-registered rule and pass the validator. Study 2 is running and its design is not changed; the observation is a limitation of the geometric rule, to be reported. | Claude |
| 2026-11-22 | Stage 4 lean graph | Asked whether to pre-register and run the lean-graph experiment proposed in `16_review_and_proposed_experiment.md` §5 (and to add the scoring comment to the limitations slide and fix two references), the owner answered: "Yes". Design in `17_prereg_leangraph.md`: S1, L1 (lean true edges), L2 (inverted), L3 (length control) on the 400 Study 2 test edits; q8_0, 4,096 tokens. Design choices below the approved proposal, made by Claude before any output: S1 is run again inside the run (1,600 calls, not 1,200) so all contrasts are within one run; lean-edge rule by anchor kind; L3 keeps S2's pairs with the predicate "and". | Claude |
| 2026-11-21 | D9 (final) | Owner, 21 Nov: "We don't need the 'The human rater' because professor told me that does not have necessary doing this things." **No human rater check** will be run. The perp rule (fixed m = 0, k = 1; pre-registered sensitivity grid) is the study's evaluation metric. Rater validation is removed from the next steps; reports state that success is decided by this automatic rule. | Claude |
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
| 2026-11-16 12:40 JST | G1 (data part) | `git clone` SPG, `checkout 19f3fe7ef86af47804b0d5c189936823244a7d1e`, `sha256sum "Perceptual Grouping/house.ndjson"` (host `spark-9752`, see G0 row) | `32e5ef9b29590175cee6df16a089a0b0b9c2c4e1429e5bd7a5202c3a079a819a`, HEAD `19f3fe7e…`: **PASS** (matches). Data not committed. |
| 2026-11-16 12:41 JST | G0 | `nvidia-smi`; `/proc/version`; `/etc/dgx-release`; `command -v ollama`; `systemctl status ollama` | **FAIL.** (1) GPU is `NVIDIA GB10` (driver 580.142, CUDA 13.0), host `NVIDIA DGX Spark` (DGX OS 7.2.3), Ubuntu 24.04.4 native on aarch64, kernel 6.17.0-1014-nvidia; **not** an RTX 5080, **not** WSL2 (`/usr/lib/wsl/lib/nvidia-smi` absent). (2) Ollama is **not installed** (no binary, no `ollama.service`). (3) The GPU is **not free**: `nvidia-smi` lists `VLLM::EngineCore` using 21,963 MiB (Docker container `nvcr.io/nvidia/vllm:26.02-py3`, up 7 days) and a `ray-worker-spark-9752` container is running. Queue stopped at G0; nothing was installed, pulled or run on the GPU. Recorded by Claude (OpenResearch agent). |
| 2026-11-16 13:30 JST | G0 (re-run on GB10, owner decision of 16 Nov) | GPU; Ollama install and version; server env; tags; `ollama show`; templates | GPU `NVIDIA GB10` (Ollama: CUDA compute 12.1, iGPU, total 119.7 GiB, available 88.6 GiB at start), shared with a running vLLM container (21,963 MiB) and a Ray worker (left running, per owner). No sudo: Ollama **0.40.16** (pinned; GitHub release of 9 Nov 2026, `ollama-linux-arm64.tar.zst` sha256 `e45b8e6d…dcbc224` matches the release's `sha256sum.txt`) installed in `~/.local/opt/ollama-0.40.16`, run as a user process in tmux session `sbw-ollama` (`~/sbw-ollama/serve.sh`): `OLLAMA_HOST=127.0.0.1:11434`, `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_MAX_LOADED_MODELS=1`, `OLLAMA_MODELS=~/sbw-ollama/models` (private store), flash attention off, KV cache type default (f16). `ollama list`: `qwen3-vl:8b-instruct-q8_0` ID `cc61569a6185` (9.9 GB), `qwen3-vl:8b-instruct-q4_K_M` ID `70e58e37beb1` (6.2 GB): both match the pinned prefixes. `ollama show`: capabilities completion, vision, tools (no `thinking`) for both; renderer/parser `qwen3-vl-instruct`. `ollama show --template`: identical for both tags (sha256 `b507b9c2…`). **PASS** (GPU-free condition waived by the owner). |
| 2026-11-16 13:30 JST | G1 | `uv sync --locked` (uv 0.12.23) | exit 0; Python 3.14.8, numpy 2.5.3, Pillow 12.3.0. **PASS** |
| 2026-11-16 13:32 JST | G2 | `uv run --locked ./harness/validate_all.sh "$SPG"`; `git status --short harness/logs` | script exit 0 (92 s); clean deck exit=0, clean perp exit=0; all 6 plants exit=1 (flip_left, no_yflip, c3_identity, c0_leak, c3_moves_points, classify_any_part); `git status --short harness/logs` empty. **PASS** |
| 2026-11-16 13:32 JST | G3 | `tools/fingerprint.py "$SPG"` | exit 0 ("all fingerprints match"), on aarch64/glibc 2.39/Python 3.14.8 vs reference x86_64/Python 3.13.16. **PASS** |
| 2026-11-16 13:33 JST | G3b | unit tests; `tools/dryrun_queue.py config/rtx5080 /tmp/sbw_dryrun` | `Ran 31 tests` OK; dry run: all 6 steps PASS, exit 0 (mock servers; not results). **PASS** |
| 2026-11-16 13:34 JST | G4 probes | `00_probe_q8_0`, `00_probe_q4_K_M` (1 feasibility edit × C0, C2; cache off), `calls_log.jsonl` | Both exit 0; digest check passed (full digests `cc61569a61859d58…` and `70e58e37beb15464…`). q8_0: prompt_eval_count C0 5,884 / C2 5,904; eval_count 340 / 232; done_reason stop / stop; thinking_chars 0 / 0; 49.6 s (incl. 20.7 s load) / 10.4 s. q4_K_M: prompt_eval_count 5,884 / 5,904; eval_count 385 / 267; done_reason stop / stop; thinking_chars 0 / 0; 27.0 s (incl. 3.6 s load) / 8.1 s. `diagnose_outputs.py` on the probes: 0 dropped repeats of the input, outputs parse. Probe outcomes are not results. **PASS** |
| 2026-11-16 13:34–14:10 JST | G4 `ollama ps` | sampled during the probes and after each determinism run | q8_0: `11 GB  100% GPU  16384`; q4_K_M: `7.9 GB  100% GPU  16384` (runner llamacpp). `nvidia-smi` during q8_0: llama-server 12,308 MiB beside vLLM 21,963 MiB, GPU util 96%. **PASS** |
| 2026-11-16 13:39–14:10 JST | G4 determinism | `01_determinism_*` run twice each (10 feasibility edits × C0, C2 = 20 calls/run, cache off); `tools/compare_runs.py` on the two runs | q8_0: **exit 2**: raw_differs 8/20, class_differs 0, success_flips 0. q4_K_M: **exit 2**: raw_differs 6/20, class_differs 2, success_flips 2. Recorded as the noise floor (same inputs; GPU shared with vLLM). Over the 40 calls per precision: q8_0 mean 28.2 s/call (median 17.0, 9.7–124.0), eval_count mean 666 (median 390, max 3,000), done_reason stop 36 / **length 4**, thinking_chars max 0, warm decode median 23.3 tok/s; q4_K_M mean 17.0 s/call (median 13.2, 6.7–84.4), eval_count mean 578 (median 425, max 3,000), done_reason stop 38 / **length 2**, thinking_chars 0, 33.8 tok/s. prompt_eval_count C0 5,884–6,084, C2 5,904–6,097 (≤ 0.37 × num_ctx). `length` = num_predict 3,000 reached; kept as is (config fixed; those outputs are scored as they fall). Wall time: q8_0 pair 18.9 min, q4_K_M pair 11.7 min. **PASS** (no stop condition). |
| 2026-11-16 14:48 JST | G6 | `02_pilot_q8_0` (50 feasibility edits × C0, C1; 100 calls, 05:10:23–05:48:21 UTC, 37.9 min ≈ 22.7 s/call) → `pilot_decision.py` → `runs/rtx5080/pilot/pilot_decision.json` (input sha256 `83f8f8a1…`) | **Decision: GO** (rule perp, digest `cc61569a…`). C0: success 11/50 (22%, 95% CI 12–36%), parse 48/50, copied example 0/50, size-matched chance 5.95/50, p = 0.0251 (needed ≥ 12) → C0 alone is **not** above chance at α = .025. C1: success 20/50 (40%, 95% CI 26–55%), parse 49/50, copied 0/50, chance 6.01/50, p = 1.0e-7. Checks: F1_format True, F2_copy True, F3_above_chance True (via C1), ceiling hit False. Pilot is a gate, not a test of H1. |

### Stage 1 graph check (SPG houses), `config/stage1_graph/`

| Date | Gate | Measurement | Value |
|---|---|---|---|
| 2026-11-19 12:30 JST | Pre-run checks | unit tests; `validate_all.sh`; mock dry run | 38/38 OK; clean 0/0, plants 6/6 = 1, logs unchanged; dry run 12 edits PASS, GN/GE/GR input hashes differ for 12/12 edits |
| 2026-11-19 12:30 JST | Probe | `01_probe_q8_0.json` (1 test edit x GN/GE/GR, cache off, num_predict 4096) | exit 0, digest check passed; prompt_eval_count GN 6,074 / GE 6,132 / GR 6,132; eval_count 578 / 445 / 409; done_reason stop x3; thinking_chars 0; 30.9 / 19.0 / 17.5 s; `ollama ps` 11 GB 100% GPU 16384. Not a result. **PASS** |

### Study 2 data (SketchyScene-7k), measurements before any design is fixed

| Date | Item | Measurement | Value |
|---|---|---|---|
| 2026-11-19 13:35 JST | Fetch | archive sha256; file counts | `a2f76f7c…540b`, 786,718,895 bytes; train 5,617 / val 535 / test 1,113 scenes (matches the README) |
| 2026-11-19 13:45 JST | Class mapping | instance boxes drawn with names on test scenes 1 and 2 | names match the drawings (grass, bottle, grape, flower; picnic rug, dog, people, …) |
| 2026-11-19 13:50 JST | Selection counts (test split) | objects per scene; planned rule "4–12 objects, ≥ 1 repeated category" | median 18 objects (min 6, max 43); 156 scenes with 4–12 objects, **152** with a repeated category (enough for 50 pilot + 100 test, with no spare). Most repeated: grass 70, cloud 55, people 48, tree 44, house 28 scenes. Data facts, not results; the rule is fixed in Study 2's own pre-registration. |

### Study 2 gates (SketchyScene), `config/study2/`

| Date | Gate | Measurement | Value |
|---|---|---|---|
| 2026-11-19 22:03 JST | Probe | `02_probe_q8_0.json` (1 pilot edit x S0-S4, cache off, num_predict 4096) | exit 0, digest check passed; prompt_eval_count S0 5,700 / S1 5,701 / S2 5,913 / S3 5,701 / S4 5,913; eval_count 297 / 633 / 354 / 432 / 620; done_reason stop x5; thinking_chars 0. Not a result. **PASS** |
| 2026-11-19 23:40 JST | G6 pilot | `03_pilot_q8_0.json` (50 pilot edits x S0/S1; 100 calls, 13:03-14:39 UTC) -> `tools/pilot_decision_scenes.py` -> `runs/study2/pilot/pilot_decision.json` | **Decision: GO.** S0 17/50 (34%, CI 21-49%), parse 49/50, copied 0, size-matched chance 7.0 (p = .0002, needed >= 13); S1 20/50 (40%, CI 26-55%), parse 47/50, copied 0, chance 6.4 (p < .0001, needed >= 12). F1, F2, F3 True; ceiling not hit. The pilot is a gate, not a test. Study 2 started automatically at 14:39:52 UTC. |

### Stage 3 gates (visual graph), `config/stage3_visual/`

| Date | Gate | Measurement | Value |
|---|---|---|---|
| 2026-11-21 00:53 JST | Probe | `01_probe_q8_0.json` (1 test edit x V0/V1/V2, cache off, num_predict 4096) | exit 0, digest check passed; prompt_eval_count 5,994 for all three (identical text, same image size); eval_count 666 / 414 / 461; done_reason stop x3; thinking_chars 0. Not a result. **PASS**. Full run started 15:53 UTC. |
| 2026-11-22 09:56 JST | Probe (Stage 4) | `config/stage4_lean/01_probe_q8_0.json` (1 test edit x S1/L1/L2/L3, cache off, num_predict 4096) | exit 0, digest check passed; prompt_eval_count S1 5,860 / L1 6,025 / L2 6,025 / L3 6,744; eval_count 284 / 700 / 409 / 263; done_reason stop x4; thinking_chars 0. Not a result. **PASS**. Full run started 00:56 UTC. |
| 2026-11-23 12:50 JST | Stage 4 analysis | `tools/analyze_lean.py` once on the complete run (1,600 / 1,600 rows, exit 0, ended 14:26 UTC 22 Nov) | H-L1 +4.0 pp, Holm p = .68; H-L2 +2.5, Holm .68; H-L3 -4.8, Holm .25: **none supported**. Observation: identical S1 inputs re-run gave a different success outcome on 84 / 400 edits (21.0%); earlier flip-rate readings corrected in reports 09, 12, 14, 15. Report: `18_results_stage4.md`. |

### Phase B: two GB10 servers, `config/gb10/` (when available)

| Date | Gate | Measurement | Value |
|---|---|---|---|
| | G0 | per server: system (DGX Spark or other GB10), `nvidia-smi`, `free -g`, Ollama version (same pinned version on both) | |
| | G1–G3 | per server: SPG sha256; validate_all.sh; fingerprint.py exit code (exit 2 = images differ from x86) | |
| | G4 | per server and precision: digest, `ollama ps`, seconds per call | |
| | G4 | calibration: `compare_runs.py` exit codes (A vs A, A vs B, and Phase A q4_K_M vs Phase B q4_K_M) | |
| | G6 | pilot decision (`runs/gb10/pilot/pilot_decision.json`) | |
