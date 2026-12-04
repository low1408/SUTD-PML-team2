"""Post-audit validation ablation: diagnosing and mitigating the 80+ age disparity.

Reproduces the frozen v9 NumpyRandomForest (class_weight="balanced", 100 trees,
max_depth=8, min_samples_leaf=40, max_features=83), diagnoses per-age-band
calibration, AUROC/AUPRC, and vital-sign profiles, and evaluates both
post-processing (age-stratified thresholds, subgroup Platt recalibration) and
training-time mitigations (3x 80+ upweighting, causal patient-relative baseline
deltas + Age x vital interactions).

Strict split hygiene:
- Models are fitted on Hospital A `train` only.
- All calibrators and thresholds are fitted/tuned on Hospital A `calibration` only.
- All results are evaluated out-of-sample on Hospital A `validation`.
- `internal_test` and `external_test` (Hospital B) are never loaded or scored.

Usage:
    python scripts/age_bias_ablation.py \
        --data data/physionet/combined.parquet \
        --splits data/physionet/splits.csv
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

from sepsis_warning.data.cohorts import load_cohorts
from sepsis_warning.features import META, feature_table
from sepsis_warning.models.numpy.logistic import PlattCalibrator, calibrate_frozen
from sepsis_warning.models.numpy.random_forest import NumpyRandomForest
from sepsis_warning.models.policy import tune_threshold
from sepsis_warning.reporting.model_report import (
    AGE_BINS,
    AGE_LABELS,
    _stay_summary,
    _summaries,
    stay_attributes,
    subgroup_table,
)

V9_RF_PARAMS = {
    "n_estimators": 100,
    "max_depth": 8,
    "min_samples_leaf": 40,
    "max_features": 83,
    "bootstrap": True,
    "class_weight": "balanced",
    "max_bins": 255,
    "seed": 42,
}


def add_age_band(df: pd.DataFrame) -> pd.Series:
    return pd.cut(df["Age"], AGE_BINS, labels=AGE_LABELS, right=False).astype(object)


def eval_variable_threshold(
    frame: pd.DataFrame,
    probs: np.ndarray,
    thresholds_per_row: np.ndarray,
    cooldown: int = 6,
    draws: int = 200,
    seed: int = 42,
) -> pd.DataFrame:
    """Compute subgroup metrics with row-specific thresholds (prob >= thr <=> margin >= 0)."""
    df = frame[["patient_id", "hour", "label", "Age", "Gender"]].copy()
    df["margin"] = probs - thresholds_per_row
    groups = stay_attributes(df)
    return subgroup_table(df, "margin", 0.0, cooldown, groups, scope="validation", draws=draws, seed=seed)


def tune_threshold_for_subset(
    df: pd.DataFrame,
    probs: np.ndarray,
    budget: float = 0.20,
    cooldown: int = 6,
) -> float:
    tmp = df[["patient_id", "hour", "label"]].copy()
    tmp["probability"] = probs
    chosen = tune_threshold(tmp, budget=budget, cooldown=cooldown)
    return float(chosen["threshold"])


def print_age_table(title: str, tbl: pd.DataFrame) -> None:
    print(f"\n=== {title} ===")
    sub = tbl[tbl["attribute"].isin(["all", "age_band"])]
    print(f"{'Group':<28} {'Recall (95% CI)':<24} {'Precision':<10} {'Utility (95% CI)':<24} {'FA/day (95% CI)':<22}")
    for _, r in sub.iterrows():
        g = str(r["group"])
        rec = f"{r['recall']:.3f} ({r['recall_ci_low']:.3f}-{r['recall_ci_high']:.3f})" if pd.notna(r["recall"]) else "-"
        prec = f"{r['precision']:.3f}" if pd.notna(r["precision"]) else "-"
        util = f"{r['utility']:.3f} ({r['utility_ci_low']:.3f}-{r['utility_ci_high']:.3f})" if pd.notna(r["utility"]) else "-"
        fa = (
            f"{r['false_alerts_per_day']:.3f} ({r['false_alerts_per_day_ci_low']:.3f}-{r['false_alerts_per_day_ci_high']:.3f})"
            if pd.notna(r["false_alerts_per_day"])
            else "-"
        )
        print(f"{g:<28} {rec:<24} {prec:<10} {util:<24} {fa:<22}")


def add_relative_and_interaction_features(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """Strictly causal early-stay (hours 1..6) baseline deltas and Age x vital interactions."""
    out = df.copy()
    new_cols: list[str] = []
    early_mask = out["hour"] <= 6
    for v in ("HR", "Temp", "MAP", "SBP", "Resp", "O2Sat"):
        col = f"{v}__last"
        early_vals = out[col].where(early_mask)
        baseline = early_vals.groupby(out["patient_id"], sort=False).expanding().mean().reset_index(level=0, drop=True)
        baseline = baseline.groupby(out["patient_id"], sort=False).ffill()
        delta_col = f"{v}__delta_from_early"
        out[delta_col] = out[col] - baseline
        new_cols.append(delta_col)

    age = out["Age"].to_numpy(dtype=float)
    is80 = (age >= 80.0).astype(float)
    out["is_80plus"] = is80
    new_cols.append("is_80plus")

    for v in ("Temp", "HR", "MAP", "SBP", "Resp"):
        c_age = f"Age_x_{v}"
        out[c_age] = age * out[f"{v}__last"]
        new_cols.append(c_age)

        c_80_delta = f"is80_x_{v}_delta"
        out[c_80_delta] = is80 * out[f"{v}__delta_from_early"]
        new_cols.append(c_80_delta)

    return out, new_cols


def run_ablation(data: Path, splits_path: Path, window: int = 6, budget: float = 0.20, cooldown: int = 6,
                 skip_training_fixes: bool = False) -> None:
    t0 = time.perf_counter()
    args = SimpleNamespace(data=data, splits=splits_path, synthetic=False, seed=42, window=window)
    splits, _ = load_cohorts(args)
    tables = {name: feature_table(splits[name], window) for name in ("train", "calibration", "validation")}
    columns = [c for c in tables["train"] if c not in META]
    train, cal, val = tables["train"], tables["calibration"], tables["validation"]
    cal_age, val_age = add_age_band(cal), add_age_band(val)
    print(f"Built {len(columns)} features for train/cal/val in {time.perf_counter() - t0:.1f}s.", flush=True)

    # 1. Baseline v9 NumpyRandomForest
    base = NumpyRandomForest(**V9_RF_PARAMS).fit(train[columns], train["label"])
    v9_cal = calibrate_frozen(base, cal, columns)
    cal_probs = v9_cal.predict_proba(cal[columns])[:, 1]
    val_probs = v9_cal.predict_proba(val[columns])[:, 1]
    cal_logits = v9_cal.base.decision_function(cal[columns])
    val_logits = v9_cal.base.decision_function(val[columns])

    print("\n================ DIAGNOSTICS BY AGE BAND (VALIDATION) ================")
    for band in AGE_LABELS:
        m = (val_age == band).to_numpy()
        y, p = val["label"].to_numpy()[m], val_probs[m]
        print(
            f"{band:<6} prev={100*y.mean():.2f}% mean_p={100*p.mean():.2f}% "
            f"AUROC={roc_auc_score(y, p):.3f} AUPRC={average_precision_score(y, p):.3f}"
        )

    # Baseline (exact v9 thr=0.05) + M1A + M1B
    print_age_table("Baseline v9 RF (global thr=0.050)", eval_variable_threshold(val, val_probs, np.full(len(val), 0.05), cooldown))

    cal_80 = (cal_age == "80+").to_numpy()
    thr_80 = tune_threshold_for_subset(cal[cal_80], cal_probs[cal_80], budget=budget, cooldown=cooldown)
    print_age_table(
        f"M1A: 80+-only threshold ({thr_80:.3f} for 80+, 0.050 for <80)",
        eval_variable_threshold(val, val_probs, np.where((val_age == "80+").to_numpy(), thr_80, 0.05), cooldown),
    )

    band_thrs = {
        band: tune_threshold_for_subset(cal[(cal_age == band).to_numpy()], cal_probs[(cal_age == band).to_numpy()], budget=budget, cooldown=cooldown)
        for band in AGE_LABELS
    }
    print(f"\nCalibration-tuned per-age-band thresholds: {band_thrs}")
    print_age_table(
        "M1B: Per-age-band thresholds (all calibration-tuned)",
        eval_variable_threshold(val, val_probs, val_age.map(band_thrs).to_numpy(dtype=float), cooldown),
    )

    # 80+ Pareto sweep
    val_80_df = val[(val_age == "80+").to_numpy()][["patient_id", "hour", "label", "Age", "Gender"]].copy()
    val_80_df["probability"] = val_probs[(val_age == "80+").to_numpy()]
    print("\n--- 80+ Validation Threshold Sweep ---")
    for t in (0.030, 0.035, 0.040, 0.043, 0.045, 0.050):
        s = _summaries(_stay_summary(val_80_df, "probability", t, cooldown).sum(axis=0))
        print(f"thr={t:.3f} recall={s['recall']:.3f} util={s['utility']:.3f} fa/day={s['false_alerts_per_day']:.3f}")

    # M2: Subgroup Platt recalibration
    cal_sub, val_sub = np.zeros(len(cal)), np.zeros(len(val))
    for band in AGE_LABELS:
        mc, mv = (cal_age == band).to_numpy(), (val_age == band).to_numpy()
        pc = PlattCalibrator().fit(cal_logits[mc], cal["label"].to_numpy()[mc])
        cal_sub[mc], val_sub[mv] = pc.predict(cal_logits[mc]), pc.predict(val_logits[mv])
    thr_sub = tune_threshold_for_subset(cal, cal_sub, budget=budget, cooldown=cooldown)
    print_age_table(
        f"M2: Subgroup Platt recalibration (cal-tuned global thr={thr_sub:.3f})",
        eval_variable_threshold(val, val_sub, np.full(len(val), thr_sub), cooldown),
    )

    if skip_training_fixes:
        return

    # M3: 3x sample weight on 80+
    sw = np.where(train["Age"].to_numpy() >= 80.0, 3.0, 1.0)
    m3 = calibrate_frozen(NumpyRandomForest(**V9_RF_PARAMS).fit(train[columns], train["label"], sample_weight=sw), cal, columns)
    m3_cal, m3_val = m3.predict_proba(cal[columns])[:, 1], m3.predict_proba(val[columns])[:, 1]
    thr_m3 = tune_threshold_for_subset(cal, m3_cal, budget=budget, cooldown=cooldown)
    print(f"\nM3 (3x 80+) validation 80+ AUROC = {roc_auc_score(val['label'].to_numpy()[(val_age=='80+').to_numpy()], m3_val[(val_age=='80+').to_numpy()]):.3f}")
    print_age_table(f"M3: 3x 80+ upweighting (global thr={thr_m3:.3f})", eval_variable_threshold(val, m3_val, np.full(len(val), thr_m3), cooldown))

    # M4: Causal early-stay baselines + Age x vital interactions
    train_fe, new_cols = add_relative_and_interaction_features(train)
    cal_fe, _ = add_relative_and_interaction_features(cal)
    val_fe, _ = add_relative_and_interaction_features(val)
    all_cols = columns + new_cols
    m4 = calibrate_frozen(NumpyRandomForest(**V9_RF_PARAMS).fit(train_fe[all_cols], train_fe["label"]), cal_fe, all_cols)
    m4_cal, m4_val = m4.predict_proba(cal_fe[all_cols])[:, 1], m4.predict_proba(val_fe[all_cols])[:, 1]
    thr_m4 = tune_threshold_for_subset(cal_fe, m4_cal, budget=budget, cooldown=cooldown)
    over_80 = (val_age == "80+").to_numpy()
    m4_auroc = roc_auc_score(val["label"].to_numpy()[over_80], m4_val[over_80])
    print(f"\nM4 (baseline deltas + Age x vital) validation 80+ AUROC = {m4_auroc:.3f}")
    print_age_table(f"M4: Baseline deltas + Age x vital (global thr={thr_m4:.3f})", eval_variable_threshold(val, m4_val, np.full(len(val), thr_m4), cooldown))


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate mitigations for the 80+ age disparity on Hospital A.")
    parser.add_argument("--data", type=Path, default=Path("data/physionet/combined.parquet"))
    parser.add_argument("--splits", type=Path, default=Path("data/physionet/splits.csv"))
    parser.add_argument("--window", type=int, default=6)
    parser.add_argument("--budget", type=float, default=0.20)
    parser.add_argument("--cooldown", type=int, default=6)
    parser.add_argument("--skip-training-fixes", action="store_true")
    args = parser.parse_args()
    run_ablation(args.data, args.splits, args.window, args.budget, args.cooldown, args.skip_training_fixes)


if __name__ == "__main__":
    main()
