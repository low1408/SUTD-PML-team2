| Scope | Attribute | Group | Stays | Septic stays | Recall | Precision | Hourly utility | False alerts / non-septic patient-day |
|---|---|---|---:|---:|---:|---:|---:|---:|
| validation | all | all stays | 3,051 | 268 | 0.456 (0.404-0.515) | 0.132 (0.117-0.148) | 0.381 (0.329-0.435) | 0.147 (0.133-0.163) |
| validation | sex | female | 1,299 | 119 | 0.453 (0.380-0.550) | 0.129 (0.106-0.154) | 0.372 (0.301-0.452) | 0.147 (0.121-0.172) |
| validation | sex | male | 1,752 | 149 | 0.458 (0.376-0.530) | 0.135 (0.113-0.157) | 0.388 (0.319-0.451) | 0.146 (0.129-0.170) |
| validation | sex | *largest gap (best - worst)* | | | 0.005 (0.002-0.119) | | 0.016 (0.002-0.111) | |
| validation | age_band | <45 | 432 | 41 | 0.462 (0.285-0.586) | 0.162 (0.120-0.203) | 0.407 (0.244-0.521) | 0.194 (0.143-0.249) |
| validation | age_band | 45-64 | 1,134 | 87 | 0.521 (0.421-0.622) | 0.141 (0.117-0.173) | 0.440 (0.348-0.524) | 0.143 (0.120-0.167) |
| validation | age_band | 65-79 | 1,054 | 98 | 0.434 (0.351-0.531) | 0.120 (0.097-0.146) | 0.350 (0.283-0.431) | 0.148 (0.124-0.174) |
| validation | age_band | 80+ | 431 | 42 | 0.367 (0.231-0.510) | 0.115 (0.088-0.157) | 0.301 (0.183-0.418) | 0.110 (0.081-0.145) |
| validation | age_band | *largest gap (best - worst)* | | | 0.154 (0.064-0.336) | | 0.139 (0.068-0.296) | |

numpy_random_forest at its frozen threshold 0.05, on the validation split (hospital A). Hourly decisions; brackets are 95% intervals from resampling whole stays. The gap is the best group minus the worst; with several groups it is pushed upward by chance, so read it with its interval. A gap whose interval is wide means the data cannot tell the groups apart, not that they are equal.

Not checked: attributes the dataset does not record (ethnicity, language, insurance, admission diagnosis); combinations of attributes (for example women aged 80+); gender is recorded as two values only. Differences in how often each group is measured are not separated from differences in the model.
