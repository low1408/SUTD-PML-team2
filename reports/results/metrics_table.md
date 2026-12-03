| Model | Threshold | Accuracy | Precision | Recall | F1 | Avg. precision | AUROC | Hourly utility | False alerts / non-septic patient-day |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| constant_prior | 1.01 | 0.978 (0.976-0.981) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.000 (0.000-0.000) | 0.022 | 0.500 | 0.000 (0.000-0.000) | 0.000 |
| numpy_logistic_regression | 0.06 | 0.937 (0.927-0.945) | 0.123 (0.106-0.141) | 0.307 (0.259-0.351) | 0.176 (0.152-0.197) | 0.105 | 0.796 | 0.250 (0.204-0.292) | 0.149 |
| **numpy_random_forest** (selected) | 0.05 | 0.923 (0.913-0.933) | 0.132 (0.117-0.148) | 0.456 (0.404-0.515) | 0.205 (0.184-0.224) | 0.122 | 0.820 | 0.381 (0.329-0.435) | 0.147 |
| numpy_gradient_boosting | 0.06 | 0.921 (0.910-0.931) | 0.128 (0.111-0.145) | 0.455 (0.396-0.513) | 0.200 (0.179-0.221) | 0.135 | 0.830 | 0.375 (0.324-0.431) | 0.147 |
| sirs_rule (baseline) | 1.00 | 0.967 (0.964-0.970) | 0.056 (0.034-0.079) | 0.033 (0.020-0.050) | 0.042 (0.025-0.061) | 0.032 | 0.615 | 0.018 (0.004-0.032) | 0.099 |

Hourly decisions on the validation split, each model at its own validation-tuned threshold. The utility interval is for that threshold; it does not include threshold-tuning noise. Brackets are 95% intervals from resampling whole stays. A model that never alerts has precision 0 by convention (no predicted positives).
