# Early Sepsis Warning in the ICU: A Causal, Alert-Budgeted Machine Learning System on PhysioNet/CinC 2019

**Course:** 61.501 Production-Ready Machine Learning (Y2026), Singapore University of Technology and Design (SUTD)  
**Team:** Team 2 — Edwin, Jawad, Kaiyuan, Josh, Leo, Mashie  
**Repository:** [https://github.com/low1408/SUTD-PML-team2](https://github.com/low1408/SUTD-PML-team2)  
**Canonical Release:** AWS Pipeline Run `c25799fb` (MLflow Registry Model v9, commit `9d43e6e8`, frozen evaluation `2026-12-03`)  
**Scope Notice:** *Research prototype evaluated retrospectively on a public benchmark label; not clinically validated and not approved for patient care.*

---

## 1. Executive Summary

Sepsis is a life-threatening dysregulated host response to infection where every hour of delayed recognition and antimicrobial therapy measurably increases intensive care unit (ICU) mortality. At the same time, conventional bedside rules such as the Systemic Inflammatory Response Syndrome (SIRS) score trigger false flags on roughly one-third of non-septic ICU hours at Hospital A, overwhelming clinicians with alarm fatigue. This project builds an end-to-end, production-engineered **early sepsis warning system** on the **PhysioNet/Computing in Cardiology Challenge 2019** dataset (40,336 ICU stays; 1,552,210 hourly rows across two hospitals), strictly adhering to non-deep-learning classical machine learning, zero future data leakage, and freeze-before-test scientific governance.

Rather than optimizing raw hourly accuracy—which a trivial never-alert baseline achieves at 97.8% (Hospital A) and 98.6% (Hospital B) due to severe class imbalance (1.4%–2.2% positive hours)—we formulate hourly risk scoring under an explicit **alert burden budget** of at most **0.20 false alert events per non-septic patient-day** with a **6-hour per-stay cooldown**, evaluated using the official time-sensitive PhysioNet normalized utility score alongside precision, recall, F1, average precision (AP), AUROC, and calibration. Our pipeline computes **276 strictly causal hourly features** via a single shared Python module across training, offline replay, and a containerized FastAPI scoring service, preventing training/serving skew and future leakage (verified by automated prefix-invariance and future-corruption unit tests).

All modeling, hyperparameter search (3-fold stay-grouped cross-validation on Hospital A training stays), frozen-estimator Platt probability calibration (Hospital A calibration split), alert-threshold tuning, and one-standard-error (1-SE) model selection were performed exclusively on Hospital A development splits in our automated AWS ECS/Step Functions pipeline (run `c25799fb`, MLflow model version 9). From our suite of **hand-written pure-NumPy models** (`numpy_logistic_regression`, `numpy_random_forest`, `numpy_gradient_boosting`), the 1-SE rule selected **`numpy_random_forest`** (Platt-calibrated Brier score `0.0201`, threshold `0.05`, 6 h cooldown), achieving **0.381** normalized hourly utility (95% stay-bootstrap CI `0.331–0.429`) on Hospital A validation versus **0.018** for SIRS held to the same alert budget (57.4% vs. 10.2% early-detection recall, 9 h median warning lead time, hourly precision `0.132`, recall `0.456`, F1 `0.205`, AUROC `0.820`, AP `0.122`).

After human review and cryptographic SHA-256 registration (`@production`), the frozen bundle was scored **once** on held-out splits:

| Split (Frozen `numpy_random_forest`, thr `0.05`) | Normalized Utility | FA / Non-Septic Day | Early Recall (Median Lead) | AUROC | Avg. Precision (Prior) | Hourly Precision / Recall / F1 |
|---|---:|---:|---:|---:|---:|---:|
| **Hospital A Validation** (3,051 stays) | **0.381** (CI `0.331–0.429`) | 0.147 | 57.4% (9 h) | 0.820 | 0.122 (0.022) | 0.132 / 0.456 / 0.205 |
| **Hospital A Internal Test** (3,051 stays) | **0.351** | 0.145 | 53.9% (9 h) | 0.812 | 0.107 (0.022) | 0.126 / 0.432 / 0.196 |
| **Hospital B External Test** (20,000 stays) | **0.174** (SIRS ≥ 2: `-0.014`) | 0.084 | 35.4% (9 h) | 0.780 | 0.059 (0.014) | 0.083 / 0.242 / 0.123 |

The system transfers with controlled alert burden (`0.084` false alerts/day at Hospital B, well under the `0.20` budget) and decisively outperforms SIRS (`-0.014` utility at `1.518` false alerts/day), yet exhibits a pronounced cross-hospital utility drop (`0.351 → 0.174`) driven by lower sepsis prevalence (5.7% vs. 8.8%), higher admission left-censoring (19.5% vs. 12.1%), stark laboratory missingness shifts (blood gases 98%–100% missing at B vs. 86%–92% at A), and heavy model reliance on non-physiological operational proxies: hours since ICU admission (`ICULOS`, 59.6% of permutation AP drop) and lab-ordering/measurement patterns (`measurement_pattern`, 10.9% of AP drop, plus selectively ordered `FiO2` and `Lactate`), meaning the model partially tracks clinician suspicion rather than providing a purely independent physiological signal. A post-freeze validation ablation further revealed that removing `class_weight="balanced"` and refining the threshold grid from `0.01` to `0.001` lifts validation utility for `numpy_gradient_boosting` to `0.404` without hurting calibration—a clear roadmap item for future releases. Overall, our work demonstrates how rigorous causal engineering, MLOps governance, and transparent error analysis turn an imbalanced clinical benchmark into an auditable, reproducible ML system.

---

## 2. Background and Introduction

Sepsis is among the leading causes of in-hospital mortality and ICU morbidity worldwide, affecting millions of patients annually and imposing severe human and healthcare-system burdens. Under the Sepsis-3 consensus definition, sepsis represents life-threatening organ dysfunction caused by a dysregulated host response to infection (Singer et al., 2016). Clinical outcomes depend heavily on timely recognition: early initiation of blood cultures, fluid resuscitation, and broad-spectrum antimicrobials is associated with materially lower mortality, whereas delays of even a few hours allow progression toward septic shock and multi-organ failure.

In the spirit of **AI for Social Good**, machine learning offers a compelling opportunity to augment bedside vigilance by continuously synthesizing subtle multi-vital and laboratory trajectories across busy ICUs—provided the system is engineered for real hospital constraints rather than abstract leaderboard scores. Two operational realities govern any realistic ICU early-warning tool:

1. **Class imbalance invalidates raw accuracy.** Across the PhysioNet/CinC 2019 cohort, only 5.7%–8.8% of ICU stays develop sepsis, and only 1.4%–2.2% of hourly rows carry a positive label. A passive classifier that predicts "no sepsis" for every patient-hour achieves 97.8%–98.6% accuracy while providing zero clinical benefit.
2. **Lead time and alarm fatigue are dual constraints.** An alert issued six to nine hours before clinical recognition gives an ICU team actionable time to review the patient; an alert issued too late provides little incremental value, and an alert firing indiscriminately erodes clinician trust. Traditional heuristic scores such as SIRS trigger on 24%–33% of *non-septic* ICU hours (1.5–2.0 alert events per non-septic patient-day even with a 6-hour cooldown), generating unsustainable alarm fatigue.

This project addresses that tension by designing, implementing, validating, and operationalizing an **alert-budgeted, strictly causal early sepsis warning pipeline** using classical (non-deep-learning) machine learning models implemented directly in NumPy and backed by a full MLOps lifecycle (DVC data versioning, Pandera schema checks, MLflow experiment tracking and registry, FastAPI/Docker serving, AWS ECS/Step Functions/Lambda orchestration, and two-speed drift monitoring). Crucially, we maintain strict epistemic boundaries throughout: the supplied PhysioNet `SepsisLabel` is a retrospective benchmark proxy—not clinical ground truth—and our system is framed strictly as a research decision-support prototype designed to prompt clinician review rather than diagnose sepsis or initiate treatment.

---

## 3. Related Work

Our work builds on three bodies of literature: clinical rule-based scores, the PhysioNet/CinC 2019 sepsis prediction benchmark, and classical/ML early-warning architectures.

### Clinical Heuristic Scores (SIRS and qSOFA)
Historically, bedside sepsis screening relied on the **Systemic Inflammatory Response Syndrome (SIRS)** criteria introduced by Bone et al. (1992), which flag a patient when at least two of four conditions hold: temperature `> 38.0 °C` or `< 36.0 °C`, heart rate `> 90` beats/min, respiratory rate `> 20` breaths/min (or `PaCO2 < 32` mmHg), and white blood cell count `> 12` or `< 4 × 10³/µL`. Because SIRS captures generic physiological stress (post-operative pain, trauma, hypoxia), it suffers from chronically low specificity in ICUs. The **Sepsis-3** task force (Singer et al., 2016) replaced SIRS with sequential organ failure assessment (SOFA) for ICU sepsis diagnosis and introduced **qSOFA** (altered mentation, systolic blood pressure `≤ 100` mmHg, respiratory rate `≥ 22` breaths/min) for rapid screening outside the ICU. However, PhysioNet 2019 omits Glasgow Coma Scale / mentation scores, making exact qSOFA uncomputable; we therefore implement the transparent four-criterion **SIRS rule** as our primary clinical baseline, explicitly documenting missing-component handling (`docs/sirs-failure-patterns.md`).

### The PhysioNet/CinC 2019 Challenge and Utility Metric
Reyna et al. (2019, 2020) established the **PhysioNet/Computing in Cardiology Challenge 2019** using 40,336 publicly released ICU stays from two U.S. hospital systems (Hospital A and Hospital B, plus a private Hospital C test set). Rather than grading models on AUROC alone, the challenge introduced a **time-asymmetric clinical utility function** that rewards positive predictions up to 12 hours before sepsis onset (peaking at 6 hours before onset), penalizes false alarms weakly (`-0.05` per hour), and penalizes missed detections heavily (up to `-2.0` per hour) up to 3 hours after onset. We adopt this published utility formula directly as our primary evaluation objective, while extending the operational formulation with an explicit **false-alert budget per non-septic patient-day** and a **6-hour cooldown** separating hourly risk scores from bedside notification episodes.

### Published Machine Learning Sepsis Early-Warning Models
Prior ICU sepsis prediction studies demonstrated that gradient-boosted trees and survival/ensemble models outperform bedside rules when given longitudinal summary features—for example, InSight (Desautels et al., 2016) and the Modified Weibull-Cox / AISE framework (Nemati et al., 2018). Within the PhysioNet 2019 challenge specifically, top-performing non-deep-learning solutions relied heavily on **gradient-boosted decision trees** combined with **missingness/measurement-frequency features**, rolling statistics, and **path signatures** (Morrill et al., 2019; Yang et al., 2020).

**What we reuse vs. what we change:**
- **Reused:** Causal trailing-window vital/lab summaries, explicit missingness and time-since-measurement indicators, the official PhysioNet utility function (Reyna et al., 2019), and a controlled ablation of Morrill et al.'s (2019) depth-2 log-signature features plus causal Hidden Markov Model (HMM) state filters.
- **Changed / Added:** (1) All primary candidate classifiers (Newton/IRLS logistic regression, random forest, histogram gradient boosting) are **hand-written in pure NumPy** and parity-tested against scikit-learn; (2) we enforce a **4-way Hospital A split** isolating calibration from training and model selection, plus a **strict single-shot frozen evaluation** on internal test and external Hospital B; (3) we replace unconstrained utility maximization with **false-alert-budgeted threshold selection** and a **6-hour cooldown**; (4) we apply **one-standard-error (1-SE) parsimony selection** via stay-level bootstrapping; and (5) we wrap the pipeline in production MLOps infrastructure (MLflow lineage/gates, FastAPI/Docker, AWS ECS/Step Functions, two-speed drift monitoring).

---

## 4. Problem Formulation and Overview

### Prediction Task and Label Semantics
Each ICU stay $i$ consists of consecutive hourly observations from hour $t = 1$ through the end of stay $T_i$. At each hour $t$, the input record $\mathbf{x}_{i,t}$ contains 38 numeric fields—34 dynamic physiological measurements and 4 static or temporal fields—any of which may be missing (`NaN`). At every hour $t$, the system produces two outputs:
1. A calibrated sepsis risk probability $\hat{p}_{i,t} = f(\mathbf{x}_{i,1:t})$ between 0 and 1, computed **strictly causally** using only observations up to and including hour $t$; and
2. A binary bedside alert decision $a_{i,t}$ (`0` = no alert, `1` = alert), governed by a frozen probability threshold $\tau$ and a 6-hour cooldown $C$.

Unlike a pathogen-specific laboratory assay, sepsis is a clinical syndrome with no single gold-standard diagnostic test (Singer et al., 2016). In PhysioNet 2019 (Reyna et al., 2020), sepsis onset $t_{\text{sepsis}}$ is reconstructed retrospectively from EHR records as $t_{\text{sepsis}} = \min(t_{\text{suspicion}}, t_{\text{SOFA}})$, where $t_{\text{suspicion}}$ is the earlier of blood-culture draw and sustained IV antibiotic administration ($\ge 72\text{ h}$ unless death or discharge) and $t_{\text{SOFA}}$ is an acute $\ge 2$-point SOFA increase within $[t_{\text{suspicion}} - 24\text{ h}, t_{\text{suspicion}} + 12\text{ h}]$. The binary target $y_{i,t} = \text{SepsisLabel}_{i,t}$ is **already shifted 6 hours earlier** than $t_{\text{sepsis}}$: for septic stays, $y_{i,t} = 1$ for all $t \ge t_{\text{sepsis}} - 6$ and $0$ earlier; for non-septic stays, $y_{i,t} = 0$ throughout. We never shift `SepsisLabel` a second time. Consequently, hourly false negatives and false positives in this benchmark measure agreement with retrospective clinical recognition and treatment rather than an independent biological test. Stays already positive at their first recorded hour ($y_{i,1} = 1$) are **left-censored** (true onset cannot be inferred) and are excluded from early-detection recall and lead-time denominators while remaining in hourly classification and utility calculations.

### Utility Objective, Alert Budget, and Cooldown Policy
Following Reyna et al. (2019), hourly binary decisions $\hat{y}_{i,t} = \mathbb{I}[\hat{p}_{i,t} \ge \tau]$ receive per-hour utility $u(i, t, \hat{y}_{i,t})$ relative to $t_{\text{sepsis}}$:
- For **non-septic stays**: $u = -0.05$ if $\hat{y}_{i,t} = 1$, else $0$.
- For **septic stays**, defining $\delta = t - t_{\text{sepsis}}$:
  - Positive decision ($\hat{y}_{i,t} = 1$): ramps linearly from $0$ at $\delta = -12$ to $+1.0$ at $\delta = -6$, decays linearly from $+1.0$ at $\delta = -6$ to $0$ at $\delta = +3$, incurs $-0.05$ for $\delta < -12$, and $0$ for $\delta > +3$.
  - Negative decision ($\hat{y}_{i,t} = 0$): $0$ for $\delta \le -6$, ramps down linearly to $-2.0$ at $\delta = +3$, and $0$ for $\delta > +3$.

The aggregate **normalized hourly utility** rescales total cohort utility $U_{\text{total}}$ relative to the always-negative predictor ($U_{\text{inaction}}$) and an oracle predictor ($U_{\text{optimal}}$):

$$U_{\text{norm}} = \frac{U_{\text{total}} - U_{\text{inaction}}}{U_{\text{optimal}} - U_{\text{inaction}}} \in (-\infty, 1].$$

To prevent alarm fatigue, we separate **hourly positive flags** $\hat{y}_{i,t}$ (used for hourly classification and PhysioNet utility) from **notification events** $a_{i,t}$: once an alert fires at hour $t^*$ for stay $i$, further notifications for stay $i$ are suppressed until $t - t^* \ge 6$ hours. On the validation split, we select the threshold $\tau$ maximizing $U_{\text{norm}}$ subject to an explicit **alert burden budget**:

$$\text{FA/day} = \frac{\sum_{i \in \mathcal{N}} \sum_{t=1}^{T_i} a_{i,t}}{\sum_{i \in \mathcal{N}} T_i / 24} \le 0.20 \text{ false alert events per non-septic patient-day},$$

where $\mathcal{N}$ is the set of non-septic stays. This `0.20` limit is a research operating constraint (roughly 1 false alert per 5 non-septic patient-days); in real clinical deployment, hospitals must set their own acceptable limit (Section 9).

### Data-Split Isolation and End-to-End Pipeline
To guarantee unbiased selection and cross-hospital transfer assessment, we partition stays deterministically (`seed = 42`, stratified by stay-level sepsis outcome):
- **Hospital A (20,336 stays):** 55% **Train** (11,183 stays) → 15% **Calibration** (3,051 stays) → 15% **Validation** (3,051 stays) → 15% **Internal Test** (3,051 stays).
- **Hospital B (20,000 stays):** 100% **External Test**, held out completely from feature selection, model fitting, calibration, and threshold tuning.

Everything left of the **Model Freeze** boundary (Figure 1) uses only Hospital A train, calibration, and validation splits. Only after the candidate model, feature contract, Platt calibrator, and alert threshold pass automated MLflow promotion gates and named human review is the frozen bundle scored **once** on Internal Test and Hospital B.

![End-to-End Causal Early Sepsis Warning Pipeline](pipeline.png)
*Figure 1: End-to-end causal early sepsis warning pipeline showing strict separation between development/selection (Hospital A train, calibration, validation) and frozen evaluation/serving across the SHA-256 MLflow `@production` freeze boundary. Recreate: `python scripts/generate_pipeline_diagram.py`.*

---

## 5. Data Description

### Dataset Source, Cohorts, and Split Counts
The dataset is the **PhysioNet/Computing in Cardiology Challenge 2019** release v1.0.0 (Reyna et al., 2019; DOI `10.13026/v64v-d857`), consisting of 40,336 pipe-delimited (`.psv`) files—one per ICU stay—totalling **1,552,210 hourly rows** across two anonymized hospital systems (Hospital A: 20,336 stays; Hospital B: 20,000 stays). Raw `.psv` files are verified via SHA-256 manifests and compiled into a single local Parquet file (`combined.parquet`, SHA-256 `85f04495…`) versioned with DVC (`dvc.yaml`) and kept strictly out of Git. Table 1 details exact split counts across all five partitions (`splits.csv`, seed `42`, SHA-256 `c71b3b34…`).

| Split | Hospital | ICU Stays | Septic Stays (%) | Hourly Rows | Positive Hours (%) | Role |
|---|---|---:|---:|---:|---:|---|
| `train` | A | 11,183 | 984 (8.80%) | 435,449 | 9,417 (2.16%) | Preprocessing, CV tuning, base model fit |
| `calibration` | A | 3,051 | 269 (8.82%) | 117,195 | 2,564 (2.19%) | Frozen-estimator Platt scaling |
| `validation` | A | 3,051 | 268 (8.78%) | 118,668 | 2,578 (2.17%) | Threshold tuning, 1-SE selection, bias audit |
| `internal_test` | A | 3,051 | 269 (8.82%) | 118,903 | 2,577 (2.17%) | Frozen single-shot within-hospital test |
| `external_test` | B | 20,000 | 1,142 (5.71%) | 761,995 | 10,780 (1.41%) | Frozen single-shot cross-hospital test |
| **Total** | **A + B** | **40,336** | **2,932 (7.27%)** | **1,552,210** | **27,916 (1.80%)** | Full PhysioNet/CinC 2019 public cohort |

*(Note: Individual `.psv` files represent ICU stays, not guaranteed unique patients, because the dataset provides no person-level identifier.)*

### Input Schema, Cleaning Rules, and Exclusions
Each raw `.psv` file contains 40 input columns plus `SepsisLabel`:
- **8 Vital Signs (`DYNAMIC`):** `HR` (beats/min), `O2Sat` (%), `Temp` (°C), `SBP` (mmHg), `MAP` (mmHg), `DBP` (mmHg), `Resp` (breaths/min), `EtCO2` (mmHg).
- **26 Laboratory Measurements (`DYNAMIC`):** blood gases (`BaseExcess`, `HCO3`, `FiO2`, `pH`, `PaCO2`, `SaO2`), chemistry/metabolic (`AST`, `BUN`, `Alkalinephos`, `Calcium`, `Chloride`, `Creatinine`, `Bilirubin_direct`, `Bilirubin_total`, `Glucose`, `Lactate`, `Magnesium`, `Phosphate`, `Potassium`, `TroponinI`), and hematology/coagulation (`Hct`, `Hgb`, `PTT`, `WBC`, `Fibrinogen`, `Platelets`).
- **4 Demographic / Time Fields (`STATIC`):** `Age` (years; values ≥ 90 top-coded as 100), `Gender` (0 = female, 1 = male), `HospAdmTime` (hours between hospital admission and ICU admission; negative when hospital admission precedes ICU admission), and `ICULOS` (ICU hour index, 1-based).
- **Explicitly Excluded from Predictors:** `Unit1` and `Unit2` (MICU/SICU administrative identifiers, missing in ~39% of rows, excluded to prevent shortcut learning on ward assignment), plus `patient_id`, `hospital`, and `SepsisLabel`.

**Validation and Cleaning Policy (`validate` / Pandera):** All 40,336 stays and 1,552,210 rows pass hard schema invariants: required columns present, numeric types, no infinite values, binary non-decreasing `SepsisLabel`, and strictly consecutive hourly `ICULOS` within every stay. Crucially, **missing measurements (`NaN`) are preserved—never treated as zero or normal**—and **extreme physiological values are logged on training data for review rather than silently clipped or dropped** (`reports/results/run/extreme_value_review_train.csv` flags small counts such as 90 `O2Sat < 50%`, 108 `Resp < 4`, 177 `FiO2 < 0.21`, 80 `MAP > 220`, and 21 `Glucose > 800 mg/dL` out of 435,449 training rows), preserving real-world clinical extremes and sensor noise.

### Exploratory Data Analysis: Hospital A vs. Hospital B Domain Shift
Exploratory comparisons (`compare-hospitals`) used **Hospital A training data only** (11,183 stays) alongside descriptive aggregate summaries of Hospital B (20,000 stays), never touching A's validation or internal test splits. Four domain shifts directly foreshadow cross-hospital generalization challenges:

1. **Lower sepsis prevalence and more admission left-censoring at Hospital B:** Septic stays drop from **8.8%** at A to **5.7%** at B, and positive hours drop from **2.2%** to **1.4%** (Figure 2). Moreover, **19.5%** of septic stays at B are already positive from hour 1 versus **12.1%** at A (223 of 1,142 B septic stays cannot receive any early warning).
2. **Stark charting and missingness divergence:** Measurement practices differ far more than physiological distributions (Figure 3). Blood-gas panels are almost never recorded at B (`BaseExcess` 99.8% missing at B vs. 89.4% at A; `HCO3` 99.8% vs. 91.9%; `FiO2` 97.7% vs. 85.6%; `pH` 97.8% vs. 88.4%; `Chloride` 99.4% vs. 91.7%), and `Resp` is missing twice as often at B (21.1% vs. 9.9%). Conversely, `DBP` is missing in 47.7% of A hours vs. only 13.9% at B, and `EtCO2` is **100.0% missing at A** but recorded in 7.6% of B hours (meaning any model trained on A has never seen a non-null `EtCO2` reading).
3. **Subtle vital-sign and charting shifts:** Stay length (median 39 vs. 38 h, IQR 25–47 vs. 23–47 h), median age (64.7 vs. 62.0 years; 15.2% vs. 11.6% aged 80+), and sex (58.0% vs. 53.7% male) are broadly comparable, and `HR`, `Temp`, and `Resp` align closely—yet `MAP` is noticeably higher at B (median 84 vs. 77 mmHg) and Hospital B predominantly charts `Resp` in even integers (16, 18, 20), evidencing distinct EHR charting workflows (Figure 4).
4. **Baseline SIRS fires more often in non-septic Hospital A patients:** Even a fixed clinical rule (`SIRS ≥ 2`) fires on 32.9% of non-septic hours at A vs. 24.4% at B (while firing similarly on septic stays: 46.7% vs. 44.1%), confirming genuine case-mix and measurement-cadence differences independent of ML overfitting.

![Cohort Prevalence Comparison](../figures/01_cohort_prevalence.png)
*Figure 2: Cohort size, stay-level sepsis prevalence (8.8% vs. 5.7%), and hourly positive-label fraction (2.2% vs. 1.4%) comparing Hospital A (train split, 11,183 stays) and Hospital B (20,000 stays). Recreate: `python -m sepsis_warning compare-hospitals --data data/physionet/combined.parquet --splits data/physionet/splits.csv --output reports/figures`.*

![Missingness Shift Between Hospital A and Hospital B](../figures/04_missingness.png)
*Figure 3: Percentage of missing hourly rows per physiological variable across Hospital A (train) and Hospital B, highlighting blood-gas sparsity at B, DBP sparsity at A, and zero EtCO2 coverage at A. Recreate: `python -m sepsis_warning compare-hospitals --data data/physionet/combined.parquet --splits data/physionet/splits.csv --output reports/figures`.*

![Vital Sign Distributions Hospital A vs Hospital B](../figures/05_vital_signs.png)
*Figure 4: Observed distributions of HR, MAP, Temp, and Resp across Hospital A (train) and Hospital B, illustrating higher median MAP (84 vs. 77 mmHg) and even-number respiratory charting at B. Recreate: `python -m sepsis_warning compare-hospitals --data data/physionet/combined.parquet --splits data/physionet/splits.csv --output reports/figures`.*

---

## 6. Details of the Solution

### Codebase and Shared Causal Feature Engineering
The complete, documented implementation is hosted publicly at [https://github.com/low1408/SUTD-PML-team2](https://github.com/low1408/SUTD-PML-team2) (canonical AWS v9 pipeline commit `9d43e6e8`; latest repository state includes post-audit improvements and chronological provenance logs).

Every consumer—training (`train`), hyperparameter tuning (`tune`), frozen evaluation (`evaluate`), offline drift replay (`monitor-replay`), and live API scoring (`serve`)—invokes the single shared function `build_features(frame, window=6)` in `src/sepsis_warning/features/core.py`. For each of the 34 dynamic variables, the builder constructs **8 strictly causal features** at ICU hour $t$ using only rows $\le t$ within the same stay:
1. `last`: stay-local forward-filled last observed value (never backfilled; remains `NaN` prior to first observation);
2. `missing_now`: indicator (`1.0` if unobserved at hour $t$, else `0.0`);
3. `never_seen`: indicator (`1.0` if never observed through hour $t$, else `0.0`);
4. `hours_since_seen`: elapsed ICU hours (`ICULOS - last_seen_ICULOS`);
5. `mean_6h`, `std_6h`, `observations_6h`: trailing 6-hour rolling mean, population standard deviation (`ddof=0`), and observation count;
6. `change_6h`: difference between current forward-filled value and its value 6 hours earlier (`last[t] - last[t-6]`).

Combined with the 4 static/temporal columns (`Age`, `Gender`, `HospAdmTime`, `ICULOS`), this produces **276 `float32` features per hour** (`34 × 8 + 4 = 276`, feature-contract SHA-256 `8416b94b…`). Any remaining missing values (e.g., variables never observed up to hour $t$) are filled inside each model pipeline using medians fitted strictly on the **training split**.

**Automated Anti-Leakage Verification:** Our test suite (`tests/test_invariants.py`, part of over 65 test modules covering data, models, calibration, API, monitoring, and cloud workflows) enforces three mathematical invariants on every CI run: (i) corrupting all measurements at hour $t+1$ onward leaves features and model probabilities at hours $\le t$ bit-for-bit unchanged; (ii) scoring an incremental prefix `[1..t]` produces identical outputs to scoring the full stay; and (iii) substituting a deliberately leaking backward-fill triggers an immediate test failure (`test_a_leaking_fill_changes_earlier_rows`).

### Model Ladder: Hand-Written Pure-NumPy Classifiers
To comply with the no-deep-learning requirement while demonstrating full algorithmic mastery, we implemented our entire primary candidate ladder from scratch in **pure NumPy** (`src/sepsis_warning/models/numpy/`):
- **Complexity 0 — `constant_prior`:** Prevalence-only reference predicting the training positive-hour rate (`0.0216`).
- **Clinical Baseline — `sirs_rule`:** Transparent four-criterion SIRS score (evaluated both at standard `≥ 2` criteria and held to the `0.20` FA/day alert budget, which forces threshold `4/4` criteria).
- **Complexity 1 — `numpy_logistic_regression` (`models/numpy/logistic.py`):** L2-regularized binary logistic regression trained via chunked Newton–Raphson / IRLS with Armijo backtracking line search and standardized inputs (converged in 9 iterations, `11.1 s` fit time on 435,449 rows).
- **Complexity 2 — `numpy_random_forest` (`models/numpy/random_forest.py`):** Histogram-binned (`max_bins=255`) bagged decision tree ensemble (Breiman, 2001) with Gini impurity splitting, bootstrap sampling, feature subsampling (`max_features`), depth and leaf constraints (`221.5 s` fit time).
- **Complexity 3 — `numpy_gradient_boosting` (`models/numpy/gradient_boosting.py`, `histogram_trees.py`):** Histogram-based binary log-loss gradient boosted trees using second-order Newton leaf weights, L2 leaf regularization, and best-first leaf-wise splitting (`342.8 s` fit time).

All three NumPy estimators pass automated parity checks against their `scikit-learn` counterparts in `tests/test_model_config.py`. As a validation-only sanity check (never scored on test splits), our earlier `scikit-learn` reference run (`reports/2026-12-03-reference-sklearn-v8/`, AWS v8) achieved validation utilities of `0.250` (LR), `0.379` (RF), and `0.383` (HistGradientBoosting)—confirming our pure-NumPy implementations (`0.250`, `0.381`, `0.375`) are fully competitive with industry-standard Cython libraries.

### Hyperparameter Tuning (Training Split Only)
Hyperparameter search (`python -m sepsis_warning tune --numpy-models-only --trials 6 --folds 3`) evaluated the hand-picked reference configuration (`models.toml`) plus 6 randomly sampled configurations from `src/sepsis_warning/training/tuning_space.toml` using **3-fold patient-grouped stratified cross-validation on the 11,183 Hospital A training stays only** (`seed = 42`), selecting by mean cross-validated average precision (`cv_ap_mean`) and logging every trial live to MLflow (`sepsis-warning-tuning`). Calibration, validation, and test splits were never read during tuning. Table 2 summarizes the search space, reference vs. tuned hyperparameters, and cross-validated gains.

| Model | Search Space (`tuning_space.toml`) | Reference Settings (`cv_ap_mean`) | Tuned Settings (`tuned_models.toml`) | Tuned `cv_ap_mean` (± std) | Gain |
|---|---|---|---|---:|---:|
| `numpy_logistic_regression` | `C ∈ {0.01, 0.03, 0.1, 0.3, 1.0, 3.0}` | `C=0.3` (`0.0851`) | `C=0.01`, `class_weight="balanced"` | `0.0855` (± `0.0072`) | `+0.0004` |
| `numpy_random_forest` | `n_estimators ∈ {60,100,150}`, `max_depth ∈ {6,8,10,12}`, `min_samples_leaf ∈ {10,20,40}`, `max_features ∈ {sqrt, 83}` | `n=80, depth=8, leaf=20` (`0.0808`) | `n_estimators=100`, `max_depth=8`, `min_samples_leaf=40`, `max_features=83`, `class_weight="balanced"` | `0.0920` (± `0.0112`) | `+0.0112` |
| `numpy_gradient_boosting` | `lr ∈ {0.03,0.06,0.1}`, `max_iter ∈ {100,150,200}`, `max_leaf_nodes ∈ {7,15,31}`, `l2 ∈ {0.5,2,8}`, `leaf ∈ {20,50,100}` | `lr=0.06, iter=100, leaves=15, l2=2.0` (`0.1025`) | `learning_rate=0.03`, `max_iter=200`, `max_leaf_nodes=7`, `min_samples_leaf=50`, `l2_regularization=2.0`, `class_weight="balanced"` | `0.1079` (± `0.0188`) | `+0.0054` |

*(Note: All three AWS v9 NumPy models defaulted to `class_weight="balanced"` inside the model constructors; we also implemented an Optuna TPE + median-pruner backend via `tune --search optuna` for faster iterative exploration.)*

![Hyperparameter Tuning Results](../results/fig_tuning.png)
*Figure 5: Three-fold stay-grouped cross-validated average precision on Hospital A training stays across all configurations tested in AWS v9 (`tuning_results.csv`), showing reference defaults and selected winners. Recreate: `python -m sepsis_warning model-report --run artifacts/real --output reports/results --tuning artifacts/tuning --bootstrap 200`.*

### Probability Calibration, Alert Policy, and 1-SE Selection
Because `class_weight="balanced"` upweights positive hours by ~23× during training, raw model scores are severely overconfident (uncalibrated validation Brier scores `0.1332` for RF, `0.1580` for GBDT, `0.1723` for LR—far worse than the constant prior's `0.0213`). We therefore freeze each fitted base estimator and fit **Platt scaling** (Platt, 1999)—a two-parameter logistic map on log-odds—exclusively on the **3,051-stay Hospital A calibration split**. Post-calibration validation Brier scores drop cleanly below the prior baseline: **`0.0201`** (`numpy_random_forest`), **`0.0199`** (`numpy_gradient_boosting`), and **`0.0204`** (`numpy_logistic_regression`).

On the **3,051-stay Hospital A validation split**, each calibrated model sweeps candidate thresholds (`0.01` grid in AWS v9) under the 6-hour cooldown to select the threshold maximizing normalized hourly utility while maintaining `FA/day ≤ 0.20`. Uncertainty is quantified via **200 whole-stay bootstrap draws** (preserving intra-stay temporal correlation). Finally, our **one-standard-error (1-SE) selection rule** (Hastie et al., 2009) picks the simplest model whose validation utility lies within 1 bootstrap SE of the highest-utility candidate:
- `numpy_random_forest` (complexity 2) achieved the highest validation utility **`0.3808`** (`SE = 0.0258`, thr `0.05`, `0.147` FA/day).
- `numpy_gradient_boosting` (complexity 3) scored **`0.3753`** (`SE = 0.0259`, thr `0.06`, `0.147` FA/day), also within 1 SE.
- `numpy_logistic_regression` (complexity 1) scored **`0.2502`** (`SE = 0.0214`), outside 1 SE (`0.3808 - 0.0258 = 0.3550`).

Thus, **`numpy_random_forest`** was selected both as the highest-utility and simplest model within 1 SE, registered in MLflow as `sepsis-warning` v9 (`bundle_sha256: 09426145…`), checked by automated promotion gates (`gates.py`: beats constant prior and SIRS at budget, satisfies FA budget, beats prior Brier score), and approved by human review before touching any test split.

### Explored Methods and Ablation Studies (Not Adopted Into Frozen v9)
Following disciplined ML practice, we tested two major extensions on Hospital A validation **without contaminating the frozen v9 test evaluation**:

1. **Temporal Latent Representations — Causal HMM & Path Signatures (`scripts/h03_ablation.py`):** Inspired by Morrill et al. (2019), we implemented a 3-state forward-only Gaussian Hidden Markov Model (`features/hmm.py`, Baum–Welch fitted on train, causal forward filter only) and depth-2 trailing 6-hour path log-signatures (`features/signature.py`, 15 features), and ran a controlled 4-arm paired-bootstrap ablation on top of our 276-feature contract (Arm A: base 276; Arm B: +HMM; Arm C: +signatures; Arm D: +both). Across 9 model-arm comparisons on validation, only 2 of 9 paired-bootstrap 95% CIs for AP excluded zero (LR+HMM `+0.0012`, RF+both `+0.0133`), gradient boosting saw no statistically significant gain (`-0.0033` to `+0.0045`), and **no arm improved normalized utility**—at the cost of `+0.6 s` (HMM) and `+1.1 s` (signatures) extra feature latency per 1,000 stays. We therefore kept the simpler 276-feature contract.
2. **Post-Audit Ablation — Removing `class_weight="balanced"` and Refining the Threshold Grid (`reports/2026-12-04-numpy-unweighted-run/`):** Auditing v9 revealed that both `numpy_random_forest` (`0.147` FA/day) and `numpy_gradient_boosting` (`0.147` FA/day) left ~26% of the `0.20` alert budget unused because the coarse `0.01` grid jumped straight from `0.05`/`0.06` to `0.04`/`0.05` (which exceeded `0.20`), and because `class_weight="balanced"` distorted raw probability density in the critical `[0.00, 0.15]` operating tail before Platt rescaling. We implemented a vectorized `0.001`-step threshold grid over `[0.000, 0.153]` (`models/policy.py`) and re-ran full-cohort Hospital A validation with `class_weight=None` (test splits untouched):
   - Uncalibrated Brier dropped immediately from `0.1332–0.1580` to **`0.0199–0.0200`** (calibrated out of the box before Platt scaling).
   - **`numpy_gradient_boosting`** (`class_weight=None`, `0.001` grid, thr `0.051`, `0.193` FA/day) jumped to **`0.4035` utility** (`+0.0282`, CI `0.353–0.450`), **`0.1432` AP** (`+0.0085`), **`0.8314` AUROC**, and **`60.2%` early recall** (`+7.3 pp`).
   - **`numpy_random_forest`** (`class_weight=None`, `0.001` grid, thr `0.042`, `0.197` FA/day) rose to **`0.3903` utility** (`+0.0095`, AP `0.1244`, early recall `58.6%`).
   - Controlled 3,000-stay isolation showed the fine `0.001` grid matched or beat `0.01` on 12/12 runs (up to `+0.056` utility). Because the frozen v9 model had already been evaluated on test splits, we preserve v9 as our single unbiased test evaluation and record unweighted training + fine-grid thresholding as our top validated upgrade for v10.

### Production Engineering, Serving Demo, Latency, and Monitoring
To bridge research code and production readiness, the repository delivers a complete MLOps stack (details in [`docs/README.md`](https://github.com/low1408/SUTD-PML-team2/blob/main/docs/README.md)):
- **Experiment Tracking, Lineage & Registry (`lifecycle/`):** MLflow logs dataset hashes, git commits, training loss curves, validation sweeps, CPU/RAM system metrics, and aggregate tables (`mlflow.log_table`) while strictly excluding patient rows. Registered bundles carry SHA-256 checksums checked before `joblib` deserialization, `@candidate → @production` promotion requires passing `gates.py` plus named human sign-off, and rollback is one command.
- **FastAPI Serving & Hardened Docker Image (`serving/`, `Dockerfile`):** Exposes `GET /health`, `GET /model` (live model card), `POST /score` (full hourly stay), and `POST /predict` (batch up to 64 stays, atomic validation so one bad payload never mutates the alert cooldown ledger). Rejects inputs containing `SepsisLabel` (`422`), caps request bodies at 5 MB, runs as non-root `uid 10001`, and excludes all data/models from image layers via an allowlist `.dockerignore`.
- **Measured Serving Latency (`scripts/latency.py`, Docker 2 vCPU, synthetic demo model, 200 requests/row):**

| Stay Length (hours) | Concurrent Clients | p50 (ms) | p95 (ms) | p99 (ms) | Throughput (req/s) | Failures |
|---:|---:|---:|---:|---:|---:|---:|
| 24 | 1 | 41 | 67 | 116 | 21.7 | 0 |
| 72 | 1 | 41 | 72 | 121 | 21.7 | 0 |
| 336 | 1 | 49 | 75 | 121 | 18.8 | 0 |
| 336 | 8 | 564 | 680 | 941 | 13.9 | 0 |

Stay length adds only ~8 ms between 24 h and 336 h at p50; single-worker locked execution yields 14–22 req/s, ample for hourly ICU scoring (scaled horizontally via ECS Fargate tasks or AWS Lambda, which answered cold start in ~1.8 s and warm calls in milliseconds).
- **CI/CD & Cloud Pipeline (`.github/workflows/`, `infra/cloudformation/`):** GitHub Actions runs unit tests, Ruff lint, mypy, `pip-audit`, Docker smoke tests, `cfn-lint`, and refuses committed data/model binaries. Four release workflows orchestrate AWS ECS/Step Functions training, human approval, S3 model publication, Lambda/ECS serving, and scheduled Evidently monitoring.
- **Two-Speed Drift Monitoring (`monitoring/offline.py`, `docs/monitoring-plan.md`):** Because clinical sepsis labels settle days after discharge, monitoring separates **fast unlabeled checks** (schema errors, missingness shifts, observed-value PSI, newly populated variables like `EtCO2`, score PSI, alert-rate ratio every 2,000 patient-hours with 2-window persistence) from **slow settled-label checks** (calibration-in-the-large, AUROC, utility, early recall, false-alert burden, subgroup utility gaps every 20,000 patient-hours, requiring ≥ 300 stays and ≥ 20 septic stays). Crucially, **unlabeled alarms trigger investigation, never automatic retraining**. In AWS v9's live Evidently monitoring check (`reports/results/monitoring/metrics.json`, 2,301 scored rows vs. 118,668 validation reference rows), `13/38` tracked columns (`34.2%`, below the `50%` global limit) drifted—chiefly `probability` (normed Wasserstein `0.267`), `input_warnings` (`0.232`), and missingness of `DBP`, `FiO2`, `BaseExcess`, `pH`, `Chloride`, and `HCO3`—matching our Hospital A vs. B EDA findings while alert-rate ratio stayed stable at `0.865`.

### Reproducibility Instructions
**Environment & Hardware (AWS v9 `reports/results/environment.json`):** Linux x86_64 (`6.1.190`), 8 vCPU, Python `3.12.16`, `numpy==2.5.4`, `pandas==3.1.1`, `scikit-learn==1.7.2`, `scipy==1.18.1`, `matplotlib==3.11.2`, `joblib==1.6.0`, `pyarrow==24.0.0`, global seed `42`.  
**Dataset:** PhysioNet/CinC Challenge 2019 v1.0.0 ([https://physionet.org/content/challenge-2019/1.0.0/](https://physionet.org/content/challenge-2019/1.0.0/), CC BY 4.0).

```bash
# 1. Clone and install editable package with tracking & serving extras
git clone https://github.com/low1408/SUTD-PML-team2.git && cd SUTD-PML-team2
python -m pip install -e ".[tracking,serve]"

# 2. Download, validate, prepare Parquet, and create deterministic stay-level splits (seed 42)
python scripts/download_data.py --output data/physionet
python -m sepsis_warning prepare --data data/physionet --output data/physionet/combined.parquet
python -m sepsis_warning validate --data data/physionet/combined.parquet
python -m sepsis_warning split --data data/physionet/combined.parquet

# 3. EDA, SIRS baseline, tuning (train only), training/selection (val only), and validation report
python -m sepsis_warning compare-hospitals --data data/physionet/combined.parquet --splits data/physionet/splits.csv --output reports/figures
python -m sepsis_warning baseline --data data/physionet --output artifacts/baseline
python -m sepsis_warning tune --data data/physionet/combined.parquet --output artifacts/tuning --numpy-models-only --trials 6 --folds 3 --mlflow-uri sqlite:///artifacts/mlflow.db
python -m sepsis_warning train --data data/physionet/combined.parquet --output artifacts/real --models-config artifacts/tuning/tuned_models.toml --numpy-models-only --mlflow-uri sqlite:///artifacts/mlflow.db --register-model
python -m sepsis_warning model-report --run artifacts/real --output artifacts/report_val --tuning artifacts/tuning --bootstrap 200

# 4. ONLY after freezing and promoting the selected model: single-shot held-out test evaluation
python -m sepsis_warning evaluate --data data/physionet/combined.parquet --model artifacts/real/model.joblib --output artifacts/evaluation
python -m sepsis_warning model-report --run artifacts/real --output artifacts/report_test --evaluation artifacts/evaluation

# 5. Run unit test suite (including anti-leakage invariants) & local Docker serving smoke test
python -m unittest discover -s tests
bash scripts/docker_smoke_test.sh
```

---

## 7. Evaluation

### 7.1 Baseline and Multi-Model Comparison

Table 3 compares all AWS v9 candidate models and clinical/reference baselines on the **Hospital A validation split** (3,051 stays, 118,668 hours, 268 septic stays, 244 lead-time-eligible stays, 24 left-censored stays), with 95% confidence intervals computed by resampling whole stays (200 draws).

| Model | Role / Threshold | Accuracy (95% CI) | Precision (95% CI) | Recall (95% CI) | F1 (95% CI) | Avg. Prec. | AUROC | Brier | Early Recall (Lead) | FA / Day | Hourly Utility (95% CI) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `constant_prior` | Ref (`1.01`) | 0.978 (`0.976–0.981`) | 0.000 (`0.000–0.000`) | 0.000 (`0.000–0.000`) | 0.000 (`0.000–0.000`) | 0.022 | 0.500 | 0.0213 | 0.0% (—) | 0.000 | 0.000 (`0.000–0.000`) |
| `sirs_rule` (budget) | Baseline (`4/4`) | 0.967 (`0.964–0.970`) | 0.056 (`0.034–0.079`) | 0.033 (`0.020–0.050`) | 0.042 (`0.025–0.061`) | 0.032 | 0.615 | — | 10.2% (7 h) | 0.099 | 0.018 (`0.004–0.032`) |
| `sirs_rule` (std `≥2`) | Unbudgeted (`≥2/4`) | 0.652 | 0.033 | 0.536 | 0.063 | 0.032 | 0.615 | — | 77.9% (8 h) | **1.982** | 0.084 |
| `numpy_logistic_regression` | Candidate (`0.06`) | 0.937 (`0.927–0.945`) | 0.123 (`0.106–0.141`) | 0.307 (`0.259–0.351`) | 0.176 (`0.152–0.197`) | 0.105 | 0.796 | 0.0204 | 47.1% (8 h) | 0.149 | 0.250 (`0.204–0.292`) |
| **`numpy_random_forest`** | **Selected (`0.05`)** | **0.923** (`0.913–0.933`) | **0.132** (`0.117–0.148`) | **0.456** (`0.404–0.515`) | **0.205** (`0.184–0.224`) | 0.122 | 0.820 | 0.0201 | **57.4% (9 h)** | 0.147 | **0.381** (`0.329–0.435`)* |
| `numpy_gradient_boosting` | Candidate (`0.06`) | 0.921 (`0.910–0.931`) | 0.128 (`0.111–0.145`) | 0.455 (`0.396–0.513`) | 0.200 (`0.179–0.221`) | **0.135** | **0.830** | **0.0199** | 52.9% (9 h) | 0.147 | 0.375 (`0.324–0.431`) |

*\*Note: `selection_metrics.json` reports utility CI `0.331–0.429` (`SE = 0.0258`) from `train`'s bootstrap draw; `metrics_table.md` reports `0.329–0.435` from `model-report`'s independent 200-draw stay bootstrap. Both yield identical selection conclusions.*

**Why accuracy is misleading:** `constant_prior` achieves the highest accuracy (`97.8%` on Hospital A; `98.6%` on Hospital B) with zero recall, zero F1, and zero utility. Under the clinical alert budget (`≤ 0.20` FA/day), `numpy_random_forest` delivers **21× higher utility** (`0.381` vs. `0.018`), **5.6× higher early recall** (`57.4%` vs. `10.2%`), and **4.9× higher hourly F1** (`0.205` vs. `0.042`) than budget-held SIRS. Even when SIRS is allowed to violate the alert budget by **10×** (`1.982` FA/day at standard `≥ 2` criteria), its utility reaches only `0.084` with `3.3%` hourly precision because 40,107 false-alarm hours swamp its true detections.

Table 4 presents the **single frozen evaluation** of `numpy_random_forest` (v9, threshold `0.05`, 6 h cooldown) across Validation, Internal Test (Hospital A), and External Test (Hospital B), directly alongside the unbudgeted SIRS (`≥ 2`) baseline (`reports/results_test/evaluation_metrics.json`, `reports/baselines/baseline_metrics.csv`).

| Metric | Val — `numpy_rf` (A, 3,051) | Int. Test — `numpy_rf` (A, 3,051) | Int. Test — SIRS ≥ 2 (A, 3,051) | Ext. Test — `numpy_rf` (B, 20,000) | Ext. Test — SIRS ≥ 2 (B, 20,000) |
|---|---:|---:|---:|---:|---:|
| **Normalized hourly utility** | **0.381** | **0.351** | 0.087 | **0.174** | -0.014 |
| **FA / non-septic patient-day** | **0.147** | **0.145** | 1.972 | **0.084** | 1.518 |
| **Alert events (total)** | 1,916 | 1,872 | 10,114 | 6,127 | 50,469 |
| **Early-detection recall** | **57.4%** (140/244) | **53.9%** (132/245) | 75.9% (186/245) | **35.4%** (321/906) | 75.5% (684/906) |
| **Median warning lead time** | 9.0 h | 9.0 h | 8.0 h | 9.0 h | 8.0 h |
| **AUROC** | 0.820 | 0.812 | 0.624 | 0.780 | 0.665 |
| **Average precision (prior)** | 0.122 (0.022) | 0.107 (0.022) | 0.033 (0.022) | 0.059 (0.014) | 0.028 (0.014) |
| **Brier score** | 0.0201 | 0.0202 | — | 0.0136 | — |
| **Hourly accuracy** | 0.923 | 0.923 | 0.658 | 0.951 | 0.739 |
| **Hourly precision** | 0.132 | 0.126 | 0.033 | 0.083 | 0.028 |
| **Hourly recall** | 0.456 | 0.432 | 0.529 | 0.242 | 0.511 |
| **Hourly specificity** | 0.933 | 0.934 | 0.661 | 0.962 | 0.742 |
| **Hourly F1** | **0.205** | **0.196** | 0.063 | **0.123** | 0.052 |
| **Hourly TP / FP / FN / TN** | 1,176 / 7,725 / 1,402 / 108,365 | 1,114 / 7,695 / 1,463 / 108,631 | 1,364 / 39,476 / 1,213 / 76,850 | 2,612 / 28,909 / 8,168 / 722,306 | 5,511 / 193,933 / 5,269 / 557,282 |

On Hospital A Internal Test, performance tracks validation tightly (`0.351` vs. `0.381`, squarely inside the validation 95% CI `0.331–0.429`), with virtually identical false-alert burden (`0.145` vs. `0.147`/day) and identical `9.0 h` median lead time. On Hospital B (20,000 unseen stays), the frozen model holds its alert budget comfortably (`0.084` FA/day, less than half the limit) and achieves `0.174` utility against `-0.014` for SIRS (worse than doing nothing), while ranking degrades moderately (`AUROC 0.812 → 0.780`, AP `0.107 → 0.059`, still `4.2×` the `0.014` Hospital B base rate). However, the fixed threshold `0.05` becomes overly conservative under Hospital B's lower prevalence and higher blood-gas missingness, cutting hourly recall from `43.2%` to `24.2%` and early-detection recall from `53.9%` to `35.4%`.

*(For training-split convergence, `candidate_details.json` confirms smooth optimization without divergence: `numpy_logistic_regression` converged in 9 IRLS iterations from objective `3018.3` to `2315.8`, and `numpy_gradient_boosting` reduced balanced log-loss monotonically from `0.6931` to `0.4828` across 200 boosting rounds; Figure 11.)*

### 7.2 Diagnostic Plots

Figures 6–11 present the complete suite of validation diagnostic plots produced by `model-report` for AWS v9. Every figure is aggregate-only and directly reproducible.

![Precision-Recall Curves](fig_pr_curves.png)
*Figure 6: Hourly precision–recall curves on Hospital A validation (3,051 stays) for all NumPy candidates, constant prior (`0.022`), and SIRS baseline, with each model's budget-tuned operating point marked. Recreate: `python -m sepsis_warning model-report --run artifacts/real --output reports/results --tuning artifacts/tuning --bootstrap 200`.*

![Model Comparison Bar Chart](../results/fig_metrics_bars.png)
*Figure 7: Side-by-side comparison of hourly precision, recall, F1, average precision, and normalized hourly utility across all candidates and SIRS on Hospital A validation. Recreate: `python -m sepsis_warning model-report --run artifacts/real --output reports/results --tuning artifacts/tuning --bootstrap 200`.*

![Threshold Trade-Off Curve](../results/fig_threshold_tradeoff.png)
*Figure 8: Hourly precision, recall, and F1 as a function of alert threshold for `numpy_random_forest` on Hospital A validation, marking the selected threshold (`0.05`). Recreate: `python -m sepsis_warning model-report --run artifacts/real --output reports/results --tuning artifacts/tuning --bootstrap 200`.*

![Calibration Reliability Curve](../results/fig_calibration.png)
*Figure 9: Calibration reliability diagram comparing observed septic-hour frequency against predicted calibrated probabilities on Hospital A validation after frozen-estimator Platt scaling (`Brier = 0.0201`). Recreate: `python -m sepsis_warning model-report --run artifacts/real --output reports/results --tuning artifacts/tuning --bootstrap 200`.*

![Hourly Confusion Matrices](fig_confusion.png)
*Figure 10: Hourly confusion matrices on Hospital A validation (118,668 hours) contrasting selected `numpy_random_forest` (`TP=1,176, FP=7,725, FN=1,402, TN=108,365`) against budget-held SIRS (`TP=86, FP=1,445, FN=2,492, TN=114,645`). Recreate: `python -m sepsis_warning model-report --run artifacts/real --output reports/results --tuning artifacts/tuning --bootstrap 200`.*

![Training Loss Curves](fig_loss_curves.png)
*Figure 11: Training-split optimization trajectories for the iterative pure-NumPy estimators (`numpy_logistic_regression` Newton/IRLS objective over 9 iterations and `numpy_gradient_boosting` weighted binary log-loss over 200 iterations). Recreate: `python -m sepsis_warning model-report --run artifacts/real --output reports/results --tuning artifacts/tuning --bootstrap 200`.*

### 7.3 Feature Importance and Clinical Sense-Check

We assessed feature importance via **grouped permutation importance** on the Hospital A validation split (`reports/results/feature_importance.md`), simultaneously shuffling all 8 derived columns belonging to each measurement (or all columns belonging to each feature kind) across 3 repeats and measuring the drop in average precision from the baseline `0.1224` (Table 5 and Figure 12). Note that because physiological signals correlate, individual drops do not sum to 100%.

| Rank | Measurement / Feature Group | Columns | Drop in AP (sd) | Share of Model AP | Clinical & Operational Interpretation |
|---:|---|---:|---:|---:|---|
| 1 | **`ICULOS`** | 1 | `0.0729` (`0.0004`) | **59.6%** | **Care-time proxy, not physiology:** Longer ICU stays carry far higher sepsis hazard; vulnerable to shift if ICU admission/discharge practices differ. |
| 2 | **`FiO2`** | 8 | `0.0186` (`0.0007`) | **15.2%** | Inspired oxygen fraction (respiratory support intensity); missing in **97.7%** of Hospital B hours vs. 85.6% at A. |
| 3 | **`Lactate`** | 8 | `0.0130` (`0.0029`) | **10.6%** | Clinically gold-standard marker of tissue hypoperfusion in sepsis—but also strongly reflects clinician suspicion (ordered selectively). |
| 4 | **`Calcium`** | 8 | `0.0118` (`0.0004`) | **9.6%** | Hypocalcemia is common in critical illness/sepsis; frequently bundled in arterial blood-gas / ICU lab panels. |
| 5 | **`Temp`** | 8 | `0.0117` (`0.0011`) | **9.5%** | Core infection vital sign (fever/hypothermia); clinically sensible and consistently available (~66% missing at both A and B). |
| 6 | `Phosphate` | 8 | `0.0061` (`0.0040`) | 5.0% | Metabolic/renal electrolyte marker often drawn in sicker ICU patients. |
| 7 | `Magnesium` | 8 | `0.0054` (`0.0027`) | 4.4% | Electrolyte panel marker; correlates with repeated lab monitoring. |
| 8 | `HR` | 8 | `0.0038` (`0.0003`) | 3.1% | Tachycardia vital sign; core sepsis response, low missingness at both sites. |
| 9 | `BUN` | 8 | `0.0034` (`0.0010`) | 2.8% | Renal organ dysfunction indicator (component of severity scoring). |
| 10 | `Resp` | 8 | `0.0032` (`0.0002`) | 2.6% | Tachypnea vital sign; missingness doubles at B (21.1% vs. 9.9%). |
| — | *By kind: `static` (Age, Sex, HospAdmTime, ICULOS)* | 4 | `0.0735` (`0.0006`) | **60.1%** | Dominated almost entirely by `ICULOS` (`0.0729` of `0.0735`). |
| — | *By kind: `measured_values`* | 136 | `0.0496` (`0.0015`) | **40.5%** | Physiological levels, trailing means, stds, and 6 h changes. |
| — | *By kind: `measurement_pattern`* | 136 | `0.0134` (`0.0013`) | **10.9%** | `missing_now`, `never_seen`, `hours_since_seen`, and `observations_6h` (clinical ordering cadence). |

![Grouped Permutation Feature Importance](../results/fig_feature_importance.png)
*Figure 12: Grouped permutation importance on Hospital A validation showing AP drop per measurement group (top) and per feature kind (`static`, `measured_values`, `measurement_pattern`). Recreate: `python -m sepsis_warning model-report --run artifacts/real --output reports/results --tuning artifacts/tuning --bootstrap 200`.*

**Clinical sense-check:** While high rankings for `Lactate`, `FiO2`, `Temp`, `HR`, `BUN`, and `Resp` align with bedside sepsis pathophysiology, **over half of the model's AP (`59.6%`) depends on `ICULOS`**, and another **`10.9%` comes directly from `measurement_pattern`** (whether and how recently a test was ordered). This explains a central finding of our cross-hospital test: `FiO2` is the #2 measurement group (`15.2%` AP share) yet goes from `85.6%` missing at Hospital A to `97.7%` missing at Hospital B, directly degrading B's recall when hospital-specific charting workflows change.

### 7.4 Subgroup and Cross-Hospital Bias Audit

We audited `numpy_random_forest` (frozen threshold `0.05`) across recorded **sex** and **age band** (`<45`, `45–64`, `65–79`, `80+`) on Hospital A validation with 200 stay-bootstrap intervals (`reports/results/subgroup_table.md`, Table 6).

| Attribute | Subgroup | Stays | Septic Stays | Hourly Recall (95% CI) | Hourly Precision (95% CI) | Hourly Utility (95% CI) | FA / Non-Septic Day (95% CI) |
|---|---|---:|---:|---:|---:|---:|---:|
| Overall | All stays | 3,051 | 268 | 0.456 (`0.404–0.515`) | 0.132 (`0.117–0.148`) | 0.381 (`0.329–0.435`) | 0.147 (`0.133–0.163`) |
| **Sex** | Female | 1,299 | 119 | 0.453 (`0.380–0.550`) | 0.129 (`0.106–0.154`) | 0.372 (`0.301–0.452`) | 0.147 (`0.121–0.172`) |
| | Male | 1,752 | 149 | 0.458 (`0.376–0.530`) | 0.135 (`0.113–0.157`) | 0.388 (`0.319–0.451`) | 0.146 (`0.129–0.170`) |
| | *Largest gap (best − worst)* | — | — | `0.005` (`0.002–0.119`) | — | `0.016` (`0.002–0.111`) | — |
| **Age Band** | `< 45` | 432 | 41 | 0.462 (`0.285–0.586`) | 0.162 (`0.120–0.203`) | 0.407 (`0.244–0.521`) | 0.194 (`0.143–0.249`) |
| | `45–64` | 1,134 | 87 | 0.521 (`0.421–0.622`) | 0.141 (`0.117–0.173`) | 0.440 (`0.348–0.524`) | 0.143 (`0.120–0.167`) |
| | `65–79` | 1,054 | 98 | 0.434 (`0.351–0.531`) | 0.120 (`0.097–0.146`) | 0.350 (`0.283–0.431`) | 0.148 (`0.124–0.174`) |
| | `80+` | 431 | 42 | 0.367 (`0.231–0.510`) | 0.115 (`0.088–0.157`) | **0.301** (`0.183–0.418`) | **0.110** (`0.081–0.145`) |
| | *Largest gap (best − worst)* | — | — | **`0.154`** (`0.064–0.336`) | — | **`0.139`** (`0.068–0.296`) | — |

**Key Fairness Findings:**
- **Sex parity:** Performance across female and male stays is closely matched (utility `0.372` vs. `0.388`, gap `0.016`; recall `0.453` vs. `0.458`, gap `0.005`; identical `0.147` vs. `0.146` FA/day).
- **Age disparity (80+ under-alerting):** Utility is highest in patients aged `45–64` (`0.440`) and lowest in patients aged **`80+`** (`0.301`), producing a `0.139` utility gap (CI `0.068–0.296`) and `0.154` recall gap (CI `0.064–0.336`). Crucially, the `80+` group also has the lowest false-alert rate (`0.110` FA/day vs. `0.194` in `<45`), indicating the model systematically **under-alerts elderly patients**—clinically consistent with muted febrile and tachycardic responses in geriatric sepsis (Norman, 2000; Girard et al., 2005). Note that extreme-value gaps across four groups are biased slightly upward by chance, and CIs remain wide due to only 41–42 septic stays in the `<45` and `80+` strata.
- **Cross-hospital disparity:** Hospital B exhibits a `0.177` utility drop relative to Hospital A Internal Test (`0.351 → 0.174`), demonstrating that site shift is the single largest equity and reliability gap in this dataset.
- **What was NOT checked:** Ethnicity, language, socioeconomic/insurance status, admission diagnosis, and intersectional subgroups (e.g., women aged `80+`) are absent from PhysioNet 2019; additionally, `reports/results_test/` currently captures aggregate test metrics without per-test-split subgroup tables, which we flag as an explicit gap in Section 10.

#### Follow-Up Validation Ablation: Diagnosing and Mitigating the 80+ Disparity
To distinguish a fixable operating-point bias from an underlying signal deficit, we conducted a controlled post-audit ablation on the exact v9 `numpy_random_forest` (`scripts/age_bias_ablation.py`). All calibrators and thresholds were fitted strictly on Hospital A `calibration` (3,051 stays) and evaluated out-of-sample on `validation` (3,051 stays), leaving frozen v9 test splits untouched. Diagnostic breakdown revealed two distinct causes behind the `80+` gap: (1) **upper-tail score compression** rather than broken mean calibration (`80+` mean predicted probability `2.19%` vs. `2.31%` observed prevalence, ratio `0.95`, while mean septic `HR` is only `86.1 bpm` vs. `94.6 bpm` in `<45` and non-septic baseline `Temp` is lower at `36.81 °C`); and (2) a genuine **discrimination deficit**, with `80+` AUROC (`0.780`) trailing younger age bands (`0.820–0.838`) by `0.040–0.058`.

| Validation Ablation Arm (`calibration`-tuned, `validation`-evaluated) | `80+` AUROC | `80+` Recall (95% CI) | `80+` Utility (95% CI) | `80+` FA/day | All-Stays Util (FA/day) | Max Age Util Gap |
|---|---:|---:|---:|---:|---:|---:|
| **Baseline v9 RF** (`thr = 0.050` global) | 0.780 | 0.367 (`0.231–0.510`) | 0.301 (`0.183–0.418`) | 0.110 | 0.381 (`0.147`) | 0.139 |
| **M1A: `80+`-only threshold** (`0.043` for `80+`, `0.050` `<80`) | **0.780** | **0.430** (`0.286–0.571`) | **0.340** (`0.223–0.457`) | **0.195** | **0.387** (`0.159`) | **0.100** |
| **M1B: Per-age-band thresholds** (`0.051 / 0.049 / 0.047 / 0.043`) | **0.780** | **0.430** (`0.286–0.571`) | **0.340** (`0.223–0.457`) | **0.195** | **0.391** (`0.174`) | **0.104** |
| **M2: Subgroup Platt recalibration** (`thr = 0.048` global) | 0.780 | 0.402 (`0.263–0.538`) | 0.319 (`0.203–0.433`) | 0.166 | 0.391 (`0.176`†) | 0.124 |
| **M3: `3×` sample weight on `80+`** (`thr = 0.047` global) | 0.780 | 0.374 (`0.236–0.525`) | 0.312 (`0.191–0.442`) | 0.079 | 0.387 (`0.168`) | 0.128 |
| **M4: Early-stay baseline deltas + `Age × vital`** (`thr = 0.048`) | 0.776 | 0.367 (`0.223–0.503`) | 0.297 (`0.175–0.418`) | 0.129 | 0.392 (`0.178`) | 0.154 |

*(†In M2, `<45` rose to `0.261` FA/day, exceeding the `0.20` budget; in M1B, all four age bands remained strictly below `0.20` FA/day out-of-sample: `0.177 / 0.157 / 0.182 / 0.195`.)*

Three empirical findings emerge: (1) **Age-stratified post-processing (Hardt et al., 2016) cleanly resolves the operating-point under-alerting** with zero retraining—calibration-tuned thresholds decrease monotonically with age (`0.051 → 0.049 → 0.047 → 0.043`), lifting `80+` recall from `0.367` to `0.430` (`+6.3 pp`) and `80+` utility from `0.301` to `0.340` (`+0.039`), cutting the max age recall gap by `41%` (`0.154 → 0.091`) while staying under `0.20` FA/day in every stratum and lifting overall validation utility to `0.391`; (2) **training-time fixes did not lift `80+` discrimination**—`3×` upweighting (`0.780`), causal early-stay baseline deltas plus `Age × vital` interactions (`0.776`), and unweighted `class_weight=None` training (`0.782` AUROC, `0.307` utility) all left `80+` AUROC unchanged, and even exceeding the false-alert budget (`thr = 0.035`, `0.391` FA/day) caps `80+` utility at `0.358`; and (3) **uncertainty remains material**—with only 42 septic `80+` validation stays, the 95% CIs of baseline (`0.183–0.418`) and M1A/M1B (`0.223–0.457`) overlap, confirming that closing the residual gap likely requires geriatric clinical inputs absent from PhysioNet (e.g., beta-blocker/medication exposure and delirium/mental-status scores) plus larger elderly cohorts.

### 7.5 Model Malfunctioning and Failure Analysis

To preserve patient privacy, individual stay probability trajectories (`fig_failure_examples.png` and `replay.html`) are intentionally excluded from Git and this public report (see `reports/results/PROVENANCE.md`). Instead, we diagnose failure modes rigorously using aggregate error counts across both the clinical SIRS baseline (`docs/sirs-failure-patterns.md`) and our selected `numpy_random_forest`.

#### 1. Where the SIRS Baseline Fails (Hospital A Validation, `sirs-failures`)
- **Non-specific physiological stress drives 73% of false alarms:** Standard SIRS (`≥ 2`) flagged **40,107 non-septic hours**. Combinations of tachycardia (`HR`), tachypnea (`Resp`), and abnormal `WBC` alone accounted for **73.0%** of all false-alarm hours (`HR+Resp` 20.1%, `Resp+WBC` 18.0%, `HR+WBC` 17.4%, `HR+Resp+WBC` 17.4%), with temperature-containing combinations contributing 27.0%.
- **Sub-threshold physiology causes most misses:** Of 2,578 septic hours, SIRS missed 1,197 (46.4%). Although missing `WBC` explained part of this gap (`20.7%` of missed hours never had a `WBC` measurement vs. `8.6%` of caught hours), **83.3%** of the 54 completely unwarned septic stays *did* have a `WBC` test before onset yet reached a median peak of only **1** SIRS criterion in the 12 hours prior to onset.
- **Early-stay blindness:** In ICU hours `1–6`, SIRS recall drops to `39.5%` (vs. `57.0%` after hour 48) because few labs have returned.

![SIRS Threshold Tradeoff](../figures/08_sirs_threshold_tradeoff.png)
*Figure 13: SIRS threshold trade-off across `≥1` to `≥4` criteria on Hospital A validation, demonstrating why forcing SIRS under the `0.20` FA/day budget requires `4/4` criteria and collapses early recall to `10.2%`. Recreate: `python -m sepsis_warning baseline --data data/physionet --output artifacts/baseline`.*

#### 2. Where Our Selected Model (`numpy_random_forest`) Fails
Examining confusion matrices, subgroup tables, feature importance, and Hospital B transfer reveals **four concrete failure mechanisms**:
1. **Unwarned early-onset and left-censored stays:** On Hospital A validation, `numpy_random_forest` misses `1,402 / 2,578` septic hours (`FN`) and fails to issue an early alert for `104 / 244` (`42.6%`) eligible septic stays; additionally, `24` validation stays (`23` internal test; **`223` Hospital B stays**) already carry `SepsisLabel = 1` at `ICULOS = 1`, making early warning impossible because no pre-onset trajectory exists. Even when onset occurs in hours `1–6`, high lab sparsity and the model's heavy reliance on `ICULOS` (`59.6%` AP share) depress predicted probabilities below `0.05`.
2. **Cross-hospital under-triggering from missingness shift:** On Hospital B, the model misses **8,168 / 10,780** septic hours (`75.8%` hourly FN rate; `64.6%` of eligible septic stays unwarned) while firing only `0.084` FA/day (using just 42% of its `0.20` alert budget). Because `FiO2` (`15.2%` AP share) and blood gases are 98%–100% missing at Hospital B and imputed to Hospital A training medians, B stays systematically receive attenuated risk probabilities.
3. **False positives in long, acutely ill non-septic stays:** The model generates `7,725` false-positive hours (`629` non-septic alert events) on Hospital A validation and `28,909` FP hours (`2,429` events) on Hospital B. Because `ICULOS` dominates splits and ICU sepsis prevalence is low (`1.4%–2.2%`), prolonged non-septic stays with abnormal vitals or frequent blood-gas/lactate draws trigger alerts at `8.3%–13.2%` hourly precision (roughly 1 true septic hour per 7.5–12 flagged hours).
4. **Blunted physiological response in older adults (`80+`):** Hourly recall falls to `36.7%` (utility `0.301`) in patients aged `80+` alongside the lowest false-alert rate (`0.110`/day), showing systematic under-sensitivity when elderly patients do not mount pronounced fever or tachycardia.

---

## 8. Discussion

### What Worked Well
1. **Alert-budgeted utility beats bedside rules decisively:** Framing sepsis warning around false-alert burden and time-weighted utility exposes a stark clinical reality. Held to the same `≤ 0.20` FA/day budget, SIRS collapses (`0.018` utility, `10.2%` early recall); left unconstrained at `≥ 2`, SIRS floods wards with `1.5–2.0` false alerts per non-septic patient-day and achieves negative utility (`-0.014`) at Hospital B. Our calibrated `numpy_random_forest` achieves `0.351` utility on Internal Test and `0.174` on Hospital B while maintaining `0.145` and `0.084` FA/day—showing that a large share of the clinical value comes from **precision under an explicit attention budget**, not raw sensitivity alone.
2. **Pure-NumPy models matched `scikit-learn`:** Hand-written Newton/IRLS logistic regression, histogram random forest, and histogram gradient boosting matched `scikit-learn` reference models on the identical validation split (`0.250 / 0.381 / 0.375` vs. `0.250 / 0.379 / 0.383`), demonstrating that transparent, dependency-light algorithms require no performance compromise on structured tabular clinical data.
3. **Strict causal invariants and freeze-before-test discipline:** Automated future-corruption tests, training-only imputation/tuning, separate calibration splits, cryptographic SHA-256 verification, and single-shot test evaluation prevented the optimistic leakage that plagues retrospective ICU ML studies—evidenced by how closely Internal Test (`0.351`) tracked Validation (`0.381`).

### What Surprised Us
1. **Dominance of `ICULOS` (`59.6%` of AP) and healthcare-process circularity:** We expected vital signs and lactate to carry the majority of predictive power. Grouped permutation revealed instead that hours since ICU admission alone accounts for nearly 60% of the model's AP, with `measurement_pattern` adding another 10.9%. This mirrors the published PhysioNet 2019 literature: the 1st-place official-phase winner documented that `ICULOS` alone was the single most important feature and achieved a standalone utility score of `0.282` before adding physiological series or path signatures (Morrill et al., 2020), reflecting zero missingness and strong stay-length/truncation correlation in the cohort. Within a single stable ICU staffed by rotating nurses and residents, healthcare-process signals can genuinely aid care escalation; however, for independent physiological early warning and multi-hospital portability, relying on ordering cadence and stay duration creates circularity (echoing clinician suspicion) and breaks when lab-ordering or discharge habits shift at Hospital B. Crucially, simply dropping `measurement_pattern` (`10.9%`) would **not** make the model independent of clinician judgment: `ICULOS` (`59.6%`) is over 5× larger, median-imputed `measured_values` still encode missingness implicitly, and `SepsisLabel` itself embeds clinician action via $t_{\text{suspicion}}$ (blood cultures and IV antibiotics).
2. **Threshold granularity and `class_weight="balanced"` hurt GBDT in v9:** Before our post-audit ablation, it was surprising that `numpy_gradient_boosting` had higher AUROC (`0.830` vs. `0.820`), higher AP (`0.135` vs. `0.122`), and better calibrated Brier (`0.0199` vs. `0.0201`) yet slightly *lower* utility (`0.375` vs. `0.381`) than `numpy_random_forest`. Auditing the threshold sweep revealed the mathematical cause: `class_weight="balanced"` stretches log-odds before Platt scaling, and a coarse `0.01` grid in the narrow `[0.04, 0.07]` operating band forced GBDT to stop at `0.06` (`0.147` FA/day), wasting a quarter of the alert budget. Switching to `class_weight=None` with a `0.001` grid eliminated this distortion and pushed GBDT to `0.4035` validation utility (`+0.0282`).
3. **Complex temporal features (HMM & log-signatures) did not improve utility:** Despite path signatures being a centerpiece of winning PhysioNet 2019 entries, our controlled 4-arm ablation showed that well-engineered 6-hour causal rolling statistics and recency indicators already capture most accessible temporal signal on this cohort—adding HMM states and depth-2 log-signatures brought zero utility gain at higher compute cost.

### What the Uncertainty Intervals Say About Our Claims
Whole-stay bootstrap intervals on validation (`±0.05` utility width for `numpy_random_forest`: `0.331–0.429`; `±0.12` width in smaller age strata like `80+`: `0.183–0.418`) discipline our conclusions:
- We **can** confidently claim that both pure-NumPy tree ensembles substantially outperform `constant_prior`, budget-held SIRS (`0.004–0.032`), and `numpy_logistic_regression` (`0.204–0.292`)—their 95% CIs do not overlap.
- We **cannot** claim statistical superiority between `numpy_random_forest` (`0.381`) and `numpy_gradient_boosting` (`0.375`) in v9—their CIs overlap almost completely, which is precisely why the 1-SE parsimony rule is scientifically appropriate.
- Similarly, the `80+` age-group deficit (`0.301` vs. `0.440`, gap CI `0.068–0.296`) is statistically above zero and warrants clinical investigation, whereas female vs. male (`0.372` vs. `0.388`, gap CI `0.002–0.111`) shows no practically meaningful difference.

---

## 9. Recommendations

Based on our cross-hospital evidence, clinical design specification (`docs/clinical-use-design-and-validation-plan.md`), and two-speed monitoring framework (`docs/monitoring-plan.md`), any hospital considering deploying an early sepsis warning model of this type should follow five concrete gates before exposing a single clinician to live alerts:

1. **Gate 0 — Co-design the clinical target and alert budget:** Replace the retrospective PhysioNet benchmark `SepsisLabel` with an institutionally audited clinical sepsis onset definition, and have ICU directors—not ML engineers—set the acceptable false-alert burden, cooldown duration, minimum actionable lead time, and escalation workflow. Alerts must prompt **bedside clinical review**, never autonomous diagnosis or treatment orders.
2. **Gate 1 — Local recalibration and threshold re-tuning (not blind transfer):** Our Hospital B results prove that transporting a frozen threshold across EHR systems with different base rates and lab-ordering frequencies leaves over half the alert budget unused (`0.084` FA/day) and drops early recall to `35.4%`. Before deployment at a new site, run a governed local recalibration and threshold-selection pass on a historical calibration/validation slice from the target hospital, adopt unweighted training (`class_weight=None`) with a `0.001`-resolution threshold grid, and evaluate age-stratified alert thresholds (Section 7.4) to counter systematic under-alerting in `80+` patients while keeping every age stratum within the `≤ 0.20` FA/day budget.
3. **Gate 2 — Prospective silent (shadow) trial:** Deploy the containerized scorer (`serve`, SHA-256 verified) in shadow mode against live EHR feeds for several months without displaying alerts to staff. Verify real-time charting latency (when labs actually post vs. draw time), EHR unit consistency, live missingness profiles, and calibration across all ICU units and age bands—specifically auditing sensitivity in adults aged `80+`.
4. **Gate 3 — Enforce two-speed monitoring with human-in-the-loop governance:** Operate fast unlabeled checks (schema, missingness, feature PSI, score PSI, alert rate) hourly/daily and slow settled-label checks (calibration-in-the-large, AUROC, utility, subgroup utility gaps) weekly once discharge diagnoses settle. Keep **`automatic_retraining = false`**: drift alerts must route to named owners for root-cause triage (fixing broken EHR feeds or unit changes first) rather than blindly retraining on drifted data.
5. **Gate 4 — Engineering hardening prior to any operational pilot:** Before moving beyond a research demo, resolve the operational items surfaced during our repository audit: (i) align the AWS `observability.yaml` drift-retrain trigger payload with `pipeline-ecs.yaml` parameters (`numpy_models`, `search`) or remove automated retrain triggers completely to match our governance policy; (ii) add authentication/TLS and private VPC routing in front of the FastAPI service; (iii) extend `evaluate` to generate per-split stay-bootstrap CIs and test-set subgroup fairness tables automatically; and (iv) format selected thresholds to 3 decimal places in reports (`0.051`) to support fine-grid policies.

---

## 10. Limitations and Future Work

### Key Limitations
1. **Benchmark label is not biological ground truth (label circularity):** Because sepsis has no confirmatory gold-standard test (Singer et al., 2016) and PhysioNet defines $t_{\text{sepsis}}$ via clinician-initiated blood cultures and sustained IV antibiotics ($t_{\text{suspicion}}$, Reyna et al., 2020), retrospective labels encode clinical recognition rather than biological onset. If clinicians miss true sepsis, a model alert is penalized as a *false positive*; conversely, if clinicians empirically treat non-infectious organ dysfunction with cultures and 72 h IV antibiotics, a silent model is penalized as a *false negative*. High benchmark scores therefore do not prove reduced mortality or independent clinical utility.
2. **Retrospective, two-hospital scope with no person IDs:** Only two anonymized U.S. hospital systems are publicly available. Because `.psv` files represent ICU stays without person-level identifiers, a readmitted patient could appear across training and test splits (`Risk R02`), slightly inflating within-hospital estimates.
3. **Heavy dependence on `ICULOS` and care-practice missingness:** With `59.6%` of AP tied to `ICULOS` and `10.9%` to `measurement_pattern` (plus `15.2%` to `FiO2`), the model relies substantially on ICU stay duration and clinician testing behavior—limiting portability across sites with distinct lab-ordering workflows.
4. **Incomplete fairness and test-split uncertainty coverage:** PhysioNet omits race/ethnicity, language, insurance status, comorbidities, and admission diagnosis, preventing comprehensive equity auditing. In addition, AWS v9 `reports/results_test/evaluation_metrics.json` reports point estimates on Internal Test and Hospital B without stay-bootstrap CIs or Hospital B subgroup tables (validation CIs and subgroup tables are complete).
5. **Synthetic latency and simulated monitoring streams:** Docker latency benchmarks (`41 ms` p50) used the synthetic `hist_gradient_boosting` demo rather than the final `numpy_random_forest` under live HL7/FHIR EHR ingestion, and offline drift replay simulates a step shift (A → B) rather than gradual longitudinal drift because PhysioNet records lack calendar timestamps.
6. **Dataset licensing ambiguity:** PhysioNet 2019 documentation references both CC BY 4.0 and ODbL across pages (`Risk R14`); accordingly, raw data and patient-level outputs are kept strictly local and out of Git.

### Concrete Future Work
- **Release v10 with validated ablation upgrades:** Promote the `class_weight=None` + `0.001` threshold grid configuration (which lifted validation utility to `0.4035` for `numpy_gradient_boosting`), evaluate **utility-regret sample weighting** (`utility_training_targets()` already implemented and unit-tested in `models/policy.py`), and benchmark on a newly governed external ICU dataset (e.g., MIMIC-IV / eICU) rather than re-testing on Hospital B.
- **Mitigate `ICULOS`, `measurement_pattern`, and pre-workup circularity:** Jointly ablate `measurement_pattern` indicators and regularize/ablate `ICULOS` alongside missingness-dropout augmentation to test whether physiological generalization across hospitals improves, and evaluate models strictly *before* clinician workup ($t < t_{\text{suspicion}}$) to isolate independent early-warning value.
- **Aggregate SHAP explainability, geriatric clinical inputs, and test-split fairness automation:** Complete aggregate TreeSHAP summaries (`M03`) to complement grouped permutation importance, extend `evaluate` so every frozen test run emits stay-grouped bootstrap CIs and sex/age subgroup tables automatically, and incorporate geriatric predictors absent from PhysioNet (such as beta-blocker/vasoactive medication records and mental-status/delirium scores) alongside larger `80+` cohorts to overcome the residual `80+` AUROC ceiling (`0.780`) identified in Section 7.4.

---

## 11. Future Research Directions

Beyond immediate engineering iterations, four longer-term research directions merit investigation (several intentionally deferred here to honor the course's non-deep-learning rule):

1. **Causal Deep Sequence and Irregular-Time Models:** Recurrent architectures (causal GRUs), Temporal Convolutional Networks (TCNs), structured state-space models (Mamba/S4), and Neural Controlled Differential Equations (Neural CDEs) naturally handle irregularly sampled ICU labs and long-range multivariate trajectories without manual forward-fill assumptions.
2. **Domain-Invariant and Causally Robust Clinical Learning:** Applying invariant risk minimization, multi-hospital domain adaptation, or causal discovery to separate true physiological deterioration from hospital-specific measurement patterns (`missing_now`, `FiO2` availability, `ICULOS` distributions) could dramatically narrow the `0.351 → 0.174` cross-hospital utility gap.
3. **Conformal Prediction and Uncertainty-Aware Alerting:** Wrapping hourly sepsis risk scores in longitudinal conformal prediction sets would allow the system to abstain or flag high epistemic uncertainty—particularly during the first 6 hours of an ICU stay or when blood-gas panels are completely absent at a new hospital.
4. **Contextual & Clinician-Budgeted Alert Policies:** Formulating bedside alerting as a constrained Markov Decision Process or contextual bandit that adapts alert thresholds to ward occupancy, patient age/frailty (addressing the `80+` sensitivity gap), and prior clinician acknowledgments could optimize real-world human–AI teaming rather than isolated hourly scores.

---

## Member Contributions

*(Placeholder full names and student IDs are marked in brackets for team confirmation prior to final PDF export; technical attributions reflect verified deliverables across [`contributions.md`](https://github.com/low1408/SUTD-PML-team2/blob/main/contributions.md), [`TEAM-TASKS.md`](https://github.com/low1408/SUTD-PML-team2/blob/main/TEAM-TASKS.md), and the Git commit history.)*

| Member (Full Name / Student ID) | Primary Area | Key Contributions |
|---|---|---|
| **Edwin** `[Full Name, Student ID]` | Data Engineering, EDA & Clinical Baselines | Built official PhysioNet download and Parquet preparation pipeline (`prepare`, 40,336 stays / 1,552,210 hours with SHA-256 verification), DVC data versioning (`dvc.yaml`), Pandera schema validation (`validate`), reproducible Hospital A/B stay-level splitting (`split`, seed 42), Hospital A vs. B exploratory analysis (`compare-hospitals`, 7 EDA figures, `docs/hospital-a-vs-b.md`), SIRS rule baseline and failure-pattern analysis (`baseline`, `docs/sirs-failure-patterns.md`), and the local real-data NumPy validation run (`reports/2026-12-01-numpy-local-run/`). |
| **Jawad** `[Full Name, Student ID]` | Causal Feature Engineering & Utility Metric | Designed and implemented the shared causal feature builder (`features/core.py`: 276 features covering last-seen values, stay-local forward fill, trailing 6-hour rolling statistics, and per-lab missingness/never-seen/recency indicators), authored the anti-leakage and prefix-invariance test suite (`tests/test_invariants.py`), implemented and benchmarked the PhysioNet normalized utility score (`normalized_utility`), and enforced the shared feature contract across training, replay, and serving. |
| **Kaiyuan** `[Full Name, Student ID]` | Hand-Written NumPy Models, Calibration, Alert Policy & Ablation | Implemented the pure-NumPy model suite (`models/numpy/`: Newton/IRLS logistic regression, random forest, histogram gradient boosting) with scikit-learn parity tests, frozen-estimator Platt probability calibration, budget-constrained alert threshold tuning with 6-hour cooldown and one-standard-error selection (`models/policy.py`), subgroup fairness checks (`subgroup_rows`/`subgroup_gap`), the post-audit fine-grid (`0.001`) threshold optimization and `class_weight=None` vs. `balanced` ablation (`reports/2026-12-04-numpy-unweighted-run/`), chronological results organization, and final report synthesis. |
| **Josh** `[Full Name, Student ID]` | Temporal Feature Representations & Ablation Study | Implemented forward-only causal Hidden Markov Model state features (`features/hmm.py`, Baum–Welch + forward filter) and depth-2 trailing-window log-signature features (`features/signature.py`), designed and executed the 4-arm paired-bootstrap ablation study (`scripts/h03_ablation.py`, `docs/h03-ablation-plan.md`), and authored the latent-feature presentation material. |
| **Leo** `[Full Name, Student ID]` | MLOps, Tuning, Serving, CI/CD & AWS Deployment | Built MLflow experiment tracking, lineage, tracing, and model registry with promotion gates (`lifecycle/`), Optuna/random hyperparameter tuning (`training/tuning.py`), frozen evaluation and automated report generation (`evaluation/frozen.py`, `reporting/model_report.py`), the FastAPI scoring service (`serving/`), non-root Docker packaging and latency benchmarking (`Dockerfile`, `scripts/latency.py`), GitHub Actions CI/CD workflows, AWS CloudFormation/ECS/Step Functions/Lambda pipeline producing the canonical v9 release (`c25799fb`), and the end-to-end project notebook. |
| **Mashie** (Mohamad Aklamash Mohamad Shafiq, 1011180) | Drift Monitoring, Risk Register, Model Card & Deck | Built two-speed drift monitoring (`monitoring/offline.py`: 12 fast and slow checks with frozen thresholds, owners and responses, including the sex and age-band subgroup gap check `subgroup_rows`/`subgroup_gap`; `monitor-setup`/`monitor-replay`; `docs/monitoring-plan.md`; 20 tests) and its split-identity guard; the shared hash-checked scorer used by `evaluate` and monitoring (`models/scoring.py`); the 28-item risk register with three reviews (`docs/risk-register.md`); the v9 model card (`docs/model-card.md`); the hospital B, explanation, monitoring and governance slides and the deck's move to v9; and reviews of the report, slides and videos against the run evidence. |

---

## References

1. **Bone, R. C., Balk, R. A., Cerra, F. B., Dellinger, R. P., Fein, A. M., Knaus, W. A., Schein, R. M. H., & Sibbald, W. J.** (1992). Definitions for sepsis and organ failure and guidelines for the use of innovative therapies in sepsis. *Chest*, 101(6), 1644–1655.
2. **Breiman, L.** (2001). Random forests. *Machine Learning*, 45(1), 5–32.
3. **Desautels, T., Calvert, J., Hoffman, J., Jay, M., Kerem, Y., Shieh, L., Shimabukuro, D., Chettipally, U., Feldman, M. D., Barton, C., Wales, D. J., & Das, R.** (2016). Prediction of sepsis in the intensive care unit with minimal electronic health record data: A machine learning approach. *JMIR Medical Informatics*, 4(3), e28.
4. **Girard, T. D., Opal, S. M., & Ely, E. W.** (2005). Insights into severe sepsis in older patients: From epidemiology to evidence-based management. *Clinical Infectious Diseases*, 40(5), 719–727.
5. **Hardt, M., Price, E., & Srebro, N.** (2016). Equality of opportunity in supervised learning. *Advances in Neural Information Processing Systems (NeurIPS)*, 29, 3315–3323.
6. **Hastie, T., Tibshirani, R., & Friedman, J.** (2009). *The Elements of Statistical Learning: Data Mining, Inference, and Prediction* (2nd ed.). Springer. *(One-standard-error rule for parsimonious model selection.)*
7. **Morrill, J., Kormilitzin, A., Nevado-Holgado, A., Swaminathan, S., Howison, S., & Lyons, T.** (2019). The signature-based model for early detection of sepsis from electronic health records in the intensive care unit. *Computing in Cardiology (CinC)*, 46, 1–4.
8. **Morrill, J. H., Kormilitzin, A., Nevado-Holgado, A. J., Swaminathan, S., Howison, S. D., & Lyons, T. J.** (2020). Utilization of the signature method to identify the early onset of sepsis from multivariate physiological time series in critical care monitoring. *Critical Care Medicine*, 48(10), e976–e981.
9. **Nemati, S., Holder, A., Razmi, F., Stanley, M. D., Clifford, G. D., & Buchman, T. G.** (2018). An interpretable machine learning model for accurate prediction of sepsis in the ICU. *Critical Care Medicine*, 46(4), 547–553.
10. **Norman, D. C.** (2000). Fever in the elderly. *Clinical Infectious Diseases*, 31(1), 148–151.
11. **Platt, J. C.** (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. In *Advances in Large Margin Classifiers* (pp. 61–74). MIT Press.
12. **Reyna, M. A., Josef, C. S., Jeter, R., Shashikumar, S. P., Westover, M. B., Nemati, S., Clifford, G. D., & Sharma, A.** (2019). Early Prediction of Sepsis from Clinical Data: The PhysioNet/Computing in Cardiology Challenge 2019 (version 1.0.0). *PhysioNet*. [https://doi.org/10.13026/v64v-d857](https://doi.org/10.13026/v64v-d857).
13. **Reyna, M. A., Josef, C. S., Jeter, R., Shashikumar, S. P., Westover, M. B., Nemati, S., Clifford, G. D., & Sharma, A.** (2020). Early prediction of sepsis from clinical data: The PhysioNet/Computing in Cardiology Challenge 2019. *Critical Care Medicine*, 48(2), 210–217.
14. **Singer, M., Deutschman, C. S., Seymour, C. W., Shankar-Hari, M., Annane, D., Bauer, M., Bellomo, R., Bernard, G. R., Chiche, J.-D., Coopersmith, C. M., Hotchkiss, R. S., Levy, M. M., Marshall, J. C., Martin, G. S., Opal, S. M., Rubenfeld, G. D., van der Poll, T., Vincent, J.-L., & Angus, D. C.** (2016). The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3). *JAMA*, 315(8), 801–810.
15. **Yang, M., Liu, C., Wang, X., Li, Y., Gao, H., Liu, X., & Li, J.** (2020). An explainable artificial intelligence predictor for early detection of sepsis. *Critical Care Medicine*, 48(11), e1091–e1096.
