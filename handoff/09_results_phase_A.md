# Phase A results: Study 1 on Qwen3-VL-8B-Instruct (q8_0 confirmatory, q4_K_M ablation)

Written 17 Nov 2026, 13:50 JST, by Claude (OpenResearch agent). Status words as in `02_evidence_ledger.md`.
Every number below is copied from the file named next to it. All run files are under `runs/rtx5080/` (not committed).

> Hardware note: the queue named `rtx5080` ran on an **NVIDIA GB10 (DGX Spark, aarch64)** host, `spark-9752`,
> by the owner's decision of 16 Nov ("You can run via the GB10"). The configs were not edited. The GPU was shared
> with another user's vLLM server throughout, as the owner allowed. See §4 and `DECISIONS.md`.

## 1. Direct answer

For Qwen3-VL-8B-Instruct (q8_0, served by Ollama 0.40.16), on 360 template edits of 60 SPG houses scored with
the perp rule:

- **H1 is supported.** Part names (C1) raised edit success from 26.7% to 37.5% compared with neutral tags (C0):
  **+10.8 points (95% CI 5.0 to 16.4), Holm p = .00026.** The gain comes with fewer wrong-part errors. (VERIFIED)
- **H2 is not supported.** Adding the relations list (C2) did not improve on names alone: **−2.8 points (95% CI
  −8.3 to 2.8), Holm p = .34.** The estimate is null, and slightly negative. (VERIFIED)
- **The manipulation check passes.** Shuffled names (C3) scored 25.3%, 12.2 points below C1 (95% CI 7.2 to 17.2,
  p = 2.2e−6). So the model uses the names, not just the presence of words. (VERIFIED)
- **Precision ablation (surprise):** q4_K_M did **not** do worse. Pooled over C0–C3 it scored **3.3 points higher**
  than q8_0 (95% CI 0.2 to 6.4, sign-flip p = .041). That fails the ±5-point equivalence test, but only because the
  90% CI's upper bound is 5.9. About a quarter of edits flipped between precisions (DR 25.8%). Every `no_output`
  failure is an output that hit the 3,000-token limit, and q8_0 hit that limit more than twice as often (111 vs 50
  calls). This suggests the q4_K_M advantage is at least partly about output length rather than placement
  (INFERENCE; §2.6).
- The names gain did **not** detectably differ between precisions (names DiD +0.3 points, 95% CI −7.2 to 7.8;
  exploratory).

## 2. Evidence

### 2.1 Gates (measurements, not results): `handoff/DECISIONS.md`, Phase A table, rows dated 2026-11-16

| Gate | Measurement | Outcome |
|---|---|---|
| Step 1 / G1 data | SPG at `19f3fe7e…`; `house.ndjson` sha256 `32e5ef9b…a079a819a` | PASS |
| G0 (first attempt) | No Ollama; GB10 instead of the RTX 5080; GPU busy | FAIL → stopped, reported; owner then chose the GB10 |
| G0 (re-run) | Ollama **0.40.16** (user-space, checksum verified), `NUM_PARALLEL=1`, `MAX_LOADED_MODELS=1`, private model store; tags `qwen3-vl:8b-instruct-q8_0` = `cc61569a6185`, `-q4_K_M` = `70e58e37beb1` (match pins); `vision` present, `thinking` absent; `ollama show --template` identical | PASS (GPU-free condition waived by the owner) |
| G1 | `uv sync --locked` exit 0 (Python 3.14.8, numpy 2.5.3, Pillow 12.3.0) | PASS |
| G2 | `validate_all.sh`: clean deck 0, clean perp 0, 6/6 plants 1; `harness/logs` unchanged | PASS |
| G3 | `fingerprint.py` exit 0 (aarch64 vs x86 reference); 31 tests OK; dry run all PASS | PASS |
| G4 probes | prompt_eval_count C0 5,884 / C2 5,904; eval_count q8_0 340/232, q4_K_M 385/267; done_reason stop; thinking_chars 0; warm call q8_0 10.4 s, q4_K_M 8.1 s | PASS |
| G4 `ollama ps` | q8_0 `11 GB 100% GPU 16384`; q4_K_M `7.9 GB 100% GPU 16384` | PASS |
| G4 determinism | `compare_runs.py` exit 2 both. q8_0: raw outputs differ 8/20, class 0/20, **success flips 0/20**. q4_K_M: raw 6/20, class 2/20, **success flips 2/20**. Recorded as the noise floor | PASS (exit 2 = record and continue) |

Measured times (replacing the plan's, `08_plan_to_18Nov.md` §4): Study 1 q8_0 took **11.05 h** (mean 27.6 s/call),
and q4_K_M took **6.13 h** (15.3 s/call) (`runs/rtx5080/study1/*/cache_ollama/calls_log.jsonl`).

### 2.2 Pilot gate (G6): `runs/rtx5080/pilot/pilot_decision.json`

**Decision: GO** (perp; q8_0; 50 feasibility edits × C0, C1).

| Input | Success | Parse | Copied example | Size-matched chance (expected) | p vs chance | Needed |
|---|---|---|---|---|---|---|
| C0 | 11/50 (22%, CI 12–36%) | 48/50 | 0/50 | 5.95 | **0.0251** | ≥ 12 |
| C1 | 20/50 (40%, CI 26–55%) | 49/50 | 0/50 | 6.01 | 1.0e−7 | ≥ 12 |

F1 format True, F2 copy True, F3 above chance True (**through C1 only**: C0 missed α = .025 by one success), ceiling
not hit. The 3 × 3 chance baselines were 4.63 (C0) and 4.67 (C1). The q4_K_M pilot (descriptive, from the run's
summary in `runs/queue_phaseA.log`) gave C0 14/50 and C1 15/50.

### 2.3 Study 1, success by input: `runs/rtx5080/analysis/analysis.json` (`descriptive`)

Both runs are complete: 1,440/1,440 rows each, digests as pinned, `subset: false`. Finished 02:20 JST
(q8_0) and 08:27 JST (q4_K_M) on 17 Nov, both **before the 12:00 cut-off**.

| Precision | C0 | C1 | C2 | C3 |
|---|---|---|---|---|
| q8_0 | 26.7% [21.7, 31.9] | 37.5% [32.2, 43.1] | 34.7% [30.0, 39.4] | 25.3% [20.3, 30.6] |
| q4_K_M | 29.2% [23.3, 35.3] | 40.3% [34.2, 46.4] | 41.7% [35.8, 48.1] | 26.4% [20.8, 32.2] |

**Failure classes, q8_0** (success / wrong part / wrong direction / no output, n = 360 each):
C0 96 / 208 / 35 / 21; C1 135 / 177 / 27 / 21; C2 125 / 181 / 26 / 28; C3 91 / 209 / 35 / 25.
**q4_K_M:** C0 105 / 217 / 32 / 6; C1 145 / 181 / 26 / 8; C2 150 / 172 / 23 / 15; C3 95 / 219 / 35 / 11.

### 2.4 Confirmatory tests, q8_0: `analysis.json` → `confirmatory`

| Test | Rates | Gain (pts, 95% CI) | Gain/loss pairs | McNemar p | Holm p | Supported |
|---|---|---|---|---|---|---|
| H1: C1 vs C0 | 26.7 → 37.5 | **+10.8 [5.0, 16.4]** | 70 / 31 | 0.000131 | **0.000262** | **Yes** |
| H2: C2 vs C1 | 37.5 → 34.7 | **−2.8 [−8.3, 2.8]** | 40 / 50 | 0.343 | **0.343** | **No** |
| Manipulation: C1 vs C3 | 25.3 → 37.5 | +12.2 [7.2, 17.2] | 65 / 21 | 2.15e−6 | — | — |

### 2.5 Pre-specified secondary analyses, q8_0: `analysis.json` → `secondary`

- **Wrong-part rate, C1 vs C0:** 57.8% → 49.2%, **−8.6 points [−14.4, −2.8]**, McNemar p = .0057. `no_output` is
  unchanged (21 vs 21), so the H1 gain comes from fewer wrong-part errors, not from fewer format failures.
- **Proposal ("deck") rule:** H1 45.0% → 50.6%, +5.6 [0.0, 11.1], p = .049, Holm p = .099, **not supported**.
  H2 −1.7 [−6.4, 3.1], Holm p = .56, not supported. Manipulation +11.1 [6.1, 16.1], p = 4.5e−5. The lenient rule
  passes more misplaced edits in both inputs, which shrinks the measured gain.
- **By edit type:** one-part edits (n = 300): H1 +11.0 [4.7, 17.3], Holm p = .0014, supported. H2 −2.3 [−8.3, 4.0],
  not supported. Between edits (n = 60): H1 +10.0 [0.0, 20.0], Holm p = .22. **H2 −5.0 [−16.7, 6.7]**, p = .61.
  Manipulation +15.0 [3.3, 26.7], p = .035. No relations gain appears where relations should matter most. The
  between subset is small.
- **Without the 9 oracle-failure edits** (D3 sensitivity, n = 351): H1 +11.1 [5.1, 17.0], Holm p = .00026,
  supported. H2 −2.8 [−8.5, 2.8], not supported. Manipulation +12.5. No conclusion changes.
- **m/k grid** (D9 sensitivity, 9 cells, m ∈ {0,1,2}, k ∈ {0.5,1,2}): H1 ranges **+7.2 to +10.8 points**, with
  McNemar p ≤ .011 in every cell. H2 ranges **−2.8 to +1.1**, with p ≥ .34 in every cell. Manipulation ranges +7.5 to
  +12.2, p ≤ .0045. The conclusions do not depend on the rule's margins.

### 2.6 Precision ablation, q4_K_M vs q8_0: `analysis.json` → `precision.q4_K_M`

| Measure | Value |
|---|---|
| Pooled change (C0–C3, n = 1,440) | **+3.3 points** (31.0% → 34.4%), 95% CI [0.2, 6.4], 90% CI [0.8, 5.9] |
| Sign-flip p (Holm, one contrast) | 0.041 |
| Equivalent within ±5 points (TOST) | **No** (90% CI upper bound 5.9) |
| Per input (McNemar, Holm across 4) | C0 +2.5 (Holm p 1.0); C1 +2.8 (1.0); C2 +6.9 [0.8, 13.3] (p .025, **Holm p .099**); C3 +1.1 (1.0) |
| DR / NDR / PR, pooled | **25.8%** [22.9, 28.8] / **11.25%** [9.4, 13.3] / **14.6%** [12.4, 16.9] |
| Class-level divergence, pooled | 36.1% |
| Names DiD (C1−C0 at q4_K_M minus at q8_0), exploratory | +0.3 [−7.2, 7.8], p = 1.0 |
| Relations DiD (C2−C1), exploratory | +4.2 [−4.2, 12.5], p = .37 |

**Output length and truncation** (`calls_log.jsonl` of each Study 1 run; diagnostic, not pre-registered as a test):

| | q8_0 | q4_K_M |
|---|---|---|
| Mean eval_count (tokens) | 656 | 522 |
| Calls stopped at num_predict = 3,000 (`done_reason: length`) | **111** (C0 26, C1 25, C2 32, C3 28) | **50** (10, 10, 17, 13) |
| `no_output` class | 95 | 40 |
| `no_output` among the truncated calls | 95 / 95 `no_output` calls were truncated | 40 / 40 |
| thinking_chars (max) | 0 | 0 |

The q4_K_M pooled gain is about 48 successes (495 vs 447 over 1,440). It comes with 55 fewer `no_output`
failures, all of them truncations. Successes among non-truncated calls are 445/1,329 (33.5%) for q8_0 and
493/1,390 (35.5%) for q4_K_M. That gap is smaller, but it is post hoc and descriptive only, with no test.
(INFERENCE: q8_0 more often writes past the token budget; at this budget that counts as a failure.)

### 2.7 Output diagnostics: `runs/rtx5080/analysis/diagnose_{q8_0,q4_K_M}.json`

Copied example house: q8_0 0 / 1 / 2 / 1 (C0–C3 of 360); q4_K_M 3 / 0 / 0 / 0. No strokes block: q8_0 2 / 6 / 6 / 3;
q4_K_M 1 / 1 / 9 / 2. Dropped repeats of input strokes: q8_0 0 / 34 / 0 / 34; q4_K_M 1 / 0 / 3 / 0. Median added
strokes 1–2. SketchAgent's in-text `<thinking>` block was present in ≥ 351 of 360 outputs in every cell. That is
the expected format; it is not Ollama's separate thinking channel, which stayed at 0.

## 3. Pre-registered expectations (`07_precision_ablation.md` §6) vs what happened

| # | Expectation | Outcome | Verdict |
|---|---|---|---|
| 1 | The pilot is the main risk (format or copying failure) | GO; parse 96–98%, copying 0/50. C0 was only marginally above chance (p = .0251) | **Contradicted** (risk did not materialise; C0 near chance in the pilot) |
| 2 | H1 holds, mainly through fewer wrong-part errors | +10.8 [5.0, 16.4], Holm p = .00026; wrong-part −8.6 [−14.4, −2.8]; no_output unchanged | **Confirmed** |
| 3 | H2 small or null over 360; any gain sits in the between edits | H2 −2.8 [−8.3, 2.8] (null). Between edits: −5.0 [−16.7, 6.7], no gain there either | **Confirmed** (null) for the main part; the "gain in between edits" part was **not observed** |
| 4 | C3 below C1, possibly below C0 | C3 12.2 points below C1 (p = 2.2e−6). C3 25.3% vs C0 26.7%: about equal (not tested) | **Confirmed** (below C1); "below C0" not observed |
| 5 | q8_0 ≈ bf16 | bf16 not run (Phase B) | **Not tested** |
| 6 | q4_K_M vs q8_0: small drop (0–5 points), DR ≥ ~10%, NDR > PR | Pooled **+3.3** (q4_K_M higher), 95% CI [0.2, 6.4]; DR 25.8%; NDR 11.25% < PR 14.6% | Direction **contradicted**; churn (DR ≥ 10%) **confirmed**; NDR > PR **contradicted** |
| 7 | No detectable names × precision interaction | Names DiD +0.3 [−7.2, 7.8], p = 1.0 | **Confirmed** (CI wide) |
| 8 | Output lengths and call times similar across precisions | q8_0 longer (656 vs 522 tokens) and truncated 2.2× as often (111 vs 50); 27.6 vs 15.3 s/call | **Contradicted**: not similar; q8_0, not q4_K_M, is the longer one |

## 4. Caveats and threats to validity

1. **One model, one server.** Qwen3-VL-8B-Instruct via Ollama 0.40.16 (llama.cpp runner), greedy decoding
   (temperature 0, top_k 1), num_ctx 16384, num_predict 3,000. Nothing here generalises to other VLMs, other
   serving stacks or other prompts.
2. **Hardware differs from the plan.** The "rtx5080" queue ran on a GB10 (aarch64), and the GPU was shared with a
   vLLM server. Sharing should affect only timing, because our server ran one request at a time (INFERENCE). The
   planned cross-hardware check (RTX 5080 vs GB10) is no longer available from these runs.
3. **Automatic rule, no human raters (D9).** Success is decided by the perp rule alone. The m/k grid shows the
   conclusions are stable over the rule's margins, but agreement with human judgement is unmeasured.
4. **Floor.** Success is low (25–42%). The pilot's size-matched chance level was about 12% (6.0/50), and C0 was only
   marginally above it there (p = .0251). Study 1 has no chance baseline of its own; read C0 and C3 with that in mind.
5. **Determinism noise floor.** On identical inputs, q4_K_M flipped success in 2 of 20 calls and q8_0 in 0 of 20
   (G4). Twenty calls is a very rough estimate. Part of the 25.8% between-precision DR may be run-to-run
   nondeterminism rather than precision; the design cannot separate the two.
6. **Truncation confound.** All `no_output` failures are 3,000-token truncations, which are more common at q8_0.
   The precision contrast is therefore partly a verbosity contrast. num_predict was fixed in advance and was not
   changed after seeing outputs.
7. **k-quants, not "4-bit" in general.** q4_K_M and q8_0 are specific GGUF formats. bf16 was not run, so nothing
   here says anything about full precision.
8. **Multiplicity and status.** H1 and H2 are the only confirmatory tests (Holm across the two). Everything else is
   secondary or exploratory, reported without a claim of effect. The precision p = .041 comes from the pre-registered
   P1 test, but it runs opposite to the expected direction and sits beside the truncation confound. Treat it as
   a finding to replicate, not a settled effect.
9. **Process.** The analysis ran at 13:42 JST on 17 Nov, after the 12:00 cut-off, because the agent's monitoring
   session lapsed overnight. Both runs had completed before the cut-off (02:20 and 08:27 JST), no data were added
   afterwards, and each analysis was run once on the complete files. No harness file, config, prompt, rule or
   threshold was changed at any point.

## 5. Confidence

- **H1 (names help at q8_0): high.** The gain is large relative to its CI and survives the oracle-failure
  sensitivity check and all 9 m/k cells. It is significant under perp but not under the lenient deck rule
  (Holm p = .099).
- **H2 (relations add nothing beyond names): moderate.** The null is consistent across every sensitivity check, but
  the between subset (n = 60) is too small to exclude a modest gain there.
- **Manipulation check: high.**
- **Precision result (q4_K_M ≥ q8_0): low.** The CI barely excludes 0. It is entangled with truncation and with the
  determinism noise floor, and it is a single run per precision.

## 6. Conclusion (scope: Qwen3-VL-8B-Instruct via Ollama, these 60 SPG houses, the perp rule)

For Qwen3-VL-8B-Instruct served by Ollama at q8_0, labelling the sketch's strokes with part names raised the share
of edits that landed correctly by about 11 points over neutral tags. That came mostly from fewer edits beside the
wrong part. Shuffling the names removed the gain. Adding a text list of relations between parts gave no further
improvement. Moving from Q8_0 to Q4_K_M did not reduce edit success: it rose by 3.3 points (95% CI 0.2 to 6.4), with
25.8% of edits changing outcome. Much of that difference coincides with q8_0 more often running out of its output
budget. The names benefit was similar at both precisions.

## 7. What to show on 18 Nov

- **Headline:** part names help this model place edits. C0 26.7% → C1 37.5% (+10.8 pts, 95% CI 5.0–16.4, Holm
  p = .0003), with shuffled names back at 25.3%. Show the four-bar chart C0–C3 with CIs.
- **Honest null:** the relations list (C2) adds nothing over names (−2.8 pts, CI −8.3 to 2.8), including on the 60
  "between" edits.
- **Where the gain comes from:** wrong-part errors fall by 8.6 points; format failures are unchanged.
- **Precision surprise:** q4_K_M is not worse (+3.3 pts pooled), but 1 in 4 edits flips. Every "no output" is a
  token-limit truncation, and q8_0 hits the limit twice as often. Present this as a finding to replicate.
- **Limits:** one model; automatic rule without raters; ran on a shared GB10, not the planned RTX 5080; bf16 not run.

## 8. History of this file

The first version (16 Nov, commit `a8cec58`) reported the G0 stop on the first attempt: no Ollama, wrong host,
busy GPU. The owner then decided to run on the GB10 (`DECISIONS.md`, 2026-11-16), and this version replaces it.
`START_HERE.md` §2 item 1 ("No real model has ever been called") is now out of date. It was left unedited for the
owner to update.

## Correction, 23 Nov 2026

A re-run of identical inputs in Stage 4 (`18_results_stage4.md` §3) changed the success outcome on 21.0% of edits
(class on 31.5%). Flip rates between conditions in this report (DR, class divergence) are at or near that noise
floor, so they do not show that the manipulated content changes outcomes. The confirmatory paired tests are not
affected.
