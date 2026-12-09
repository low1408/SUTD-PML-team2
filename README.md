# Early sepsis warning across hospitals

A research pipeline for hourly sepsis-warning experiments on the PhysioNet/CinC
Challenge 2019 data. It uses classical machine-learning models, causal
patient-level features, an explicit alert policy, and a held-out source cohort
for external evaluation.

**Research software only:** scores are not diagnoses or treatment advice.
`SepsisLabel` is already shifted six hours before the challenge-defined onset;
the model estimates that benchmark label, not a clinically validated six-hour
risk.

## Demo: the ICU ward screen (hospital → API → alert)

This is what a care team would see. Each bed is scored every ICU hour by
sending its record to the scoring API (`POST /score`, one request per bed,
the way a hospital's integration engine would call it). A bed turns amber when
its risk crosses the threshold, an alert is sent to the feed on the right, and
the same bed stays quiet for 6 hours (cooldown).

![ICU ward replay: 12 beds scored hourly through the scoring API](docs/design/ward-replay-api-synthetic.png)

- **Open the interactive page:**
  [`docs/design/ward-replay-api-synthetic.html`](docs/design/ward-replay-api-synthetic.html).
  Open it in a browser and press **Play** or drag the hour slider; the bundled
  preview works offline. Tick **Show outcomes (hindsight)** to see which beds
  really became septic. **Score via Lambda** optionally sends only the
  synthetic vitals to the configured scoring URL and replaces the preview
  scores with API results.
- **What it uses:** invented (synthetic) patients. The bundled preview uses a
  random forest trained on synthetic data; live mode uses whichever model is
  loaded by the configured scoring API, which may be trained on real data.
  Model outputs on invented data are a software demo, not clinical evidence.
  Real patient pages are never committed.
- **Before live browser scoring:** host the page over HTTPS and configure the
  scoring Function URL's CORS allowlist for that exact page origin, `GET` and
  `POST`, and the `content-type` request header. The current SAM template uses
  IAM authentication, which browser JavaScript cannot safely sign; direct
  browser scoring therefore also requires an explicitly public Function URL.
  Do not put AWS credentials in the page. Each `/score` request uses a generated
  demo ID and may write synthetic alert rows to the API's alert ledger.
- **Rebuild it through the API yourself:**

```bash
python -m pip install -e ".[serve]"
python -m sepsis_warning demo --data data/synthetic --output artifacts/demo --numpy-models-only
python -m sepsis_warning serve --model artifacts/demo/model.joblib &      # scoring API on :8000
python -m sepsis_warning ward --api-url http://127.0.0.1:8000 --data data/synthetic \
    --output artifacts/ward/ward-api.html                                  # every bed-hour goes through the API
# (on synthetic data the demo may select a different model than the committed page)
```

  The same `ward --api-url ... --sign` command can point at the deployed AWS
  endpoint (IAM-signed). More detail: [ICU ward replay](docs/ward-replay.md),
  [serving](docs/serving.md).

## Quick start

Python 3.12 or newer:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
python -m sepsis_warning demo
MPLBACKEND=Agg python -m unittest discover -s tests -v
```

The demo generates synthetic data and writes to `artifacts/demo/`. It needs no
PhysioNet download or AWS account. Choose a new output directory if that path
already exists. Synthetic results validate software behavior only; they are
not evidence of model performance.

## Live dashboards

- **Evidently AI:** [http://54.79.166.227:8000/](http://54.79.166.227:8000/)
- **MLflow:** [http://16.178.222.241:5000](http://16.178.222.241:5000)

## Find the right guide

| Goal | Start here |
|---|---|
| Run the whole pipeline step by step and see the results (Jupyter) | [notebooks/run_full_project.ipynb](notebooks/run_full_project.ipynb) |
| Understand the repository and code | [Code map and data contracts](docs/agent-repository-guide.md) |
| Run a real-data ML experiment | [Real-data workflow](docs/testing/real-data.md) |
| Measure the deployed API | [AWS API performance test](docs/testing/performance.md) |
| Understand the dataset and evaluation boundaries | [Data profile](docs/data-profile.md), [validation plan](docs/clinical-use-design-and-validation-plan.md) |
| Version private data | [Data versioning](docs/data-versioning.md) |
| Track experiments and review models | [MLflow and registry](docs/mlflow.md) |
| Run the scoring API or local Docker stack | [Serving](docs/serving.md), [local production-like stack](docs/local-production.md) |
| Review monitoring and runbooks | [Monitoring plan](docs/monitoring-plan.md), [runbooks](docs/runbooks/README.md) |
| Run the four GitHub workflows (deploy, train and release, demo and monitor) | [Run order](docs/RUN-ORDER.md), [every choice and the GitHub setup](docs/WORKFLOWS.md) | for old github action runs check - https://github.com/leothelucifer/SUTD-PML-team2/actions/
| Understand CI/CD | [CI/CD guide](docs/cicd.md) |
| Set up AWS or inspect infrastructure | [Deploy to an AWS account](docs/deploy-to-any-account.md), [CloudFormation](infra/cloudformation/README.md) |
| Browse all documentation | [Documentation index](docs/README.md) |

## Repository map

| Path | Responsibility |
|---|---|
| [`src/sepsis_warning/data`](src/sepsis_warning/data) | Read and validate records, prepare Parquet, download data, and persist patient splits |
| [`src/sepsis_warning/features`](src/sepsis_warning/features) | Causal, patient-local feature construction |
| [`src/sepsis_warning/models`](src/sepsis_warning/models) | Candidate models, probability scoring, and alert policy |
| [`src/sepsis_warning/training`](src/sepsis_warning/training) | Training and grouped hyperparameter search |
| [`src/sepsis_warning/evaluation`](src/sepsis_warning/evaluation) | Baselines, frozen evaluation, and cohort analyses |
| [`src/sepsis_warning/lifecycle`](src/sepsis_warning/lifecycle) | MLflow tracking, registry, model manifests, and promotion gates |
| [`src/sepsis_warning/serving`](src/sepsis_warning/serving) | Scoring API, client, and alert persistence |
| [`src/sepsis_warning/monitoring`](src/sepsis_warning/monitoring) | Prediction logs and drift-monitoring checks |
| [`scripts`](scripts) / [`tests`](tests) | Data and CI helpers / unit, contract, and regression tests |

The command-line interface is [`src/sepsis_warning/cli.py`](src/sepsis_warning/cli.py);
run `python -m sepsis_warning --help` for the current command list.

## Real-data results: tuned AWS v9 run and untuned local NumPy run

Two committed aggregate result sets are stored in this repository:

- **AWS pipeline run `c25799fb` (model version 9, 3 Dec 2026, tuned NumPy models):** in
  [`reports/results/`](reports/results/PROVENANCE.md) (validation) and
  [`reports/results_test/evaluation_metrics.json`](reports/results_test/evaluation_metrics.json) (frozen internal and
  Hospital B test splits). Tuned with `--numpy-models-only --trials 6 --folds 3`. `numpy_random_forest` was selected
  (threshold 0.05, 6 h cooldown): validation utility 0.381, internal test utility 0.351 (early recall 53.9%, FA/day
  0.145), Hospital B external test utility 0.174 (early recall 35.4%, FA/day 0.084, AUROC 0.780, AP 0.059).
- **Local untuned NumPy run (1 Dec 2026, validation only):** in
  [`reports/2026-12-01-numpy-local-run/`](reports/2026-12-01-numpy-local-run/README.md), trained at commit `369a8d9` using the untuned
  defaults in `models.toml`. `numpy_gradient_boosting` was selected on validation (utility 0.398). The test splits were
  not scored.

| Model (hospital A validation, 3,051 stays) | Utility (95% CI) | AUROC | Avg. precision | False alerts / non-septic patient-day | Septic stays warned early |
|---|---:|---:|---:|---:|---:|
| **AWS v9: NumPy random forest, tuned (selected)** | **0.381 (0.331-0.429)** | **0.820** | **0.122** | **0.147** | **57.4%** |
| AWS v9: NumPy gradient boosting, tuned | 0.375 (0.324-0.421) | 0.830 | 0.135 | 0.147 | 52.9% |
| AWS v9: NumPy logistic regression, tuned | 0.250 (0.210-0.295) | 0.796 | 0.105 | 0.149 | 47.1% |
| *Local untuned: NumPy gradient boosting (selected)* | *0.398 (0.351-0.443)* | *0.831* | *0.139* | *0.185* | *57.8%* |
| *Local untuned: NumPy random forest* | *0.334 (0.281-0.381)* | *0.818* | *0.116* | *0.140* | *51.6%* |
| *Local untuned: NumPy logistic regression* | *0.250 (0.210-0.296)* | *0.795* | *0.105* | *0.151* | *47.1%* |
| Constant prior | 0.000 | 0.500 | 0.022 | 0.000 | 0% |

- **Overlapping intervals:** the validation utility intervals of tuned `numpy_random_forest` (0.331-0.429), tuned
  `numpy_gradient_boosting` (0.324-0.421), and untuned `numpy_gradient_boosting` (0.351-0.443) all overlap.
- **Note on intervals:** utility intervals above are from each run's `selection_metrics.json`; `metrics_table.md`
  reports slightly different intervals from `model-report`'s own 200 stay-bootstrap draws.

Full aggregate results (metrics with accuracy, precision, recall and F1, PR and calibration curves, a bias audit by sex
and age, feature importance, and run configs) are in [`reports/results/`](reports/results/PROVENANCE.md) (AWS v9) and
[`reports/2026-12-01-numpy-local-run/`](reports/2026-12-01-numpy-local-run/README.md) (local untuned). To repeat the local untuned run, follow
the [real-data workflow](docs/testing/real-data.md) to prepare and split the data (install `.[tracking]` if using
`--mlflow-uri`), then run:

```bash
python -m sepsis_warning train --data data/physionet/combined.parquet --output artifacts/train_numpy \
  --mlflow-uri sqlite:///artifacts/mlflow.db --models-config reports/2026-12-01-numpy-local-run/run/models_numpy_only.toml
```

The local run takes about 27 minutes on one CPU. Each NumPy model runs single-threaded
and the models fit one after another.

## Data and result safety

Keep downloaded patient records, model bundles, and patient-level predictions
under the ignored `data/` and `artifacts/` directories. Never commit or share
them. Freeze features, calibration, model, and alert policy before calling
`evaluate` on either test split; do not retune against hospital B and describe
it as an untouched test.

## Deliverables & documentation

- **Final submission report:** [`reports/final/report_submission.pdf`](reports/final/report_submission.pdf) ([HTML/Markdown source](reports/final/report_submission_html.md))
- **Final presentation slides (28 slides with embedded demo videos):** [GitHub Release `v1.0-submission`](https://github.com/low1408/SUTD-PML-team2/releases/tag/v1.0-submission)
- **Model card (v9):** [`docs/model-card.md`](docs/model-card.md) · **Team contributions:** [`contributions.md`](contributions.md)
- **Full documentation index:** [`docs/README.md`](docs/README.md) (experiment design, infrastructure, operational details, and archived project records)
