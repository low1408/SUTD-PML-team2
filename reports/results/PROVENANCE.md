# Results from AWS

Collected by the `collect-results` workflow from the private artifact bucket. Aggregate outputs only: no model, no patient-level files, no ward replays.

| | |
|---|---|
| Pipeline run | `1da4a26a-aff6-4e70-a119-4e7cad0285d4` |
| Model version | 5 |
| Collected | 2026-12-01 14:41 UTC |
| Commit | 6c8690a543d961e4ce681ed9b4602ddbd4f92b75 |
| Workflow run | https://github.com/leothelucifer/SUTD-PML-team2/actions/runs/46665836822 |
| Approved by | `arn:aws:sts::<aws-account>:assumed-role/sepsis-dev-EcsPlatform-139JU3M93UX-ApproverTaskRole-BzYRn4YD1v8N/0b5d8edd684a464fb34946f02af1d4b0` |
| Reviewed by | `leothelucifer` |
| Frozen evaluation at | `2026-12-01T14:06:59+00:00` |

## Files

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `reports/results/FIGURES.md` | 2918 | `aab421ea235697eb…` |
| `reports/results/environment.json` | 288 | `c9633b2d35fac2cb…` |
| `reports/results/feature_importance.csv` | 3516 | `02a05d90a9920502…` |
| `reports/results/feature_importance.md` | 1604 | `24ca9d6304561a75…` |
| `reports/results/fig_calibration.png` | 121024 | `7225b953460ddc66…` |
| `reports/results/fig_confusion.png` | 89023 | `c7fa3b388549c941…` |
| `reports/results/fig_feature_importance.png` | 97999 | `669ab2bdb0afa480…` |
| `reports/results/fig_loss_curves.png` | 58486 | `468878cde2377540…` |
| `reports/results/fig_metrics_bars.png` | 86054 | `c51c3fb61201ba80…` |
| `reports/results/fig_pr_curves.png` | 167714 | `05ce5b407af1f37e…` |
| `reports/results/fig_threshold_tradeoff.png` | 97056 | `d52f83011e6e7e22…` |
| `reports/results/fig_tuning.png` | 144327 | `6e569939965c4192…` |
| `reports/results/figures_manifest.json` | 5869 | `c00475296b78038c…` |
| `reports/results/metrics_table.csv` | 3862 | `b48b524aa44d91ac…` |
| `reports/results/metrics_table.md` | 1849 | `1320d96aaf430070…` |
| `reports/results/monitoring/metrics.json` | 6456 | `c179b57e4d9ba431…` |
| `reports/results/registry.json` | 350 | `7b16085df47ea347…` |
| `reports/results/run/candidate_details.json` | 6260 | `3211cc49d89458ad…` |
| `reports/results/run/config.json` | 9355 | `c5464274483d7566…` |
| `reports/results/run/extreme_value_review_train.csv` | 504 | `954018e9bd0c6d97…` |
| `reports/results/run/manifest.json` | 1646 | `7f39f047fb88baed…` |
| `reports/results/run/run_metadata.json` | 1548 | `b9c58642bb7287a5…` |
| `reports/results/run/selection_metrics.json` | 47273 | `ae60c926f10f1ef3…` |
| `reports/results/run/validation_models.csv` | 2325 | `e4f1375a86f748ee…` |
| `reports/results/subgroup_table.csv` | 3047 | `953109dea8ebe733…` |
| `reports/results/subgroup_table.md` | 1998 | `8c2635dffcfec34a…` |
| `reports/results/tuning/tuned_models.toml` | 1410 | `261fe19af590aeb6…` |
| `reports/results/tuning/tuning_best.json` | 2908 | `fee755178e1e8604…` |
| `reports/results/tuning/tuning_results.csv` | 5215 | `d526183b63f7f675…` |
| `reports/results_test/evaluation_metrics.json` | 2670 | `ae2b23bf86ef06a4…` |

## Skipped on purpose

| S3 key | Why |
|---|---|
| `reports/1da4a26a-aff6-4e70-a119-4e7cad0285d4/fig_failure_examples.png` | individual stays: opt in with --include-failure-examples |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/publish/model/publish.json` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/calibration.json` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/feature_importance.csv` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/metrics.json` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/mlflow_run.json` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/model.joblib` | never copied (model.joblib: patient-level, executable or a replay) |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/replay.html` | never copied (replay.html: patient-level, executable or a replay) |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/FIGURES.md` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/environment.json` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/feature_importance.csv` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/feature_importance.md` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/fig_calibration.png` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/fig_confusion.png` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/fig_failure_examples.png` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/fig_feature_importance.png` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/fig_loss_curves.png` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/fig_metrics_bars.png` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/fig_pr_curves.png` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/fig_threshold_tradeoff.png` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/fig_tuning.png` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/figures_manifest.json` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/metrics_table.csv` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/metrics_table.md` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/subgroup_table.csv` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/report/subgroup_table.md` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/split_manifest.csv` | never copied (split_manifest: patient-level, executable or a replay) |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/validation_predictions.csv` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/validation_scores.csv` | not on the allowlist |
| `training-output/1da4a26a-aff6-4e70-a119-4e7cad0285d4/training/model/validation_threshold_sweep.csv` | not on the allowlist |
