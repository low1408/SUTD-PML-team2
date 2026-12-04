# Local run of the NumPy models (validation only)

Aggregate results of training the three hand-written NumPy models (PR #68) on the
real PhysioNet data, on a Windows laptop on 1 Dec 2026, at commit `369a8d9`. The
summary is in the [main README](../../README.md#real-data-results-tuned-aws-v9-run-and-untuned-local-numpy-run).
The test splits were not scored.

NumPy gradient boosting was selected: validation utility 0.398 at 0.185 false alerts
per non-septic patient-day. The team's tuned AWS v9 NumPy run (`numpy_random_forest`
selected, validation utility 0.381) is in [`reports/results/`](../results/); that run
used tuned settings (`--numpy-models-only --trials 6 --folds 3`) whereas this local run
used the untuned defaults in `models.toml`.

## What is here

| Path | What it holds |
|---|---|
| `metrics_table.md` / `.csv` | Every candidate and the SIRS baseline: accuracy, precision, recall, F1, average precision, AUROC, utility, false alerts |
| `subgroup_table.md` / `.csv` | Bias audit of the selected model by sex and age band, with 95% intervals |
| `feature_importance.md` / `.csv` | Permutation importance of the selected model by measurement |
| `fig_*.png` | Figures F1-F6 and F10; `FIGURES.md` gives each one's recreate command |
| `figures_manifest.json`, `environment.json` | File hashes and package versions behind the figures |
| `run/` | The `train` outputs: selection, per-model validation metrics, calibration, threshold sweep, config, model manifest, and `models_numpy_only.toml` |

## Left out on purpose

These stay in the private `artifacts/` folder, as the repository's data rules require:

- `fig_failure_examples.png` (F7): trajectories of individual stays.
- `validation_predictions.csv`, `validation_scores.csv`, `split_manifest.csv`, `replay.html`: patient-level rows.
- `model.joblib`: model bundles stay out of git.

In `run/config.json`, `data_root` was changed from the local absolute path to
`data/physionet/combined.parquet`; nothing else was edited.

## Recreate it

With the PhysioNet data prepared and split (see the main README):

```bash
python -m sepsis_warning train --data data/physionet/combined.parquet --output artifacts/train_numpy \
  --mlflow-uri sqlite:///artifacts/mlflow.db --models-config reports/2026-12-01-numpy-local-run/run/models_numpy_only.toml
python -m sepsis_warning model-report --run artifacts/train_numpy --output artifacts/report_numpy
```

`train` took 27 minutes on one CPU. The utility interval in `metrics_table.md`
(0.347-0.447) differs slightly from the one in `run/validation_models.csv`
(0.351-0.443) because `model-report` draws its own bootstrap resamples.
