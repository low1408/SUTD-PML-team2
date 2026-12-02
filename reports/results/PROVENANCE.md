# Results from AWS

Collected by the `collect-results` workflow from the private artifact bucket. Aggregate outputs only: no model, no patient-level files, no ward replays.

| | |
|---|---|
| Pipeline run | `c658239b-5bf8-4a28-8539-4fe3dfa90cf6` |
| Model version | 7 |
| Collected | 2026-12-02 12:48 UTC |
| Commit | f3a711667a790dd639c4e8fa6c9dd414ea6bb883 |
| Workflow run | https://github.com/leothelucifer/SUTD-PML-team2/actions/runs/46884364038 |
| Approved by | `arn:aws:sts::<aws-account>:assumed-role/sepsis-dev-EcsPlatform-139JU3M93UX-ApproverTaskRole-BzYRn4YD1v8N/a7f49a4b9dca4b96925265eec8ab588d` |
| Reviewed by | `leothelucifer` |
| Frozen evaluation at | `2026-12-02T09:10:05+00:00` |

## Files

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `reports/results/FIGURES.md` | 2918 | `43e3e903f864446c…` |
| `reports/results/environment.json` | 288 | `c9633b2d35fac2cb…` |
| `reports/results/feature_importance.csv` | 3476 | `0bad59473ff6d133…` |
| `reports/results/feature_importance.md` | 1604 | `c0aae191b665e57c…` |
| `reports/results/fig_calibration.png` | 97964 | `0378288965dd5832…` |
| `reports/results/fig_confusion.png` | 89464 | `502d33b6279d3aa6…` |
| `reports/results/fig_feature_importance.png` | 99444 | `0ffa3d09467a8f93…` |
| `reports/results/fig_loss_curves.png` | 60719 | `dd91a9cb084c6839…` |
| `reports/results/fig_metrics_bars.png` | 72292 | `2f9a18ba71c65a13…` |
| `reports/results/fig_pr_curves.png` | 147068 | `287e413b1b84d8ef…` |
| `reports/results/fig_threshold_tradeoff.png` | 104017 | `756c6e624a2d65c2…` |
| `reports/results/fig_tuning.png` | 147648 | `e9de753759e90f98…` |
| `reports/results/figures_manifest.json` | 5875 | `9eea8f343f7f39b3…` |
| `reports/results/metrics_table.csv` | 2457 | `c9b31a2cf32eb71c…` |
| `reports/results/metrics_table.md` | 1357 | `3529ac654c4c6fa0…` |
| `reports/results/monitoring/metrics.json` | 6445 | `0b0d8ba8b68445c6…` |
| `reports/results/registry.json` | 350 | `7d3267ea22e9ee6d…` |
| `reports/results/run/candidate_details.json` | 5547 | `2667427ea99cb3ce…` |
| `reports/results/run/config.json` | 9353 | `2551fb97712d7392…` |
| `reports/results/run/extreme_value_review_train.csv` | 504 | `954018e9bd0c6d97…` |
| `reports/results/run/manifest.json` | 1706 | `e5792cea968bae51…` |
| `reports/results/run/run_metadata.json` | 1548 | `563097092e0a4e89…` |
| `reports/results/run/selection_metrics.json` | 27537 | `85efcb0874a3c62d…` |
| `reports/results/run/validation_models.csv` | 1469 | `79057b544e09f55a…` |
| `reports/results/subgroup_table.csv` | 3041 | `81833276651859b6…` |
| `reports/results/subgroup_table.md` | 2004 | `049c74b7ce85a996…` |
| `reports/results/tuning/tuned_models.toml` | 1408 | `a5047aa72444f363…` |
| `reports/results/tuning/tuning_best.json` | 2677 | `1f53047f69f87346…` |
| `reports/results/tuning/tuning_results.csv` | 4153 | `3d1db1baf47fe4cf…` |
| `reports/results_test/evaluation_metrics.json` | 2672 | `ebfcb07de0068f1e…` |

## Skipped on purpose

| S3 key | Why |
|---|---|
| `reports/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/fig_failure_examples.png` | individual stays: opt in with --include-failure-examples |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/publish/model/publish.json` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/calibration.json` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/feature_importance.csv` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/metrics.json` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/mlflow_run.json` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/model.joblib` | never copied (model.joblib: patient-level, executable or a replay) |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/replay.html` | never copied (replay.html: patient-level, executable or a replay) |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/FIGURES.md` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/environment.json` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/feature_importance.csv` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/feature_importance.md` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/fig_calibration.png` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/fig_confusion.png` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/fig_failure_examples.png` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/fig_feature_importance.png` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/fig_loss_curves.png` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/fig_metrics_bars.png` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/fig_pr_curves.png` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/fig_threshold_tradeoff.png` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/fig_tuning.png` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/figures_manifest.json` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/metrics_table.csv` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/metrics_table.md` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/subgroup_table.csv` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/report/subgroup_table.md` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/split_manifest.csv` | never copied (split_manifest: patient-level, executable or a replay) |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/validation_predictions.csv` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/validation_scores.csv` | not on the allowlist |
| `training-output/c658239b-5bf8-4a28-8539-4fe3dfa90cf6/training/model/validation_threshold_sweep.csv` | not on the allowlist |
