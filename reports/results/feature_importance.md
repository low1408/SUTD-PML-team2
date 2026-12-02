| Rank | Measurement | Columns | Drop in average precision | Share of the model's average precision |
|---:|---|---:|---:|---:|
| 1 | ICULOS | 1 | 0.0716 (sd 0.0007) | 57.0% |
| 2 | FiO2 | 8 | 0.0220 (sd 0.0006) | 17.5% |
| 3 | Lactate | 8 | 0.0133 (sd 0.0041) | 10.6% |
| 4 | Calcium | 8 | 0.0124 (sd 0.0008) | 9.9% |
| 5 | Temp | 8 | 0.0109 (sd 0.0015) | 8.7% |
| 6 | BUN | 8 | 0.0061 (sd 0.0008) | 4.9% |
| 7 | HR | 8 | 0.0060 (sd 0.0008) | 4.8% |
| 8 | Phosphate | 8 | 0.0058 (sd 0.0029) | 4.7% |
| 9 | Resp | 8 | 0.0056 (sd 0.0011) | 4.5% |
| 10 | Magnesium | 8 | 0.0034 (sd 0.0033) | 2.7% |
| 11 | SBP | 8 | 0.0033 (sd 0.0008) | 2.7% |
| 12 | SaO2 | 8 | 0.0031 (sd 0.0004) | 2.5% |
| 13 | AST | 8 | 0.0030 (sd 0.0006) | 2.4% |
| 14 | Creatinine | 8 | 0.0027 (sd 0.0013) | 2.2% |
| 15 | HCO3 | 8 | 0.0023 (sd 0.0019) | 1.8% |

| | Kind of feature | Columns | Drop in average precision | Share of the model's average precision |
|---:|---|---:|---:|---:|
|  | static | 4 | 0.0715 (sd 0.0010) | 57.0% |
|  | measured_values | 136 | 0.0538 (sd 0.0016) | 42.9% |
|  | measurement_pattern | 136 | 0.0194 (sd 0.0010) | 15.4% |

numpy_random_forest on the validation split: average precision 0.125 before shuffling. Each row shuffles every column built from one measurement (or every column of one kind) together, 3 times; top 15 of 38 measurements shown, all in `feature_importance.csv`. Correlated groups share importance, so drops do not add up. `measurement_pattern` is whether and when something was measured, which reflects care practice as well as physiology; `ICULOS` is hours since ICU admission.
