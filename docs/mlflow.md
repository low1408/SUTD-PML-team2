# MLflow tracking and model registry (L01)

Everything stays in one local SQLite file, `artifacts/mlflow.db`, with run and
model files next to it in `artifacts/mlartifacts/`. Both are Git-ignored. Only
local stores are accepted (`sqlite:`, `file:` or a localhost server); a shared
or cloud server needs team approval first.

```bash
pip install -e ".[tracking]"
```

Use `sqlite:///artifacts/mlflow.db`. MLflow 3 refuses the old `file:` store
(it is in maintenance mode), and the model registry needs a database.

## Selection runs

```bash
python -m sepsis_warning train --data data/physionet/combined.parquet --output artifacts/run-001 \
  --splits-summary data/physionet/splits.csv.summary.json \
  --mlflow-uri sqlite:///artifacts/mlflow.db
mlflow ui --backend-store-uri sqlite:///artifacts/mlflow.db     # http://127.0.0.1:5000
```

Experiment `sepsis-warning-selection`, one parent run per `train` or `demo`:

| Run | What is logged |
|---|---|
| Parent | Tags: data mode, selected model, `research_only`. Params: seed, split and DVC hashes, feature-contract hash, git commit, package versions. Metrics: the selected model's **validation** metrics and threshold. Artifacts: `config.json`, `selection_metrics.json`, `validation_models.csv`, `run_metadata.json`, `candidate_details.json`. |
| One nested run per candidate | Tags: candidate name, implementation (`numpy`, `sklearn` or `reference`), whether it was selected. Params: the model's settings and its validation threshold. Metrics: validation AUROC, AP, Brier, utility, false alerts per non-septic patient-day, early detection, lead time, fit time. Step metric `training_loss` when the model records one (the NumPy models' Newton and boosting losses). |

Never logged: held-out test results (internal test, hospital B), patient-level
predictions, the split manifest, replay or ward pages, raw data. `train`
does not score the test splits at all, so selection runs can only hold
validation numbers. The run also logs `manifest.json` (versions, hashes and
validation metrics of the selected bundle).

## What else a run records (lineage and observability)

| Where | What was added |
|---|---|
| Datasets column, every `tune`, `train` and `evaluate` run | The split, its stay and hour counts, the data mode and the hashes of the source Parquet and `splits.csv`. The dataset behind each entry is a one-row summary table, never patient rows. `tune` lists `train`; `train` lists `train`, `calibration` and `validation`; `evaluate` lists `internal_test+external_test`. |
| Selection run, Charts tab | Step metrics `validation_sweep.utility`, `validation_sweep.early_detection_recall` and `validation_sweep.false_alert_events_per_nonseptic_patient_day`, one point per threshold (step = threshold x 1000, since thresholds below 0.153 are 0.001 apart), so the operating-point trade-off is a curve. Runs logged before 2026-12-04, including model v9's selection run, used threshold x 100, so their fine-grid points share steps; read those from the CSV. The same numbers are in the artifact `validation_threshold_sweep.csv`. |
| Selection run, artifacts | `feature_importance.csv` (grouped permutation importance, measurement groups only). |
| Evaluation run (`sepsis-warning-evaluation`) | Hourly precision, recall, F1, specificity and accuracy under `internal_test.*` and `external_test.*`, beside utility, AUROC, AP, Brier and the alert metrics. Artifact `evaluation_metrics.json` (aggregates only). Tags: `model_version`, `model_uri`, `bundle_sha256`, `selection_run_id`, and `pipeline_run` when the model came from the cloud pipeline. |
| Experiments | Each project experiment has a description saying which split it may hold. A description a person wrote is never replaced. |
| Registered model `sepsis-warning` | A description and scope tags (`scope`, `model_family`, `feature_count`, `feature_causality`, `target`), set only when blank. Each version has a signature (input and output schema) and a made-up input example: two hours with every measurement missing. |
| `model-report --mlflow-uri` | Attaches the aggregate tables and figures (`metrics_table`, `subgroup_table`, `feature_importance.md`, `fig_pr_curves.png`, `fig_calibration.png`, `fig_feature_importance.png`) to the selection run, and `test_metrics_table` to the evaluation run when `--evaluation` is given. Both folders must have been logged with `--mlflow-uri` first. `fig_failure_examples.png` shows individual stays and is never attached. |
| Optuna search | `tune --search optuna` (workflow 3 `train_options` with `optuna search`) replaces random sampling with Optuna: a seeded TPE sampler proposes each next configuration, and a median pruner stops a trial after a fold when its running mean average precision is below the median of the earlier trials at that fold. **The rule:** same score (mean average precision over the patient-grouped folds of the training split), same folds, the reference settings scored first in full and never pruned, then up to `trials` further distinct configurations (a configuration proposed twice is not fitted twice), at most `5 x trials` proposals. A pruned trial is kept with the folds it finished (`pruned` column in `tuning_results.csv`, `pruned=true` tag on its MLflow child run) and is never the winner. The parent run records `search`. Needs `pip install -e ".[tuning]"`; the default random search needs nothing extra. With three folds the early stop rests on one noisy fold, so a good configuration can occasionally be pruned: the saving is time (mostly for the slow NumPy gradient boosting), not a better optimum. |
| Step traces (AWS) | Each ECS pipeline step that has a tracking address (tune, train, evaluate and publish, promote, monitor reference) opens one MLflow trace span, `pipeline-step <mode>`, in the `my-experiment` experiment (Traces tab). It records only the mode, the pipeline run id and the step's settings (`data_source`, `limit`, `force`, `trials`, `folds`, `search`, `include_numpy_models`, `seed`, `git_commit`): never the environment, the bucket, a reviewer's name, the data or a model. A failing step's span is marked as an error. It uses the address the step already uses for its runs, so no new network path is opened. Switch it off with `HP_tracing=false` in the step's environment. A tracing problem is printed and ignored. It shows the steps and their timing, not what happens inside the training code; the runs and child runs show that. |
| Tables | The aggregate CSVs `tuning_results.csv` (tuning parent run, `tables/`), `validation_models.csv` (selection run, `tables/`), and `metrics_table.csv`, `subgroup_table.csv` and `test_metrics_table.csv` (`model-report/tables/`) are also logged with `mlflow.log_table`, so the UI shows them as sortable, filterable tables and `mlflow.load_table` reads them back across runs. The plain files stay attached. Only these allow-listed names are accepted, never a stay-level file; a table over 2,000 rows is skipped. The PR and calibration figures stay plain PNG artifacts: the UI already previews them, and `log_figure` would only save the same picture. |
| Tuning run, written live | `tune` with `--mlflow-uri` (and the AWS Tune step) opens the `tune` parent run when the search starts and adds each configuration as a nested run as soon as its cross-validation finishes, so a running step can be watched and a lost step leaves its trials behind. The winner's `best` tag is set when its model's search is done; the hashes, the dataset summary and the aggregate files are added at the end. The parent run is `FAILED` with an `error` tag if the search raises. `log_tuning` still writes the same runs after the fact. A tracking problem is printed once and the logging stops; it never stops the search. |
| Resources run (`sepsis-warning-resources`) | `train` with `--mlflow-uri` (and the AWS Train step) records CPU and memory while it fits, as MLflow system metrics (`system/cpu_utilization_percentage`, `system/system_memory_usage_megabytes`, ...) in a `train` run tagged with the pipeline run id. At the end it logs `peak.cpu_percent`, `mean.cpu_percent`, `peak.system_memory_mb`, the process's own `peak.process_rss_mb` and `peak.largest_child_rss_mb`, and, where the container exposes them, `container.memory_limit_mb` and `peak.container_memory_mb`. Compare the peak with the limit to see whether the task size (4 vCPU, 16 GB on AWS) is right. The tuning parent run carries the same figures. It needs `psutil` (in the `tracking` extra); without it the peak figures from the operating system are still logged. Switch it off with `--no-system-metrics` or `HP_log_system_metrics=false`. |
| `sepsis-warning-monitoring` | The Evidently report job logs the aggregate drift numbers (rows, drifted share, score drift, alert-rate ratio, bundle hash) when `--mlflow-uri` or `MLFLOW_TRACKING_URI` is set. |

The signature is enforced by MLflow's own `pyfunc` loader: send `ICULOS` as whole hours (an integer column) and the
measurements as `float64` columns (`frame[columns].astype(float)`). The scoring API does not use the pyfunc loader.

## Registry

```bash
# Register the selected bundle as a new version; it becomes @candidate
python -m sepsis_warning train ... --mlflow-uri sqlite:///artifacts/mlflow.db --register-model

# After the team has reviewed that version (model card, tests, validation results)
python -m sepsis_warning promote --version 3 --reviewed-by "Kaiyuan"

# Serve whatever @production points at; the bundle's SHA-256 is checked before loading
pip install -e ".[serve]"
python -m sepsis_warning serve --model-uri models:/sepsis-warning@production
```

| Piece | Meaning |
|---|---|
| Registered model `sepsis-warning` | One version per registered bundle: calibrated model, feature list, window, threshold and cooldown. |
| Version tags | `bundle_sha256`, model name, threshold, cooldown, window, synthetic flag, data mode, git commit, feature-contract and split hashes. |
| `@candidate` | Set automatically to the newest registered bundle. Nothing serves it by default. |
| `@production` | Moved only by `promote`, which runs the promotion gates (`gates.py`: beats the no-model reference and SIRS at the same alert budget, within the budget, calibrated; `--require-real-data` also refuses synthetic models), needs `--reviewed-by`, and records the approver's identity (`production_approved_by`; on AWS it must differ from `registered_by`). The version records `production_reviewed_by`, `production_promoted_at` and `previous_production`. |
| Rollback | `promote --version <previous_production> --reviewed-by <name>`; `promote` prints the exact command. |

A registered version is the freeze record: it fixes the model, features,
calibration and threshold, with hashes that show which data, split and code
produced it. Internal-test and hospital-B results come from that version
once, in the separate `sepsis-warning-evaluation` experiment:

```bash
python -m sepsis_warning evaluate --data data/physionet/combined.parquet \
  --model-uri models:/sepsis-warning/3 --output artifacts/evaluation-v3
```

The version is tagged `frozen_evaluated_at`; a second `evaluate` on it is
refused. The split's hash must match the one in the model's manifest.

The model can also be loaded with MLflow's standard loader, which checks the
same hash and scores through the API's validation and feature code:

```python
import mlflow
model = mlflow.pyfunc.load_model("models:/sepsis-warning@production")
scores = model.predict(hourly_rows)   # columns: stay_id, ICULOS and the model inputs
```

## Safety notes

- A bundle is a Joblib file, which can run code when loaded. It is loaded only
  after its SHA-256 matches the `bundle_sha256` recorded at registration.
- Local runs use SQLite. The current AWS setup uses an ECS-hosted MLflow
  service with PostgreSQL; do not expose a tracking server or database publicly.
- The scoring images do not include MLflow. In AWS, `publish` copies the
  registered bundle to S3 and the service loads it with its pinned hash.

## On AWS: ECS-backed MLflow

The current deployment runs MLflow on ECS backed by PostgreSQL. The
workflow 2 (`scale-up` and `scale-to-zero`) starts and stops the MLflow service and database; this
avoids paying for them while idle. See the [ECS runbook](ecs-runbook.md) for
the current components and the [workflow reference](WORKFLOWS.md) for the
controls. AWS workflows configure the tracking URI; use the local SQLite
examples above only for local experiments.

## Optional legacy backend

The repository retains an optional SageMaker MLflow integration. It is not
the default deployment. See the [legacy SageMaker design](aws-serverless.md)
and [`adapters/aws/sagemaker_train.py`](../src/sepsis_warning/adapters/aws/sagemaker_train.py)
before enabling that backend.
