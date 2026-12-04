# scikit-learn reference models (validation only)

These scikit-learn models exist only to check that the hand-written NumPy models are competitive. They are **not** the project's
models and no test-split result of theirs is reported here. Source: pipeline run eaa61476 (registry model v8), random search,
6 configurations per model, patient-grouped 3-fold cross-validation on the training split, seed 42.
Validation split: 3,051 hospital A stays, threshold tuned to 0.2 false alerts per non-septic patient-day.

| Model | Validation utility | Utility SE | AUROC | Average precision | False alerts per non-septic patient-day | Early-detection recall |
|---|---:|---:|---:|---:|---:|---:|
| constant_prior | 0.000 | 0.0000 | 0.500 | 0.022 | 0.000 | 0.000 |
| logistic_regression | 0.250 | 0.0214 | 0.796 | 0.105 | 0.149 | 0.471 |
| random_forest | 0.379 | 0.0259 | 0.817 | 0.121 | 0.177 | 0.561 |
| hist_gradient_boosting | 0.383 | 0.0257 | 0.832 | 0.145 | 0.169 | 0.561 |

The NumPy models were tuned separately (Optuna), so this shows the hand-written models are competitive, not that they are identical.
Same-split NumPy numbers are in `reports/results/run/selection_metrics.json` after the NumPy-only run (model v9) is collected.
