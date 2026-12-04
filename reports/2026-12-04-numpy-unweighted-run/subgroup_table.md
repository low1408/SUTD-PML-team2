| Scope | Attribute | Group | Stays | Septic stays | Recall | Precision | Hourly utility | False alerts / non-septic patient-day |
|---|---|---|---:|---:|---:|---:|---:|---:|
| validation | all | all stays | 3,051 | 268 | 0.482 (0.422-0.539) | 0.120 (0.107-0.135) | 0.390 (0.335-0.441) | 0.197 (0.178-0.216) |
| validation | sex | female | 1,299 | 119 | 0.466 (0.385-0.549) | 0.118 (0.097-0.140) | 0.375 (0.294-0.452) | 0.189 (0.158-0.222) |
| validation | sex | male | 1,752 | 149 | 0.495 (0.402-0.561) | 0.121 (0.101-0.140) | 0.403 (0.318-0.463) | 0.204 (0.179-0.230) |
| validation | sex | *largest gap (best - worst)* | | | 0.028 (0.003-0.138) | | 0.028 (0.002-0.118) | |
| validation | age_band | <45 | 432 | 41 | 0.577 (0.413-0.689) | 0.156 (0.113-0.204) | 0.486 (0.340-0.582) | 0.270 (0.215-0.330) |
| validation | age_band | 45-64 | 1,134 | 87 | 0.528 (0.411-0.631) | 0.120 (0.098-0.147) | 0.427 (0.317-0.511) | 0.196 (0.163-0.228) |
| validation | age_band | 65-79 | 1,054 | 98 | 0.437 (0.356-0.548) | 0.112 (0.092-0.133) | 0.351 (0.287-0.442) | 0.175 (0.144-0.206) |
| validation | age_band | 80+ | 431 | 42 | 0.399 (0.257-0.533) | 0.103 (0.075-0.142) | 0.310 (0.183-0.432) | 0.184 (0.133-0.252) |
| validation | age_band | *largest gap (best - worst)* | | | 0.177 (0.084-0.348) | | 0.176 (0.092-0.308) | |

numpy_random_forest at its frozen threshold 0.04, on the validation split (hospital A). Hourly decisions; brackets are 95% intervals from resampling whole stays. The gap is the best group minus the worst; with several groups it is pushed upward by chance, so read it with its interval. A gap whose interval is wide means the data cannot tell the groups apart, not that they are equal.

Not checked: attributes the dataset does not record (ethnicity, language, insurance, admission diagnosis); combinations of attributes (for example women aged 80+); gender is recorded as two values only. Differences in how often each group is measured are not separated from differences in the model.
