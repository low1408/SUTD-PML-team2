| Model | Threshold | Accuracy | Precision | Recall | F1 | Avg. precision | AUROC | Hourly utility | False alerts / non-septic patient-day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| constant_prior | 1.01 | 0.978 (0.976-0.981) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.022 | 0.500 | 0.000 (0.000-0.000) | 0.000 |
| numpy_logistic_regression | 0.06 | 0.937 (0.927-0.945) | 0.123 (0.106-0.141) | 0.307 (0.259-0.351) | 0.176 (0.152-0.197) | 0.105 | 0.796 | 0.250 (0.204-0.292) | 0.149 |
| **numpy_random_forest** (selected) | 0.05 | 0.923 (0.911-0.932) | 0.132 (0.116-0.149) | 0.458 (0.404-0.518) | 0.204 (0.182-0.225) | 0.125 | 0.817 | 0.380 (0.327-0.438) | 0.132 |
| numpy_gradient_boosting | 0.06 | 0.918 (0.907-0.927) | 0.124 (0.110-0.140) | 0.460 (0.402-0.526) | 0.195 (0.174-0.217) | 0.138 | 0.826 | 0.377 (0.325-0.430) | 0.185 |
| sirs_rule (baseline) | 1.00 | 0.967 (0.964-0.970) | 0.056 (0.034-0.079) | 0.033 (0.020-0.050) | 0.042 (0.025-0.061) | 0.032 | 0.615 | 0.018 (0.004-0.032) | 0.099 |

Hourly decisions on the validation split, each model at its own validation-tuned threshold. The utility interval is for that threshold; it does not include threshold-tuning noise. Brackets are 95% intervals from resampling whole stays. A model that never alerts has precision 0 by convention (no predicted positives).
