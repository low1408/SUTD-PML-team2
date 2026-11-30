# Results from AWS

Collected by the `collect-results` workflow from the private artifact bucket. Aggregate outputs only: no model, no patient-level files, no ward replays.

| | |
|---|---|
| Pipeline run | `4613ff37-f741-44b9-baac-45026f896caa` |
| Model version | 4 |
| Collected | 2026-11-30 22:22 UTC |
| Commit | 026d406d9329009757ff55735a6593df74cc70f5 |
| Workflow run | https://github.com/leothelucifer/SUTD-PML-team2/actions/runs/46526140086 |
| Approved by | `arn:aws:sts::<aws-account>:assumed-role/sepsis-dev-EcsPlatform-139JU3M93UX-ApproverTaskRole-BzYRn4YD1v8N/e5c53507fa23434391904f6c7bd91bd1` |
| Reviewed by | `leothelucifer` |
| Frozen evaluation at | `2026-11-30T14:37:07+00:00` |

## Files

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `reports/results/FIGURES.md` | 2959 | `4d991c2933646d0b…` |
| `reports/results/environment.json` | 288 | `c9633b2d35fac2cb…` |
| `reports/results/feature_importance.csv` | 3516 | `02a05d90a9920502…` |
| `reports/results/feature_importance.md` | 1604 | `24ca9d6304561a75…` |
| `reports/results/fig_calibration.png` | 96397 | `ad8bf8106113afb1…` |
| `reports/results/fig_confusion.png` | 89023 | `c7fa3b388549c941…` |
| `reports/results/fig_feature_importance.png` | 97999 | `669ab2bdb0afa480…` |
| `reports/results/fig_metrics_bars.png` | 68366 | `9b82f908a6425f44…` |
| `reports/results/fig_pr_curves.png` | 143573 | `cd68aaa6d23650ce…` |
| `reports/results/fig_threshold_tradeoff.png` | 97056 | `d52f83011e6e7e22…` |
| `reports/results/fig_tuning.png` | 144327 | `6e569939965c4192…` |
| `reports/results/figures_manifest.json` | 5655 | `427946e9f3ef9472…` |
| `reports/results/metrics_table.csv` | 2445 | `968142e3db8a7002…` |
| `reports/results/metrics_table.md` | 1344 | `cfe400b025d44e6d…` |
| `reports/results/monitoring/metrics.json` | 6443 | `99add7eb467f3901…` |
| `reports/results/registry.json` | 350 | `60c834ee3bd817de…` |
| `reports/results/run/candidate_details.json` | 2285 | `759df393503f6b53…` |
| `reports/results/run/config.json` | 9355 | `52975460fe536827…` |
| `reports/results/run/extreme_value_review_train.csv` | 504 | `954018e9bd0c6d97…` |
| `reports/results/run/manifest.json` | 1646 | `05c1c41abb90bf1c…` |
| `reports/results/run/run_metadata.json` | 1548 | `178ebd52480a9434…` |
| `reports/results/run/selection_metrics.json` | 27503 | `997ead10f048e04a…` |
| `reports/results/run/validation_models.csv` | 1460 | `9cc35b01adedea8c…` |
| `reports/results/subgroup_table.csv` | 3047 | `953109dea8ebe733…` |
| `reports/results/subgroup_table.md` | 1998 | `8c2635dffcfec34a…` |
| `reports/results/tuning/tuned_models.toml` | 1410 | `261fe19af590aeb6…` |
| `reports/results/tuning/tuning_best.json` | 2908 | `9dfc8e65f945aedd…` |
| `reports/results/tuning/tuning_results.csv` | 5217 | `88754b6c6a156a7e…` |
| `reports/results_test/evaluation_metrics.json` | 2670 | `7623fcc757fafd98…` |

## Skipped on purpose

| S3 key | Why |
|---|---|
| `reports/4613ff37-f741-44b9-baac-45026f896caa/fig_failure_examples.png` | individual stays: opt in with --include-failure-examples |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/publish/model/publish.json` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/calibration.json` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/feature_importance.csv` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/metrics.json` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/mlflow_run.json` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/model.joblib` | never copied (model.joblib: patient-level, executable or a replay) |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/replay.html` | never copied (replay.html: patient-level, executable or a replay) |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/FIGURES.md` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/environment.json` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/feature_importance.csv` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/feature_importance.md` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/fig_calibration.png` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/fig_confusion.png` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/fig_failure_examples.png` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/fig_feature_importance.png` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/fig_metrics_bars.png` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/fig_pr_curves.png` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/fig_threshold_tradeoff.png` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/fig_tuning.png` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/figures_manifest.json` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/metrics_table.csv` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/metrics_table.md` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/subgroup_table.csv` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/report/subgroup_table.md` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/split_manifest.csv` | never copied (split_manifest: patient-level, executable or a replay) |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/validation_predictions.csv` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/validation_scores.csv` | not on the allowlist |
| `training-output/4613ff37-f741-44b9-baac-45026f896caa/training/model/validation_threshold_sweep.csv` | not on the allowlist |
