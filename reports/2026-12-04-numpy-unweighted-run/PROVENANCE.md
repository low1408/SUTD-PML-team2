# Local Run Provenance: Unweighted (`class_weight=None`) NumPy RF & GBDT (Validation Only)

Aggregate outputs only: no model bundle, no patient-level rows, no ward replays, and no held-out test evaluations.

## Run Metadata

| Field | Value |
|---|---|
| Run date (UTC) | `2026-12-04T07:23:46+00:00` |
| Base git commit | `67798c39dcb9bbe5bd73a391f4d9cc04540f7165` + local working-tree changes (`factory.py` `class_weight="none"` TOML normalization; `policy.py` fine `0.001` threshold grid over `[0.000, 0.153]`) |
| Data mode | `physionet` (`data/physionet/combined.parquet`, SHA-256 `85f044951122bff3…`) |
| Split manifest | `data/physionet/splits.csv` (seed `42`, SHA-256 `c71b3b34f59a0bf0…`) |
| Cohort sizes | Train: 11,183 stays (435,449 h) · Calibration: 3,051 stays (117,195 h) · Validation: 3,051 stays (118,668 h) |
| Feature contract | 276 causal features (`window_hours=6`, SHA-256 `8416b94b46c872ce…`) |
| Hyperparameter config | `run/models_numpy_rf_gb_unweighted.toml` (SHA-256 `629a197b93060a29…`) — identical hyperparameters to AWS v9 (`reports/results/tuning/tuned_models.toml`), with `class_weight = "none"` |
| Operating policy | Budget `0.20` false alerts / non-septic patient-day · `6 h` cooldown · `0.001` threshold grid over `[0.000, 0.153]` |
| Environment | Python `3.13.5`, NumPy `2.5.4`, pandas `3.1.1`, scikit-learn `1.7.2` |
| Test splits scored? | **No** (validation only; `internal_test` and Hospital B untouched) |

---

## Comparison Log: `class_weight="balanced"` (AWS v9) vs. `class_weight=None` (Local Run)

### 1. Full Hospital A Cohort (11,183 train / 3,051 cal / 3,051 val stays)

Both runs share the exact same `combined.parquet` (`85f04495…`), `splits.csv` (`c71b3b34…`, seed 42), 276 causal features (`8416b94b…`), and tuned hyperparameters for `numpy_random_forest` (`n_estimators=100, max_depth=8, max_features=83, min_samples_leaf=40`) and `numpy_gradient_boosting` (`n_estimators/max_iter=200, learning_rate=0.03, max_leaf_nodes=7, min_samples_leaf=50, l2_regularization=2.0`).

| Model | Run | Class weight | Threshold grid | Chosen thr | AUROC | Avg. Precision | Uncal → Cal Brier | Early recall | False alerts / day | Hourly utility (95% CI) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `numpy_gradient_boosting` | AWS v9 (`c25799fb`) | `balanced` | `0.01` | `0.060` | `0.8299` | `0.1347` | `0.1580 → 0.0199` | `52.9%` | `0.147` | `0.3753` (`0.324–0.421`) |
| **`numpy_gradient_boosting`** | **2026-12-04 local** | **`None`** | **`0.001`** | **`0.051`** | **`0.8314`** | **`0.1432`** | **`0.0199 → 0.0198`** | **`60.2%`** | **`0.193`** | **`0.4035`** (`0.353–0.450`) |
| `numpy_random_forest` | AWS v9 (`c25799fb`) | `balanced` | `0.01` | `0.050` | `0.8205` | `0.1224` | `0.1332 → 0.0201` | `57.4%` | `0.147` | `0.3808` (`0.331–0.429`) |
| **`numpy_random_forest`** | **2026-12-04 local** | **`None`** | **`0.001`** | **`0.042`** | `0.8169` | **`0.1244`** | **`0.0200 → 0.0200`** | **`58.6%`** | **`0.197`** | **`0.3903`** (`0.340–0.438`) |

**Key findings on the full cohort:**
- **Calibration out of the box:** Removing `class_weight="balanced"` drops uncalibrated Brier from `0.1332–0.1580` to `0.0199–0.0200`, already better than the constant-prior baseline (`0.0213`) before Platt scaling runs.
- **Gradient boosting gains across every metric:** `numpy_gradient_boosting` (`None` + `0.001` grid) gained **+0.0282 utility** (`0.4035`), **+0.0085 AP** (`0.1432`), **+0.0015 AUROC** (`0.8314`), and **+7.3 pp early recall** (`60.2%`) at `0.193` false alerts/day.
- **1-SE selection note:** `select_candidate` still chose `numpy_random_forest` (`0.3903`) under the marginal 1-SE rule (`0.4035 - 0.3903 = 0.0132 < SE 0.0255`), even though `numpy_gradient_boosting` dominated on every individual metric including lower false-alert burden (`0.193` vs. `0.197`/day).

### 2. Controlled Subsample Isolation (3,000 train / 1,500 cal / 3,051 val stays)

To separate the effect of `class_weight` from the `0.001` threshold grid, both settings were evaluated on the exact same fine `0.001` grid and coarse `0.01` grid:

| Model | Class weight | AUROC | AP | Uncal → Cal Brier | Fine `0.001` Util (thr, FA/d) | Coarse `0.01` Util (thr, FA/d) | Paired $\Delta U$ (`None - bal`, 95% CI) |
|---|---|---:|---:|---:|---:|---:|---|
| `numpy_random_forest` | `balanced` | `0.7993` | `0.1230` | `0.0976 → 0.0202` | `0.3417` (`0.051`, 0.190) | `0.3011` (`0.06`, 0.114) | `+0.0204` (`-0.019` to `+0.058`) |
| `numpy_random_forest` | `None` | `0.8099` | `0.1223` | `0.0201 → 0.0201` | `0.3621` (`0.044`, 0.146) | `0.3609` (`0.04`, 0.194) | |
| `numpy_gradient_boosting` | `balanced` | `0.8130` | `0.1236` | `0.1420 → 0.0201` | `0.3714` (`0.050`, 0.189) | `0.3714` (`0.05`, 0.189) | `+0.0016` (`-0.020` to `+0.021`) |
| `numpy_gradient_boosting` | `None` | `0.8152` | `0.1213` | `0.0201 → 0.0201` | `0.3730` (`0.046`, 0.189) | `0.3649` (`0.05`, 0.149) | *(uncalibrated `None`: `0.3746`)* |

---

## Reproduce

```bash
python -m sepsis_warning train \
  --data data/physionet/combined.parquet \
  --output artifacts/train_numpy_unweighted \
  --models-config reports/2026-12-04-numpy-unweighted-run/run/models_numpy_rf_gb_unweighted.toml \
  --numpy-models-only --skip-data-checks --importance-repeats 0
python -m sepsis_warning model-report \
  --run artifacts/train_numpy_unweighted \
  --output artifacts/report_numpy_unweighted
```

---

## Files Included

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `reports/2026-12-04-numpy-unweighted-run/FIGURES.md` | 2569 | `328da1df693f491f…` |
| `reports/2026-12-04-numpy-unweighted-run/environment.json` | 297 | `f143b30175623787…` |
| `reports/2026-12-04-numpy-unweighted-run/fig_calibration.png` | 86683 | `cb80d406b3e0b08c…` |
| `reports/2026-12-04-numpy-unweighted-run/fig_confusion.png` | 90479 | `7128b916823d2e4a…` |
| `reports/2026-12-04-numpy-unweighted-run/fig_loss_curves.png` | 60636 | `7ade9cfd79a88353…` |
| `reports/2026-12-04-numpy-unweighted-run/fig_metrics_bars.png` | 67227 | `261bdf776be7f8a2…` |
| `reports/2026-12-04-numpy-unweighted-run/fig_pr_curves.png` | 136505 | `622985fdbb4aa32e…` |
| `reports/2026-12-04-numpy-unweighted-run/fig_threshold_tradeoff.png` | 108800 | `5165c34a2eba6362…` |
| `reports/2026-12-04-numpy-unweighted-run/figures_manifest.json` | 5063 | `300d4d6b779b8c09…` |
| `reports/2026-12-04-numpy-unweighted-run/metrics_table.csv` | 1981 | `ff404c6514985898…` |
| `reports/2026-12-04-numpy-unweighted-run/metrics_table.md` | 1186 | `c2b304abf76d963b…` |
| `reports/2026-12-04-numpy-unweighted-run/run/calibration.json` | 14932 | `26e5db0e36b41785…` |
| `reports/2026-12-04-numpy-unweighted-run/run/candidate_details.json` | 6436 | `be1ab25ae63d01dc…` |
| `reports/2026-12-04-numpy-unweighted-run/run/config.json` | 8364 | `6b9677ac4a6814a8…` |
| `reports/2026-12-04-numpy-unweighted-run/run/manifest.json` | 1708 | `2c49b90cd0404832…` |
| `reports/2026-12-04-numpy-unweighted-run/run/metrics.json` | 20621 | `e767948dac9a361c…` |
| `reports/2026-12-04-numpy-unweighted-run/run/models_numpy_rf_gb_unweighted.toml` | 654 | `629a197b93060a29…` |
| `reports/2026-12-04-numpy-unweighted-run/run/run_metadata.json` | 1547 | `f4309f353a38468e…` |
| `reports/2026-12-04-numpy-unweighted-run/run/selection_metrics.json` | 20621 | `e767948dac9a361c…` |
| `reports/2026-12-04-numpy-unweighted-run/run/validation_models.csv` | 1186 | `6d72d4e823b95a4c…` |
| `reports/2026-12-04-numpy-unweighted-run/run/validation_threshold_sweep.csv` | 14339 | `1073e29d0adbd559…` |
| `reports/2026-12-04-numpy-unweighted-run/subgroup_table.csv` | 3031 | `62fe4d6c57020ca9…` |
| `reports/2026-12-04-numpy-unweighted-run/subgroup_table.md` | 2004 | `d4e18b50e7f5f452…` |

## Skipped on Purpose

| Source file | Why |
|---|---|
| `artifacts/report_numpy_unweighted/fig_failure_examples.png` | individual stay trajectories (patient-level) |
| `artifacts/train_numpy_unweighted/model.joblib` | model bundle stays out of Git |
| `artifacts/train_numpy_unweighted/replay.html` | patient-level ward replay |
| `artifacts/train_numpy_unweighted/split_manifest.csv` | per-stay patient IDs |
| `artifacts/train_numpy_unweighted/validation_predictions.csv` | patient-level hourly rows |
| `artifacts/train_numpy_unweighted/validation_scores.csv` | patient-level hourly scores |
