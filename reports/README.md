# Reports Index

All committed aggregate outputs in `reports/` (no patient-level files, no `.joblib` model bundles).

## Canonical Final Submission Run (Latest)

| Folder | Date (UTC) | Run / Model | Scope |
|---|---|---|---|
| [`results/`](results/PROVENANCE.md) | 2026-12-03 | AWS pipeline `c25799fb` (model **v9**, `numpy_random_forest`) | Tuned NumPy candidates, validation tables & figures, tuning results, approval registry, drift summary, and full SHA-256 provenance (`PROVENANCE.md`). Kept at `results/` because Workflow 3 (`3-train-and-release.yml`) and `scripts/collect_results.py` write here. |
| [`results_test/`](results_test/evaluation_metrics.json) | 2026-12-03 | AWS pipeline `c25799fb` (model **v9**, frozen evaluation) | Aggregate held-out metrics on Hospital A internal test (3,051 stays) and Hospital B external test (20,000 stays). Kept at `results_test/` for Workflow 3 and `scripts/collect_results.py`. |
| [`final/`](final/report.md) | — | Course final report | Final report draft ([`report.md`](final/report.md)) tied to `results/` and `results_test/`. |

## Chronological Historical & Reference Runs

| Folder | Date | Run / Model | Scope |
|---|---|---|---|
| [`2026-11-26-final-validation/`](2026-11-26-final-validation/report.md) | 2026-11-26 | Archived AWS snapshot (`hist_gradient_boosting`) | Earlier end-to-end validation snapshot (superseded by `results/` v9). |
| [`2026-12-01-numpy-local-run/`](2026-12-01-numpy-local-run/README.md) | 2026-12-01 | Local Windows run (`369a8d9`, untuned NumPy models) | Validation-only aggregate results of the 3 untuned hand-written NumPy models (`numpy_gradient_boosting` utility 0.398). |
| [`2026-12-03-reference-sklearn-v8/`](2026-12-03-reference-sklearn-v8/README.md) | 2026-12-03 | AWS pipeline `eaa61476` (model **v8**, scikit-learn reference) | Validation-only scikit-learn reference table confirming NumPy parity. |
| [`2026-12-04-numpy-unweighted-run/`](2026-12-04-numpy-unweighted-run/PROVENANCE.md) | 2026-12-04 | Local full-cohort run (`class_weight=None` + `0.001` threshold grid) | Validation-only comparison of unweighted vs. balanced `numpy_random_forest` (`0.3903`) and `numpy_gradient_boosting` (`0.4035`), with full provenance and SHA-256 manifest. |

## Shared EDA & Rule Baselines

| Folder | Contents |
|---|---|
| [`baselines/`](baselines/baseline_metrics.csv) | SIRS rule baseline metrics and validation threshold sweep. |
| [`figures/`](figures/README.md) | Hospital A (train) vs. Hospital B exploratory comparison figures and summary CSVs. |
