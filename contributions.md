# Team members and contributions

> Course attribution record. The task status below is historical; use the
> [README](README.md) and [documentation index](docs/README.md) for current
> implementation and workflow information.

Team 2, 61.501 Production Ready ML: early sepsis warning on the PhysioNet 2019 challenge data.

This is the contribution statement the project brief asks for. It summarises
[TEAM-TASKS.md](TEAM-TASKS.md), which holds every task's evidence, review history and
acceptance criteria. Live status is in the GitHub issues linked from
[team-status.md](team-status.md). Each status below is the owner's own record in the
tracker, last updated between 2026-11-08 and 2026-12-04. Where a tracker note no longer
matches the repository, the difference is listed under
[Checked against the repository](#checked-against-the-repository-on-2026-11-24).

Before submission: add full names and student IDs (the repository records first names
only), and have each person confirm their section.

## Summary

| Member | Area | Done | In review | In progress | Not started or deferred | Slides |
|---|---|---|---|---|---|---|
| Edwin | Data and baselines | E01, E04, E06 | E02, E03 | E05 | E07 | 4, 5, 9, 10 |
| Jawad | Features and the utility metric | J01 to J06 | | J07 | | 6, 7 |
| Kaiyuan | Models, calibration and alert policy | | K01 to K06 | K07 | | 3, 8, 11, 12 |
| Josh | Temporal feature experiments | H01, H02, H03, H06 | | | H04 (optional), H05 (deferred) | 14 |
| leo | Reproducibility, serving and deployment design | L04 | L01, L02, L03, L05 | L06 | L07 | 16, 17, 18 |
| Mashie | Replay, monitoring, risk and reporting | M02, M04 to M07 | M01 | | M03 (deferred) | 13, 15, 19, 20 |

Slides 1, 2, 21 and 22 (cover, problem, lessons, close) are shared. leo assembled the deck and the video script (PR #99); Mashie moved it to model v9 and rebuilt the `.pptx` (M06).

## Edwin: data and baselines

- **E01 Download and Parquet preparation (done).** `prepare` command
  ([data/prepare.py](src/sepsis_warning/data/prepare.py), [test_prepare.py](tests/test_prepare.py)). Full data:
  40,336 records and 1,552,210 hourly rows, with no hash mismatch against the manifest.
- **E02 Data versioning with DVC (in review).** [dvc.yaml](dvc.yaml), [dvc.lock](dvc.lock),
  [docs/data-versioning.md](docs/data-versioning.md). A fresh clone restored the prepared files with matching hashes.
- **E03 Schema checks with Pandera (in review).** `validate` command ([data/schema.py](src/sepsis_warning/data/schema.py),
  [test_schema.py](tests/test_schema.py)). All stays pass the hard rules; extreme values are counted for review, never rejected.
- **E04 Hospital A and B split (done).** `split` command ([data/splits.py](src/sepsis_warning/data/splits.py),
  [test_splits.py](tests/test_splits.py)): 55/15/15/15 of hospital A, all of hospital B as the external test, seed 42.
- **E05 Exploratory analysis (in progress).** `compare-hospitals` command
  ([evaluation/hospital_comparison.py](src/sepsis_warning/evaluation/hospital_comparison.py)), seven figures in
  [reports/figures](reports/figures/README.md), findings in [docs/hospital-a-vs-b.md](docs/hospital-a-vs-b.md).
- **E06 SIRS rule baseline (done).** `baseline` command ([evaluation/baselines.py](src/sepsis_warning/evaluation/baselines.py),
  [test_baselines.py](tests/test_baselines.py)), results in [reports/baselines](reports/baselines), failure patterns in
  [docs/sirs-failure-patterns.md](docs/sirs-failure-patterns.md). The utility was recomputed independently with the official formula.
- **E07 Slides 4, 5, 9, 10 (not started).**

## Jawad: features and the utility metric

- **J01 to J03 Causal features (done).** The shared builder in [features/core.py](src/sepsis_warning/features/core.py): last value,
  missing now, never seen, hours since seen, and a trailing window of mean, standard deviation, count and change.
  Forward fill stays inside one stay and never uses a later hour.
- **J04 Leakage tests (done).** [test_invariants.py](tests/test_invariants.py): corrupting the next hour leaves earlier
  features unchanged, scoring a prefix matches the full stay, and a deliberately leaking fill is caught.
- **J05 Utility score (done).** `normalized_utility` in [models/policy.py](src/sepsis_warning/models/policy.py) matches the published
  example and is timed on 24,000 patient-hours.
- **J06 Shared feature module (done).** `train`, replay and the scoring service call the same `build_features`; the
  saved column list travels with the model. [scripts/causal_features.py](scripts/causal_features.py) demonstrates it.
- **J07 Slides 6 and 7 (in progress).** Drafted; team review not recorded.

## Kaiyuan: models, calibration and alert policy

- **K01 to K03 Hand-written NumPy models (in review).** Logistic regression
  ([numpy/logistic.py](src/sepsis_warning/models/numpy/logistic.py)), random forest ([numpy/random_forest.py](src/sepsis_warning/models/numpy/random_forest.py))
  and histogram gradient boosting ([numpy/gradient_boosting.py](src/sepsis_warning/models/numpy/gradient_boosting.py),
  [numpy/histogram_trees.py](src/sepsis_warning/models/numpy/histogram_trees.py)), each checked against scikit-learn in
  [test_model_config.py](tests/test_model_config.py). They are optional candidates (`train --include-numpy-models`).
  K03 is a gradient-boosting re-implementation, not LightGBM; the owner is to confirm that this meets the item.
- **K04 Probability calibration (in review).** Platt scaling on a frozen model, fitted on the calibration split
  (`fit_calibrated` in [models/factory.py](src/sepsis_warning/models/factory.py)).
- **K05 Alert threshold and six-hour cooldown (in review).** Threshold tuned to the false-alert budget on validation,
  with the one-standard-error selection rule and bootstrap intervals ([models/policy.py](src/sepsis_warning/models/policy.py),
  [test_utility_weights.py](tests/test_utility_weights.py)).
- **K06 Fairness checks (in review).** Subgroup utility gaps by recorded sex and age band in
  [monitoring/offline.py](src/sepsis_warning/monitoring/offline.py). Age bands are <45, 45-64, 65-79 and 80+.
- **K07 Slides 3, 8, 11, 12 (in progress).**

## Josh: temporal feature experiments

- **H01 HMM forward-pass states (done).** [features/hmm.py](src/sepsis_warning/features/hmm.py) (forward filter and Baum-Welch),
  [scripts/fit_hmm.py](scripts/fit_hmm.py).
- **H02 Signature features (done).** [features/signature.py](src/sepsis_warning/features/signature.py): depth-2 log-signature over a
  trailing six-hour window.
- **H03 Ablation with and without the new features (done).** [scripts/h03_ablation.py](scripts/h03_ablation.py),
  plan in [docs/h03-ablation-plan.md](docs/h03-ablation-plan.md). On validation (3,051 stays) neither feature set
  helps logistic regression or gradient boosting: every 95% paired-bootstrap interval includes zero. Random forest
  with HMM states gains 0.012 average precision (95% interval 0.003 to 0.024), the only one of nine intervals above zero.
- **H04 Optional GMM (not started). H05 Optional GRU (deferred):** deep learning is outside the course rules.
- **H06 Slide 14 (done).** See the [presentation source index](docs/presentation/README.md); the `.pptx` is not rebuilt.

## leo: reproducibility, serving and deployment design

- **L01 MLflow tracking and registry (in review).** [lifecycle/tracking.py](src/sepsis_warning/lifecycle/tracking.py),
  [lifecycle/registry.py](src/sepsis_warning/lifecycle/registry.py), [docs/mlflow.md](docs/mlflow.md). `train --register-model` registers a
  candidate with its hashes; `promote` moves the production alias after a named review; `serve` checks the hash first.
- **L02 FastAPI service (in review).** [serving/service.py](src/sepsis_warning/serving/service.py), [serving/api.py](src/sepsis_warning/serving/api.py):
  `/health`, `/model`, `/score`, `/predict`. Tested for replay parity, prefix scoring and concurrent isolation.
- **L03 Docker image (in review).** [Dockerfile](Dockerfile), [scripts/docker_smoke_test.sh](scripts/docker_smoke_test.sh),
  [docs/serving.md](docs/serving.md): non-root user, pinned requirements, no data or model in the image.
- **L04 CI with GitHub Actions (done).** [1-ci-build.yml](.github/workflows/1-ci-build.yml).
- **L05 Latency tests (in review).** [scripts/latency.py](scripts/latency.py). In the Docker image on 2 CPUs, one client:
  p50 41 ms, p95 67 ms, p99 116 ms for a 24-hour stay. No numeric target is agreed yet.
- **L06 AWS deployment design (in progress).** CloudFormation templates in
  [infra/cloudformation](infra/cloudformation/README.md), checked with cfn-lint in CI. The tracker records that
  nothing is deployed to an AWS account.
- **L07 Slides 16, 17, 18 (not started).**

## Mashie: replay, monitoring, risk and reporting

Mohamad Aklamash Mohamad Shafiq, student ID 1011180. Updated 2026-12-04 against `main` at `7aa4fe3`.

- **M02 Two-speed drift monitoring (done).** [monitoring/offline.py](src/sepsis_warning/monitoring/offline.py) with
  `monitor-setup` and `monitor-replay`, [test_monitoring.py](tests/test_monitoring.py) (20 tests) and
  [docs/monitoring-plan.md](docs/monitoring-plan.md), merged in #52. Twelve checks: six fast ones without labels
  (schema, missingness, input drift, new variables, score drift, alert rate) and six slow ones on settled labels
  (calibration, discrimination, utility, early detection, false-alert burden, and the subgroup gap by sex and age band,
  `subgroup_rows`/`subgroup_gap`). Thresholds come from no-shift windows of hospital A validation; each check has an
  owner and a response; the commands never retrain. On 2026-12-04 the reference was made to pin the saved split by its
  SHA-256 and to refuse a split the model was not trained on (the robustness probe in the report review).
- **Shared scorer (M01, M02).** [models/scoring.py](src/sepsis_warning/models/scoring.py) loads a model bundle only after
  checking its SHA-256 and scores whole cohorts with the frozen threshold and cooldown; used by the frozen `evaluate`,
  both monitoring commands and the Evidently reference. Merged in #52.
- **M01 Hospital B replay (in review).** The replay runs through `monitor-replay --split external_test` and the shared
  scorer. leo added the A-validation-against-B comparison with a stay bootstrap
  ([evaluation/cross_source.py](src/sepsis_warning/evaluation/cross_source.py)) and the `--after-freeze` gate in #81.
  v9's hospital B results are in the report; intervals for them need the v9 bundle, which is only in the private bucket.
- **M04 Model card (done).** [docs/model-card.md](docs/model-card.md) for model v9. The API's selection card
  ([reporting/model_card.py](src/sepsis_warning/reporting/model_card.py)) is leo's serving work.
- **M05 Risk register (done).** [docs/risk-register.md](docs/risk-register.md): 28 risks with likelihood, impact, owner,
  evidence and remaining exposure; reviewed on 2026-11-08, 2026-11-19 (#84) and 2026-12-04 (v9).
- **M06 Final deck assembly (done).** leo assembled the deck and the video script (PR #99). Mashie checked results
  against artifacts in the PR #98 and #99 reviews and, on 2026-12-04, moved all results slides and the cover to v9 and
  rebuilt the `.pptx`.
- **M07 Slides 13, 15, 19, 20 (done).** Hospital B test, explanations (permutation importance), monitoring and
  governance, on v9.
- **M03 SHAP explanations (deferred).** No `shap` dependency was agreed; grouped permutation importance is used instead,
  and the report lists TreeSHAP as future work.
- **Reviews.** The report (PR #98), the presentation and script (PR #99) and both videos, checked against the run
  evidence.

## Checked against the repository on 2026-11-24

These tracker notes are out of date. The tracker rows themselves are unchanged; their owners should update them.

- **K04:** the tracker says the Brier-score promotion gate is only on a branch. [lifecycle/gates.py](src/sepsis_warning/lifecycle/gates.py)
  is in this repository.
- **L06:** the tracker says canary releases, `pipeline.yaml`, `observability.yaml` and `apigw.yaml` are only on a
  branch. All four are in this repository.
- **L04:** `tests.yml` now does more than the tracker lists: Ruff lint, mypy on the serving modules, `pip-audit`, a
  coverage floor, Docker image builds with a smoke test and a latency budget, and CloudFormation lint.
- **K06:** the tracker says no fairness report is recorded. `model-report` now writes a subgroup table by sex, age
  band and hospital with intervals. No table from real data is committed yet.
- **M03:** SHAP is still not started. `train` and `model-report` now give grouped permutation importance instead.

## Work the tracker does not attribute

These parts of the repository have no task in the tracker. Record who built each one so the report's contribution
table is complete.

- Hyperparameter search: `tune` ([training/tuning.py](src/sepsis_warning/training/tuning.py)).
- The one frozen test evaluation: `evaluate` ([evaluation/frozen.py](src/sepsis_warning/evaluation/frozen.py)).
- Results tables and figures: `model-report` ([reporting/model_report.py](src/sepsis_warning/reporting/model_report.py),
  [evaluation/importance.py](src/sepsis_warning/evaluation/importance.py)).
- ICU ward replay: `ward` ([reporting/ward.py](src/sepsis_warning/reporting/ward.py), [docs/ward-replay.md](docs/ward-replay.md)).
- The report draft: [reports/final/report.md](reports/final/report.md).
