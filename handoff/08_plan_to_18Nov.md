# Run plan to Progress 2 (Wed 18 Nov 2026) and the move to the GB10 servers

Status: PLANNED, written 14 Nov 2026 by Claude at the owner's request. **No model has run.** Every time below
is a planning estimate (INFERENCE) until gate G4 measures seconds per call. Claim IDs refer to
`02_evidence_ledger.md`.

## 1. What the owner decided on 14 Nov (words in `DECISIONS.md`)

- **Scoring rule (D2):** perp is primary ("The stricter one seems great for me."). The proposal's rule is reported
  as secondary, re-scored from the same outputs.
- **Progress 2 (D8):** Wednesday 18 Nov 2026. The final talk and report dates are still unknown.
- **Experiment design (D11) and floor rule (D5):** delegated to Claude ("you can design"). The design is in
  `07_precision_ablation.md`. The floor rule is section 3 below and `tools/pilot_decision.py`.
- **Hardware:** two GB10 servers were mentioned, then (01:00): "There is no current GB10 now, just request for
  the task for the experiment running before we move to them." **Reading used:** the GB10s are requested but not
  available. The experiments run now on the RTX 5080 (Phase A); the GB10s add a later phase (Phase B). If this
  reading is wrong, only the choice of queue changes; both queues are ready.

## 2. Two phases

| | Phase A: now, one RTX 5080 16 GB (WSL2) | Phase B: once the two GB10 servers exist |
|---|---|---|
| Role | **Confirmatory Study 1** (H1, H2, manipulation check) and the first precision contrast | Full-precision reference, a three-level precision ablation, a hardware replication |
| Precisions | **q8_0 (primary)**, q4_K_M | bf16 (reference), q8_0, q4_K_M |
| Why | Both should fit fully in 16 GB (6.2 and 9.9 GB of weights [E4], plus the KV cache; G4 checks `ollama ps`); bf16 (18 GB) cannot, so it would run partly on the CPU | bf16 fits in the GB10's 128 GB unified memory [E16], so all three precisions should run fully on the GPU |
| Configs | `config/rtx5080/` (8 files) | `config/gb10/` (17 files; houses split between the two servers) |
| Gate file | `runs/rtx5080/pilot/pilot_decision.json` | `runs/gb10/pilot/pilot_decision.json` |
| Calls | 3,080 (+ 84 for G4) | 4,620 (+ about 130 for G4 and calibration), split over two servers |
| Planning time | **about 5–13 h** of GPU time in total [X6] | **about 16–46 h per server**, the servers in parallel [X6] |

The RTX 5080 is the faster machine for this 8B model: decoding is limited by memory bandwidth, and it has
960 GB/s [E18] against the GB10's 273 GB/s [E16]. The GB10 adds memory capacity, not speed.

## 3. Floor rule for the go/no-go pilot (D5)

Applied by `tools/pilot_decision.py` to the primary pilot only (Phase A: q8_0, `02_pilot_q8_0.json`): the 50
feasibility edits under C0 and C1, scored with perp. Fixed on 14 Nov before any output exists. Do not change it
after seeing pilot outputs.

| Check | Rule | On 50 edits | Why |
|---|---|---|---|
| F1 Format | Parseable output in ≥ 90% of edits, in both C0 and C1 | ≥ 45 | Otherwise the study measures format compliance, not placement |
| F2 Copying | Copies the in-context example house in ≤ 10% of edits, in both inputs | ≤ 5 | An 11B open model copied that example in SketchAgent's tests [L2] |
| F3 Above chance | In C0 **or** C1, successes beat a size-matched random-placement baseline at one-sided exact p < .025 (.05 split over the two inputs) | about 10–16, see below | Below chance there is nothing for names or precision to change |
| Ceiling | C0 success ≥ 80% | ≥ 40 | The proposal's stop rule: names cannot show a gain |

**Decision**, in this order: NO_GO_FORMAT, NO_GO_COPY, NO_GO_CHANCE, STOP_CEILING, else GO. All checks are reported
whatever the decision. Study 1 configs refuse to start unless the gate file says GO.

**The chance baseline.** For each output, a box with the model's own width and height is dropped at 2,000 uniform
positions in the sketch's extent and scored with the same rule; the count under chance is Poisson-binomial
(exact). The bar therefore depends on how large the model draws. On the real feasibility houses under perp
(MOCK-ONLY computations, 14 Nov) [H25]:

| Drawn object (cells) | Expected chance | Successes needed (p < .025) |
|---|---|---|
| 3 × 3 | 9.3% (4.7 of 50) | 10 |
| 6 × 6 | 11.8% | 11 |
| 10 × 10 | 15.2% | 14 |
| 15 × 15 | 19.7% | 16 |

This replaces the "16% chance" quoted on 13 Nov. That figure (H14) was one random draw of 3 × 3 marks; averaged
over 2,000 draws per edit the same marks pass 9.5% [H25]. The oracle's target boxes are 1–6 cells wide.

**Mock checks of the tool on the real houses** (MOCK-ONLY) [H26]: name follower → GO (C0 4/50, C1 47/50); random marks →
NO_GO_CHANCE (C0 8/50, p = .08); oracle → STOP_CEILING (47/50); garbage → NO_GO_FORMAT. Unit tests add a copier
→ NO_GO_COPY and three INVALID cases (incomplete pilot, wrong rule, hand-edited output).

**If the pilot is not GO**, stop and report it to the owner; it is a finding about this model and setup, not a
reason to change prompts, rules or thresholds. Options are the owner's to choose: present the no-go at
Progress 2; or, once the GB10s arrive, a larger Qwen3-VL Instruct model as a capacity check (a new,
pre-registered arm that needs the owner's approval). STOP_CEILING follows the proposal: stop Study 1 as designed.

## 4. Phase A queue (RTX 5080), in order

Commands are in `04_migration_runbook.md`. One precision at a time; no agent session on the GPU during a run
(D0). Planning times assume 1,000 output tokens per call (range for 500–1,500 in brackets) [X6].

| Step | Config(s) | Calls | Time | Pass condition |
|---|---|---|---|---|
| G0–G3 setup | runbook | 0 | hours of setup | as in START_HERE §4 |
| Dry run | `tools/dryrun_queue.py config/rtx5080 <tmp>` | mock | < 1 min | every step PASS |
| G4 probes | `00_probe_q8_0`, `00_probe_q4_K_M` | 4 | minutes | digest matches; `ollama ps` 100% GPU; thinking_chars 0; done_reason recorded |
| G4 determinism | `01_determinism_*`, each run **twice** | 80 | 30.6 min (measured, G4, GB10: q8_0 18.9 + q4_K_M 11.7; plan was ~15 min) | `compare_runs.py` exit 0; exit 2 → record the flip count as a noise floor and continue |
| Pilot (gate) | `02_pilot_q8_0` → `pilot_decision.py` | 100 | ~47 min (measured, G4: 100 × 28.2 s mean/call, q8_0 on GB10; plan was ~20 min) | the decision file is written; GO lets Study 1 start |
| Pilot (descriptive) | `03_pilot_q4_K_M` | 100 | ~28 min (measured, G4: 100 × 17.0 s mean/call, q4_K_M on GB10; plan was ~15 min) | none (descriptive) |
| Study 1, confirmatory | `04_study1_q8_0` | 1,440 | ~11.3 h (measured, G4: 1,440 × 28.2 s mean/call on GB10, shared with vLLM; plan was 5.1 h on the RTX 5080) | 1,440 rows; no truncation stop |
| Study 1, ablation | `05_study1_q4_K_M` | 1,440 | ~6.8 h (measured, G4: 1,440 × 17.0 s mean/call on GB10; plan was 3.6 h) | 1,440 rows |
| Analysis | `analyze_study1.py --primary q8_0` | 0 | ~1 min | analysis.json and analysis.md written |

If q8_0 at num_ctx 16384 is not 100% on the GPU at G4, make new configs with num_ctx 12288 for **every**
precision and phase before the pilot (prompt ≈ 4–5k tokens plus at most 3,000 output tokens), and record why
in `DECISIONS.md`. If it still spills, stop and ask the owner.

Note (16 Nov): the owner moved Phase A to the GB10 host `spark-9752` (`DECISIONS.md`, 2026-11-16). The
"measured, G4" times above are per-call means from the G4 determinism runs (C0 and C2 feasibility edits, 40 calls
per precision) times the call count; C1/C3 inputs and test edits may differ.

## 5. Day plan to 18 Nov (JST)

| Day | Work | Output |
|---|---|---|
| Sat 14 Nov | G0–G3 on the RTX 5080: pinned Ollama install, pull the two Instruct tags, repo, SPG, `uv sync`, `validate_all.sh`, fingerprints, 31 unit tests, both dry runs | gate records in `DECISIONS.md` |
| Sun 15 Nov | G4 probes and determinism; pilot q8_0 → decision; if GO, start Study 1 q8_0 (overnight); pilot q4_K_M | pilot decision file |
| Mon 16 Nov | Study 1 q4_K_M; analysis | `analysis.md` |
| Tue 17 Nov | **Cut-off 12:00.** Only complete runs are analysed. Slides; check every number against `analysis.json` | Progress 2 deck (owner uploads it) |
| Wed 18 Nov | Progress 2 | |

Incomplete runs at the cut-off are shown as counts only, labelled "in progress", with no p-values (no interim
tests). The 360-edit size is fixed in advance and never changes with the results.

## 6. Progress 2 (18 Nov): what to show and what not to claim

- **Show:** the design changes since the approval (no commercial model; precision ablation; two phases; perp
  primary; floor rule); the pilot decision with its numbers; if complete, H1, H2 and the manipulation check at
  q8_0 with 95% CIs, and the q4_K_M contrast with flip rates (DR, NDR); limitations (one model; automatic rule
  without human raters; bf16 not run yet).
- **Do not claim:** anything about bf16 (not run), "VLMs" in general, "understanding" or "graph reasoning"
  (C2 sends a text list of relations); do not present mock numbers or interim tests as results.

## 7. Phase B (two GB10 servers), when they arrive

1. **Each server:** G0–G4 with the ARM64 Ollama package, the **same pinned Ollama version** on both
   (`OLLAMA_VERSION=<x.y.z>` in the install command [E17]), `OLLAMA_NUM_PARALLEL=1`, `OLLAMA_MAX_LOADED_MODELS=1`,
   nothing else using the GPU. Repo at the same commit; `uv sync --locked` (the lock has aarch64 wheels for numpy
   and Pillow); fingerprints (G3).
2. **Dry run:** `tools/dryrun_queue.py config/gb10 <tmp>`.
3. **Calibration:** `01_calib_bf16` and `01_calib_q4_K_M` twice on server A and once on server B; compare with
   `compare_runs.py`. Also compare `runs/gb10/calib/q4_K_M` with Phase A's `runs/rtx5080/determinism/q4_K_M`
   (same edits, inputs and tag): a cross-hardware check. Exit 1 from the cross-hardware comparison means the
   images differ between x86 and ARM64 (see G3); then compare within the GB10s only.
4. **Gate pilot:** `02_pilot_bf16_shard0` on server A and `_shard1` on server B; copy shard 1's run directory to
   server A; `pilot_decision.py` on both shards; copy the decision file to the same path on server B.
5. **Queue per server:** `03_pilot_*` (descriptive), then `04_study1_bf16`, `05_study1_q8_0`, `06_study1_q4_K_M`
   for its shard. Each house stays on one server for every precision and input, so the server is a block and
   every precision contrast is within a server.
6. **Analysis:** `analyze_study1.py --primary bf16` with all six shards (within-GB10 ablation; its H1/H2 tables are
   a robustness check, not the confirmatory test). Cross-hardware: `--primary q8_0@rtx5080` with
   `q8_0@rtx5080=<Phase A run>` and `q8_0@gb10=<both Phase B shards>`.

**Do not raise `OLLAMA_NUM_PARALLEL` to save time.** Batched serving makes an output depend on its batch-mates:
GPU kernels are not batch-invariant, and in a busy server "the load (and thus batch-size) nondeterministically
varies" [L11]. That would add flips unrelated to precision.
