# Stage 3 visual-graph arm

| Input | Success % (95% CI) | Classes |
|---|---|---|
| V0 | 45.6 [40.8, 50.3] | {'wrong_direction': 35, 'success': 164, 'wrong_part': 144, 'no_output': 17} |
| V1 | 46.4 [40.8, 51.9] | {'success': 167, 'wrong_part': 140, 'wrong_direction': 32, 'no_output': 21} |
| V2 | 50.0 [44.7, 55.6] | {'success': 180, 'wrong_part': 125, 'no_output': 29, 'wrong_direction': 26} |

| Test | Rates (%) | Diff (pts, 95% CI) | Gain/loss | McNemar p | Holm p | Supported |
|---|---|---|---|---|---|---|
| V-A_V1_vs_V0 | 45.6 -> 46.4 | 0.8 [-5.8, 7.5] | 57/54 | 0.8496 | 0.8496 | False |
| V-B_V1_vs_V2 | 50.0 -> 46.4 | -3.6 [-9.2, 1.9] | 45/58 | 0.2369 | 0.4738 | False |

Flips V1 vs V2: DR 28.6%, class divergence 38.1%.

Report every row, including nulls. Stage 1 text-graph rates are descriptive only.
