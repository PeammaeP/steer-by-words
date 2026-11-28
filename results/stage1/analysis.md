# Stage 1 graph check (test_ollama-qwen3-vl-8b-instruct-q8_0_20261119T033102Z)

Model: ollama-qwen3-vl:8b-instruct-q8_0; perp rule; 360 test edits.

| Input | Success % (95% CI) | Classes |
|---|---|---|
| GN | 46.1 [41.4, 51.1] | {'success': 166, 'wrong_part': 153, 'no_output': 23, 'wrong_direction': 18} |
| GE | 39.2 [34.2, 44.4] | {'success': 141, 'wrong_part': 179, 'wrong_direction': 18, 'no_output': 22} |
| GR | 36.7 [31.9, 41.4] | {'success': 132, 'wrong_part': 183, 'no_output': 25, 'wrong_direction': 20} |

| Test | Rates (%) | Diff (pts, 95% CI) | Gain/loss | McNemar p | Holm p | Supported |
|---|---|---|---|---|---|---|
| G-A_GE_vs_GN | 46.1 -> 39.2 | -6.9 [-11.7, -2.2] | 31/56 | 0.009673 | 0.01935 | False |
| G-B_GE_vs_GR | 36.7 -> 39.2 | 2.5 [-1.7, 6.7] | 41/32 | 0.3492 | 0.3492 | False |

Edge-use flips GE vs GR: DR 20.3%, NDR 11.4%, PR 8.9%, class divergence 30.3%.

Report every row, including nulls. Study 1 reference rates are descriptive only (different output limit).
