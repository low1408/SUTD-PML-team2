| Rank | Measurement | Columns | Drop in average precision | Share of the model's average precision |
|---:|---|---:|---:|---:|
| 1 | ICULOS | 1 | 0.0745 (sd 0.0004) | 61.4% |
| 2 | FiO2 | 8 | 0.0142 (sd 0.0012) | 11.7% |
| 3 | Temp | 8 | 0.0110 (sd 0.0009) | 9.0% |
| 4 | Lactate | 8 | 0.0093 (sd 0.0027) | 7.6% |
| 5 | HR | 8 | 0.0068 (sd 0.0009) | 5.6% |
| 6 | Resp | 8 | 0.0060 (sd 0.0011) | 5.0% |
| 7 | Calcium | 8 | 0.0057 (sd 0.0018) | 4.7% |
| 8 | Phosphate | 8 | 0.0022 (sd 0.0018) | 1.8% |
| 9 | Platelets | 8 | 0.0017 (sd 0.0005) | 1.4% |
| 10 | BUN | 8 | 0.0017 (sd 0.0006) | 1.4% |
| 11 | BaseExcess | 8 | 0.0012 (sd 0.0003) | 1.0% |
| 12 | HospAdmTime | 1 | 0.0010 (sd 0.0001) | 0.8% |
| 13 | SaO2 | 8 | 0.0010 (sd 0.0008) | 0.8% |
| 14 | AST | 8 | 0.0009 (sd 0.0010) | 0.8% |
| 15 | DBP | 8 | 0.0009 (sd 0.0001) | 0.7% |

| | Kind of feature | Columns | Drop in average precision | Share of the model's average precision |
|---:|---|---:|---:|---:|
|  | static | 4 | 0.0751 (sd 0.0007) | 61.9% |
|  | measurement_pattern | 136 | 0.0329 (sd 0.0022) | 27.1% |
|  | measured_values | 136 | 0.0255 (sd 0.0017) | 21.0% |

random_forest on the validation split: average precision 0.121 before shuffling. Each row shuffles every column built from one measurement (or every column of one kind) together, 3 times; top 15 of 38 measurements shown, all in `feature_importance.csv`. Correlated groups share importance, so drops do not add up. `measurement_pattern` is whether and when something was measured, which reflects care practice as well as physiology; `ICULOS` is hours since ICU admission.
