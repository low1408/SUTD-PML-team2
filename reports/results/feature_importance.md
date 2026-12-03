| Rank | Measurement | Columns | Drop in average precision | Share of the model's average precision |
|---:|---|---:|---:|---:|
| 1 | ICULOS | 1 | 0.0729 (sd 0.0004) | 59.6% |
| 2 | FiO2 | 8 | 0.0186 (sd 0.0007) | 15.2% |
| 3 | Lactate | 8 | 0.0130 (sd 0.0029) | 10.6% |
| 4 | Calcium | 8 | 0.0118 (sd 0.0004) | 9.6% |
| 5 | Temp | 8 | 0.0117 (sd 0.0011) | 9.5% |
| 6 | Phosphate | 8 | 0.0061 (sd 0.0040) | 5.0% |
| 7 | Magnesium | 8 | 0.0054 (sd 0.0027) | 4.4% |
| 8 | HR | 8 | 0.0038 (sd 0.0003) | 3.1% |
| 9 | BUN | 8 | 0.0034 (sd 0.0010) | 2.8% |
| 10 | Resp | 8 | 0.0032 (sd 0.0002) | 2.6% |
| 11 | PTT | 8 | 0.0029 (sd 0.0009) | 2.3% |
| 12 | Creatinine | 8 | 0.0025 (sd 0.0010) | 2.1% |
| 13 | Hct | 8 | 0.0024 (sd 0.0008) | 1.9% |
| 14 | TroponinI | 8 | 0.0020 (sd 0.0010) | 1.7% |
| 15 | pH | 8 | 0.0016 (sd 0.0007) | 1.3% |

| | Kind of feature | Columns | Drop in average precision | Share of the model's average precision |
|---:|---|---:|---:|---:|
|  | static | 4 | 0.0735 (sd 0.0006) | 60.1% |
|  | measured_values | 136 | 0.0496 (sd 0.0015) | 40.5% |
|  | measurement_pattern | 136 | 0.0134 (sd 0.0013) | 10.9% |

numpy_random_forest on the validation split: average precision 0.122 before shuffling. Each row shuffles every column built from one measurement (or every column of one kind) together, 3 times; top 15 of 38 measurements shown, all in `feature_importance.csv`. Correlated groups share importance, so drops do not add up. `measurement_pattern` is whether and when something was measured, which reflects care practice as well as physiology; `ICULOS` is hours since ICU admission.
