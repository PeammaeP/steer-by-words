# Phase A results: stopped at gate G0 (16 Nov 2026)

Written 16 Nov 2026, 12:45 JST, by Claude (OpenResearch agent) running unattended on host `spark-9752`.
Status words as in `02_evidence_ledger.md`.

## 1. Direct answer

**There are still no model results.** The Phase A queue stopped at gate G0, before any model call. (VERIFIED)

The machine this agent was given is **not** the Phase A machine. It is an NVIDIA DGX Spark (GB10, aarch64,
native Ubuntu), not an RTX 5080 under WSL2. Ollama is not installed, and another workload (a vLLM server) is
using about 22 GB of the GPU. Each of these alone fails G0 under the brief's stop rule ("any gate failing"). So H1,
H2, the manipulation check and the q4_K_M vs q8_0 ablation were **not run**. Nothing here supports or contradicts
any hypothesis.

The only step that ran is Step 1 (the dataset). It passed.

## 2. Evidence

All values come from commands run on 16 Nov 2026 and are recorded in `handoff/DECISIONS.md` (Phase A table,
rows dated 2026-11-16).

| Step / gate | What was checked | Measured | Outcome |
|---|---|---|---|
| Step 1 (G1 data) | `git -C data/SketchX-PRIS-Dataset rev-parse HEAD`; `sha256sum "…/Perceptual Grouping/house.ndjson"` | HEAD `19f3fe7ef86af47804b0d5c189936823244a7d1e`; sha256 `32e5ef9b29590175cee6df16a089a0b0b9c2c4e1429e5bd7a5202c3a079a819a` | **PASS** (matches `data/README.md`) |
| G0, GPU | `nvidia-smi`; `nvidia-smi -L` | `NVIDIA GB10`, driver 580.142, CUDA 13.0; memory usage "Not Supported" (unified memory) | **FAIL**: not the RTX 5080 |
| G0, platform | `/proc/version`, `/etc/os-release`, `/etc/dgx-release`, `free -g` | Ubuntu 24.04.4 LTS, kernel 6.17.0-1014-nvidia, aarch64; `DGX_NAME="DGX Spark"`, DGX OS 7.2.3; 119 GiB RAM; no `/usr/lib/wsl/lib/nvidia-smi` | Not WSL2 / x86 as `04_migration_runbook.md` assumes |
| G0, Ollama | `command -v ollama`; `systemctl status ollama` | no binary; `Unit ollama.service could not be found.` | **FAIL**: no Ollama version to record |
| G0, GPU free (rule 5) | `nvidia-smi` process list; `docker ps` | `VLLM::EngineCore` at 21,963 MiB (container `nvcr.io/nvidia/vllm:26.02-py3`, up 7 days); container `ray-worker-spark-9752` up 3 weeks | **FAIL**: "Nothing else on the GPU" does not hold |
| G1 (uv sync), G2, G3, G4 | — | not run (queue stopped at G0) | — |
| G6 pilot, Study 1, analysis | — | not run; `runs/` does not exist | — |

**Pre-registered expectations (`07_precision_ablation.md` §6):** all eight are **untested**. None is confirmed or
contradicted.

## 3. What I did not do, and why

- **I did not install Ollama, restart services or pull models.** Installing a system service on a machine that is
  already serving other GPU work needs root. The brief also assumes a different machine.
- **I did not stop the vLLM or Ray containers.** They are someone else's workloads (one has run for 3 weeks).
- **I did not run the `config/gb10/` (Phase B) queue,** even though this host is a GB10. The brief asked for Phase A.
  Phase B needs two servers with the same pinned Ollama version and an idle GPU (`08_plan_to_18Nov.md` §7), and the
  choice of queue is the owner's (`08_plan_to_18Nov.md` §1: "only the choice of queue changes").
- **I did not run `config/rtx5080/` here.** It would put GB10/aarch64 outputs under `runs/rtx5080/`. That would
  mislabel the hardware and could confound the later cross-hardware check (§7 step 3).
- **I did not run G1–G3 (uv sync, `validate_all.sh`, fingerprints, unit tests, dry run).** They do not need the GPU,
  but the stop rule says to stop at the first failing gate. They are cheap to run next (see §6).

## 4. Conflicts between the brief and the repository (noted as instructed)

1. The brief says "You are in the repository root (steer-by-words/) inside Ubuntu WSL2 on a PC with one RTX 5080".
   In fact, this session's working directory was an empty OpenResearch worktree (one commit, "Initialize
   OpenResearch project", no project files). The project was found at `/home/admin/steer-by-words` (branch `main`,
   commit `1b57f84 Handoff v3 (14 Nov)`, remote `PeammaeP/steer-by-words`). All work and commits are in that
   directory. Nothing was pushed.
2. The hardware is a GB10, not an RTX 5080 (§2).
3. `MANIFEST.sha256` lists the 14 Nov hashes of `handoff/CHANGELOG.md` and `handoff/DECISIONS.md`. Both files
   now hold new entries, as the brief requires, so `sha256sum -c MANIFEST.sha256` will report them as changed. This
   is expected and is not a fault in the package.

## 5. Caveats and confidence

- The G0 failure is **VERIFIED**. The commands and their output are quoted above. Confidence: high.
- It is **INFERENCE** that this host is one of the two GB10 servers the owner mentioned (D11). It is a DGX Spark,
  but nothing on it names the project.
- Time to the cut-off: at 12:45 JST on Mon 16 Nov, about 23 h remain before Tue 17 Nov 12:00 JST. The plan
  estimates Phase A at about 5–13 h of GPU time (INFERENCE, `08_plan_to_18Nov.md` §2; not measured, because G4 did
  not run). A complete q8_0 Study 1 by the cut-off is still possible only if the RTX 5080 run starts soon.

## 6. Decisions for Peam (none taken here)

1. **Where should Phase A run?** (a) On the RTX 5080 PC as planned: start this same brief there. Step 1 is
   machine-independent and quick to repeat. (b) On this GB10: that is a change of design (Phase B hardware, one
   server only, `config/gb10/` or new configs). It needs your decision and a `DECISIONS.md` entry.
2. **If this GB10 is to be used:** may Ollama be installed (needs sudo), and may the vLLM container be stopped (or
   should runs wait until the GPU is free)? Who else uses this machine?
3. **Should G1–G3 run here now** (no GPU needed) as an aarch64 readiness check for Phase B? A fingerprint exit 2
   (image only) would be expected information, not a failure (`04_migration_runbook.md` §5).

## 7. What to show on 18 Nov (if nothing else runs before the cut-off)

- The design since approval: Qwen3-VL-8B **Instruct** only; perp primary; the floor rule with its size-matched
  chance baseline; the two-phase precision ablation. All of these were fixed before any output.
- Status, stated plainly: **no model results yet**. The dataset is fetched and verified (sha256 match). The first
  run attempt stopped at the environment gate because the machine was wrong, Ollama was missing and the GPU was busy.
- The ready-to-run queue: 8 Phase A configs (3,080 calls + 84 G4 calls) and the gate that blocks Study 1 without a
  pilot GO. Say that the harness was checked against mock servers only.
- Next steps and their dates, once the hardware question (§6.1) is answered.
- Do not show mock numbers as results, and make no claims about bf16, "VLMs" or "understanding".
