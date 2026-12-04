| Rank | Measurement | Columns | Drop in average precision | Share of the model's average precision |
|---:|---|---:|---:|---:|
| 1 | ICULOS | 1 | 0.0903 (sd 0.0008) | 64.9% |
| 2 | Temp | 8 | 0.0227 (sd 0.0004) | 16.3% |
| 3 | SBP | 8 | 0.0081 (sd 0.0011) | 5.8% |
| 4 | Resp | 8 | 0.0071 (sd 0.0017) | 5.1% |
| 5 | FiO2 | 8 | 0.0054 (sd 0.0004) | 3.9% |
| 6 | HR | 8 | 0.0045 (sd 0.0006) | 3.3% |
| 7 | Hgb | 8 | 0.0035 (sd 0.0018) | 2.5% |
| 8 | HospAdmTime | 1 | 0.0034 (sd 0.0032) | 2.4% |
| 9 | BUN | 8 | 0.0034 (sd 0.0006) | 2.4% |
| 10 | Hct | 8 | 0.0033 (sd 0.0003) | 2.3% |
| 11 | O2Sat | 8 | 0.0028 (sd 0.0004) | 2.0% |
| 12 | Lactate | 8 | 0.0026 (sd 0.0009) | 1.9% |
| 13 | Platelets | 8 | 0.0025 (sd 0.0007) | 1.8% |
| 14 | PTT | 8 | 0.0023 (sd 0.0004) | 1.6% |
| 15 | Calcium | 8 | 0.0022 (sd 0.0004) | 1.6% |

| | Kind of feature | Columns | Drop in average precision | Share of the model's average precision |
|---:|---|---:|---:|---:|
|  | static | 4 | 0.0922 (sd 0.0016) | 66.3% |
|  | measured_values | 136 | 0.0525 (sd 0.0006) | 37.8% |
|  | measurement_pattern | 136 | 0.0151 (sd 0.0025) | 10.9% |

numpy_gradient_boosting on the validation split: average precision 0.139 before shuffling. Each row shuffles every column built from one measurement (or every column of one kind) together, 3 times; top 15 of 38 measurements shown, all in `feature_importance.csv`. Correlated groups share importance, so drops do not add up. `measurement_pattern` is whether and when something was measured, which reflects care practice as well as physiology; `ICULOS` is hours since ICU admission.
