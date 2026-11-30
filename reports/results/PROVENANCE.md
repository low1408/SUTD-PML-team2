# Results from AWS

Collected by the `collect-results` workflow from the private artifact bucket. Aggregate outputs only: no model, no patient-level files, no ward replays.

| | |
|---|---|
| Pipeline run | `6210d146-76e5-466c-abfd-ac6aa019c8fc` |
| Model version | 3 |
| Collected | 2026-11-30 04:39 UTC |
| Commit | cc98d5f600013f1d2134f5b49e337805b92dd7d6 |
| Workflow run | https://github.com/leothelucifer/SUTD-PML-team2/actions/runs/46354422217 |
| Approved by | `arn:aws:sts::<aws-account>:assumed-role/sepsis-dev-EcsPlatform-139JU3M93UX-ApproverTaskRole-BzYRn4YD1v8N/55f85ac0625b4e3093de0ef4ca579232` |
| Reviewed by | `leothelucifer` |
| Frozen evaluation at | `2026-11-30T02:26:10+00:00` |

## Files

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `reports/results/FIGURES.md` | 2959 | `ae7de3e8de71a5c1…` |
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
| `reports/results/figures_manifest.json` | 5655 | `5fe00d2657092ac1…` |
| `reports/results/metrics_table.csv` | 2440 | `27ede016768e78db…` |
| `reports/results/metrics_table.md` | 1344 | `cfe400b025d44e6d…` |
| `reports/results/monitoring/metrics.json` | 6420 | `e4a201364c41984f…` |
| `reports/results/registry.json` | 350 | `35b0555a4ff07a47…` |
| `reports/results/run/candidate_details.json` | 2285 | `ca37050ce766af99…` |
| `reports/results/run/config.json` | 9355 | `a0a82769ad1a6ce7…` |
| `reports/results/run/extreme_value_review_train.csv` | 504 | `954018e9bd0c6d97…` |
| `reports/results/run/manifest.json` | 1646 | `63367b79937552ef…` |
| `reports/results/run/run_metadata.json` | 1318 | `f368c536671b0536…` |
| `reports/results/run/selection_metrics.json` | 27503 | `997ead10f048e04a…` |
| `reports/results/run/validation_models.csv` | 1460 | `9cc35b01adedea8c…` |
| `reports/results/subgroup_table.csv` | 3048 | `b53e500fc695e736…` |
| `reports/results/subgroup_table.md` | 1998 | `8c2635dffcfec34a…` |
| `reports/results/tuning/tuned_models.toml` | 1410 | `261fe19af590aeb6…` |
| `reports/results/tuning/tuning_best.json` | 2722 | `59414a71d55733f0…` |
| `reports/results/tuning/tuning_results.csv` | 5216 | `e7007749b168a4a8…` |
| `reports/results_test/evaluation_metrics.json` | 1754 | `7267fb6dd619cbbc…` |

## Skipped on purpose

| S3 key | Why |
|---|---|
| `reports/6210d146-76e5-466c-abfd-ac6aa019c8fc/fig_failure_examples.png` | individual stays: opt in with --include-failure-examples |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/publish/model/publish.json` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/calibration.json` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/feature_importance.csv` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/metrics.json` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/model.joblib` | never copied (model.joblib: patient-level, executable or a replay) |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/replay.html` | never copied (replay.html: patient-level, executable or a replay) |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/FIGURES.md` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/environment.json` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/feature_importance.csv` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/feature_importance.md` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/fig_calibration.png` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/fig_confusion.png` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/fig_failure_examples.png` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/fig_feature_importance.png` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/fig_metrics_bars.png` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/fig_pr_curves.png` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/fig_threshold_tradeoff.png` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/fig_tuning.png` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/figures_manifest.json` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/metrics_table.csv` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/metrics_table.md` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/subgroup_table.csv` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/report/subgroup_table.md` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/split_manifest.csv` | never copied (split_manifest: patient-level, executable or a replay) |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/validation_predictions.csv` | not on the allowlist |
| `training-output/6210d146-76e5-466c-abfd-ac6aa019c8fc/training/model/validation_scores.csv` | not on the allowlist |
