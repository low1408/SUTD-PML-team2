| Scope | Attribute | Group | Stays | Septic stays | Recall | Precision | Hourly utility | False alerts / non-septic patient-day |
|---|---|---|---:|---:|---:|---:|---:|---:|
| validation | all | all stays | 3,051 | 268 | 0.463 (0.405-0.520) | 0.123 (0.108-0.137) | 0.379 (0.331-0.436) | 0.177 (0.162-0.195) |
| validation | sex | female | 1,299 | 119 | 0.471 (0.397-0.566) | 0.123 (0.104-0.144) | 0.384 (0.319-0.465) | 0.174 (0.144-0.201) |
| validation | sex | male | 1,752 | 149 | 0.456 (0.379-0.529) | 0.123 (0.099-0.143) | 0.375 (0.306-0.438) | 0.179 (0.159-0.204) |
| validation | sex | *largest gap (best - worst)* | | | 0.015 (0.002-0.127) | | 0.009 (0.002-0.113) | |
| validation | age_band | <45 | 432 | 41 | 0.513 (0.371-0.625) | 0.154 (0.118-0.205) | 0.443 (0.300-0.540) | 0.229 (0.183-0.289) |
| validation | age_band | 45-64 | 1,134 | 87 | 0.540 (0.436-0.640) | 0.132 (0.111-0.159) | 0.449 (0.355-0.527) | 0.170 (0.146-0.199) |
| validation | age_band | 65-79 | 1,054 | 98 | 0.414 (0.328-0.513) | 0.106 (0.085-0.130) | 0.324 (0.239-0.400) | 0.183 (0.156-0.215) |
| validation | age_band | 80+ | 431 | 42 | 0.367 (0.225-0.510) | 0.112 (0.084-0.151) | 0.298 (0.178-0.423) | 0.129 (0.097-0.165) |
| validation | age_band | *largest gap (best - worst)* | | | 0.173 (0.089-0.362) | | 0.151 (0.094-0.313) | |

random_forest at its frozen threshold 0.05, on the validation split (hospital A). Hourly decisions; brackets are 95% intervals from resampling whole stays. The gap is the best group minus the worst; with several groups it is pushed upward by chance, so read it with its interval. A gap whose interval is wide means the data cannot tell the groups apart, not that they are equal.

Not checked: attributes the dataset does not record (ethnicity, language, insurance, admission diagnosis); combinations of attributes (for example women aged 80+); gender is recorded as two values only. Differences in how often each group is measured are not separated from differences in the model.
