# Study 2 analysis (study2_test_ollama-qwen3-vl-8b-instruct-q8_0_20261119T143953Z)

Model: ollama-qwen3-vl:8b-instruct-q8_0; perp rule on instance boxes.

| Input | Success % (95% CI) | Unique | Repeated | Classes |
|---|---|---|---|---|
| S0 | 28.2 [23.8, 33.0] | 33.0 | 23.5 | {'wrong_object': 165, 'success': 113, 'no_output': 16, 'wrong_direction': 76, 'wrong_instance': 30} |
| S1 | 43.8 [38.5, 49.0] | 53.5 | 34.0 | {'success': 175, 'wrong_object': 123, 'wrong_direction': 56, 'no_output': 28, 'wrong_instance': 18} |
| S2 | 35.8 [31.5, 40.0] | 46.5 | 25.0 | {'success': 143, 'no_output': 32, 'wrong_instance': 33, 'wrong_object': 135, 'wrong_direction': 57} |
| S3 | 26.8 [22.8, 30.8] | 31.5 | 22.0 | {'wrong_object': 188, 'success': 107, 'wrong_instance': 28, 'wrong_direction': 60, 'no_output': 17} |
| S4 | 38.8 [34.0, 43.5] | 50.5 | 27.0 | {'success': 155, 'wrong_object': 142, 'wrong_instance': 26, 'wrong_direction': 51, 'no_output': 26} |

| Test | Estimate (pts, 95% CI) | p | Holm p | Supported |
|---|---|---|---|---|
| H1s_S1_vs_S0 | 15.5 [10.0, 20.8] | 8.914e-09 | 2.674e-08 | True |
| H2s_S2_vs_S1 | -8.0 [-13.2, -2.8] | 0.004455 | 0.00891 | False |
| H3_repeated_minus_unique | -2.0 [-12.5, 8.5] | 0.78 | 0.78 | False |
| check names_used_S1_vs_S3 | 17.0 [12.0, 22.0] | 4.564e-10 | - | - |
| check graph_used_S2_vs_S4 | -3.0 [-7.2, 1.2] | 0.2615 | - | - |

Flips S2 vs S4: DR 24.0%, class divergence 39.0%.

Report every row, including nulls.
