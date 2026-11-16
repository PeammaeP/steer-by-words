# Code map

All paths are relative to the repository root. The experiment code is byte-identical to the 8 Nov version
(`steer_harness.zip`); only the deck checker was swapped for its v11 version [H20]. Files added on 13 Nov are marked **new**; files added or
changed on 14 Nov are marked **14 Nov**.

## Files

| File | Role | Notes |
|---|---|---|
| `harness/spg.py` | Load SPG `house.ndjson`; decode strokes (cumulative offsets, y down, pen 1 ends a stroke); part boxes; door/window clustering; qualifying rule; `sensitivity()` | `TOL = 0.0`; `PART_NAMES = {0 roof, 1 body, 2 window, 3 door}` |
| `harness/build.py` | Grid conversion (50 × 50, y flipped, longer side 40 cells); scene-graph relations; seeded split and edits; C0–C3 sketch XML; request messages; canvas image | `RES 50, CELL 12, SPAN 40, SEED 20261104`; `EDIT_PROMPT`; `render()` returns JPEG bytes |
| `harness/sketchagent_prompts.py` | SketchAgent's `system_prompt`, `sketch_first_prompt`, `gt_example` copied verbatim (MIT licence inside) | `gt_example` is the in-context house example (see risk T1) |
| `harness/models.py` | Mock backends (oracle, name_follower, random, opposite, other_part, garbage) and `Anthropic` (Messages API; temperature 0, top_k 1; disk cache; retries) | `Anthropic` has never been run [H1] |
| `harness/score.py` | Output parser, success rule, failure classes | `M = 0, K = 1` provisional; `PERP = False` (perp rule switch) |
| `harness/run.py` | Run one edit set under chosen inputs; write `<tag>.jsonl` (one row per call) and `<tag>.config.json` (seed, rule, m, k, file hashes, dataset hash, sampling) | CLI flags; `run.run()` is the function every entry point calls |
| `harness/validate.py`, `harness/validate_all.sh` | 13 checks with mock models; 6 planted faults must each make a check fail | writes `harness/logs/*.txt` and `harness/runs_validate/` (~60 MB, ignored) |
| `harness/checks/numcheck_progress.py` | Recomputes every number on the Progress 1 slides (v11) and compares it with the slide text; 11 planted slide faults | `python3 -I harness/checks/numcheck_progress.py handoff/sources/progress1_deck_v11/slides handoff/sources/progress1_deck_v11/deck.json harness <abs house.ndjson> handoff/sources/proposal_deck_v14/slides [--plant]`; run `validate_all.sh` first (it reads `harness/runs_validate/`). 13 Nov: 178/178 pass [H24] |
| **new** `harness/ollama_backend.py` | Ollama `/api/chat` backend, same interface as the others | mock-tested only; guards listed in its docstring |
| **new** `harness/run_config.py` | Fixed entry point: all settings from a committed JSON config | rejects unknown keys and `DECIDE`/`FILL` placeholders; checks the SPG sha256; pins the Ollama digest. **14 Nov:** `shard` (fixed house split between servers) and `gate` (Study 1 refuses to start without a GO pilot decision); run.py itself is unchanged |
| **new** `harness/tests/` | 31 tests (18 of 13 Nov; 13 of 14 Nov in `test_analysis.py`) against `tools/mock_ollama.py` and synthetic houses, with mutation and null controls | `python3 -I -m unittest discover -s harness/tests` |
| **14 Nov** `tools/stats_util.py` | Exact binomial, McNemar, Clopper–Pearson, Holm, Poisson-binomial tail, cluster bootstrap, sign-flip permutation; pure Python | values pinned to SciPy 1.18.1 in the tests |
| **14 Nov** `tools/pilot_decision.py` | Floor and ceiling rule (D5) on the primary pilot; writes the gate file | refuses mixed models, digests, rules, incomplete or hand-edited runs (decision INVALID) |
| **14 Nov** `tools/compare_runs.py` | Loads runs; compares two runs of one config (determinism, calibration) | exit 0 identical / 1 not comparable / 2 outputs differ |
| **14 Nov** `tools/analyze_study1.py` | Pre-registered Study 1 tests and the precision ablation | refuses incomplete sets, mismatched inputs, edited outputs; `--allow-subset` for tests only |
| **14 Nov** `tools/dryrun_queue.py` | Runs a whole queue against mock servers | plumbing check before a real run |
| **new** `tools/mock_ollama.py` | Local stand-in for an Ollama server (fixed answers) | not a model |
| **new** `tools/fingerprint.py` | Reproducibility gate G3, against `handoff/fingerprints.json` | exit 0 / 1 (stop) / 2 (image only) |
| **new** `tools/diagnose_outputs.py` | Exploratory counts on raw outputs: no strokes, copied example, re-drawn input, thinking text | diagnostics only; does not change classification |
| **new** `config/selftest_mock_oracle.json`, `config/study1_test_C0-C3_TEMPLATE.json` | Self-test (mock oracle); template for a new arm | the template cannot run until its placeholders are filled. **14 Nov:** the old G4 probe and pilot template were replaced by the queues below |
| **14 Nov** `config/rtx5080/` | Phase A queue (8 configs: probes, determinism, pilot, Study 1 at q8_0 and q4_K_M) | file order = run order |
| **14 Nov** `config/gb10/` | Phase B queue (17 configs: probes, calibration, pilot and Study 1 for bf16, q8_0, q4_K_M, each split in two shards) | shard 0 on server A, shard 1 on server B |
| **new** `tools/power/` | Planning power: `power_A.py` and `power_A2.py` (proposal numbers), `power_precision.py` (ablation) | needs scipy; planning estimates only |

## Data flow for one call

`spg.load` → `spg.qualifying_indices` → `build.splits` → `build.make_edits` → `build.house` →
`build.build_input(h, edit, cond)` → backend(inp, edit, h) → raw text → `score.parse` (drops strokes identical to input
strokes) → `score.classify` → one JSONL row (edit, cond, input_sha, raw, added strokes and box, part boxes, class).

## Invariants and the checks that guard them

| Invariant | Guard |
|---|---|
| 120 qualifying houses; split 50/60/10; 360 test edits, 30 door / 30 window | `validate.py` checks 1–3; `tools/fingerprint.py` |
| y axis points up on the grid | check 4 (roof above body in ≥ 90%); plant `no_yflip` |
| C0–C3 differ only in `<id>` tags and the C2 relations block; C0 has no part names; C3 moves every name | check 5; plants `c0_leak`, `c3_identity`, `c3_moves_points` |
| Scorer direction correct | oracle ≥ 95% and the opposite mock = 100% wrong direction; plant `flip_left` |
| Wrong-part edits are not scored as success | random ≤ 35% and other_part mostly wrong_part; plant `classify_any_part` |
| The names reach the model (C1/C2) and C3 removes them | name follower: C1, C2 ≥ 95% and C0, C3 at least 40 points lower |
| The same model weights in every run (Ollama) | `expected_digest` in the config; digest is part of the cache key |
| No silent truncation (Ollama) | `prompt_eval_count < 0.9 × num_ctx`, else stop |
| Study 1 runs only after a GO pilot | `gate` in every Study 1 config; tested with NO-GO, wrong-rule and missing files |
| Inputs identical across precisions and machines | `analyze_study1.py` refuses a pair with different `input_sha` |
| Stored classes not edited by hand | re-scoring each row must reproduce its class (pilot and analysis tools) |

Pass thresholds were set after a first clean run. Their value comes from each planted fault failing them, not from
the clean pass. The grid flip and the point shift are each caught by a single check, so those checks must stay.

## Known differences from SketchAgent (identical across C0–C3)

1. The image shows the original SPG polylines; SketchAgent would render Bezier fits of the stroke points.
2. Stroke points are simplified (Douglas–Peucker, at most 16 per stroke, rounded to cells).
3. One added sentence asks for only the new strokes.
4. **New with Ollama:** the image travels in the message's `images` field, so where it sits within the turn is decided by Ollama's chat template, not by SketchAgent's image-then-text order. The system prompt is sent as a `system` message.

These may shift the absolute level of C0 compared with SketchAgent's own runs. They cannot explain differences
between C0 and C3.

## How to extend (when the user decides to)

- **Study 2 loader:** add a SketchyScene module beside `spg.py` that yields objects as boxes, a box-input builder
  beside `build.sketch_xml`, and scene edits with unique and repeated anchors. Add mock controls and planted faults
  in the style of `validate.py` before any model run.
- **Study 3 scoring:** score against the ghost box enlarged by k. This needs the form's card records (sketch ID and
  ghost box).
- **Analysis:** McNemar, Holm, cluster bootstrap and permutation tests are in `tools/analyze_study1.py` (14 Nov). The logistic mixed model (exploratory) is not implemented: it needs a statistics package that the locked environment does not include.
- Every extension needs a CHANGELOG entry and passing checks. Never edit `score.py` rules after outputs exist; add a
  new, named rule instead.
