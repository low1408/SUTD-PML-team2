| Scope | Attribute | Group | Stays | Septic stays | Recall | Precision | Hourly utility | False alerts / non-septic patient-day |
|---|---|---|---:|---:|---:|---:|---:|---:|
| validation | all | all stays | 3,051 | 268 | 0.458 (0.404-0.518) | 0.132 (0.116-0.149) | 0.380 (0.327-0.438) | 0.132 (0.118-0.149) |
| validation | sex | female | 1,299 | 119 | 0.447 (0.372-0.539) | 0.129 (0.106-0.153) | 0.369 (0.301-0.439) | 0.123 (0.098-0.150) |
| validation | sex | male | 1,752 | 149 | 0.467 (0.382-0.546) | 0.133 (0.111-0.157) | 0.389 (0.319-0.454) | 0.139 (0.122-0.163) |
| validation | sex | *largest gap (best - worst)* | | | 0.019 (0.001-0.134) | | 0.020 (0.004-0.119) | |
| validation | age_band | <45 | 432 | 41 | 0.503 (0.322-0.616) | 0.171 (0.127-0.217) | 0.441 (0.275-0.533) | 0.167 (0.126-0.222) |
| validation | age_band | 45-64 | 1,134 | 87 | 0.515 (0.413-0.625) | 0.140 (0.114-0.169) | 0.432 (0.339-0.521) | 0.126 (0.101-0.150) |
| validation | age_band | 65-79 | 1,054 | 98 | 0.418 (0.339-0.516) | 0.117 (0.093-0.141) | 0.337 (0.265-0.417) | 0.131 (0.110-0.159) |
| validation | age_band | 80+ | 431 | 42 | 0.389 (0.252-0.533) | 0.115 (0.085-0.155) | 0.312 (0.193-0.436) | 0.120 (0.086-0.163) |
| validation | age_band | *largest gap (best - worst)* | | | 0.125 (0.052-0.324) | | 0.129 (0.068-0.285) | |

numpy_random_forest at its frozen threshold 0.05, on the validation split (hospital A). Hourly decisions; brackets are 95% intervals from resampling whole stays. The gap is the best group minus the worst; with several groups it is pushed upward by chance, so read it with its interval. A gap whose interval is wide means the data cannot tell the groups apart, not that they are equal.

Not checked: attributes the dataset does not record (ethnicity, language, insurance, admission diagnosis); combinations of attributes (for example women aged 80+); gender is recorded as two values only. Differences in how often each group is measured are not separated from differences in the model.
