# Results from AWS

Collected by the `collect-results` workflow from the private artifact bucket. Aggregate outputs only: no model, no patient-level files, no ward replays.

| | |
|---|---|
| Pipeline run | `394b9228-c385-44dd-9b70-afd139b10957` |
| Model version | 6 |
| Collected | 2026-12-02 05:21 UTC |
| Commit | 1bf0f89053f3b7899347f72ca245c403cbe22f8e |
| Workflow run | https://github.com/leothelucifer/SUTD-PML-team2/actions/runs/46816222556 |
| Approved by | `arn:aws:sts::<aws-account>:assumed-role/sepsis-dev-EcsPlatform-139JU3M93UX-ApproverTaskRole-BzYRn4YD1v8N/20504de33c334e82955327d3d98e29e6` |
| Reviewed by | `leothelucifer` |
| Frozen evaluation at | `2026-12-02T04:27:29+00:00` |

## Files

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `reports/results/FIGURES.md` | 2918 | `9a5b5f94265b01d1…` |
| `reports/results/environment.json` | 288 | `c9633b2d35fac2cb…` |
| `reports/results/feature_importance.csv` | 3520 | `2195fa6199d0c730…` |
| `reports/results/feature_importance.md` | 1607 | `bee9fa9dd26975d7…` |
| `reports/results/fig_calibration.png` | 97072 | `3672cbb679677b5c…` |
| `reports/results/fig_confusion.png` | 89301 | `7089dc736db82b3f…` |
| `reports/results/fig_feature_importance.png` | 98114 | `428a033e2f9d8e6b…` |
| `reports/results/fig_loss_curves.png` | 58764 | `11a61054155e1aca…` |
| `reports/results/fig_metrics_bars.png` | 72311 | `f97d91ff15b26001…` |
| `reports/results/fig_pr_curves.png` | 144137 | `a6af4756c149a94c…` |
| `reports/results/fig_threshold_tradeoff.png` | 105574 | `e06001b38eed5495…` |
| `reports/results/fig_tuning.png` | 151364 | `a018485a6baea189…` |
| `reports/results/figures_manifest.json` | 5875 | `9e0dbbd23d25eb53…` |
| `reports/results/metrics_table.csv` | 2455 | `42f058775f5aad7f…` |
| `reports/results/metrics_table.md` | 1357 | `3319cf72f38841c6…` |
| `reports/results/monitoring/metrics.json` | 6443 | `a54cd1b296f67ef7…` |
| `reports/results/registry.json` | 350 | `8a3c7c4bbe6754a9…` |
| `reports/results/run/candidate_details.json` | 6823 | `d770ba3515bd0a9a…` |
| `reports/results/run/config.json` | 9354 | `9756fe8a23fb3d02…` |
| `reports/results/run/extreme_value_review_train.csv` | 504 | `954018e9bd0c6d97…` |
| `reports/results/run/manifest.json` | 1706 | `340e68ce25d0f49f…` |
| `reports/results/run/run_metadata.json` | 1548 | `4a37238d5b3b272e…` |
| `reports/results/run/selection_metrics.json` | 27539 | `84635b4265c11c7e…` |
| `reports/results/run/validation_models.csv` | 1469 | `dc7e8633bf752c80…` |
| `reports/results/subgroup_table.csv` | 3041 | `1bf67999d414b641…` |
| `reports/results/subgroup_table.md` | 2004 | `daf0a4606f0802ad…` |
| `reports/results/tuning/tuned_models.toml` | 1409 | `3eac76a759d65617…` |
| `reports/results/tuning/tuning_best.json` | 2554 | `4411a659359880dd…` |
| `reports/results/tuning/tuning_results.csv` | 4270 | `419c142658658b97…` |
| `reports/results_test/evaluation_metrics.json` | 2675 | `ed361f4e8d927952…` |

## Skipped on purpose

| S3 key | Why |
|---|---|
| `reports/394b9228-c385-44dd-9b70-afd139b10957/fig_failure_examples.png` | individual stays: opt in with --include-failure-examples |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/publish/model/publish.json` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/calibration.json` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/feature_importance.csv` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/metrics.json` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/mlflow_run.json` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/model.joblib` | never copied (model.joblib: patient-level, executable or a replay) |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/replay.html` | never copied (replay.html: patient-level, executable or a replay) |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/FIGURES.md` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/environment.json` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/feature_importance.csv` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/feature_importance.md` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/fig_calibration.png` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/fig_confusion.png` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/fig_failure_examples.png` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/fig_feature_importance.png` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/fig_loss_curves.png` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/fig_metrics_bars.png` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/fig_pr_curves.png` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/fig_threshold_tradeoff.png` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/fig_tuning.png` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/figures_manifest.json` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/metrics_table.csv` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/metrics_table.md` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/subgroup_table.csv` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/report/subgroup_table.md` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/split_manifest.csv` | never copied (split_manifest: patient-level, executable or a replay) |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/validation_predictions.csv` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/validation_scores.csv` | not on the allowlist |
| `training-output/394b9228-c385-44dd-9b70-afd139b10957/training/model/validation_threshold_sweep.csv` | not on the allowlist |
