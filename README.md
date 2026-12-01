# Early sepsis warning across hospitals

A research pipeline for hourly sepsis-warning experiments on the PhysioNet/CinC
Challenge 2019 data. It uses classical machine-learning models, causal
patient-level features, an explicit alert policy, and a held-out source cohort
for external evaluation.

**Research software only:** scores are not diagnoses or treatment advice.
`SepsisLabel` is already shifted six hours before the challenge-defined onset;
the model estimates that benchmark label, not a clinically validated six-hour
risk.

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

## Find the right guide

| Goal | Start here |
|---|---|
| Understand the repository and code | [Code map and data contracts](docs/agent-repository-guide.md) |
| Run a real-data ML experiment | [Real-data workflow](docs/testing/real-data.md) |
| Measure the deployed API | [AWS API performance test](docs/testing/performance.md) |
| Understand the dataset and evaluation boundaries | [Data profile](docs/data-profile.md), [validation plan](docs/clinical-use-design-and-validation-plan.md) |
| Version private data | [Data versioning](docs/data-versioning.md) |
| Track experiments and review models | [MLflow and registry](docs/mlflow.md) |
| Run the scoring API or local Docker stack | [Serving](docs/serving.md), [local production-like stack](docs/local-production.md) |
| Review monitoring and runbooks | [Monitoring plan](docs/monitoring-plan.md), [runbooks](docs/runbooks/README.md) |
| Run the four GitHub workflows (deploy, train and release, demo and monitor) | [Run order](docs/RUN-ORDER.md), [every choice and the GitHub setup](docs/WORKFLOWS.md) |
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

## Local run: NumPy models on the real data (validation only)

On 1 Dec 2026, the three hand-written NumPy models (PR #68) were trained locally
on the real PhysioNet data at commit `369a8d9`. NumPy gradient boosting was
selected, with validation utility 0.398 against 0.379 for the team's selected
scikit-learn random forest. The test splits were not scored.

| Model (hospital A validation, 3,051 stays) | Utility (95% CI) | AUROC | Avg. precision | False alerts / non-septic patient-day | Septic stays warned early |
|---|---:|---:|---:|---:|---:|
| **NumPy gradient boosting (selected)** | **0.398 (0.351-0.443)** | **0.831** | **0.139** | **0.185** | **57.8%** |
| NumPy random forest | 0.334 (0.281-0.381) | 0.818 | 0.116 | 0.140 | 51.6% |
| NumPy logistic regression | 0.250 (0.210-0.296) | 0.795 | 0.105 | 0.151 | 47.1% |
| Constant prior | 0.000 | 0.500 | 0.022 | 0.000 | 0% |
| *Team: scikit-learn random forest, tuned (selected)* | *0.379 (0.331-0.436)* | *0.817* | *0.121* | *0.177* | *56.1%* |
| *Team: scikit-learn gradient boosting, tuned* | *0.383 (0.329-0.439)* | *0.832* | *0.145* | *0.169* | *56.1%* |

- **Not like-for-like:** the scikit-learn rows use the tuned settings from the
  AWS run; the NumPy rows use the untuned defaults in `models.toml`.
- **Overlapping intervals:** NumPy gradient boosting's interval overlaps both
  tuned scikit-learn models, so the gap may be noise.
- **Open question:** tune NumPy gradient boosting the same way and compare again
  before deciding anything.

To repeat it, save the config below as `artifacts/models_numpy_only.toml`, then
run `prepare`, `split` and:

```bash
python -m sepsis_warning train --data data/physionet/combined.parquet --output artifacts/train_numpy \
  --mlflow-uri sqlite:///artifacts/mlflow.db --models-config artifacts/models_numpy_only.toml
```

<details>
<summary>artifacts/models_numpy_only.toml</summary>

```toml
[constant_prior]
kind = "sklearn.constant_prior"
complexity = 0

[numpy_logistic_regression]
kind = "numpy.logistic_regression"
complexity = 1
params = { C = 0.3, class_weight = "balanced" }

[numpy_random_forest]
kind = "numpy.random_forest"
complexity = 2
params = { n_estimators = 80, max_depth = 8, min_samples_leaf = 20 }

[numpy_gradient_boosting]
kind = "numpy.gradient_boosting"
complexity = 3
params = { learning_rate = 0.06, max_iter = 100, max_leaf_nodes = 15, l2_regularization = 2.0 }
```

</details>

The run takes about 27 minutes on one CPU. Each NumPy model runs single-threaded
and the models fit one after another.

## Data and result safety

Keep downloaded patient records, model bundles, and patient-level predictions
under the ignored `data/` and `artifacts/` directories. Never commit or share
them. Freeze features, calibration, model, and alert policy before calling
`evaluate` on either test split; do not retune against hospital B and describe
it as an untouched test.

The detailed project report is a draft at
[`reports/final/report.md`](reports/final/report.md). Consult the documentation
index for experiment design, infrastructure, operational details, and archived
project records.
