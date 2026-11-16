# Migration runbook: Ubuntu on WSL2 + NVIDIA RTX 5080 (16 GB) + Ollama + Qwen3-VL-8B + OpenResearch

Written 13 Nov 2026 and updated 14 Nov (two-phase plan) in the Claude cloud workspace, **without access to the
target machines**. Commands marked [source] were taken from the documentation named in `02_evidence_ledger.md`
(E1–E20), read on 13–14 Nov 2026.
Commands marked [tested here] were run in the cloud workspace (Linux, Python 3.13.16, no GPU, no Ollama).
Everything else is a recommendation (INFERENCE) to be confirmed by the gates.

## 0. Two roles for one model

Qwen3-VL-8B can serve as (a) the agent that does the work, through OpenCode inside OpenResearch, and/or
(b) the model under study, through `harness/ollama_backend.py`. Which one is D0 in `03_open_questions.md`.
Steps 1–5 below are needed for either role. Step 6 is for role (a); steps 7–8 are for role (b).

## 1. Windows side

1. Install a current NVIDIA GeForce driver **on Windows only**. "Do not install any Linux display driver in WSL"; installing one overwrites the driver that WSL maps in from Windows [source: NVIDIA CUDA on WSL guide v13.5]. Ollama needs driver 550 or newer, and it lists the RTX 5080 under compute capability 12.0 [source: Ollama GPU docs].
2. Use an Ubuntu WSL2 distribution with glibc 2.35 or newer (check with `ldd --version`). The OpenResearch Linux app needs it [source: OpenResearch README]. The harness pins numpy 2.5.3, which needs Python 3.12 or newer [tested here: uv resolver]. If the distribution's Python is older, uv's documentation describes installing a newer one per project (not tested here).
3. Optional `%UserProfile%\.wslconfig`: WSL2 gets 50% of Windows RAM by default (`memory=`), and `localhostForwarding` defaults to true [source: Microsoft WSL config]. Raise `memory` if Ollama spills to CPU. Apply changes with `wsl --shutdown`.
4. To run Ollama as a service, enable systemd. Put this in `/etc/wsl.conf`, then run `wsl.exe --shutdown` from PowerShell [source: Microsoft WSL config]:
   ```ini
   [boot]
   systemd=true
   ```
5. Recommendation: keep the repository inside the Linux file system (for example `~/research/steer-by-words`), not under `/mnt/c`.

## 2. GPU visible inside WSL (gate G0, part 1)

```bash
nvidia-smi || /usr/lib/wsl/lib/nvidia-smi     # must list the GeForce RTX 5080
```
`nvidia-smi` has a limited feature set on WSL [source: NVIDIA]. A CUDA toolkit is only needed to compile CUDA code, and Ollama ships its own runtime [source: NVIDIA; INFERENCE for Ollama].

## 3. Ollama (gate G0, part 2)

```bash
curl -fsSL https://ollama.com/install.sh | sh          # [source: Ollama Linux docs]
ollama --version                                       # must be >= 0.12.7 for Qwen3-VL [source: Ollama library]
# Record this version. Every later install for this study (and both GB10 servers in Phase B) uses the same one:
#   curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION=<that version> sh      [source: Ollama Linux docs, E17]
systemctl status ollama --no-pager                     # is the service running? (needs systemd)
# if there is no service: run `ollama serve` in a second terminal and leave it open
ollama pull qwen3-vl:8b-instruct-q8_0                  # 9.9 GB, Phase A primary precision (D11)   [source: Ollama tags page]
ollama pull qwen3-vl:8b-instruct-q4_K_M                # 6.2 GB, ablation level
# bf16 (18 GB) is NOT used on the RTX 5080: it exceeds 16 GB VRAM (partial CPU offload). It runs in Phase B (GB10).
ollama show qwen3-vl:8b-instruct-q8_0                  # capabilities must include vision
ollama list                                            # ID column = digest prefix; on 13 Nov the tags page showed
                                                       # q8_0 cc61569a6185, q4_K_M 70e58e37beb1, bf16 6827d8f39c2f
# DO NOT use the plain tag qwen3-vl:8b: on 13 Nov it had the same digest as qwen3-vl:8b-thinking.
```
Facts to keep in mind [source: Ollama FAQ and API spec]:
- The **default context is 4096 tokens**. The experiment backend always sends `num_ctx` (16384 in the configs) and refuses to start without it.
- Memory grows with `OLLAMA_NUM_PARALLEL` × context. Keep `OLLAMA_NUM_PARALLEL=1` (the default) for experiments: batched serving makes an output depend on its batch-mates [L11], which would add flips unrelated to precision. Also set `OLLAMA_MAX_LOADED_MODELS=1` so only one precision is loaded at a time.
- `OLLAMA_KV_CACHE_TYPE` (f16 default, q8_0, q4_0) applies to every model on the server. Changing it changes numerics, so fix it for the whole study (D7).
- Server variables go in `sudo systemctl edit ollama`, as `[Service]` lines like `Environment="OLLAMA_KEEP_ALIVE=30m"`. Logs: `journalctl -e -u ollama` [source: Ollama Linux docs].
- `ollama ps` shows where a loaded model sits. `100% GPU` means fully on the GPU [source: FAQ].
- On the tags page, `qwen3-vl:8b` shares its digest with `8b-thinking`, so it is the Thinking model. The owner chose Instruct (D1), so use only explicit `qwen3-vl:8b-instruct-<precision>` tags, and pin each digest in the config (`expected_digest` accepts the 12-character prefix shown by `ollama list`).
- Before the ablation, diff `ollama show --template` across the q8_0, q4_K_M and bf16 tags. If the templates differ, the precision comparison is confounded; stop and report.

## 4. Repository and data (gate G1)

```bash
mkdir -p ~/research && cd ~/research && unzip steer_by_words_handoff_2026-11-14_v3.zip && cd steer-by-words
sha256sum -c MANIFEST.sha256                           # every file must say OK
git init && git add -A && git commit -m "Handoff from Claude cloud workspace, 13 Nov 2026"
git clone https://github.com/KeLi-SketchX/SketchX-PRIS-Dataset.git data/SketchX-PRIS-Dataset
git -C data/SketchX-PRIS-Dataset checkout 19f3fe7ef86af47804b0d5c189936823244a7d1e
sha256sum "data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson"   # 32e5ef9b...a079a819a
```
Python environment, preferred: install uv (docs.astral.sh/uv), then `uv sync --locked` [tested here]. Prefix
Python commands with `uv run --locked`; under it, `python3` inside scripts is the locked one [tested here].
Fallback: `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`.

## 5. Reproduce before changing anything (gates G2, G3)

```bash
SPG="$(pwd)/data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson"   # absolute: the script cd's
uv run --locked ./harness/validate_all.sh "$SPG"        # ~4 min on the cloud CPU [tested here]
cat harness/logs/validate_all.txt                       # clean deck/perp exit=0; all 6 plants exit=1
git status --short harness/logs                         # must print nothing: logs identical to 8 and 13 Nov
uv run --locked python -I tools/fingerprint.py "data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson"
uv run --locked python -I harness/run_config.py config/selftest_mock_oracle.json   # 97.5% in C0-C3
uv run --locked python -I -m unittest discover -s harness/tests                 # 31 tests, OK (mock only)
uv run --locked python -I tools/dryrun_queue.py config/rtx5080 /tmp/sbw_dryrun   # every step PASS (mock servers)
```
- Fingerprint exit 0: identical data, splits, edits, request text and image.
- Exit 2: only the image differs (Pillow, libjpeg or a font). Record it in `handoff/DECISIONS.md` and continue. The image is still identical across C0–C3.
- Exit 1: stop. It is not the same experiment.

## 6. Role (a): the agent (OpenResearch + OpenCode + Ollama)

- Install OpenResearch: the desktop app (Linux AppImage) or the CLI, `curl -LsSf https://openresearch.sh/install.sh | sh`, then `orx up`, which serves the dashboard at `http://127.0.0.1:4791` [source: OpenResearch README]. WSL is not mentioned in its documentation [E3]. With `localhostForwarding` on, the Windows browser should reach that address (INFERENCE; check it).
- Usage analytics are on by default in release builds. `orx telemetry off` disables them (D10) [source].
- Local models run through OpenCode with Ollama [source: OpenResearch README]. OpenResearch's own guide is `openresearch.sh/docs/agents`, which could not be fetched from the cloud workspace, so follow it on the machine.
- Ollama's OpenCode page says OpenCode needs at least a 64k-token context. It configures `~/.config/opencode/opencode.json` with a provider `ollama` using `@ai-sdk/openai-compatible` and `baseURL` `http://localhost:11434/v1`, or `ollama launch opencode --config` writes the config for you [source: Ollama OpenCode page]. OpenAI-style clients cannot pass `num_ctx`, so set the server default instead: `OLLAMA_CONTEXT_LENGTH=65536` in the service environment [source: FAQ for the variable; INFERENCE that this is the right lever].
- Check VRAM after loading: `ollama ps` should show 100% GPU. If 64k does not fit, try `OLLAMA_KV_CACHE_TYPE=q8_0` or a smaller context. This changes numerics for experiments too, so decide D7 first. Which Instruct tag the agent uses is free: q4_K_M (6.2 GB) leaves more room for a 64k context than q8_0 (INFERENCE; check `ollama ps`). Never run the agent while an experiment batch runs.
- Set the OpenResearch run command once. Every experiment node then differs only in committed `config/experiment.json` (OpenResearch's fixed-run-contract rule [E2]):
  ```bash
  orx project edit <projectId> --run-command 'uv run --locked python -I harness/run_config.py config/experiment.json'
  ```
  For a node: copy the queue config for that step (for example `config/rtx5080/02_pilot_q8_0.json`) to `config/experiment.json` and commit it on the node's branch. Never edit it after the run.

## 7. Role (b): the model under study, Phase A on the RTX 5080 (gate G4)

The queue is `config/rtx5080/`, run in file order; the plan, times and pass conditions are in
`08_plan_to_18Nov.md` §4. One precision at a time; no agent session during a run.

```bash
R="uv run --locked python -I"
$R harness/run_config.py config/rtx5080/00_probe_q8_0.json        # 1 edit x C0,C2; cache off; digest pinned
ollama ps                                                         # while loaded: PROCESSOR must read 100% GPU
$R harness/run_config.py config/rtx5080/00_probe_q4_K_M.json
cat runs/rtx5080/probe/q8_0/cache_ollama/calls_log.jsonl          # tokens, done_reason, thinking_chars, seconds
for p in q8_0 q4_K_M; do                                          # determinism: the same config twice
  $R harness/run_config.py config/rtx5080/01_determinism_$p.json; sleep 2
  $R harness/run_config.py config/rtx5080/01_determinism_$p.json
  $R tools/compare_runs.py $(ls runs/rtx5080/determinism/$p/*.jsonl | tail -2)   # exit 0 = identical
done
```
Record each of these in `handoff/DECISIONS.md` (measurements, not results):
- `prompt_eval_count` for C0 and C2. The backend stops if it is at least 0.9 × num_ctx, which suggests truncation. The prompt is about 12,000 characters for the longest input [H21], but tokens were never measured.
- `done_reason`: `stop` is expected. Anything else (for example a length limit) means num_predict or the format needs a look.
- `thinking_chars` > 0 means the tag returned a separate reasoning channel, unlike SketchAgent's in-text `<thinking>`. Stop and ask.
- Seconds per call and `eval_count`: replace the planning times in `08_plan_to_18Nov.md` with the measured ones.
- `ollama ps`: if q8_0 is not 100% GPU at num_ctx 16384, stop; make new configs with num_ctx 12288 for every precision and phase, record why, and repeat G4.
- Determinism: `compare_runs.py` exit 0 (identical), or exit 2 with the number of differing outputs (the noise floor for flips).
- Look at the raw text. Is it SketchAgent's format? Did it copy the example house? `$R tools/diagnose_outputs.py runs/rtx5080/probe/*/*.jsonl` counts this.

## 8. The pilot and Study 1 (gate G6), only after G0–G5

```bash
# $R and $SPG as defined in sections 5 and 7
$R harness/run_config.py config/rtx5080/02_pilot_q8_0.json                 # 50 feasibility edits x C0,C1
$R tools/pilot_decision.py --spg "$SPG" --out runs/rtx5080/pilot/pilot_decision.json runs/rtx5080/pilot/q8_0/*.jsonl
$R harness/run_config.py config/rtx5080/03_pilot_q4_K_M.json               # descriptive, no decision
# Only if the decision is GO (the configs refuse otherwise):
$R harness/run_config.py config/rtx5080/04_study1_q8_0.json                # confirmatory, 1,440 calls
$R harness/run_config.py config/rtx5080/05_study1_q4_K_M.json              # ablation, 1,440 calls
$R tools/analyze_study1.py --primary q8_0 --out runs/rtx5080/analysis runs/rtx5080/study1/*/*.jsonl
$R tools/diagnose_outputs.py runs/rtx5080/study1/q8_0/*.jsonl              # copied example, parse diagnostics
```
- The floor rule and what each decision means: `08_plan_to_18Nov.md` §3. A no-go is reported to the owner; it is a finding, not a reason to change prompts, rules or thresholds.
- Report every count: parse rate, the four classes, the diagnostics, seconds per call (`calls_log.jsonl`), and the 95% CIs. Read success against the size-matched chance level that `pilot_decision.py` prints (about 9–20% under perp on these edits, depending on object size [H25]), not the single-draw 16% of H14.
- If a run stops part-way (power cut, reboot), rerun the same config: cached calls are reused (cache on) and the new run gets a new tag. Analyse only the complete run: when a directory holds more than one `.jsonl`, pass the complete one by name instead of the `*` pattern (both tools refuse duplicate rows).

## 9. Phase B: the two GB10 servers (when available)

Plan and order: `08_plan_to_18Nov.md` §7. Differences from the RTX 5080 steps:
- The GB10 runs Linux on ARM64 (DGX OS on DGX Spark), not WSL: skip section 1. Confirm the system at G0 (`nvidia-smi`, `free -g`; 128 GB unified memory on DGX Spark [E16]).
- Install the **same pinned Ollama version** on both servers with `OLLAMA_VERSION=<version>` [E17]; Ollama lists the GB10 under compute capability 12.1 [E16]. Set `OLLAMA_NUM_PARALLEL=1` and `OLLAMA_MAX_LOADED_MODELS=1` on both.
- Pull all three tags on both servers: `qwen3-vl:8b-instruct-bf16`, `-q8_0`, `-q4_K_M`.
- Repo at the same commit on both; `uv sync --locked` (the lock includes aarch64 wheels for numpy 2.5.3 and Pillow 12.3.0). Run G2, G3 and `tools/dryrun_queue.py config/gb10 /tmp/sbw_dryrun` on each.
- G3 exit 2 on ARM64 means the canvas bytes differ from x86. Then Phase A and Phase B inputs are not identical, and only within-GB10 comparisons are made [T8].
- The agent can stay on the WSL2 machine and reach the servers over SSH (OpenResearch lists SSH among its compute options [E20]; not tested here) or run on a GB10 (OpenResearch has an ARM64 AppImage [E20]); never during a run.

## 10. Troubleshooting

| Symptom | Likely cause | Action |
|---|---|---|
| `Cannot reach Ollama` | server not running | `systemctl status ollama` or `ollama serve` |
| `does not report the vision capability` | wrong tag | `ollama show <tag>`; pick a vision tag (D1) |
| `Model digest changed` | the tag was updated upstream | stop; ask the user; never mix digests in one study |
| `prompt may have been truncated` | num_ctx too small | raise num_ctx in a **new** config; record it |
| `ollama ps` shows CPU/GPU split | context or KV cache too large for 16 GB | new configs with num_ctx 12288 for every precision and phase (D7); keep the KV cache at f16 |
| `the pilot decision is ... not 'GO'` | the gate refused Study 1 | report the pilot to the owner (`08_plan_to_18Nov.md` §3) |
| `analysis refused: ... not the complete pre-registered set` | a run is incomplete | finish the run; never analyse partial data |
| `analysis refused: inputs differ` | inputs not byte-identical across runs | find why (G3, Pillow, code changes); do not compare those runs |
| fingerprint exit 1 | different data or code | check the SPG sha256 and `git status`; do not continue |
| GPU lost after sleep | driver state | Ollama's Linux advice (reload `nvidia_uvm`) may not apply on WSL. Try `wsl --shutdown` (INFERENCE) |
