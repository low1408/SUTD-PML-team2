| Scope | Attribute | Group | Stays | Septic stays | Recall | Precision | Hourly utility | False alerts / non-septic patient-day |
|---|---|---|---:|---:|---:|---:|---:|---:|
| validation | all | all stays | 3,051 | 268 | 0.487 (0.427-0.541) | 0.125 (0.111-0.139) | 0.398 (0.347-0.447) | 0.185 (0.165-0.204) |
| validation | sex | female | 1,299 | 119 | 0.474 (0.401-0.565) | 0.123 (0.102-0.147) | 0.382 (0.306-0.454) | 0.186 (0.154-0.215) |
| validation | sex | male | 1,752 | 149 | 0.497 (0.412-0.566) | 0.127 (0.106-0.146) | 0.410 (0.342-0.474) | 0.184 (0.158-0.211) |
| validation | sex | *largest gap (best - worst)* | | | 0.023 (0.002-0.137) | | 0.028 (0.002-0.134) | |
| validation | age_band | <45 | 432 | 41 | 0.551 (0.382-0.671) | 0.165 (0.127-0.222) | 0.483 (0.324-0.581) | 0.233 (0.167-0.304) |
| validation | age_band | 45-64 | 1,134 | 87 | 0.544 (0.430-0.639) | 0.129 (0.108-0.155) | 0.449 (0.350-0.524) | 0.180 (0.151-0.211) |
| validation | age_band | 65-79 | 1,054 | 98 | 0.446 (0.369-0.538) | 0.111 (0.093-0.133) | 0.349 (0.289-0.421) | 0.184 (0.155-0.219) |
| validation | age_band | 80+ | 431 | 42 | 0.397 (0.261-0.542) | 0.114 (0.085-0.156) | 0.319 (0.201-0.442) | 0.155 (0.115-0.216) |
| validation | age_band | *largest gap (best - worst)* | | | 0.154 (0.080-0.349) | | 0.163 (0.089-0.319) | |

numpy_gradient_boosting at its frozen threshold 0.06, on the validation split (hospital A). Hourly decisions; brackets are 95% intervals from resampling whole stays. The gap is the best group minus the worst; with several groups it is pushed upward by chance, so read it with its interval. A gap whose interval is wide means the data cannot tell the groups apart, not that they are equal.

Not checked: attributes the dataset does not record (ethnicity, language, insurance, admission diagnosis); combinations of attributes (for example women aged 80+); gender is recorded as two values only. Differences in how often each group is measured are not separated from differences in the model.
