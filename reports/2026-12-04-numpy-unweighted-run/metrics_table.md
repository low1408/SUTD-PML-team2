| Model | Threshold | Accuracy | Precision | Recall | F1 | Avg. precision | AUROC | Hourly utility | False alerts / non-septic patient-day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| constant_prior | 1.01 | 0.978 (0.976-0.981) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.022 | 0.500 | 0.000 (0.000-0.000) | 0.000 |
| **numpy_random_forest** (selected) | 0.04 | 0.912 (0.900-0.922) | 0.120 (0.107-0.135) | 0.482 (0.422-0.539) | 0.192 (0.174-0.212) | 0.124 | 0.817 | 0.390 (0.335-0.441) | 0.197 |
| numpy_gradient_boosting | 0.05 | 0.913 (0.902-0.923) | 0.124 (0.110-0.139) | 0.494 (0.439-0.549) | 0.198 (0.179-0.217) | 0.143 | 0.831 | 0.403 (0.355-0.453) | 0.193 |
| sirs_rule (baseline) | 1.00 | 0.967 (0.964-0.970) | 0.056 (0.034-0.079) | 0.033 (0.020-0.050) | 0.042 (0.025-0.061) | 0.032 | 0.615 | 0.018 (0.004-0.032) | 0.099 |

Hourly decisions on the validation split, each model at its own validation-tuned threshold. The utility interval is for that threshold; it does not include threshold-tuning noise. Brackets are 95% intervals from resampling whole stays. A model that never alerts has precision 0 by convention (no predicted positives).
