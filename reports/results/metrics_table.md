| Model | Threshold | Accuracy | Precision | Recall | F1 | Avg. precision | AUROC | Hourly utility | False alerts / non-septic patient-day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| constant_prior | 1.01 | 0.978 (0.976-0.981) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.022 | 0.500 | 0.000 (0.000-0.000) | 0.000 |
| logistic_regression | 0.06 | 0.937 (0.927-0.945) | 0.123 (0.106-0.141) | 0.307 (0.259-0.351) | 0.176 (0.152-0.197) | 0.105 | 0.796 | 0.250 (0.204-0.292) | 0.149 |
| **random_forest** (selected) | 0.05 | 0.916 (0.906-0.926) | 0.123 (0.108-0.137) | 0.463 (0.405-0.520) | 0.194 (0.173-0.213) | 0.121 | 0.817 | 0.379 (0.331-0.436) | 0.177 |
| hist_gradient_boosting | 0.06 | 0.918 (0.908-0.928) | 0.126 (0.111-0.142) | 0.468 (0.407-0.530) | 0.199 (0.178-0.218) | 0.145 | 0.832 | 0.383 (0.329-0.439) | 0.169 |
| numpy_logistic_regression | 0.06 | 0.937 (0.927-0.945) | 0.123 (0.106-0.141) | 0.307 (0.259-0.352) | 0.175 (0.152-0.196) | 0.105 | 0.795 | 0.250 (0.204-0.291) | 0.151 |
| numpy_random_forest | 0.07 | 0.927 (0.915-0.936) | 0.127 (0.109-0.145) | 0.405 (0.349-0.467) | 0.193 (0.170-0.218) | 0.116 | 0.818 | 0.334 (0.277-0.389) | 0.140 |
| numpy_gradient_boosting | 0.06 | 0.915 (0.904-0.925) | 0.125 (0.111-0.139) | 0.487 (0.427-0.541) | 0.199 (0.180-0.218) | 0.139 | 0.831 | 0.398 (0.347-0.447) | 0.185 |
| sirs_rule (baseline) | 1.00 | 0.967 (0.964-0.970) | 0.056 (0.034-0.079) | 0.033 (0.020-0.050) | 0.042 (0.025-0.061) | 0.032 | 0.615 | 0.018 (0.004-0.032) | 0.099 |

Hourly decisions on the validation split, each model at its own validation-tuned threshold. The utility interval is for that threshold; it does not include threshold-tuning noise. Brackets are 95% intervals from resampling whole stays. A model that never alerts has precision 0 by convention (no predicted positives).
