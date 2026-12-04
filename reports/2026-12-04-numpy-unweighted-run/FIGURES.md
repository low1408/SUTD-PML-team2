# Figures and tables

Made from `artifacts/train_numpy_unweighted` (validation), seed 42, 200 bootstrap draws over whole stays.

Every figure is recreated by the command below the table; each figure also prints it on the image.

| ID | File | What it shows | Made from | Stay-level data |
|---|---|---|---|---|
| F1 | `fig_pr_curves.png` | Hourly precision against recall for every candidate and the baseline, with each model's tuned operating point marked. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | no (aggregates) |
| F2 | `fig_metrics_bars.png` | Precision, recall, F1, average precision and hourly utility for every model and the baseline. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | no (aggregates) |
| F3 | `fig_threshold_tradeoff.png` | Precision, recall and F1 as the alert threshold moves; the chosen threshold is marked. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | no (aggregates) |
| F4 | `fig_calibration.png` | Observed septic-hour rate against predicted probability. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | no (aggregates) |
| F5 | `fig_confusion.png` | Hourly confusion matrices of the selected model and the SIRS baseline. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | no (aggregates) |
| F6 | `fig_loss_curves.png` | Training loss per iteration for the NumPy models. | `candidate_details.json` | no (aggregates) |
| F7 | `fig_failure_examples.png` | Probability trajectories of missed septic stays and false-alert stays (anonymised). Individual stay trajectories: check this file before it leaves the private artifacts folder. | `validation_scores.csv`, `validation_models.csv`, `selection_metrics.json` | yes, keep private |
| F10 | (not made) | Important features: the run folder has no feature_importance.csv; re-run `train` with the current code (and without --importance-repeats 0) | | |

## Tables

The same command writes the tables (aggregates only; copy the `.md` files into the report):

- `metrics_table.md`: Every candidate and the SIRS baseline on validation (also `metrics_table.csv`).
- `subgroup_table.md`: Bias audit: the selected model by recorded sex and age band on validation, with the largest gap (also `subgroup_table.csv`).

## Recreate

```bash
python -m sepsis_warning model-report --run artifacts/train_numpy_unweighted --output artifacts/report_numpy_unweighted --bootstrap 200 --seed 42
```

Environment and hardware notes: `environment.json`.
