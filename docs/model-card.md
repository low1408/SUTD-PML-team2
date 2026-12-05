# Model card: sepsis-warning v9

**Maintainer:** Mashie (M04). **Written:** 2026-12-04, from the frozen release in
[`reports/results/`](../reports/results/PROVENANCE.md) and
[`reports/results_test/`](../reports/results_test/evaluation_metrics.json). Every number below comes from those
files; the final report ([`reports/final/report.md`](../reports/final/report.md)) gives the full analysis.

This is a research prototype on a public benchmark. It is not a medical device, it has not been validated in a
clinic, and it must not be used for patient care.

## 1. Model details

| | |
|---|---|
| Name and version | `sepsis-warning` version 9, MLflow alias `@production` |
| Release | AWS pipeline run `c25799fb-3dc2-4b0d-84e3-3c496083da98`, commit `9d43e6e8` |
| Estimator | `numpy_random_forest`: the team's hand-written NumPy random forest (100 trees, maximum depth 8, 83 features tried per split, at least 40 samples per leaf) |
| Calibration | Platt scaling on the hospital A calibration split, with the forest frozen |
| Operating policy | Alert when the calibrated probability reaches **0.05**; then a **6-hour cooldown** per stay |
| Alert budget | At most 0.20 false alert events per non-septic patient-day, set on validation (a project policy, not a clinical limit) |
| Inputs | 276 causal features per ICU hour, built from that stay's hours up to the current one (6-hour window) |
| Bundle SHA-256 | `09426145f04b096d515944f8d478b240e5ee95b7298ce116fa73847225b5c0b0` (checked before loading) |
| Feature columns SHA-256 | `8416b94b46c872cef72306dae9ca63e6a064eaf807ed27b65333af9a2a597bf3` |
| Review | Promoted 2026-12-03 09:54 UTC; reviewed by `leothelucifer` and approved by a separate approver role; frozen evaluation 2026-12-03 10:17 UTC ([`registry.json`](../reports/results/registry.json)) |
| Served by | `GET /model` in the scoring API returns a short selection card for the loaded bundle (`reporting/model_card.py`) |

## 2. Intended use

- **Use:** an hourly risk score for an adult ICU stay that prompts a clinician to look at the patient sooner. A
  clinician decides; the model never diagnoses or orders treatment.
- **Users:** the project team and course assessors. Any clinical use would first need the gates in report
  section 9: a local label and alert budget, local recalibration, a silent trial and regulatory review.
- **Out of scope:**
  - patient care, or any hospital other than the two in the data;
  - reading the score as "sepsis in the next 6 hours", because the label is already shifted;
  - judging a person across admissions, since the data has stays, not people;
  - automatic retraining or automatic threshold changes.

## 3. Data and label

- **Source:** PhysioNet/CinC Challenge 2019 v1.0.0: 40,336 ICU stays and 1,552,210 hourly rows from two US
  hospital systems (A: 20,336 stays; B: 20,000).
- **Licence:** the challenge page says CC BY 4.0 while the dataset's `LICENSE.txt` is ODbL. This is open (risk
  register R14), so raw data, model files and patient-level outputs stay out of Git.
- **Label:** `SepsisLabel`, which the dataset already sets to 1 from 6 hours before its reconstructed onset. We
  use it as given and never shift it again. It is a retrospective benchmark label built from clinician actions
  (cultures, antibiotics, SOFA change), not clinical truth.
- **Splits:** hospital A by stay, seed 42, stratified. Hospital B is entirely external test. Parquet SHA-256
  `85f04495…`, `splits.csv` SHA-256 `c71b3b34…`.

| Split | Hospital | Stays | Septic stays | Hours | Used for |
|---|---|---:|---:|---:|---|
| Train | A | 11,183 | 984 | 435,449 | Fitting, tuning (3-fold stay-grouped CV) |
| Calibration | A | 3,051 | 269 | 117,195 | Platt scaling |
| Validation | A | 3,051 | 268 | 118,668 | Threshold, model choice, bias audit |
| Internal test | A | 3,051 | 269 | 118,903 | Frozen evaluation |
| External test | B | 20,000 | 1,142 | 761,995 | Frozen evaluation |

The unit is the ICU stay; the dataset has no person identifier, so a readmitted person could fall in two splits.

- **Inputs:** 34 vital signs and labs, plus age, sex, hours from hospital to ICU admission (`HospAdmTime`) and
  ICU hour (`ICULOS`). Ward codes (`Unit1`, `Unit2`) and identifiers are excluded. Missing values are never
  filled in the data. The NumPy forest does not impute either: at each split, missing values go to whichever side
  is better, and missingness flags are features of their own.

## 4. Features, training and selection

- **Features:** 8 per measurement (last value, missing now, never seen, hours since seen, and the 6-hour
  mean, standard deviation, count and change) plus the 4 static fields: 276 columns. The same builder
  (`features/core.py`) serves training, replay and the API.
- **Candidates:** constant prior (reference), NumPy logistic regression, NumPy random forest, NumPy gradient
  boosting.
- **Tuning:** on the training split only, 3-fold cross-validation grouped by stay, scored by average precision.
  The forest's tuned settings beat its reference settings (CV average precision 0.092 against 0.081;
  [`tuning_best.json`](../reports/results/tuning/tuning_best.json)).
- **Selection:** on validation, the highest normalized utility within the alert budget, preferring a simpler
  model within one standard error. The random forest scored 0.381 (SE 0.026); gradient boosting 0.375 and
  logistic regression 0.250.
- **Calibration:** the Brier score falls from 0.1332 before Platt scaling to 0.0201 after (constant prior:
  0.0213).

## 5. Performance

Frozen bundle, threshold 0.05, 6-hour cooldown. Internal test and hospital B were scored once by this model,
after approval ([`evaluation_metrics.json`](../reports/results_test/evaluation_metrics.json)). Intervals are
95%, from resampling whole stays; they exist for validation only.

| Metric | Validation (A) | Internal test (A) | External test (B) |
|---|---:|---:|---:|
| Normalized hourly utility | 0.381 (0.331 to 0.429) | 0.351 | 0.174 |
| False alerts per non-septic patient-day | 0.147 | 0.145 | 0.084 |
| Early detection of eligible septic stays | 57.4% (140 of 244) | 53.9% (132 of 245) | 35.4% (321 of 906) |
| Median warning lead (detected stays) | 9 h | 9 h | 9 h |
| AUROC | 0.820 | 0.812 | 0.780 |
| Average precision (prevalence) | 0.122 (0.022) | 0.107 (0.022) | 0.059 (0.014) |
| Brier score | 0.0201 | 0.0202 | 0.0136 |
| Hourly precision / recall / F1 | 0.132 / 0.456 / 0.205 | 0.126 / 0.432 / 0.196 | 0.083 / 0.242 / 0.123 |
| Hourly accuracy | 0.923 | 0.923 | 0.951 |

- **Baselines:** a model that never alerts is 97.8% accurate at A and 98.6% at B, with zero utility. The SIRS rule
  (two or more criteria) scores utility 0.087 on internal test and -0.014 at B, at 1.97 and 1.52 false alerts per
  non-septic patient-day. Held to the same 0.20 budget on validation, SIRS scores 0.018 with 10.2% early
  detection.
- **Reading B:** the budget held at B (0.084), but utility halved and early detection fell to 35.4%. The fixed
  0.05 threshold uses less than half of the alert budget there. B's lower Brier score reflects its lower
  prevalence, not better calibration. 223 of B's 1,142 septic stays are positive from their first hour and
  cannot be warned early.

## 6. Subgroups (hospital A validation)

From [`subgroup_table.md`](../reports/results/subgroup_table.md); hourly utility with 95% intervals from resampling
whole stays.

| Group | Stays (septic) | Utility | Hourly recall | False alerts/day |
|---|---|---:|---:|---:|
| Female | 1,299 (119) | 0.372 | 0.453 | 0.147 |
| Male | 1,752 (149) | 0.388 | 0.458 | 0.146 |
| Age under 45 | 432 (41) | 0.407 | 0.462 | 0.194 |
| Age 45 to 64 | 1,134 (87) | 0.440 | 0.521 | 0.143 |
| Age 65 to 79 | 1,054 (98) | 0.350 | 0.434 | 0.148 |
| Age 80 and over | 431 (42) | 0.301 | 0.367 | 0.110 |

- **Sex:** no meaningful gap (utility gap 0.016, interval 0.002 to 0.111).
- **Age:** patients 80 and over get the least benefit (utility gap 0.139, interval 0.068 to 0.296) and the
  fewest alerts: the model under-alerts older patients. Report section 7.4 shows that age-specific thresholds
  tuned on the calibration split narrow the gap on validation; they are **not** part of v9.
- **Not checked:** the data records only age and sex (no ethnicity, language, insurance or diagnosis); no
  combinations of groups; no subgroup tables for the test splits.

## 7. What the model relies on

Grouped permutation importance on validation ([`feature_importance.md`](../reports/results/feature_importance.md)):
shuffling one measurement's columns and measuring the drop in average precision (0.122 before shuffling).

- Hours since ICU admission (`ICULOS`) carries **59.6%**; then FiO2 15.2%, lactate 10.6%, calcium 9.6% and
  temperature 9.5%.
- Whether and when a test was measured carries 10.9%.
- So the model leans heavily on time in the ICU and on ordering habits. These are care-process signals that
  change between hospitals, which is part of the drop at B.
- SHAP explanations (M03) were not run; the API does not return per-alert explanations.

## 8. Monitoring

- **Two speeds** ([`monitoring-plan.md`](monitoring-plan.md)):
  - fast checks without labels every 2,000 patient-hours (schema, missingness, input and score drift, alert rate);
  - slow checks on settled labels every 20,000 patient-hours (calibration, AUROC, utility, early detection,
    alert burden, subgroup gap).
- **Reference and windows:** by design, thresholds come from hospital A validation and are fixed before any
  test replay, and (since 2026-12-04) the reference pins the split by its SHA-256. No monitoring reference has
  been built for v9 yet.
- **Input checks on hospital B:** missingness alarmed in 375 of 376 fast windows and input drift in 313 of 376,
  while the schema never failed. These checks read only inputs, so they hold for v9; they come from the replay
  in [`2026-11-26-final-validation`](../reports/2026-11-26-final-validation/evidence.json), which used the same
  `splits.csv`. The slow checks for v9 have not been replayed.
- **AWS Evidently check** ([`metrics.json`](../reports/results/monitoring/metrics.json)):
  - 13 of 38 tracked columns drifted, below the 0.5 dataset-drift default;
  - the score drifted (normed Wasserstein 0.267);
  - the alert rate held (ratio 0.865).
  - That report names serving bundle `e219c5a4199e`, which is not the frozen evaluation's bundle hash
    (`09426145…`). Confirm which file served those predictions before quoting its score drift for v9.
- **Response:** an alarm goes to a named owner and the runbook ([`runbooks/drift-alarm.md`](runbooks/drift-alarm.md)).
  The monitoring commands never retrain. An optional AWS rule can start a new training run from a drift alarm,
  but publication still needs approval (risk register R26; report section 9, gate 4).

## 9. Limitations and ethical considerations

- **Missed cases** are the main failure: about half of early-detectable septic stays at A and nearly two thirds
  at B get no early warning. Too many alarms is the other failure, which the budget limits.
- **Label:** the label follows clinician recognition, so the model partly learns when clinicians become
  suspicious.
- **Scope:** retrospective data from two US hospital systems; no person identifiers; no live data feed.
- **Hospital B:**
  - it was looked at during exploration and has been scored by several models across the project, so it is an
    exploratory external cohort rather than a blinded holdout (R03);
  - no intervals exist for the B results.
- **Fairness:** older patients are under-served (section 6), and most fairness attributes are absent from the data.
- **Latency:** the measured API latency used the synthetic demo model, not v9.
- **Privacy:** only aggregate outputs are committed; patient-level predictions, replays and failure examples stay
  in the private bucket.

Full list with owners and remaining exposure: [`risk-register.md`](risk-register.md).

## 10. Evidence

| What | File |
|---|---|
| Release, approval and file hashes | [`reports/results/PROVENANCE.md`](../reports/results/PROVENANCE.md), [`registry.json`](../reports/results/registry.json) |
| Training metadata and split identity | [`reports/results/run/run_metadata.json`](../reports/results/run/run_metadata.json) |
| Validation comparison | [`validation_models.csv`](../reports/results/run/validation_models.csv), [`metrics_table.md`](../reports/results/metrics_table.md) |
| Frozen test evaluation | [`reports/results_test/evaluation_metrics.json`](../reports/results_test/evaluation_metrics.json) |
| Subgroups and importance | [`subgroup_table.md`](../reports/results/subgroup_table.md), [`feature_importance.md`](../reports/results/feature_importance.md) |
| Figures and how to recreate them | [`reports/results/FIGURES.md`](../reports/results/FIGURES.md) |
