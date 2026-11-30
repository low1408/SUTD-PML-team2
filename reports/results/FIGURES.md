# Figures and tables

Made from `/tmp/sepsis-ecs-u4z_pdo2/model` (validation), seed 42, 200 bootstrap draws over whole stays.

Every figure is recreated by the command below the table; each figure also prints it on the image.

| ID | File | What it shows | Made from | Stay-level data |
|---|---|---|---|---|
| F1 | `fig_pr_curves.png` | Hourly precision against recall for every candidate and the baseline, with each model's tuned operating point marked. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | no (aggregates) |
| F2 | `fig_metrics_bars.png` | Precision, recall, F1, average precision and hourly utility for every model and the baseline. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | no (aggregates) |
| F3 | `fig_threshold_tradeoff.png` | Precision, recall and F1 as the alert threshold moves; the chosen threshold is marked. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | no (aggregates) |
| F4 | `fig_calibration.png` | Observed septic-hour rate against predicted probability. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | no (aggregates) |
| F5 | `fig_confusion.png` | Hourly confusion matrices of the selected model and the SIRS baseline. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | no (aggregates) |
| F7 | `fig_failure_examples.png` | Probability trajectories of missed septic stays and false-alert stays (anonymised). Individual stay trajectories: check this file before it leaves the private artifacts folder. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | yes, keep private |
| F8 | `fig_tuning.png` | Cross-validated average precision of every configuration tried, with the reference and best marked. | `/tmp/sepsis-ecs-u4z_pdo2/input/data/config/tuning_results.csv` | no (aggregates) |
| F10 | `fig_feature_importance.png` | Drop in average precision when all columns built from one measurement, or all columns of one kind, are shuffled. | `feature_importance.csv` | no (aggregates) |
| F6 | (not made) | Training-loss curves: no candidate recorded a training-loss history; only the hand-written NumPy models do (train with --include-numpy-models) | | |

## Tables

The same command writes the tables (aggregates only; copy the `.md` files into the report):

- `metrics_table.md`: Every candidate and the SIRS baseline on validation (also `metrics_table.csv`).
- `subgroup_table.md`: Bias audit: the selected model by recorded sex and age band on validation, with the largest gap (also `subgroup_table.csv`).
- `feature_importance.md`: Grouped permutation importance of the selected model on validation (also `feature_importance.csv`).

## Recreate

```bash
python -m sepsis_warning model-report --run artifacts/real --output reports/results --tuning artifacts/tuning --bootstrap 200
```

Environment and hardware notes: `environment.json`.
