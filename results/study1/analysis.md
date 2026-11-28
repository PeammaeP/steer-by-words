# Study 1 analysis (2026-11-17T04:41:56Z)

Primary precision: **q8_0**. Bootstrap B = 10000 (houses resampled); permutations R = 20000.

| Label | Model | Digest | Rows | Status |
|---|---|---|---|---|
| q8_0 | ollama-qwen3-vl:8b-instruct-q8_0 | cc61569a61859d58022573b405f576b7efa9c50442ccc8acce62e9ec781fde0f | 1440 | complete |
| q4_K_M | ollama-qwen3-vl:8b-instruct-q4_K_M | 70e58e37beb15464e19aa903dedb2cba828b89c0fb186f75ff2738c7347b96eb | 1440 | complete |

## Success by input (perp rule; % with 95% CI)

| Label | C0 | C1 | C2 | C3 |
|---|---|---|---|---|
| q8_0 | 26.7 [21.7, 31.9] | 37.5 [32.2, 43.1] | 34.7 [30.0, 39.4] | 25.3 [20.3, 30.6] |
| q4_K_M | 29.2 [23.3, 35.3] | 40.3 [34.2, 46.4] | 41.7 [35.8, 48.1] | 26.4 [20.8, 32.2] |

## Confirmatory tests (primary precision)

| Test | n | Rate A → B (%) | Gain (pts, 95% CI) | Gain/loss pairs | McNemar p | Holm p | Supported |
|---|---|---|---|---|---|---|---|
| H1_C1_vs_C0 | 360 | 26.7 → 37.5 | 10.8 [5.0, 16.4] | 70/31 | 0.0001308 | 0.0002616 | True |
| H2_C2_vs_C1 | 360 | 37.5 → 34.7 | -2.8 [-8.3, 2.8] | 40/50 | 0.3428 | 0.3428 | False |
| manipulation_C1_vs_C3 | 360 | 25.3 → 37.5 | 12.2 [7.2, 17.2] | 65/21 | 2.153e-06 | — | — |

## Precision ablation (vs the primary precision)

| Precision | Pooled change (pts, 95% CI) | 90% CI | Equivalent ±5 | Sign-flip p | Holm p | DR % | NDR % | PR % |
|---|---|---|---|---|---|---|---|---|
| q4_K_M | 3.3 [0.2, 6.4] | [0.8, 5.9] | False | 0.0413 | 0.0413 | 25.8 [22.9, 28.8] | 11.2 | 14.6 |

Exploratory: change of the names gain (C1−C0) and relations gain (C2−C1) at each precision

| Precision | Names DiD (pts, 95% CI) | p | Relations DiD (pts, 95% CI) | p |
|---|---|---|---|---|
| q4_K_M | 0.3 [-7.2, 7.8] | 1 | 4.2 [-4.2, 12.5] | 0.369 |

Report every row, including nulls. Mock or SUBSET outputs are not results.
