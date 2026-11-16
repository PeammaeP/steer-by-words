# Precision ablation (Study 1-P): design of 14 Nov 2026

Status: PLANNED. The owner added the ablation on 13 Nov ("study their inference … quantization and bits effect …
ablation studies") and delegated its design on 14 Nov ("you can design"), first mentioning two GB10 servers and
then: "There is no current GB10 now, just request for the task for the experiment running before we move to
them." This replaces the 13 Nov draft (q8_0 reference, bf16 subset only). Claim IDs refer to
`02_evidence_ledger.md`; the run plan and dates are in `08_plan_to_18Nov.md`.

## 1. What it can and cannot show

- **Can show:** whether Study 1's conclusions survive the precision people actually run locally (robustness), and
  which ability changes with precision (format, part grounding, placement).
- **Cannot show:** anything about other models. Quantized variants of one model are not independent evidence about
  "VLMs". Every claim is scoped to Qwen3-VL-8B-Instruct served by Ollama.

## 2. Evidence that shapes the design

| Evidence | What it implies here | Status |
|---|---|---|
| Reasoning LLMs: 8-bit lossless (Qwen3-8B W8A8KV8 +0.1 to +0.7 points); 4-bit weight-only −1.3 to −1.5; 3-bit −13 to −14.5; harder tasks up to 4× more degradation; minor-drop quantization does not lengthen outputs [L9] | Expect q8_0 ≈ bf16 and a small q4 drop on average, larger if the task is hard for the model; similar output lengths, hence similar call counts per hour | VERIFIED-SOURCE (AWQ/GPTQ on text reasoning, sampled decoding; transfer to GGUF k-quants and drawing edits is INFERENCE) |
| VLMs: aggregate drops ~0.8% on average, yet up to ~20% of answers change and up to ~7% go correct → incorrect; Qwen2.5-VL W4 (AWQ/GPTQ) changed 10.3–12.8% of answers, int8 4.7% [L8] | Report per-edit flips (DR, NDR, PR), not only success rates | VERIFIED-SOURCE (preprint; VQA-type tasks) |
| Set-of-Mark: open LMMs "can hardly interpret the marks"; the authors suspect scale [L10] | A weaker model may fail to use added structure (names), so a names gain could shrink at lower precision | VERIFIED-SOURCE (visual marks, few examples; transfer is INFERENCE) |
| Instruct tags: q4_K_M 6.2 GB, q8_0 9.9 GB, bf16 18 GB [E4, E15]; official GGUF sizes give ≈ 4.9 and 8.5 bits per weight for Q4_K_M and Q8_0 (5.03 and 8.71 GB against 16.4 GB at F16) [E14] | Three levels, roughly 16 → 8.5 → 4.9 bits per weight: a dose–response design | VERIFIED-SOURCE (bits per weight are computed from file sizes: INFERENCE) |
| RTX 5080: 16 GB, 960 GB/s [E18]. GB10: 128 GB unified memory, 273 GB/s [E16] | q8_0 and q4_K_M fit the RTX 5080; bf16 needs the GB10. The RTX 5080 is the faster machine for an 8B model | VERIFIED-SOURCE |
| Batched serving changes numerics: "the load (and thus batch-size) nondeterministically varies" [L11] | One request at a time on every machine | VERIFIED-SOURCE (LLM serving in general; INFERENCE for Ollama) |

## 3. Design

**Phase A (now, one RTX 5080, `config/rtx5080/`).** Within-edit factors: input C0–C3 × precision {q8_0
(primary), q4_K_M}, on all 360 test edits. Study 1 at q8_0 is the confirmatory study (H1, H2, manipulation check,
`01_project.md` §5). The q4_K_M run is the first ablation contrast.

**Phase B (two GB10 servers, `config/gb10/`, when available).** Precision {bf16 (reference), q8_0, q4_K_M} on all
360 test edits. The houses are split between the servers once, by a seeded hash stratified by edit type (30 houses
each; door and window houses balanced), and every precision and input of a house runs on the same server: the
server is a block, and every precision contrast is within a server. The q8_0 and q4_K_M runs also replicate
Phase A on different hardware.

**Why q8_0 is primary.** It is the highest precision that fits fully on the GPU available now, and 8-bit is
reported as lossless for this model family [L9]. bf16 becomes the reference for the ablation in Phase B; its
H1/H2 tables are a pre-specified robustness check, not a second confirmatory test.

**Controls (identical across precisions and machines):** edits; inputs (`input_sha` must match across runs;
the analysis refuses otherwise); prompts; num_ctx 16384; KV cache f16; greedy decoding (temperature 0, top_k 1);
seed; scoring rule (perp); Ollama version (pinned per phase, the same on both GB10s); `OLLAMA_NUM_PARALLEL=1`;
one precision loaded at a time; no other GPU work during a run; the chat template (`ollama show --template`
diffed across tags).

**Confounders and their handling**
1. *Vision encoder precision may differ between tags.* Record `ollama show --verbose` per tag. If it differs,
   the factor is "Ollama build", not "LLM weight bits": say so.
2. *k-quants are mixed precision.* Name the formats (Q8_0, Q4_K_M); never generalise to "4-bit models".
3. *Hardware.* Phase A is x86 + RTX 5080; Phase B is ARM64 + GB10. Precision contrasts are made within one
   machine type. Cross-hardware differences at the same precision are measured, not assumed away. If the canvas
   bytes differ on ARM64 (G3 exit 2), inputs differ too and the analysis refuses the comparison [T8].
4. *Nondeterminism.* G4 runs the determinism configs twice. If outputs differ, the run-to-run flip rate is the
   noise floor that DR must exceed.
5. *Floor and ceiling.* Without the floor rule a precision effect cannot show (`08_plan_to_18Nov.md` §3).

## 4. Questions and hypotheses (pre-register all, including the competing ones)

- **P1 (main effect):** does precision change edit success? HP1: success is ordered bf16 ≥ q8_0 ≥ q4_K_M; q8_0 is
  within ±5 points of bf16 (equivalence).
- **P2 (interaction, exploratory):** does the names gain (C1 − C0), or the relations gain (C2 − C1), depend on
  precision? HP2a compensation (gain larger at lower precision: names replace weaker visual grounding); HP2b
  prerequisite (gain smaller: a degraded model cannot use the names, cf. Set-of-Mark); HP2c invariance.
- **P3 (diagnosis, exploratory):** which failure class changes: no output (format), wrong part (grounding) or
  wrong direction (placement)?
- **P4 (stability):** what share of edits flips between precisions (DR), and in which direction (NDR, PR)?

## 5. Analysis plan (implemented in `tools/analyze_study1.py`, tested on mocks)

- **Confirmatory (Phase A, q8_0):** exact two-sided McNemar for H1 (C1 vs C0) and H2 (C2 vs C1), Holm across the
  two; supported if the Holm-adjusted p < .05 and the gain is above 0. Manipulation check C1 vs C3. Gains with
  95% cluster-bootstrap CIs (houses resampled, 10,000 times).
- **Pre-specified secondary:** the same under the proposal rule; the wrong-part rate C1 vs C0; gains by edit type
  (one-part, between); the sensitivity analyses of D3 (without the oracle-failure edits) and D9 (m/k grid).
- **P1:** success at each precision minus the reference, pooled over C0–C3: house-level sign-flip permutation
  test (20,000 permutations), Holm across the contrasts; 95% CI; **equivalence within ±5 points** if the 90% CI
  lies inside it (TOST). Per input: exact McNemar, Holm across all inputs and contrasts (secondary).
- **P4:** DR, NDR and PR per input and pooled, with 95% cluster-bootstrap CIs; class-level divergence.
- **P2 and P3:** difference-in-differences per edit with 95% CIs and sign-flip p-values; failure-class counts.
  Exploratory: report estimates and intervals, and no claim of an effect.
- Only complete runs are analysed (the tool refuses partial data). Report every comparison, including nulls.

## 6. Expected findings (written before any output; INFERENCE from the cited evidence)

| # | Expectation | Basis | Confidence | What would contradict it |
|---|---|---|---|---|
| 1 | **The pilot is the main risk.** The model may break the SketchAgent format or copy the example house; whether Qwen3-VL-8B passes the floor is genuinely uncertain | An 11B open model copied the example [L2]; SketchAgent's prompts were tuned for Claude 3.5 Sonnet [L3] | Low (either outcome is plausible) | A GO with parse ≥ 90% and little copying |
| 2 | **H1 holds:** C1 beats C0, mainly through fewer wrong-part errors | C1 labels the door and window strokes with their coordinates, which turns part finding into reading; the name-following mock shows the possible size (H10, H13) | Moderate, if the pilot is GO | C1 − C0 CI includes 0, or the gain comes from fewer no-output errors instead |
| 3 | **H2 is small or null** over all 360 edits; any gain sits in the 60 "between" edits | One-part edits barely need relations (proposal slide 13); the between subset is underpowered for gains below ~+20 points (`01_project.md` §5) | Moderate | C2 − C1 ≥ ~+5 points with a CI above 0 |
| 4 | **C3 scores below C1** (the names are used), possibly below C0 | Shuffled names point to the wrong strokes | Moderate, if H1 holds | C3 ≈ C1: the model ignores the names |
| 5 | **q8_0 ≈ bf16** (Phase B): pooled change within ±5 points, few flips (DR of a few %) | 8-bit lossless [L9]; int8 changed 4.7% of Qwen2.5-VL answers [L8] | Moderate–high | A drop outside ±5 points |
| 6 | **q4_K_M vs q8_0 or bf16:** a small pooled drop (0–5 points) but real churn: DR around 10% or more, NDR above PR | W4 −1.3 to −1.5 points on Qwen3-8B, more on hard tasks [L9]; W4 changed 10–13% of Qwen2.5-VL answers [L8] | Moderate for direction, low for size (k-quants and drawing edits are not what the sources tested) | Equivalence within ±5 points with DR at the noise floor |
| 7 | **No detectable names × precision interaction** (P2): the estimate's CI will be wide | Even a 10-point interaction has power 0.32–0.43 with 360 edits (X5); the precision change is small next to the model gaps in [L10] | Moderate | A DiD CI excluding 0 (then report it as exploratory, not confirmed) |
| 8 | **Output lengths and call times similar across precisions** | Minor-drop quantization does not lengthen outputs [L9] | Moderate | q4_K_M outputs markedly longer (then report it; it also costs time) |

## 7. Power (planning estimates under stated assumptions; not results)

From `tools/power/power_precision.py` (exact McNemar; simulated interaction; house clustering ignored, so optimistic):

| Test | n edits | Effect | Power (α = .05) |
|---|---|---|---|
| Precision drop within one input | 360 | 2 points | 0.11–0.18 |
| | 360 | 5 points | 0.52–0.83 |
| | 360 | 8 points | 0.92–1.00 |
| Names gain shrinks at Q4 (interaction) | 360 | 5 points | 0.11–0.14 |
| | 360 | 10 points | 0.32–0.43 |
| | 720 | 5 / 10 points | 0.23 / 0.70 |
| | 1,440 | 5 / 10 points | 0.43 / 0.94 |

Assumptions: the precision-drop rows range over 10–20% of edits flipping between precisions (bracketing [L8]);
the interaction rows at 360 edits range over an edit-difficulty spread of s_u = 1–2 (logit scale), and the 720 and
1,440 rows use s_u = 1 only; base success 35% and names gain 15 points (assumed). The pooled P1 test uses all four
inputs (1,440 pairs in 60 houses) and so has more power than a single input, by an amount that depends on the
within-house correlation; that is not computed. Raising the edit count for P2 would need a change to `build.py`
(the owner's agreement) and is not planned before 18 Nov.

## 8. Claim discipline (wording to use and avoid)

- **Use:** "For Qwen3-VL-8B-Instruct served by Ollama, moving from Q8_0 to Q4_K_M changed edit success under C0 by
  X points (95% CI …); Y% of edits flipped (Z% correct → incorrect)."
- **Avoid:** "quantization damages understanding", "graph reasoning enhances in-depth understanding", "names help
  VLMs". The study measures where an added object lands and which error occurs. C2 sends a text list of relations;
  it does not test graph reasoning.
