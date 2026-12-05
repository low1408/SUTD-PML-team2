# Early Sepsis Warning in the Intensive Care Unit: A Causal, Alert-Budgeted Machine Learning System Evaluated on the PhysioNet/CinC 2019 Challenge Data

**Course:** 61.501 Production-Ready Machine Learning (2026) • Singapore University of Technology and Design • Final Project Report  
**Authors:** Edwin • Jawad • Kaiyuan • Josh • Leo Rajesh • Mashie  
**Affiliation:** Team 2, Singapore University of Technology and Design, Singapore  
**Code:** <https://github.com/low1408/SUTD-PML-team2>  
**Release Evaluated:** AWS pipeline run `c25799fb`, MLflow model version 9, commit `9d43e6e8` (frozen evaluation on 3 December 2026)

> **Abstract:** Bedside sepsis rules such as SIRS fire so often in the intensive care unit (ICU) that clinicians learn to ignore them. We built an early sepsis warning system on the PhysioNet/CinC 2019 Challenge data (40,336 ICU stays, two hospitals) that chooses its alert threshold to maximise the challenge's time-weighted utility while allowing at most 0.20 false alerts per non-septic patient-day. Features are strictly causal and shared between training and serving, and all models were written from scratch in NumPy. The selected random forest reached a normalised utility of 0.351 on held-out Hospital A data and 0.174 on the unseen Hospital B, against 0.087 and $-0.014$ for SIRS, while staying within the alert budget. Performance dropped sharply across hospitals, the model leaned heavily on length of stay and lab-ordering patterns, and it under-alerted for patients aged 80 and over.  
> **Keywords:** sepsis, early warning, clinical decision support, alert fatigue, domain shift, MLOps

> **Scope Notice:** This is a research prototype evaluated retrospectively on a public benchmark label. It has not been clinically validated and must not be used for patient care.

---

## 1. Executive Summary

**Project.** We built an end-to-end early sepsis warning system for ICU patients using the PhysioNet/CinC 2019 Challenge data (Reyna et al., 2019, 2020): 40,336 ICU stays and 1,552,210 hourly records from two US hospital systems. Each hour, the system estimates a calibrated sepsis risk from the patient's history up to that hour and decides whether to notify the care team. The course required classical (non-deep-learning) methods aligned with *AI for Social Good*, so all three candidate models are written by hand in NumPy.

**Approach.** Positive hours make up only 1.4% to 2.2% of the data, so accuracy is not informative. We treat the problem as one of alerting under a budget: the threshold must keep false alerts at or below 0.20 per non-septic patient-day (roughly one false alert every five patient-days), with a six-hour cooldown per patient, and within that limit it should maximise the official PhysioNet utility score. Model development, tuning, calibration and threshold selection used only Hospital A. The chosen model was then frozen, cryptographically registered and scored once on a held-out Hospital A test set and on all of Hospital B.

**Results.** The selected model, a random forest, achieved the following (Table 4):
* **Hospital A validation:** utility 0.381 (95% CI 0.331–0.429), early-detection recall 57.4%, median lead time 9 hours, 0.147 false alerts per non-septic day. SIRS held to the same budget reached a utility of only 0.018.
* **Hospital A internal test:** utility 0.351, which falls inside the validation confidence interval and suggests no leakage or overfitting to the validation split.
* **Hospital B external test:** utility 0.174, compared with $-0.014$ for standard SIRS (worse than never alerting). The model used only 0.084 false alerts per day, but early recall dropped to 35.4%.

**Main concerns.** About 60% of the model's ranking ability comes from the number of hours since ICU admission, and a further 11% comes from whether and when tests were ordered. Part of what the model learns is therefore clinician behaviour rather than patient physiology, and this does not transfer well to a hospital with different charting habits. Patients aged 80 and older received fewer alerts and lower utility (0.301 vs. 0.440 for ages 45–64).

**Recommendations.** No site should reuse our frozen threshold. A hospital considering this kind of tool should (i) define its own sepsis label and alert budget with ICU clinicians, (ii) recalibrate and re-tune the threshold on local historical data, preferably with unweighted training, a finer threshold grid and age-specific thresholds, (iii) run a silent shadow trial before any alerts reach staff, and (iv) monitor drift with humans deciding when to retrain.

---

## 2. Background and Introduction

Aligned with the course theme of **AI for Social Good**, this project addresses a high-stakes clinical and societal challenge: giving ICU teams an early, low-noise warning for a condition that drives a large share of preventable hospital mortality. Sepsis is defined in the Sepsis-3 consensus as life-threatening organ dysfunction caused by a dysregulated host response to infection (Singer et al., 2016). It is one of the main causes of death in hospital, and outcomes depend strongly on how quickly it is recognised. Taking blood cultures, giving fluids and starting broad-spectrum antibiotics early are all linked to lower mortality, while a delay of a few hours can let a patient slide into septic shock and multi-organ failure.

ICU patients are monitored closely, yet early sepsis is easy to miss: its signals are spread across many vital signs and laboratory values, change slowly, and resemble the effects of surgery or trauma. Machine learning can watch all of these trajectories continuously, but whether it helps in practice depends on two constraints that leaderboard comparisons often ignore.

The first constraint is **class imbalance**. In the PhysioNet 2019 cohort, only 5.7% to 8.8% of ICU stays develop sepsis, and only 1.4% to 2.2% of hourly rows carry a positive label. A model that always says "no sepsis" is correct about 98% of the time and is clinically useless. The second constraint is the **trade-off between lead time and alarm fatigue**. A warning six to nine hours before clinical recognition gives the team time to act; a late warning adds little; and a system that fires constantly will be ignored. As we show in Section 5, the SIRS rule fires in 24% to 33% of non-septic ICU hours, which works out to about 1.5 to 2.0 alerts per non-septic patient-day even with a six-hour cooldown.

Our project addresses both constraints together. We designed an early warning pipeline that is strictly causal (it never uses future information), that limits the number of false alerts explicitly, and that is engineered like a production system, with data versioning, experiment tracking, a model registry, a containerised API and drift monitoring. We also want to be clear about what the benchmark label is. The PhysioNet `SepsisLabel` is reconstructed retrospectively from records of clinical actions; it is not an independent biological ground truth. We therefore present the system as a research decision-support prototype that prompts clinicians to review a patient, not as a diagnostic tool.

Section 3 reviews related work, Section 4 formulates the problem, Section 5 describes the data, Section 6 explains the solution and how to run it, Section 7 reports the evaluation and bias audit, and Sections 8 to 11 cover discussion, recommendations, limitations and future research.

---

## 3. Related Work

### 3.1. Clinical Screening Rules
Bedside sepsis screening has long relied on the SIRS criteria introduced by Bone et al. (1992). A patient is flagged when at least two of four conditions hold: temperature above $38.0\,^\circ\text{C}$ or below $36.0\,^\circ\text{C}$, heart rate above 90 beats/min, respiratory rate above 20 breaths/min (or $\text{PaCO}_2$ below 32 mmHg), and white blood cell count above 12 or below $4 \times 10^3/\mu\text{L}$. These conditions describe a general stress response, so SIRS is also triggered by pain, surgery and trauma, and its specificity in the ICU is low. The Sepsis-3 task force (Singer et al., 2016) replaced SIRS with the Sequential Organ Failure Assessment (SOFA) for diagnosis in the ICU and proposed quick SOFA (qSOFA) for screening outside it. qSOFA needs a measure of mental status, which the PhysioNet data do not contain, so we use the four-criterion SIRS rule as our clinical baseline and document how missing components are handled.

### 3.2. The PhysioNet/CinC 2019 Challenge
Reyna et al. (2019, 2020) released the PhysioNet/Computing in Cardiology Challenge 2019, with 40,336 public ICU stays from two US hospital systems and a hidden third test site. The challenge did not score entries on AUROC alone. Instead, it introduced a utility function that rewards predictions made up to 12 hours before sepsis onset (with the largest reward six hours before), penalises false alarms lightly, and penalises missed or late detections heavily. We use this utility function as our primary metric. Our contribution on the evaluation side is to add an explicit limit on false alerts per non-septic patient-day and a cooldown, so that the hourly risk score is separated from the decision to notify someone.

### 3.3. Machine Learning Models for Sepsis Prediction
Earlier ICU studies showed that learned models using longitudinal summaries of vital signs outperform bedside rules. Examples include InSight (Desautels et al., 2016) and the interpretable AISE model of Nemati et al. (2018). Among the classical (non-deep-learning) entries to the 2019 challenge, the strongest used gradient-boosted trees combined with features describing how often each variable was measured, rolling statistics and, in the winning entry, path signatures (Morrill et al., 2019, 2020; Yang et al., 2020).

### 3.4. How Our Work Differs
We reuse several established ideas: causal trailing-window summaries, explicit missingness and time-since-measurement indicators, the official utility function, and, as an ablation, the log-signature features of Morrill et al. (2019) together with hidden Markov model states. Our work differs in five respects. First, all three candidate classifiers are implemented from scratch in NumPy and checked against scikit-learn. Second, Hospital A is split four ways so that calibration is separate from training and from model selection, and the final model is evaluated only once on the test sets. Third, thresholds are chosen under a false-alert budget rather than by unconstrained utility maximisation. Fourth, we choose among models with the one-standard-error rule (Hastie et al., 2009), using stay-level bootstrap estimates. Fifth, the whole pipeline is built as production software, with lineage tracking, promotion gates, a containerised API and drift monitoring.

---

## 4. Problem Formulation and Overview of the Solution

### 4.1. Prediction Task and Label Definition
Each ICU stay $i$ is a sequence of hourly records from hour $t = 1$ to the end of the stay $T_i$. Each record contains 38 numeric fields (34 time-varying physiological measurements and four static or time fields), and any of them can be missing. At every hour the system produces two outputs:
1. a calibrated risk probability $\hat{p}_{i,t} = f(x_{i,1:t})$, computed only from observations up to and including hour $t$; and
2. a binary notification $a_{i,t}$ determined by a fixed threshold $\tau$ and a six-hour cooldown.

Sepsis has no single confirmatory test (Singer et al., 2016). PhysioNet therefore reconstructs onset from the record as:

$$t_{\text{sepsis}} = \min(t_{\text{suspicion}}, t_{\text{SOFA}})$$

where $t_{\text{suspicion}}$ is the earlier of a blood culture draw and the start of sustained intravenous antibiotics, and $t_{\text{SOFA}}$ is a rise of at least two SOFA points within a window from 24 hours before to 12 hours after $t_{\text{suspicion}}$ (Reyna et al., 2020). The provided label is already shifted six hours earlier: for septic stays, $y_{i,t} = 1$ for all $t \ge t_{\text{sepsis}} - 6$, and for non-septic stays it is always 0. We do not shift it again. Stays that are already positive at their first hour are called *left-censored*, because their true onset cannot be known. We exclude them from early-detection recall and lead time but keep them in the hourly metrics and the utility score.

### 4.2. Utility, Alert Budget and Cooldown
Following Reyna et al. (2019), each hourly decision $\hat{y}_{i,t} = \mathbb{1}[\hat{p}_{i,t} \ge \tau]$ earns a utility that depends on its timing relative to onset. For a non-septic stay, a positive decision costs $0.05$ and a negative decision costs nothing. For a septic stay, let $\delta = t - t_{\text{sepsis}}$. A positive decision earns a reward that rises linearly from $0$ at $\delta = -12$ to $1.0$ at $\delta = -6$ and then falls back to $0$ at $\delta = +3$; it costs $0.05$ if made earlier than $\delta = -12$. A negative decision costs nothing up to $\delta = -6$ and then grows linearly to a penalty of $2.0$ at $\delta = +3$. The total utility is normalised against a model that never alerts and an oracle:

$$U_{\text{norm}} = \frac{U_{\text{total}} - U_{\text{inaction}}}{U_{\text{optimal}} - U_{\text{inaction}}}$$

so that $0$ means "no better than never alerting" and $1$ means perfect. Hourly positive flags are used for the hourly metrics and the utility score. Notifications are handled separately: once an alert fires for a patient at hour $t^*$, further alerts for that patient are suppressed until six hours have passed. We define the alert burden as:

$$\text{FA/day} = \frac{\sum_{i \in N} \sum_{t} a_{i,t}}{\sum_{i \in N} T_i / 24}$$

where $N$ is the set of non-septic stays. On the validation split we choose $\tau$ to maximise $U_{\text{norm}}$ subject to $\text{FA/day} \le 0.20$. This limit is a research choice; in a real deployment the hospital's clinicians would set it (Section 9).

### 4.3. Data Isolation and Pipeline Overview
To keep selection unbiased and to measure transfer between hospitals, we split stays deterministically (seed 42, stratified by stay-level sepsis outcome). Hospital A (20,336 stays) is divided into training (55%), calibration (15%), validation (15%) and internal test (15%) sets. Hospital B (20,000 stays) is used entirely as an external test set and plays no role in feature design, fitting, calibration or threshold choice.

**Fig. 1** shows the full pipeline. Everything to the left of the dashed freeze boundary uses only Hospital A training, calibration and validation data. A model crosses the boundary only after it passes automated promotion gates in MLflow and a named team member has reviewed it. The frozen bundle is then scored once on the Hospital A internal test set and once on Hospital B. The figure also shows that the same feature code is used for serving, which is how we avoid differences between training and production.

> **Fig. 1.** End-to-end causal early sepsis warning pipeline (`reports/figures/pipeline_diagram.png`). Left of the dashed freeze boundary uses Hospital A development data only (train, calibration, validation); right of the boundary uses the frozen SHA-256 verified bundle on held-out test splits and in FastAPI/ECS serving.  
> *Recreate:* `python scripts/generate_pipeline_diagram.py`

---

## 5. Data Description

### 5.1. Source and Splits
We used version 1.0.0 of the PhysioNet/CinC Challenge 2019 data (Reyna et al., 2019), which consists of 40,336 pipe-delimited files, one per ICU stay, with 1,552,210 hourly rows in total. Raw files are checked against SHA-256 manifests, combined into one Parquet file and versioned with DVC; the data are never committed to Git. Table 1 lists the five partitions. Sepsis prevalence is almost identical across the four Hospital A splits, which confirms that the stratified split worked as intended. Each file is an ICU stay rather than a patient, because the dataset has no person identifier.

**Table 1.** Data partitions used in this study

| Split | Hospital | ICU stays | Septic stays (%) | Hourly rows | Positive hours (%) | Role |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Train | A | 11,183 | 984 (8.80) | 435,449 | 9,417 (2.16) | Preprocessing, tuning, model fitting |
| Calibration | A | 3,051 | 269 (8.82) | 117,195 | 2,564 (2.19) | Platt scaling |
| Validation | A | 3,051 | 268 (8.78) | 118,668 | 2,578 (2.17) | Threshold, model selection, bias audit |
| Internal test | A | 3,051 | 269 (8.82) | 118,903 | 2,577 (2.17) | Single frozen evaluation |
| External test | B | 20,000 | 1,142 (5.71) | 761,995 | 10,780 (1.41) | Single frozen evaluation |
| **Total** | **A + B** | **40,336** | **2,932 (7.27)** | **1,552,210** | **27,916 (1.80)** | **Full PhysioNet/CinC 2019 cohort** |

### 5.2. Variables and Cleaning
Each record has eight vital signs (`HR`, `O2Sat`, `Temp`, `SBP`, `MAP`, `DBP`, `Resp`, `EtCO2`), 26 laboratory values (blood gases, chemistry and haematology), and four static or time fields: `Age`, `Gender`, `HospAdmTime` (hours between hospital and ICU admission) and `ICULOS` (hour index within the ICU stay). We excluded the ward identifiers `Unit1` and `Unit2` from the predictors. They are missing in about 39% of rows, and we did not want the model to learn a shortcut based on ward assignment.

All 40,336 stays passed our schema checks: required columns present, numeric types, no infinite values, a binary and non-decreasing label, and consecutive hourly `ICULOS` values within each stay. We made two deliberate cleaning choices. Missing values are kept as missing and are never replaced by zero or a "normal" value. Extreme values are logged for review rather than clipped or removed. In the training split, for example, we flagged 90 rows with `O2Sat` below 50%, 177 with `FiO2` below 0.21 and 21 with glucose above $800\,\text{mg/dL}$ out of 435,449, and we left them in the data because they reflect real clinical extremes and sensor noise.

### 5.3. Exploratory Analysis: How the Two Hospitals Differ
We compared the Hospital A training split with Hospital B using summary statistics only, so that the Hospital A validation and test sets stayed untouched. Four differences shaped our later decisions.

* **Fewer septic patients, and more of them already septic on arrival, at Hospital B.** Fig. 2 shows that 8.8% of training stays at Hospital A are septic, compared with 5.7% at Hospital B, and that positive hours fall from 2.2% to 1.4%. The right-hand panel shows that 19.5% of Hospital B's septic stays are already positive at the first hour, against 12.1% at Hospital A. These 223 stays at Hospital B cannot receive an early warning at all, which puts a ceiling on early recall there.
* **Very different measurement habits.** The largest differences between the sites are in what gets measured, not in the measured values themselves (Fig. 3). Blood-gas variables are almost never recorded at Hospital B: `BaseExcess`, `HCO3` and `Chloride` are missing in more than 99% of hours, compared with about 89% to 92% at Hospital A. `FiO2` is missing in 97.7% of Hospital B hours and 85.6% of Hospital A hours. Respiratory rate is missing twice as often at B. The pattern reverses for diastolic blood pressure, which is missing in 47.7% of Hospital A hours but only 13.9% at B. `EtCO2` is never recorded at Hospital A, so any model trained there has never seen a value for it. Because our features include explicit missingness indicators, these differences matter directly for transfer.
* **Similar patients, slightly different charting.** Stay length (median 39 vs. 38 hours), age (median 64.7 vs. 62.0 years) and sex (58.0% vs. 53.7% male) are broadly similar, and the distributions of heart rate, temperature and respiratory rate line up closely. Mean arterial pressure is higher at Hospital B (median 84 vs. 77 mmHg), and Hospital B records respiratory rate mostly as even numbers, which points to a different charting workflow.
* **SIRS behaves differently at each site.** With the standard threshold of two criteria, SIRS fires in 32.9% of non-septic hours at Hospital A and 24.4% at Hospital B, while firing at a similar rate in septic stays (46.7% vs. 44.1%). Even a fixed rule, with no learning involved, gives different results at the two sites. This shows that the shift comes from the patient mix and the care process, not just from overfitting.

> **Fig. 2.** Stay-level sepsis prevalence, hourly positive-label rate and the share of septic stays that are positive from the first ICU hour, for the Hospital A training split (11,183 stays) and Hospital B (20,000 stays).  
> *Recreate:* `python -m sepsis_warning compare-hospitals --data data/physionet/combined.parquet --splits data/physionet/splits.csv --output reports/figures` (and `python make_figs.py`).

> **Fig. 3.** Share of hourly rows with a missing value for the variables whose missingness differs most between Hospital A (training split) and Hospital B.  
> *Recreate:* `python -m sepsis_warning compare-hospitals --data data/physionet/combined.parquet --splits data/physionet/splits.csv --output reports/figures` (and `python make_figs.py`).

These observations led to three design choices: we report results separately for each site rather than pooling them, we keep explicit missingness features but test how much the model relies on them (Section 7.3), and we treat the threshold as something that may need local re-tuning (Section 9).

---

## 6. Details of the Solution

### 6.1. Code Repository
All code is available at <https://github.com/low1408/SUTD-PML-team2>. The canonical release in this report corresponds to commit `9d43e6e8`. Later commits add the post-audit experiments described in Section 6.6 and the provenance logs. The repository's `docs/README.md` describes the modules; Section 6.8 below gives the commands to reproduce our results.

### 6.2. Causal Feature Engineering
Every part of the system (tuning, training, frozen evaluation, offline replay and the live API) calls the same function, `build_features(frame, window=6)`, in `src/sepsis_warning/features/core.py`. Using one function everywhere is the simplest way we found to guarantee that the model sees the same features in production as it saw in training. For each of the 34 time-varying variables, it computes eight features at hour $t$ using only rows up to $t$ from the same stay:
1. the last observed value, carried forward within the stay but never backwards, so it stays missing until the first measurement;
2. an indicator of whether the variable was measured in the current hour;
3. an indicator of whether it has ever been measured so far;
4. hours since it was last measured;
5. the mean, standard deviation and number of measurements over the trailing six hours (3 features); and
6. the change in the carried-forward value over the last six hours.

With the four static and time fields, this gives $34 \times 8 + 4 = 276$ features per hour. Values that remain missing, for example a laboratory test that has never been ordered, are filled inside each model pipeline with medians computed on the training split only.

We test the "no future information" property automatically on every CI run (`tests/test_invariants.py`). The tests check that (i) corrupting all data from hour $t+1$ onward leaves the features and predictions at hours up to $t$ exactly unchanged; (ii) scoring a partial stay gives the same outputs as scoring the full stay up to that point; and (iii) a deliberately leaky backward fill makes the test fail, which shows that the tests can catch the problem they are meant to catch.

### 6.3. Models
To meet the course's no-deep-learning rule, and to understand the algorithms properly, we wrote all three candidate models ourselves in NumPy (`src/sepsis_warning/models/numpy/`). They are listed below in order of increasing complexity, together with two reference baselines.
* **Constant prior.** Always predicts the training positive-hour rate (0.0216).
* **SIRS rule.** The four-criterion score, evaluated at the usual threshold of two criteria and also at the threshold needed to meet the 0.20 FA/day budget, which turns out to be all four criteria.
* **Logistic regression.** L2-regularised, fitted by Newton-Raphson (iteratively reweighted least squares) with a backtracking line search on standardised inputs. It converged in nine iterations and took 11.1 s to fit on 435,449 rows.
* **Random forest.** Bagged decision trees on histogram-binned features (255 bins), with Gini splitting, bootstrap sampling, feature subsampling, and depth and leaf-size limits (Breiman, 2001). Fit time was 221.5 s.
* **Gradient boosting.** Histogram-based boosted trees with a log-loss objective, second-order (Newton) leaf values, L2 leaf regularisation and best-first leaf-wise growth. Fit time was 342.8 s.

Each NumPy model passes parity tests against its scikit-learn counterpart (`tests/test_model_config.py`). As an extra check on validation data only, we compared them with an earlier scikit-learn run. The validation utilities were essentially the same: 0.250, 0.381 and 0.375 for our NumPy logistic regression, random forest and gradient boosting, versus 0.250, 0.379 and 0.383 for the scikit-learn versions.

### 6.4. Hyperparameter Tuning
We tuned each model with three-fold cross-validation on the 11,183 Hospital A training stays only, grouping folds by stay and stratifying by outcome. For each model we evaluated the hand-picked reference configuration and six random configurations from the search space, and we selected by mean cross-validated average precision (AP). Every trial was logged to MLflow. Table 2 lists the search spaces and outcomes. Tuning helped the random forest most (AP rose from 0.0808 to 0.0920). The gain for logistic regression was negligible. Note that the standard deviations across folds are about as large as some of the gains, so the tuned settings are a reasonable choice rather than a clearly better one. All three final models used `class_weight="balanced"`, a choice we revisit in Section 6.6.

**Table 2.** Hyperparameter search spaces and tuning results (3-fold grouped CV on Hospital A training stays)

| Model | Search space | Reference (CV AP) | Selected setting | Tuned CV AP ($\pm$ sd) |
| :--- | :--- | :--- | :--- | :---: |
| Logistic regression | $C \in \{0.01, 0.03, 0.1, 0.3, 1, 3\}$ | $C = 0.3$ (0.0851) | $C = 0.01$ | $0.0855 \pm 0.0072$ |
| Random forest | trees $\in \{60, 100, 150\}$; depth $\in \{6, 8, 10, 12\}$; min leaf $\in \{10, 20, 40\}$; max features $\in \{\text{sqrt}, 83\}$ | 80 trees, depth 8, leaf 20 (0.0808) | 100 trees, depth 8, leaf 40, 83 features | $0.0920 \pm 0.0112$ |
| Gradient boosting | learning rate $\in \{0.03, 0.06, 0.1\}$; iterations $\in \{100, 150, 200\}$; leaves $\in \{7, 15, 31\}$; L2 $\in \{0.5, 2, 8\}$; min leaf $\in \{20, 50, 100\}$ | lr 0.06, 100 iter., 15 leaves, L2 2 (0.1025) | lr 0.03, 200 iter., 7 leaves, min leaf 50, L2 2 | $0.1079 \pm 0.0188$ |

### 6.5. Calibration, Threshold Selection and Model Choice
Balanced class weights increase the weight of positive hours roughly 23-fold during training, so the raw scores are badly overconfident. Before calibration, the validation Brier scores were 0.133 (random forest), 0.158 (gradient boosting) and 0.172 (logistic regression), all far worse than the constant prior's 0.0213. We therefore kept each fitted model fixed and fitted Platt scaling (Platt, 1999), a two-parameter logistic transformation of the model's log-odds, on the separate calibration split. After calibration, all three models scored better than the prior: 0.0201, 0.0199 and 0.0204 respectively.

On the validation split, each calibrated model was then run through a grid of thresholds in steps of 0.01, with the six-hour cooldown applied, and we kept the threshold with the highest utility that still met the 0.20 FA/day limit. We estimated uncertainty from 200 bootstrap resamples of whole stays, which preserves the correlation between hours of the same patient. Finally, we applied the one-standard-error rule (Hastie et al., 2009): pick the simplest model whose utility is within one bootstrap standard error of the best one.

The random forest had the highest validation utility (0.3808, SE 0.0258, threshold 0.05, 0.147 FA/day). Gradient boosting was close behind (0.3753, threshold 0.06), within one SE, but is more complex. Logistic regression (0.2502) fell below the cut-off of 0.3550. The random forest was therefore both the best and the simplest acceptable model. It was registered in MLflow as model version 9, passed the automated promotion gates (it had to beat the constant prior and budgeted SIRS, meet the alert budget and beat the prior's Brier score) and was approved by a team reviewer before any test data were touched.

### 6.6. Methods We Tried but Did Not Adopt
**Temporal latent features.** Following Morrill et al. (2019), we added a three-state hidden Markov model run forward in time only (fitted on training data) and depth-2 log-signatures over the trailing six hours (15 features). Across nine paired-bootstrap comparisons on validation data, only two showed an AP gain whose 95% interval excluded zero (logistic regression with HMM, $+0.0012$; random forest with both, $+0.0133$). None improved utility, and the extra features cost around 0.6 to 1.1 s more per 1,000 stays. We kept the simpler feature set.

**Removing class weights and using a finer threshold grid.** When we audited the v9 run, we noticed that both tree models used only about 74% of the alert budget (0.147 FA/day). The coarse 0.01 grid jumped from a threshold that was under budget to one that was over it, and the balanced class weights squeezed the useful range of probabilities into a narrow band. We repeated the validation experiment with `class_weight=None` and a 0.001-step grid, without touching the test sets. Unweighted models were already well calibrated before Platt scaling (Brier 0.0199–0.0200). Gradient boosting improved to a validation utility of 0.4035 (95% CI 0.353–0.450) at 0.193 FA/day, with AP 0.143, AUROC 0.831 and early recall 60.2%. The random forest improved to 0.390. Because the v9 model had already been evaluated on the test sets, we did not replace it. Swapping models after seeing test results would bias the test estimate. These changes are instead the main candidate upgrade for a future release.

### 6.7. Production Engineering
MLflow records dataset hashes, git commits, training curves and threshold sweeps (never patient rows), and registered bundles carry SHA-256 checksums verified before loading. A FastAPI service in a non-root Docker image exposes health, model-card and scoring endpoints, rejects requests containing the label and holds no data or models. GitHub Actions run tests, linting, type checks, dependency audits and Docker smoke tests, and AWS Step Functions orchestrate training, approval, publication and monitoring.

We measured API latency on a two-vCPU container with a lightweight demonstration model (Appendix C, Table C1). A single client saw a median of 41 to 49 ms per request, and going from a 24-hour stay to a 14-day stay added only about 8 ms. With eight concurrent clients the median rose to about 0.6 s, because each worker handles one request at a time. Scoring happens once an hour per patient, so this is ample, and the service can be scaled out with more containers. Because the demonstration model is not the final random forest, these figures describe the overhead of the service rather than the cost of the final model.

Monitoring works at two speeds, because sepsis labels are only settled days after discharge. Fast checks that need no labels (schema errors, missingness shifts, feature and score drift, alert rate) run every 2,000 patient-hours. Slower checks that need settled labels (calibration, AUROC, utility, early recall, false-alert rate and subgroup gaps) run every 20,000 patient-hours once there are at least 300 stays and 20 septic stays. Drift alarms trigger an investigation, never automatic retraining. In a test run, 13 of 38 tracked columns drifted, mainly the predicted probability and the missingness of DBP, FiO2 and blood gases, matching Section 5.3.

### 6.8. How to Run the Code
**Requirements.** Python 3.12 on Linux (we used 8 vCPUs), with `numpy 2.5.4`, `pandas 3.1.1`, `scikit-learn 1.7.2`, `scipy 1.18.1`, `matplotlib 3.11.2`, `joblib 1.6.0` and `pyarrow 24.0.0`. The tracking and serving extras install MLflow, FastAPI and related packages. The global random seed is 42.

**Dataset.** PhysioNet/CinC Challenge 2019 v1.0.0, available at <https://physionet.org/content/challenge-2019/1.0.0/>. The download script in Appendix B fetches it automatically.

**Commands.** After cloning the repository, install the package with: `python -m pip install -e ".[tracking,serve]"`. The pipeline is then run as a sequence of subcommands of `python -m sepsis_warning`: `prepare`, `validate` and `split` build the dataset and splits; `compare-hospitals` and `baseline` produce the exploratory figures and the SIRS baseline; `tune`, `train` and `model-report` tune, fit, calibrate, select and report on validation data; and, only after a model has been frozen and promoted, `evaluate` scores the held-out test sets. The unit tests, including the leakage checks, run with `python -m unittest discover -s tests`. Appendix B lists every command with its exact arguments.

**Notebook and Frozen Model Weights.** For convenience, a documented end-to-end Jupyter notebook (`notebooks/run_full_project.ipynb`) executes the full pipeline in one place, and the frozen MLflow v9 model weights bundle (SHA-256 `09426145...`) is hosted externally for direct download at **[INSERT GOOGLE DRIVE / DROPBOX LINK TO FROZEN V9 MODEL BUNDLE]**.

---

## 7. Evaluation

### 7.1. Comparison of Models and Baselines on Validation Data
Table 3 compares all candidates and baselines on the Hospital A validation split (3,051 stays, 118,668 hours, 268 septic stays, of which 244 are eligible for lead-time analysis). Confidence intervals come from 200 bootstrap resamples of whole stays. Fig. 4 shows the two quantities that matter most for deployment: utility and alert burden.

**Table 3.** Validation performance on Hospital A (95% stay-bootstrap CIs in parentheses)

| Model (threshold) | Prec. | Recall | F1 | AP | AUROC | Brier | Early recall (lead) | FA/day | Utility (95% CI) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Constant prior | 0.000 | 0.000 | 0.000 | 0.022 | 0.500 | 0.0213 | 0.0% | 0.000 | 0.000 |
| SIRS, budget (4/4) | 0.056 | 0.033 | 0.042 | 0.032 | 0.615 | — | 10.2% (7 h) | 0.099 | 0.018 (0.004–0.032) |
| SIRS, standard ($\ge 2/4$) | 0.033 | 0.536 | 0.063 | 0.032 | 0.615 | — | 77.9% (8 h) | 1.982 | 0.084 |
| Logistic regression (0.06) | 0.123 | 0.307 | 0.176 | 0.105 | 0.796 | 0.0204 | 47.1% (8 h) | 0.149 | 0.250 (0.204–0.292) |
| **Random forest (0.05), selected** | **0.132** | **0.456** | **0.205** | **0.122** | **0.820** | **0.0201** | **57.4% (9 h)** | **0.147** | **0.381 (0.329–0.435)** |
| Gradient boosting (0.06) | 0.128 | 0.455 | 0.200 | 0.135 | 0.830 | 0.0199 | 52.9% (9 h) | 0.147 | 0.375 (0.324–0.431) |

*Note.* The utility CI for the random forest is 0.331–0.429 in the training run's own bootstrap and 0.329–0.435 in the report's independent bootstrap; both lead to the same selection.

Three points stand out. First, accuracy is misleading: the constant prior has the highest accuracy (97.8%) and no clinical value at all. Second, when SIRS is held to the same budget as our models, it must require all four criteria and then catches only 10.2% of septic stays early, for a utility of 0.018. The random forest achieves about 21 times this utility and 5.6 times the early recall. Third, letting SIRS break the budget does not save it. At the standard threshold it raises almost two false alerts per non-septic day, ten times the limit, and its precision of 3.3% means that genuine detections are lost among about 40,000 false-alarm hours. Panel (b) of Fig. 4, which uses a log scale, shows how far apart the standard SIRS rule and the learned models are on this measure.

> **Fig. 4.** Hospital A validation results. (a) Normalised utility with 95% stay-bootstrap confidence intervals (no interval was computed for unbudgeted SIRS). (b) False alerts per non-septic patient-day on a log scale; the dashed line is the 0.20 budget.  
> *Recreate:* `python -m sepsis_warning model-report --run artifacts/real --output artifacts/report_val --tuning artifacts/tuning --bootstrap 200` (and `python make_figs.py`).

The confusion matrices in Fig. 5 show where the difference comes from. The random forest flags 6.7% of non-septic hours and catches 45.6% of septic hours. Budgeted SIRS is far more conservative, flagging 1.2% of non-septic hours, but in doing so catches only 3.3% of septic hours. Both make many errors in absolute terms, which is expected when positives are so rare, but the model gets much more value out of each alert.

> **Fig. 5.** Hourly confusion matrices on Hospital A validation (118,668 hours) for the selected random forest and for SIRS held to the alert budget. Percentages are within each actual class.  
> *Recreate:* `python -m sepsis_warning model-report --run artifacts/real --output artifacts/report_val --tuning artifacts/tuning --bootstrap 200` (and `python make_figs.py`).

Fig. 6 shows the full hourly precision-recall curves and post-Platt calibration curves across all candidate models on the Hospital A validation split. Both tree ensembles dominate logistic regression and SIRS across the entire recall spectrum, and Platt scaling brings all three learned models closely onto the diagonal of perfect calibration.

> **Fig. 6.** (Left) Hourly precision-recall curves on the Hospital A validation split with dots marking each model's budgeted operating point (`reports/results/fig_pr_curves.png`). (Right) Calibration curves after Platt scaling (`reports/results/fig_calibration.png`).  
> *Recreate:* `python -m sepsis_warning model-report --run artifacts/real --output reports/results --tuning artifacts/tuning --bootstrap 200`.

### 7.2. Frozen Evaluation on Held-Out Data
Table 4 reports the single evaluation of the frozen random forest (threshold 0.05, six-hour cooldown) on the Hospital A internal test set and on Hospital B, next to the standard SIRS rule. Fig. 7 plots three of the key measures across the three splits.

**Table 4.** Frozen evaluation of the selected random forest compared with SIRS ($\ge 2$ criteria)

| Metric | Validation, RF (A) | Internal test, RF (A) | Internal test, SIRS (A) | External test, RF (B) | External test, SIRS (B) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Normalised utility | 0.381 | **0.351** | 0.087 | **0.174** | $-0.014$ |
| False alerts per non-septic day | 0.147 | 0.145 | 1.972 | 0.084 | 1.518 |
| Total alert events | 1,916 | 1,872 | 10,114 | 6,127 | 50,469 |
| Early-detection recall | 57.4% (140/244) | 53.9% (132/245) | 75.9% (186/245) | 35.4% (321/906) | 75.5% (684/906) |
| Median lead time | 9 h | 9 h | 8 h | 9 h | 8 h |
| AUROC | 0.820 | 0.812 | 0.624 | 0.780 | 0.665 |
| Average precision (base rate) | 0.122 (0.022) | 0.107 (0.022) | 0.033 (0.022) | 0.059 (0.014) | 0.028 (0.014) |
| Brier score | 0.0201 | 0.0202 | — | 0.0136 | — |
| Hourly precision / recall | 0.132 / 0.456 | 0.126 / 0.432 | 0.033 / 0.529 | 0.083 / 0.242 | 0.028 / 0.511 |
| Hourly F1 | 0.205 | 0.196 | 0.063 | 0.123 | 0.052 |
| Hourly TP / FP / FN / TN | 1,176 / 7,725 / 1,402 / 108,365 | 1,114 / 7,695 / 1,463 / 108,631 | 1,364 / 39,476 / 1,213 / 76,850 | 2,612 / 28,909 / 8,168 / 722,306 | 5,511 / 193,933 / 5,269 / 557,282 |

> **Fig. 7.** Frozen-model performance across the validation, internal test and external test splits for the selected random forest (blue) and standard SIRS (grey, test splits only). SIRS achieves higher early recall only because it raises 10 to 18 times more false alerts.  
> *Recreate:* `python -m sepsis_warning evaluate --data data/physionet/combined.parquet --model artifacts/real/model.joblib --output artifacts/evaluation` (and `python make_figs.py`).

On the Hospital A internal test set, results closely match validation. Utility is 0.351, inside the validation confidence interval, the false-alert rate is almost identical (0.145 vs. 0.147 per day), and the median lead time is the same 9 hours. This is what one would expect if there is no leakage and the model was not overfitted to the validation split.

Hospital B tells a different story. The model still stays well within its alert budget (0.084 FA/day, less than half the limit) and still clearly beats SIRS, whose utility is negative because its false alarms outweigh its detections. But utility halves to 0.174. Discrimination falls only moderately (AUROC 0.812 to 0.780), while hourly recall drops from 43.2% to 24.2% and early recall from 53.9% to 35.4%. In other words, the model can still rank patients reasonably well at Hospital B, but the threshold chosen at Hospital A is too conservative there, partly because sepsis is rarer and partly because the missing blood-gas data push risk estimates down (Section 7.5). In Fig. 7, SIRS has higher early recall than the model. This is not a sign that SIRS is better: it achieves that recall by raising between 10 and 18 times more false alerts.

The training curves recorded during fitting showed no sign of instability. Logistic regression reduced its objective from 3018.3 to 2315.8 over nine Newton iterations, and gradient boosting reduced its weighted log-loss steadily from 0.693 to 0.483 over 200 rounds. Additional diagnostic plots (threshold trade-off, training curves, tuning results and vital-sign distributions) are listed in Appendix A.

### 7.3. Important Features and a Clinical Sense-Check
We measured feature importance on the validation split with grouped permutation importance. We shuffled all eight features belonging to one measurement together (or all features of one kind), repeated this three times, and recorded the fall in average precision from its baseline of 0.1224. Because physiological variables are correlated, the drops do not add up to 100%. Table 5 lists the top ten groups, and Fig. 8 plots them.

**Table 5.** Grouped permutation importance on Hospital A validation (baseline AP 0.1224)

| Rank | Group | Features | AP drop (sd) | Share of AP | Interpretation |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | `ICULOS` | 1 | 0.0729 (0.0004) | 59.6% | Time since ICU admission; a care-process signal, not physiology |
| 2 | `FiO2` | 8 | 0.0186 (0.0007) | 15.2% | Oxygen support; missing in 97.7% of Hospital B hours |
| 3 | `Lactate` | 8 | 0.0130 (0.0029) | 10.6% | Key marker of poor perfusion, but ordered when sepsis is suspected |
| 4 | `Calcium` | 8 | 0.0118 (0.0004) | 9.6% | Low calcium is common in critical illness; part of blood-gas panels |
| 5 | `Temp` | 8 | 0.0117 (0.0011) | 9.5% | Core sign of infection |
| 6 | `Phosphate` | 8 | 0.0061 (0.0040) | 5.0% | Metabolic/renal marker drawn in sicker patients |
| 7 | `Magnesium` | 8 | 0.0054 (0.0027) | 4.4% | Electrolyte; reflects repeated lab monitoring |
| 8 | `HR` | 8 | 0.0038 (0.0003) | 3.1% | Tachycardia; core sepsis response |
| 9 | `BUN` | 8 | 0.0034 (0.0010) | 2.8% | Kidney dysfunction marker |
| 10 | `Resp` | 8 | 0.0032 (0.0002) | 2.6% | Rapid breathing; missing twice as often at Hospital B |
| — | Static fields (by kind) | 4 | 0.0735 (0.0006) | 60.1% | Almost entirely `ICULOS` |
| — | Measured values (by kind) | 136 | 0.0496 (0.0015) | 40.5% | Levels, means, variability and changes |
| — | Measurement pattern (by kind) | 136 | 0.0134 (0.0013) | 10.9% | Whether, how often and how recently a variable was measured |

> **Fig. 8.** Grouped permutation importance on Hospital A validation, measured as the drop in average precision when a group is shuffled (error bars: standard deviation over three repeats). (a) Top ten measurement groups; (b) feature kinds.  
> *Recreate:* `python -m sepsis_warning model-report --run artifacts/real --output artifacts/report_val --tuning artifacts/tuning --bootstrap 200` (and `python make_figs.py`).

Several important variables make clinical sense. Lactate, temperature, heart rate, respiratory rate and BUN all relate to infection or organ dysfunction. However, the dominant feature by a wide margin is `ICULOS`, the number of hours since ICU admission, which accounts for 59.6% of the model's AP. Another 10.9% comes from measurement-pattern features, which record whether and when a test was done rather than its result. `FiO2`, the second most important measurement group, is a good example of why this matters. It is missing in 85.6% of Hospital A hours but 97.7% of Hospital B hours, so a feature the model relies on is largely unavailable at the second site. We return to this point in Section 8.

### 7.4. Bias Audit
We audited the frozen random forest across recorded sex and four age bands on the validation split, with 200 stay-bootstrap intervals (Table 6 and Fig. 9).

**Table 6.** Subgroup performance on Hospital A validation (95% stay-bootstrap CIs)

| Attribute | Subgroup | Stays | Septic | Hourly recall (95% CI) | Hourly precision (95% CI) | Utility (95% CI) | FA/day |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Overall | All | 3,051 | 268 | 0.456 (0.404–0.515) | 0.132 (0.117–0.148) | 0.381 (0.329–0.435) | 0.147 |
| Sex | Female | 1,299 | 119 | 0.453 (0.380–0.550) | 0.129 (0.106–0.154) | 0.372 (0.301–0.452) | 0.147 |
| | Male | 1,752 | 149 | 0.458 (0.376–0.530) | 0.135 (0.113–0.157) | 0.388 (0.319–0.451) | 0.146 |
| Age | $< 45$ | 432 | 41 | 0.462 (0.285–0.586) | 0.162 (0.120–0.203) | 0.407 (0.244–0.521) | 0.194 |
| | 45–64 | 1,134 | 87 | 0.521 (0.421–0.622) | 0.141 (0.117–0.173) | 0.440 (0.348–0.524) | 0.143 |
| | 65–79 | 1,054 | 98 | 0.434 (0.351–0.531) | 0.120 (0.097–0.146) | 0.350 (0.283–0.431) | 0.148 |
| | 80+ | 431 | 42 | 0.367 (0.231–0.510) | 0.115 (0.088–0.157) | 0.301 (0.183–0.418) | 0.110 |

> **Fig. 9.** Normalised utility by sex and age band on Hospital A validation, with 95% stay-bootstrap intervals. The dotted line is the overall utility.  
> *Recreate:* `python -m sepsis_warning model-report --run artifacts/real --output artifacts/report_val --tuning artifacts/tuning --bootstrap 200` (and `python make_figs.py`).

Performance is very similar for women and men: utility is 0.372 and 0.388, recall differs by half a percentage point, and the false-alert rates are the same. Age is different. Utility is highest for patients aged 45–64 (0.440) and lowest for those aged 80 and over (0.301), a gap of 0.139 (95% CI 0.068–0.296), and recall shows a similar gap of 0.154. The oldest group also receives the fewest false alerts (0.110 per day), so the model is not simply noisier for older patients; it alerts less for them overall. This fits the clinical observation that older adults often show a weaker fever and heart-rate response to infection (Girard et al., 2005; Norman, 2000). The intervals for the youngest and oldest groups are wide, because each has only about 40 septic stays.

To find out whether the gap could be fixed after training, we ran a follow-up experiment on the same frozen model (Table 7). All thresholds and recalibrations were fitted on the calibration split and evaluated on validation, and the test sets were not used. The analysis suggested two separate causes. The first is that scores for older patients are compressed at the top end even though their average calibration is fine (mean predicted risk 2.19% against an observed rate of 2.31%); septic patients aged 80 and over had mean heart rate of 86 beats/min, compared with 95 beats/min for those under 45. The second is a real loss of discrimination, with an AUROC of 0.780 in the oldest group against 0.820–0.838 in younger groups.

**Table 7.** Mitigation experiments for the 80+ group (thresholds fitted on calibration data, evaluated on validation data)

| Approach | 80+ AUROC | 80+ recall | 80+ utility | 80+ FA/day | Overall utility (FA/day) | Largest age gap in utility |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Baseline v9 (single threshold 0.050) | 0.780 | 0.367 | 0.301 | 0.110 | 0.381 (0.147) | 0.139 |
| M1A: separate threshold for 80+ (0.043) | 0.780 | 0.430 | 0.340 | 0.195 | 0.387 (0.159) | 0.100 |
| M1B: threshold per age band (0.051/0.049/0.047/0.043) | 0.780 | 0.430 | 0.340 | 0.195 | 0.391 (0.174) | 0.104 |
| M2: recalibration per subgroup (0.048) | 0.780 | 0.402 | 0.319 | 0.166 | 0.391 (0.176)† | 0.124 |
| M3: $3\times$ sample weight for 80+ (0.047) | 0.780 | 0.374 | 0.312 | 0.079 | 0.387 (0.168) | 0.128 |
| M4: early-stay baselines + age $\times$ vital terms (0.048) | 0.776 | 0.367 | 0.297 | 0.129 | 0.392 (0.178) | 0.154 |

*Note.* † Under M2, the $< 45$ group reached 0.261 FA/day, above the budget. Under M1B all four age bands stayed below 0.20 FA/day (0.177, 0.157, 0.182 and 0.195).

The results are fairly clear. Age-specific thresholds, a post-processing method in the spirit of Hardt et al. (2016), close much of the operating-point gap without retraining. Recall for patients aged 80 and over rose from 0.367 to 0.430, their utility rose from 0.301 to 0.340, and every age band stayed within the alert budget. Changes at training time (up-weighting older patients, adding age interaction terms, or removing class weights) did not raise AUROC in this group. The confidence intervals before and after mitigation still overlap, because the group contains only 42 septic stays. Closing the rest of the gap will probably require information that PhysioNet lacks, such as medication exposure (beta-blockers mask a raised heart rate) and delirium scores, together with larger cohorts of older patients.

Several dimensions could not be audited at all: ethnicity, language, insurance status, admission diagnosis and intersections such as women aged 80 and over are not in the data. The largest disparity we did observe is between hospitals, a utility drop of 0.177 from Hospital A to Hospital B.

### 7.5. Where the Models Fail
We do not publish individual patient trajectories, for privacy reasons, so this analysis uses aggregate error counts only.

**SIRS.** Combinations of high heart rate, rapid breathing and abnormal white cell count caused 73% of the 40,107 false-alarm hours of standard SIRS on validation, as expected from a rule that measures general stress. SIRS missed 46.4% of septic hours; most of the 54 septic stays it never flagged had a white cell count before onset but reached a median of only one criterion. Its recall is also low in the first six ICU hours (39.5%, against 57.0% after hour 48), when few lab results are available.

**The selected random forest.** We found four main failure modes:
1. **No warning before onset.** On validation, the model gave no early alert for 104 of 244 eligible septic stays (42.6%). Another 24 validation stays, and 223 at Hospital B, were positive from the first hour, so an early warning was impossible. When onset falls in the first few hours, sparse lab data and the model's reliance on `ICULOS` keep risk estimates low.
2. **Under-alerting at Hospital B.** The model missed 75.8% of septic hours at Hospital B while using only 42% of its alert budget. `FiO2` and blood-gas values are almost never recorded there, so they are filled with Hospital A training medians, which pulls risk estimates down.
3. **False alerts in long, unwell but non-septic stays.** The model produced 629 false alert events on validation and 2,429 at Hospital B. Long stays with abnormal vital signs or frequent blood-gas and lactate tests attract alerts, and hourly precision is between 8% and 13%, roughly one septic hour for every 8 to 12 flagged hours.
4. **Weaker response in patients aged 80 and over.** Recall falls to 36.7% at age 80 and over with the lowest false-alert rate, as described in Section 7.4.

---

## 8. Discussion of the Results

### 8.1. What Worked
Budgeted alerting is what makes the comparison meaningful. Once false alerts are capped, the weakness of SIRS becomes obvious: held to the budget it is nearly useless, and without the budget it overwhelms staff and at Hospital B does worse than not alerting. Our model kept its alert rate within the limit at both sites while still delivering positive utility. Much of its clinical value comes from being selective, not from being sensitive at any cost.

Writing the models ourselves did not cost performance. The NumPy implementations matched scikit-learn on the same validation data. For structured clinical data of this size, transparent and lightweight implementations are a practical option.

The freeze-before-test discipline paid off. Training-only imputation and tuning, a separate calibration split, checksum-verified bundles and a single test evaluation meant that the internal test result (0.351) landed inside the validation interval. Leakage and repeated use of test data are common sources of over-optimistic results in retrospective ICU studies, and we have reasonable evidence that we avoided them.

### 8.2. What Surprised Us
**How much the model depends on `ICULOS`.** We expected vital signs and lactate to do most of the work. Instead, hours since ICU admission alone accounts for almost 60% of the model's AP, and measurement patterns add another 11%. The 2019 challenge literature reports something similar: the winning team found `ICULOS` to be the single most informative variable (Morrill et al., 2020). Partly this reflects the dataset, in which `ICULOS` is never missing and is linked to how stays were truncated. Within a single ICU, signals about the care process may still help with escalation. However, for a warning system meant to detect deterioration independently of clinicians, and to work at other hospitals, this dependence is a problem. The model partly reproduces clinicians' own suspicion, and it breaks when ordering or discharge practices change. Simply removing the measurement-pattern features would not solve this. `ICULOS` is more than five times as important, median-filled values still carry hidden information about missingness, and the label itself is defined by clinical actions (cultures and antibiotics).

**Coarse thresholds and class weights held gradient boosting back.** Before the audit, it was puzzling that gradient boosting had better AUROC, AP and Brier score than the random forest but slightly lower utility. The cause was practical rather than statistical. Balanced class weights stretched the score distribution before calibration, and the 0.01 grid could not find a threshold between "under budget" and "over budget", so about a quarter of the alert budget went unused. With unweighted training and a finer grid, gradient boosting reached a validation utility of 0.404.

**Advanced temporal features did not help.** Path signatures were central to the winning 2019 entry, yet in our controlled comparison neither they nor HMM states improved utility. It seems that simple six-hour rolling statistics and recency indicators already capture most of the temporal information that is accessible in this data.

### 8.3. What the Uncertainty Intervals Allow Us to Claim
With whole-stay bootstrap intervals about $\pm 0.05$ wide for the overall utility, and about $\pm 0.12$ wide for small subgroups, we can say the following with confidence. Both tree ensembles clearly outperform the constant prior, budgeted SIRS and logistic regression, since their intervals do not overlap. We cannot claim that the random forest is better than gradient boosting in v9, because their intervals overlap almost entirely; this is exactly the situation the one-standard-error rule is meant for. The gap for patients aged 80 and over is statistically distinguishable from zero and deserves clinical attention, whereas the difference between women and men is small and of no practical importance.

---

## 9. Recommendations

Based on our results, we would advise any hospital considering an early sepsis warning model of this kind to pass five gates before a single clinician sees a live alert:
1. **Agree the target and the alert budget with clinicians.** Replace the PhysioNet label with a locally audited definition of sepsis onset. ICU leaders, not ML engineers, should decide the acceptable false-alert rate, cooldown, minimum useful lead time and escalation route. An alert should prompt a bedside review and should never order tests or treatment on its own.
2. **Recalibrate and re-tune locally.** Our Hospital B results show that a threshold carried over from another site can leave half the alert budget unused and cut early recall to 35%. A new site should recalibrate and choose its threshold on its own historical data, using unweighted training, a 0.001-step threshold grid and age-specific thresholds, while keeping every age group within the budget.
3. **Run a silent shadow trial.** Run the verified container against live data for several months without showing alerts. Check when lab results actually arrive in the record compared with when the sample was taken, units, missingness patterns and calibration by unit and age group, especially for patients aged 80 and over.
4. **Monitor at two speeds, with humans in charge.** Run label-free drift checks hourly or daily and label-based performance checks weekly once diagnoses are settled. Keep automatic retraining switched off. Drift alarms should go to named owners, who should first look for broken data feeds or changes in practice before considering retraining.
5. **Harden the engineering before any pilot.** Align or remove the automatic retraining trigger in the AWS monitoring template so that it matches the governance policy; put authentication, TLS and private networking in front of the API; extend the evaluation step to produce bootstrap intervals and subgroup tables for test sets automatically; and report thresholds to three decimal places.

---

## 10. Limitations and Future Work

### 10.1. Limitations
* **The label is not biological truth.** Sepsis has no confirmatory test, and the PhysioNet onset time is based on blood cultures and antibiotics ordered by clinicians (Reyna et al., 2020). If clinicians missed a case, a correct model alert counts as a false positive. If they treated a non-infectious illness with cultures and antibiotics, a silent model counts as a false negative. Good benchmark scores therefore do not show that the system would reduce deaths.
* **Only two hospitals, and no patient identifiers.** Only two anonymous US hospital systems are publicly available. Because files are ICU stays without a person identifier, a readmitted patient could appear in both the training and the test splits, which may slightly inflate the Hospital A results.
* **Reliance on `ICULOS` and care-process signals.** With about 60% of AP from `ICULOS`, 11% from measurement patterns and 15% from `FiO2`, the model depends heavily on how long patients stay and how they are tested. This limits portability.
* **Incomplete fairness and uncertainty coverage.** The data lack ethnicity, language, insurance, comorbidities and admission diagnosis. In addition, our frozen test outputs contain point estimates only: we did not compute bootstrap intervals or subgroup tables for the internal test set or Hospital B.
* **Synthetic latency and simulated monitoring.** The latency figures in Appendix C come from a demonstration model rather than the final random forest, under synthetic load rather than live HL7/FHIR feeds. Our drift replay simulates a sudden switch from Hospital A to Hospital B rather than gradual drift, because the data have no calendar dates.
* **Licensing ambiguity.** Different PhysioNet pages refer to both CC BY 4.0 and ODbL for this dataset, so we keep raw data and patient-level outputs local and out of version control.

### 10.2. Future Work
* **A version 10 release.** Promote unweighted training with the 0.001 threshold grid (validation utility 0.404 for gradient boosting), test the utility-based sample weighting that is already implemented, and evaluate on a new, properly governed external dataset such as MIMIC-IV or eICU rather than reusing Hospital B.
* **Reduce reliance on care-process signals.** Jointly remove or regularise `ICULOS` and the measurement-pattern features, add random masking of measurements during training, and evaluate only on hours before the clinical work-up begins ($t < t_{\text{suspicion}}$) to measure genuinely independent early warning.
* **Better explanations and fairness reporting.** Add aggregate TreeSHAP summaries and seek data with medication and mental-status records for older patients.

---

## 11. Future Research Directions

Beyond engineering improvements, four longer-term directions seem worth exploring. Several of them were out of scope because of the course's no-deep-learning rule.
1. **Sequence models for irregular time series.** Causal recurrent networks, temporal convolutional networks, state-space models and neural controlled differential equations can work directly with irregularly sampled lab data, without the forward-fill assumptions our features rely on.
2. **Learning that is robust across hospitals.** Invariant risk minimisation, multi-site domain adaptation or causal discovery could help separate genuine physiological deterioration from site-specific measurement habits, and so narrow the gap between Hospital A and Hospital B.
3. **Uncertainty-aware alerting.** Conformal prediction could let the system say "I am not sure" in situations where it has little information, such as the first hours of a stay or a site where blood gases are never recorded.
4. **Alert policies that adapt to context.** Framing alerting as a constrained sequential decision problem could let thresholds adapt to ward workload, patient frailty and previous clinician responses, which matters more for real human-AI teamwork than hourly accuracy does.

---

## References

* Bone, R. C., Balk, R. A., Cerra, F. B., Dellinger, R. P., Fein, A. M., Knaus, W. A., Schein, R. M. H., & Sibbald, W. J. (1992). Definitions for sepsis and organ failure and guidelines for the use of innovative therapies in sepsis. *Chest*, 101(6), 1644–1655.
* Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32.
* Desautels, T., Calvert, J., Hoffman, J., Jay, M., Kerem, Y., Shieh, L., Shimabukuro, D., Chettipally, U., Feldman, M. D., Barton, C., Wales, D. J., & Das, R. (2016). Prediction of sepsis in the intensive care unit with minimal electronic health record data: A machine learning approach. *JMIR Medical Informatics*, 4(3), e28.
* Girard, T. D., Opal, S. M., & Ely, E. W. (2005). Insights into severe sepsis in older patients: From epidemiology to evidence-based management. *Clinical Infectious Diseases*, 40(5), 719–727.
* Hardt, M., Price, E., & Srebro, N. (2016). Equality of opportunity in supervised learning. In *Advances in Neural Information Processing Systems 29* (pp. 3315–3323). Barcelona: Curran Associates.
* Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The elements of statistical learning: Data mining, inference, and prediction* (2nd ed.). New York: Springer.
* Morrill, J., Kormilitzin, A., Nevado-Holgado, A., Swaminathan, S., Howison, S., & Lyons, T. (2019). The signature-based model for early detection of sepsis from electronic health records in the intensive care unit. In *2019 Computing in Cardiology (CinC)* (Vol. 46, pp. 1–4). Singapore: IEEE.
* Morrill, J. H., Kormilitzin, A., Nevado-Holgado, A. J., Swaminathan, S., Howison, S. D., & Lyons, T. J. (2020). Utilization of the signature method to identify the early onset of sepsis from multivariate physiological time series in critical care monitoring. *Critical Care Medicine*, 48(10), e976–e981.
* Nemati, S., Holder, A., Razmi, F., Stanley, M. D., Clifford, G. D., & Buchman, T. G. (2018). An interpretable machine learning model for accurate prediction of sepsis in the ICU. *Critical Care Medicine*, 46(4), 547–553.
* Norman, D. C. (2000). Fever in the elderly. *Clinical Infectious Diseases*, 31(1), 148–151.
* Platt, J. C. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. In A. J. Smola, P. Bartlett, B. Schölkopf, & D. Schuurmans (Eds.), *Advances in large margin classifiers* (pp. 61–74). Cambridge, MA: MIT Press.
* Reyna, M. A., Josef, C., Jeter, R., Shashikumar, S. P., Westover, M. B., Nemati, S., Clifford, G. D., & Sharma, A. (2019). Early prediction of sepsis from clinical data: The PhysioNet/Computing in Cardiology Challenge 2019 (version 1.0.0) [Data set]. PhysioNet. <https://doi.org/10.13026/v64v-d857>
* Reyna, M. A., Josef, C. S., Jeter, R., Shashikumar, S. P., Westover, M. B., Nemati, S., Clifford, G. D., & Sharma, A. (2020). Early prediction of sepsis from clinical data: The PhysioNet/Computing in Cardiology Challenge 2019. *Critical Care Medicine*, 48(2), 210–217.
* Singer, M., Deutschman, C. S., Seymour, C. W., Shankar-Hari, M., Annane, D., Bauer, M., Bellomo, R., Bernard, G. R., Chiche, J.-D., Coopersmith, C. M., Hotchkiss, R. S., Levy, M. M., Marshall, J. C., Martin, G. S., Opal, S. M., Rubenfeld, G. D., van der Poll, T., Vincent, J.-L., & Angus, D. C. (2016). The third international consensus definitions for sepsis and septic shock (Sepsis-3). *JAMA*, 315(8), 801–810.
* Yang, M., Liu, C., Wang, X., Li, Y., Gao, H., Liu, X., & Li, J. (2020). An explainable artificial intelligence predictor for early detection of sepsis. *Critical Care Medicine*, 48(11), e1091–e1096.

---

## Appendix A. Diagnostic Plots and Figure Provenance

The precision-recall and calibration curves are reproduced directly in Section 7.1 (Fig. 6). Additional diagnostic plots produced by the pipeline are stored in the repository and can be regenerated using the exact commands in Table A1 and Appendix B.

**Table A1.** Diagnostic plots generated by the pipeline

| Plot | What it shows | File | Command |
| :--- | :--- | :--- | :--- |
| Precision-recall curves (Fig. 6, left) | Hourly PR curves for all candidates, prior and SIRS, with each budgeted operating point | `reports/results/fig_pr_curves.png` | `model-report` (Appendix B, Step 3) |
| Calibration curve (Fig. 6, right) | Observed vs. predicted risk after Platt scaling (Brier 0.0201) | `reports/results/fig_calibration.png` | `model-report` |
| Threshold trade-off | Precision, recall and F1 of the random forest across thresholds, with 0.05 marked | `reports/results/fig_threshold_tradeoff.png` | `model-report` |
| Training curves | Newton objective for logistic regression; log-loss for gradient boosting | `reports/results/fig_loss_curves.png` | `model-report` |
| Tuning results | CV average precision for every tuning trial | `reports/results/fig_tuning.png` | `model-report --tuning` |
| Vital-sign distributions | HR, MAP, Temp and Resp at Hospitals A and B | `reports/figures/05_vital_signs.png` | `compare-hospitals` |
| SIRS threshold trade-off | SIRS performance from $\ge 1$ to 4 criteria | `reports/figures/08_sirs_threshold_tradeoff.png` | `baseline` |

Individual patient trajectories (`fig_failure_examples.png`, `replay.html`) are kept out of version control for privacy reasons. Fig. 1 is generated by `python scripts/generate_pipeline_diagram.py`; Figs. 2–5 and 7–9 are formatted from the pipeline outputs using `python make_figs.py` (Appendix B, Step 6).

---

## Appendix B. Full Reproduction Commands

Steps 1 to 3 use only development data. Step 4 should be run only after a model has been frozen and promoted.

```bash
# 1. Install
git clone https://github.com/low1408/SUTD-PML-team2.git && cd SUTD-PML-team2
python -m pip install -e ".[tracking,serve]"

# 2. Download, validate, build Parquet and create the stay-level splits
python scripts/download_data.py --output data/physionet
python -m sepsis_warning prepare --data data/physionet --output data/physionet/combined.parquet
python -m sepsis_warning validate --data data/physionet/combined.parquet
python -m sepsis_warning split --data data/physionet/combined.parquet

# 3. Exploration, SIRS baseline, tuning, training/selection and validation report
python -m sepsis_warning compare-hospitals --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv --output reports/figures
python -m sepsis_warning baseline --data data/physionet --output artifacts/baseline
python -m sepsis_warning tune --data data/physionet/combined.parquet --output artifacts/tuning \
    --numpy-models-only --trials 6 --folds 3 --mlflow-uri sqlite:///artifacts/mlflow.db
python -m sepsis_warning train --data data/physionet/combined.parquet --output artifacts/real \
    --models-config artifacts/tuning/tuned_models.toml --numpy-models-only \
    --mlflow-uri sqlite:///artifacts/mlflow.db --register-model
python -m sepsis_warning model-report --run artifacts/real --output reports/results \
    --tuning artifacts/tuning --bootstrap 200

# 4. After freezing and promotion only: single held-out test evaluation
python -m sepsis_warning evaluate --data data/physionet/combined.parquet \
    --model artifacts/real/model.joblib --output artifacts/evaluation
python -m sepsis_warning model-report --run artifacts/real --output artifacts/report_test \
    --evaluation artifacts/evaluation

# 5. Tests (including leakage checks) and Docker smoke test
python -m unittest discover -s tests
bash scripts/docker_smoke_test.sh

# 6. Regenerate report pipeline diagram and publication figures
python scripts/generate_pipeline_diagram.py
python make_figs.py
```

---

## Appendix C. Serving Latency

Table C1 gives measured API latency on a two-vCPU container. These figures were measured with a lightweight demonstration model rather than the final random forest, so they show the overhead of the service rather than the cost of the final model. Going from a 24-hour stay to a 14-day stay adds only about 8 ms at the median. With eight concurrent clients, latency rises to about 0.6 s because requests are processed one at a time per worker. Since scoring happens once an hour per patient, this is more than enough, and the service can be scaled out with more containers.

**Table C1.** Serving latency (Docker, 2 vCPU, synthetic demonstration model, 200 requests per row)

| Stay length (h) | Concurrent clients | p50 (ms) | p95 (ms) | p99 (ms) | Throughput (req/s) | Failures |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 24 | 1 | 41 | 67 | 116 | 21.7 | 0 |
| 72 | 1 | 41 | 72 | 121 | 21.7 | 0 |
| 336 | 1 | 49 | 75 | 121 | 18.8 | 0 |
| 336 | 8 | 564 | 680 | 941 | 13.9 | 0 |

---

## Appendix D. Member Contributions

Attributions are based on `contributions.md`, `TEAM-TASKS.md` and the Git history. Bracketed fields indicate student IDs / full surnames to fill in before final submission.

**Table D1.** Team 2 member roles and contributions

| Member | Main area | Key contributions |
| :--- | :--- | :--- |
| Edwin [Full Name, Student ID] | Data engineering, exploration, clinical baseline | Data download and Parquet preparation with checksums; DVC versioning; schema validation; stay-level splitting; Hospital A vs. B analysis; SIRS baseline and failure analysis; local NumPy validation run |
| Jawad [Full Name, Student ID] | Causal features and utility metric | Shared causal feature builder (276 features); leakage and prefix-invariance tests; implementation of the normalised utility score; feature contract across training, replay and serving |
| Kaiyuan [Full Name, Student ID] | NumPy models, calibration, alert policy | NumPy logistic regression, random forest and gradient boosting with parity tests; Platt calibration; budgeted threshold selection with cooldown and 1-SE rule; subgroup checks; fine-grid and class-weight ablation; report synthesis |
| Josh [Full Name, Student ID] | Temporal features and ablation | Causal HMM state features; log-signature features; four-arm paired-bootstrap ablation study |
| Savari Muthu Leo Rajesh Kumar [1012552] | MLOps, tuning, serving, cloud | MLflow tracking, registry and promotion gates; hyperparameter tuning; frozen evaluation and report generation; FastAPI service; Docker packaging and latency tests; CI/CD; AWS pipeline that produced the v9 release |
| Mohamad Aklamash Mohamad Shafiq [1011180] | Monitoring, governance, deck | Two-speed drift monitoring (12 checks with frozen thresholds, owners and runbook; `monitor-setup`/`monitor-replay`; 20 tests) and its split-identity guard; shared hash-checked scorer used by evaluation and monitoring; 28-item risk register with three reviews; v9 model card; Hospital B, explanation, monitoring and governance slides and the deck's move to v9; review of the report, slides and videos against the run evidence |
