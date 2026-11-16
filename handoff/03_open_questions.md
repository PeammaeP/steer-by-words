# Decisions: settled and open (updated 14 Nov 2026, after the owner's answers)

Every open item is the **owner's** decision. Ask, explain the options, and record the answer, dated and in the
owner's words, in `handoff/DECISIONS.md`. A "Recommendation" or "default" is Claude's inference from the cited
evidence, not the owner's decision. IDs in brackets refer to `02_evidence_ledger.md`.

## Settled on 13 Nov

- **Professor:** the proposal is approved [P8]. Recommendation: tell the professor at Progress 2 that the design
  changed after approval (no commercial model; a precision ablation; two hardware phases; perp as the primary
  rule; a floor rule). Being transparent about this protects the result.
- **D0, model roles:** Qwen3-VL-8B Instruct is the model under study, and Qwen3-VL-8B also powers the agent. No
  agent session on the GPU during an experiment batch [T7].
- **D1, model:** Qwen3-VL-8B **Instruct** only; no commercial model (budget). Every config uses an explicit
  `qwen3-vl:8b-instruct-<precision>` tag, pinned by digest; the plain `qwen3-vl:8b` tag is the Thinking model [E4].
  Consequence: every finding is about this one model, not "VLMs".
- **Scope:** the dataset-based studies continue (Study 1 on SPG houses; Study 2 on SketchyScene). Study 3 waits
  for volunteers and ethics.

## Settled on 14 Nov [P9]

- **D2, scoring rule:** perp is primary ("The stricter one seems great for me."); the proposal's rule is
  secondary, re-scored from the same outputs.
- **D8, Progress 2:** Wednesday 18 Nov 2026.
- **D11, precision ablation (delegated to Claude):** two phases (`07_precision_ablation.md`).
  - Phase A, now, on the RTX 5080: q8_0 is the primary precision (confirmatory Study 1); q4_K_M is the ablation.
  - Phase B, once the two GB10 servers exist: bf16 (full-precision reference), q8_0 and q4_K_M, with the houses
    split between the servers.
  - Reading used for "There is no current GB10 now, just request for the task for the experiment running before
    we move to them": the GB10s are requested but not available. If the owner meant something else, only the
    choice of queue changes.
- **D5, floor rule (delegated to Claude):** `08_plan_to_18Nov.md` §3 and `tools/pilot_decision.py`.
- **D4, D6, D7 (inside the delegated design):** greedy decoding (temperature 0, top_k 1); copied-example outputs
  scored as they fall and reported as a diagnostic; num_ctx 16384, KV cache f16, `OLLAMA_NUM_PARALLEL=1`,
  100% GPU. If q8_0 does not fit 100% on the RTX 5080 at num_ctx 16384, G4 decides num_ctx 12288 for every
  config before the pilot and records why.

## Defaults in use (the owner did not decide; may override before Study 1 starts)

- **D3, house exclusion:** no house is excluded. A sensitivity analysis without the 9 oracle-failure edits [H15]
  is pre-registered and computed by `tools/analyze_study1.py`. Report both.
- **D9, raters:** none. m = 0 and k = 1 stay fixed; an m ∈ {0, 1, 2} × k ∈ {0.5, 1, 2} sensitivity grid is
  pre-registered. Rule–human agreement is a stated limitation (construct validity).
  - Recommendation when time allows: the owner rates a blinded, stratified random sample (input and precision
    hidden and shuffled; for example 40 outputs per input) and reports agreement with the rule as single-rater
    evidence; add a lab mate as the second rater when one is available.
  - Do not use a VLM as the judge: it would be judging the very spatial skill under test.

## Open

- **D8, rest:** dates of the final talk and the report [U2].
- **GB10 availability:** when the two servers arrive, and whether they are DGX Spark or other GB10 systems [U7].
  Phase B starts then; nothing in Phase A waits for it.
- **If the pilot is not GO:** the owner chooses between presenting the no-go at Progress 2 and, once the GB10s
  arrive, a larger Qwen3-VL Instruct model as a capacity check (a new, pre-registered arm).
- **Optional extension (owner's approval needed):** a size ladder of Instruct tags (2b, 4b, 8b, 32b) on the
  GB10s [E15], a cleaner "capacity" manipulation than precision. Not planned before 18 Nov.

## Can wait

- **D10, OpenResearch telemetry:** on by default; `orx telemetry off` disables it [E1].
- **Study 2 prerequisites:** the SketchyScene licence and scene count [U4], and a loader for box inputs (not built).
- **Study 3 prerequisites:** volunteers and an answer on JAIST ethics review [U5].
