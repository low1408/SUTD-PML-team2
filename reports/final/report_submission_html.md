<style>
  @page {
    size: A4 portrait;
    margin: 13mm 13.5mm 14.5mm 13.5mm;
    @top-right {
      content: "61.501 PRML (2026)  \00B7  Early Sepsis Warning System";
      font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
      font-size: 7pt;
      color: #94a3b8;
    }
    @bottom-center {
      content: counter(page);
      font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
      font-size: 8pt;
      color: #64748b;
    }
  }

  @page :first {
    margin-top: 15mm;
    @top-right { content: none; }
    @bottom-center { content: none; }
  }

  * {
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }

  body, .markdown-body, .markdown-preview-view {
    font-family: "Noto Serif", Georgia, "Liberation Serif", serif;
    font-size: 8.75pt;
    line-height: 1.40;
    color: #1e293b;
    max-width: 190mm;
    margin: 0 auto;
    background: #ffffff;
  }

  p {
    margin: 0 0 4.8pt 0;
    text-align: justify;
    hyphens: auto;
    orphans: 3;
    widows: 3;
  }

  ul, ol {
    margin: 0 0 5.2pt 0;
    padding-left: 15pt;
  }

  li {
    margin-bottom: 2.6pt;
    text-align: justify;
    orphans: 3;
    widows: 3;
  }

  a {
    color: #1d4ed8;
    text-decoration: none;
  }

  code {
    font-family: "Ubuntu Mono", "DejaVu Sans Mono", "Liberation Mono", Consolas, monospace;
    font-size: 8pt;
    background: #f1f5f9;
    color: #0f172a;
    padding: 0.4pt 2.8pt;
    border-radius: 3px;
    border: 0.5pt solid #e2e8f0;
  }

  code.hash {
    font-size: 7.2pt;
    overflow-wrap: anywhere;
    word-break: break-all;
  }

  pre {
    background: #f8fafc !important;
    border: 0.75pt solid #cbd5e1;
    border-left: 3pt solid #1b365d;
    border-radius: 4px;
    padding: 7.5pt 9.5pt;
    margin: 6pt 0 9pt 0;
    overflow-x: hidden;
    white-space: pre-wrap;
    word-break: break-word;
    line-height: 1.34;
  }

  pre code {
    background: transparent !important;
    border: none;
    padding: 0;
    font-size: 7.1pt;
    color: #0f172a;
  }

  h2.section-heading {
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 12.2pt;
    font-weight: 700;
    color: #1b365d;
    margin: 10.5pt 0 5.5pt 0;
    padding-bottom: 3pt;
    border-bottom: 1.25pt solid #1b365d;
    letter-spacing: -0.01em;
    page-break-after: avoid;
    break-after: avoid;
  }

  h2.section-heading.new-page {
    margin-top: 0;
    page-break-before: always;
    break-before: page;
  }

  h3.subsection-heading, h3 {
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 9.6pt;
    font-weight: 700;
    color: #1e3a5f;
    margin: 7.5pt 0 3pt 0;
    page-break-after: avoid;
    break-after: avoid;
  }

  /* Cover / Title Page */
  .title-page {
    padding-top: 6pt;
  }

  .title-accent {
    height: 4pt;
    background: linear-gradient(90deg, #1b365d 0%, #2b547e 65%, #94a3b8 100%);
    border-radius: 2px;
    margin-bottom: 16pt;
  }

  .course-eyebrow {
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 8.5pt;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #2b547e;
    margin-bottom: 8pt;
  }

  h1.report-title {
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 19pt;
    font-weight: 700;
    line-height: 1.24;
    color: #0f172a;
    margin: 0 0 15pt 0;
    border: none;
    padding: 0;
  }

  .meta-card {
    background: #f8fafc;
    border: 0.75pt solid #cbd5e1;
    border-radius: 5px;
    padding: 10pt 13pt;
    margin-bottom: 15pt;
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 8.8pt;
    line-height: 1.5;
    color: #334155;
  }

  .meta-row {
    margin-bottom: 4pt;
  }

  .meta-row:last-child {
    margin-bottom: 0;
  }

  .meta-label {
    font-weight: 700;
    color: #1b365d;
  }

  .abstract-box {
    background: #f8fafc;
    border: 0.75pt solid #e2e8f0;
    border-left: 3.5pt solid #1b365d;
    border-radius: 0 5px 5px 0;
    padding: 12pt 14pt;
    margin-bottom: 13pt;
    page-break-inside: avoid;
    break-inside: avoid;
  }

  .abstract-title {
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 9.2pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #1b365d;
    margin-bottom: 6pt;
  }

  .abstract-box p {
    font-size: 9.1pt;
    line-height: 1.5;
    margin-bottom: 8pt;
  }

  .keywords-line {
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 8.3pt;
    color: #475569;
    padding-top: 6pt;
    border-top: 0.5pt solid #cbd5e1;
    margin-bottom: 0 !important;
    text-align: left !important;
  }

  .scope-notice {
    background: #fffbeb;
    border: 0.75pt solid #fde68a;
    border-left: 3.5pt solid #b45309;
    border-radius: 0 5px 5px 0;
    padding: 9pt 13pt;
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 8.7pt;
    line-height: 1.48;
    color: #78350f;
    page-break-inside: avoid;
    break-inside: avoid;
  }

  /* Tables (Academic Booktabs Style) */
  .table-wrap {
    margin: 7.5pt 0 9pt 0;
    page-break-inside: avoid;
    break-inside: avoid;
  }

  .table-caption {
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 8.3pt;
    line-height: 1.35;
    color: #1e293b;
    margin-bottom: 3.5pt;
    page-break-after: avoid;
    break-after: avoid;
  }

  .table-caption strong {
    color: #1b365d;
  }

  table.academic-table {
    width: 100%;
    border-collapse: collapse;
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 7.6pt;
    line-height: 1.3;
    font-variant-numeric: tabular-nums;
    border-top: 1.5pt solid #1b365d;
    border-bottom: 1.5pt solid #1b365d;
    margin: 0;
  }

  table.academic-table thead th {
    background: #f1f5f9;
    color: #0f172a;
    font-weight: 700;
    padding: 4pt 4.5pt;
    border-bottom: 1pt solid #1b365d;
    border-left: none;
    border-right: none;
    vertical-align: bottom;
  }

  table.academic-table tbody td {
    padding: 3.3pt 4.5pt;
    border-bottom: 0.5pt solid #e2e8f0;
    border-left: none;
    border-right: none;
    vertical-align: top;
    color: #1e293b;
  }

  table.academic-table tbody tr:last-child td {
    border-bottom: none;
  }

  table.academic-table tbody tr:nth-child(even) {
    background: #f8fafc;
  }

  table.academic-table tbody tr.row-highlight td {
    background: #eff6ff !important;
    font-weight: 700;
    color: #0f172a;
  }

  table.academic-table tbody tr.row-tint td {
    background: #eff6ff !important;
    color: #0f172a;
  }

  table.academic-table tbody tr.row-warn td {
    background: #fffbeb !important;
    color: #0f172a;
  }

  table.academic-table tbody tr.row-total td {
    background: #f1f5f9 !important;
    font-weight: 700;
    border-top: 1pt solid #64748b;
  }

  table.academic-table tbody tr.row-subhead td {
    background: #e2e8f0 !important;
    font-weight: 700;
    font-style: italic;
    color: #1b365d;
    padding: 2.8pt 4.5pt;
    text-align: left;
  }

  table.academic-table.compact {
    font-size: 7.35pt;
    line-height: 1.26;
  }

  table.academic-table.compact thead th,
  table.academic-table.compact tbody td {
    padding: 3pt 3.5pt;
  }

  table.academic-table.fixed-wrap {
    table-layout: fixed;
    width: 100%;
    font-size: 7.4pt;
  }

  table.academic-table.fixed-wrap code {
    font-size: 6.7pt;
    overflow-wrap: anywhere;
    word-break: break-word;
    white-space: normal;
  }

  .table-note {
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 7.5pt;
    line-height: 1.35;
    color: #475569;
    margin-top: 3.5pt;
  }

  .num { text-align: center; }
  .txt { text-align: left; }
  .nowrap { white-space: nowrap; }

  /* Figures */
  figure.report-figure {
    margin: 7.5pt 0 9pt 0;
    padding: 6.5pt 8pt 5.5pt 8pt;
    background: #ffffff;
    border: 0.75pt solid #cbd5e1;
    border-radius: 5px;
    page-break-inside: avoid;
    break-inside: avoid;
  }

  figure.report-figure img {
    display: block;
    max-width: 100%;
    height: auto;
    margin: 0 auto;
  }

  figure.report-figure figcaption {
    font-family: "Open Sans", "Noto Sans", "Segoe UI", "Liberation Sans", sans-serif;
    font-size: 7.9pt;
    line-height: 1.36;
    color: #334155;
    margin-top: 5.5pt;
    padding-top: 4.5pt;
    border-top: 0.5pt solid #e2e8f0;
    text-align: justify;
  }

  figure.report-figure figcaption strong {
    color: #1b365d;
  }

  .fig-grid-2 {
    display: flex;
    gap: 8pt;
    align-items: center;
    justify-content: space-between;
  }

  .fig-grid-2 img {
    width: 49%;
    max-width: 49%;
    margin: 0;
  }

  /* References */
  .ref-list p {
    font-size: 8.4pt;
    line-height: 1.4;
    padding-left: 18pt;
    text-indent: -18pt;
    margin: 0 0 4.5pt 0;
    text-align: left;
    overflow-wrap: break-word;
  }

  .ref-list a {
    color: #1d4ed8;
    word-break: break-all;
  }

  /* Display Math */
  .katex-display, mjx-container[display="true"] {
    margin: 5pt 0 !important;
  }
</style>

<div class="title-page">
  <div class="title-accent" style="height: 4pt; background: #1b365d; border-radius: 2px; margin-bottom: 12pt;"></div>

  <div class="course-eyebrow" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.3pt; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; color: #2b547e; margin-bottom: 6pt;">
    61.501 Production-Ready Machine Learning (2026) &bull; Singapore University of Technology and Design &bull; Final Project Report
  </div>

  <h1 class="report-title" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 17.5pt; font-weight: 700; line-height: 1.22; color: #0f172a; margin: 0 0 11pt 0;">
    Early Sepsis Warning in the Intensive Care Unit: An Alert-Budgeted Machine Learning System Evaluated on the PhysioNet/CinC 2019 Challenge Data
  </h1>

  <div class="meta-card" style="background: #f8fafc; border: 0.75pt solid #cbd5e1; border-radius: 5px; padding: 8.5pt 11pt; margin-bottom: 9pt; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.4pt; line-height: 1.46; color: #334155;">
    <div class="meta-row" style="margin-bottom: 3pt;"><span class="meta-label" style="font-weight: 700; color: #1b365d;">Authors:</span> Edwin Wong Bo Wen &bull; Jawad Bin Joha &bull; Low Kai Yuan &bull; Chen Wen Hong, Josh &bull; Savari Muthu Leo Rajesh Kumar &bull; Mohamad Aklamash Mohamad Shafiq</div>
    <div class="meta-row" style="margin-bottom: 3pt;"><span class="meta-label" style="font-weight: 700; color: #1b365d;">Affiliation:</span> Team 2, Singapore University of Technology and Design, Singapore</div>
    <div class="meta-row"><span class="meta-label" style="font-weight: 700; color: #1b365d;">Code:</span> <a href="https://github.com/low1408/SUTD-PML-team2">https://github.com/low1408/SUTD-PML-team2</a></div>
  </div>
</div>

<h2 class="section-heading" style="margin-top: 4pt; page-break-after: avoid; break-after: avoid;">1. Executive Summary</h2>

We built an end-to-end, alert-budgeted early sepsis warning pipeline on version 1.0.0 of the PhysioNet/Computing in Cardiology (CinC) Challenge 2019 cohort (Reyna et al., 2019, 2020), comprising 40,336 intensive care unit (ICU) stays and 1,552,210 hourly records from two US hospital systems. At every ICU hour, a single shared feature builder generates 276 features across training, offline replay, and containerised serving using only observations available up to that hour, and the system issues a notification only when calibrated sepsis risk crosses a fixed operating threshold outside a six-hour per-patient cooldown. To keep false alarms clinically manageable under severe class imbalance (1.4% to 2.2% positive hours), threshold selection maximises the official PhysioNet normalised utility score while capping false alerts at 0.20 per non-septic patient-day (roughly one false alert every five patient-days). All three classical candidate classifiers—logistic regression, random forest, and histogram gradient boosting—were implemented from scratch in NumPy and verified against scikit-learn. Model fitting, Platt calibration, threshold selection, and model choice used only Hospital A development splits. The selected model was then version-controlled, frozen after approval, and evaluated once on held-out Hospital A and unseen Hospital B test data.

On the Hospital A validation split (Table 3), the selected random forest achieved a normalised utility of 0.381 (95% stay-bootstrap confidence interval [CI] 0.329–0.435), 57.4% early-detection recall, a 9-hour median lead time, and 0.147 false alerts per non-septic patient-day (FA/day), whereas the Systemic Inflammatory Response Syndrome (SIRS) rule constrained to the same alert budget reached a utility of only 0.018. On held-out splits (Table 4), the frozen random forest maintained a utility of 0.351 on Hospital A internal test stays—within the validation CI, consistent with the absence of severe overfitting to the validation split—and achieved 0.174 on external Hospital B stays, compared with 0.087 and $-0.014$ for standard SIRS ($\ge 2$ criteria), which performed worse than never alerting at Hospital B. At Hospital B, however, the frozen threshold left over half the alert budget unused (0.084 FA/day vs. 0.145 on Hospital A internal test) and early-detection recall fell from 53.9% to 35.4%.

Diagnostic analyses exposed two primary clinical and deployment risks. First, grouped permutation importance showed that hours since ICU admission (`ICULOS`) is the single dominant predictor: shuffling `ICULOS` alone reduced average precision by 0.0729, eliminating 72.4% of the model's average precision gain above the 0.0217 random-chance base rate. The model also showed substantial sensitivity to measurement-pattern indicators and fraction of inspired oxygen (`FiO2`) availability. The classifier therefore captures clinician ordering behaviour alongside patient physiology, degrading when transported to a hospital with markedly different laboratory charting practices. Second, subgroup analysis showed a lower point-estimate utility (0.301 vs. 0.440 for ages 45–64) and lower alerting rate (0.110 FA/day) in patients aged 80 years and older. Although marginal CIs overlap, this operational disparity merits prospective tracking. Consequently, no hospital should reuse a threshold tuned at another site: any prospective pilot requires locally audited outcome definitions and alert budgets, local recalibration and threshold re-tuning, a silent shadow trial, and human-governed drift monitoring.

<h2 class="section-heading new-page" style="page-break-before: always; break-before: page; page-break-after: avoid; break-after: avoid;">2. Background and Introduction</h2>

Sepsis—defined by the Sepsis-3 consensus as life-threatening organ dysfunction caused by a dysregulated host response to infection (Singer et al., 2016)—accounts for roughly 11 million deaths annually worldwide, representing nearly 20% of global mortality (Rudd et al., 2020). Patient outcomes depend heavily on timely recognition: each hour of delay in completing early sepsis bundles, including blood cultures and broad-spectrum intravenous antibiotics, is associated with higher in-hospital mortality (Seymour et al., 2017). Although ICU patients are continuously monitored, early sepsis remains difficult to recognise because physiological signals are subtle, distributed across vital signs and sporadic laboratory assays, and easily confounded by trauma, surgery, or baseline organ dysfunction.

Automated risk models can track multiple vital signs and lab trends continuously, yet their clinical usefulness depends on two constraints that standard retrospective benchmarks often overlook. First, class imbalance is severe: in the PhysioNet 2019 cohort, only 5.7% to 8.8% of stays develop sepsis and 1.4% to 2.2% of hourly records carry positive labels, so overall accuracy is misleading—a model that never raises an alert still achieves roughly 98% accuracy. Second, early detection trades off directly against alarm fatigue. Warnings delivered six to nine hours before clinical onset give clinicians time for medical assessment and treatment, whereas high false-alarm rates lead clinicians to disregard alerts. As detailed in Sections 5 and 7, standard SIRS ($\ge 2$ criteria) fires in 24.4% to 32.9% of hours during non-septic ICU stays, generating 1.52 to 1.98 false alerts per non-septic patient-day even with a six-hour cooldown (Tables 3 and 4).

This study addresses both constraints within a reproducible, production-oriented machine learning operations (MLOps) architecture. We construct an online feature pipeline shared identically between offline training and live serving, enforce an explicit false-alert budget separated from hourly risk estimation via a six-hour cooldown, and isolate held-out internal and external hospital cohorts behind a frozen release gate. Because the PhysioNet `SepsisLabel` is reconstructed retrospectively from clinician orders rather than biological ground truth, the system is framed strictly as a research prototype designed to prompt bedside review.

The remainder of this report is structured as follows. Section 3 reviews clinical screening rules and prior sepsis prediction models. Section 4 formulates the prediction task, utility metric, alert policy, and split isolation. Section 5 profiles the cohort and cross-hospital differences. Section 6 details the feature pipeline, custom NumPy models, calibration, model selection, and serving architecture. Section 7 presents validation performance, frozen held-out evaluation, post-freeze sensitivity ablations, feature importance, subgroup analysis, and aggregate failure modes. Section 8 synthesises the findings, Section 9 provides deployment recommendations, Section 10 examines limitations, and Section 11 outlines future work and research directions.

<h2 class="section-heading" style="page-break-after: avoid; break-after: avoid;">3. Related Work</h2>

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">3.1. Clinical Screening Rules</h3>

Bedside sepsis screening historically relied on the SIRS criteria introduced by Bone et al. (1992), which flag a patient when at least two of four conditions hold: body temperature (`Temp`) above $38.0\,{}^\circ\text{C}$ or below $36.0\,{}^\circ\text{C}$, heart rate (`HR`) above 90 beats/min, respiratory rate (`Resp`) above 20 breaths/min or arterial partial pressure of carbon dioxide ($\text{PaCO}_2$) below 32 mmHg, and white blood cell count (`WBC`) above 12 or below $4 \times 10^3/\mu\text{L}$ (or $>10\%$ immature band forms). Because these thresholds capture a non-specific inflammatory response triggered by surgery, pain, or trauma, SIRS exhibits poor specificity and misses a notable fraction of critically ill septic patients (Kaukonen et al., 2015).

The Sepsis-3 task force (Singer et al., 2016) replaced SIRS with a clinical operationalisation requiring suspected or documented infection accompanied by an acute rise of at least two points in the Sequential Organ Failure Assessment (SOFA) score. Sepsis-3 also proposed quick SOFA (qSOFA) as a simple bedside prompt to identify infected patients outside the ICU at elevated risk of poor outcomes, rather than a standalone diagnostic screening rule. Because qSOFA requires an assessment of altered mental status absent from the PhysioNet 2019 variables, we use the four-criterion SIRS score as our clinical baseline and explicitly document its missing-value and band-form handling in Section 6.2.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">3.2. The PhysioNet/CinC 2019 Challenge</h3>

Reyna et al. (2019, 2020) released the PhysioNet/CinC Challenge 2019 dataset covering 40,336 public ICU stays from two US hospital systems alongside a hidden third external test hospital. Rather than ranking models solely by the area under the receiver operating characteristic curve (AUROC), the challenge introduced a clinical utility function that rewards detections up to 12 hours before sepsis onset (peaking at six hours before onset), lightly penalises false alarms, and heavily penalises late or missed detections. We adopt this official normalised utility as our primary performance objective while adding an explicit cap on false alerts per non-septic patient-day and a six-hour cooldown to separate estimating a patient's hourly sepsis risk from deciding when to interrupt clinicians with an alert.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">3.3. Machine Learning Models for Sepsis Prediction</h3>

Longitudinal machine learning models consistently outperform rule-based scores on retrospective electronic health record (EHR) cohorts. Early ICU systems such as InSight (Desautels et al., 2016) and the interpretable Artificial Intelligence Sepsis Expert (AISE) model (Nemati et al., 2018) demonstrated gains from temporal summaries of vital signs and labs. Among non-deep-learning entries to the 2019 challenge, top submissions combined gradient-boosted decision trees (GBDT) with measurement-frequency indicators, rolling statistics, and—in the winning entry—multi-scale path signatures (Morrill et al., 2019, 2020; Yang et al., 2020). Subsequent external validation studies, however, highlighted the fragility of sepsis prediction systems in practice: Wong et al. (2021) found that a widely deployed proprietary EHR sepsis model exhibited poor external discrimination (AUROC 0.63) and substantial alert burden when evaluated independently, underscoring the necessity of external hospital testing and explicit false-alarm constraints.

<h2 class="section-heading" style="page-break-after: avoid; break-after: avoid;">4. Problem Formulation and System Overview</h2>

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">4.1. Prediction Task and Label Definition</h3>

Each ICU stay $i$ consists of hourly records indexed from $t = 1$ to stay length $T_i$, containing 38 numeric fields (34 time-varying physiological variables and four static or time fields), of which the physiological measurements can be missing at any hour. At each hour $t$, the system produces two outputs:

1. a calibrated sepsis risk probability $\hat{p}_{i,t} = f(x_{i,1:t})$ computed strictly from observations up to and including hour $t$; and
2. a binary notification event $a_{i,t} \in \{0, 1\}$ determined by applying a fixed threshold $\tau$ and a six-hour cooldown.

Because sepsis lacks a definitive confirmatory assay (Singer et al., 2016), PhysioNet reconstructs clinical onset retrospectively as:

$$t_{\text{sepsis}} = \min(t_{\text{suspicion}}, t_{\text{SOFA}})$$

Here, $t_{\text{suspicion}}$ is the earlier timestamp of a paired blood culture draw and sustained intravenous antibiotic administration (requiring antibiotics within 72 hours after a culture, or a culture within 24 hours after antibiotics begin). Separately, $t_{\text{SOFA}}$ is the hour at which a patient experiences an acute SOFA score increase of at least two points within a 24-hour window falling between 24 hours before and 12 hours after $t_{\text{suspicion}}$ (Reyna et al., 2020). The public `SepsisLabel` is already shifted six hours early: for septic stays, $y_{i,t} = 1$ for all $t \ge t_{\text{sepsis}} - 6$, and $y_{i,t} = 0$ throughout non-septic stays. We do not apply any additional label shift.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">4.2. Utility, Alert Budget, Cooldown, and Stay-Level Metrics</h3>

Following Reyna et al. (2019), each hourly decision $\hat{y}_{i,t} = \mathbb{1}[\hat{p}_{i,t} \ge \tau]$ receives a timing-dependent utility weight. On non-septic stays, a positive decision incurs a penalty of $-0.05$ and a negative decision scores $0$. On septic stays, letting $\delta = t - t_{\text{sepsis}}$, a positive decision scores $-0.05$ for $\delta < -12$, rises linearly from $0$ at $\delta = -12$ to $+1.0$ at $\delta = -6$, declines linearly back to $0$ at $\delta = +3$, and scores $0$ for $\delta > +3$. A negative decision scores $0$ up to $\delta = -6$, decreases linearly to $-2.0$ at $\delta = +3$, and returns to $0$ for $\delta > +3$. For left-censored septic stays (positive from the first recorded hour), we match the official PhysioNet scorer's onset convention exactly. Total utility is normalised relative to an inactive predictor (never alerting) and an optimal oracle:

$$U_{\text{norm}} = \frac{U_{\text{total}} - U_{\text{inaction}}}{U_{\text{optimal}} - U_{\text{inaction}}}$$

so that $U_{\text{norm}} = 0$ corresponds to never alerting and $U_{\text{norm}} = 1$ corresponds to optimal hourly timing.

Whereas $U_{\text{norm}}$ and hourly classification metrics evaluate raw hourly threshold crossings $\hat{y}_{i,t}$, clinician-facing notifications $a_{i,t}$ enforce a six-hour per-patient cooldown: an alert fires at integer hour $t$ if and only if $\hat{p}_{i,t} \ge \tau$ and $t - t_{\text{last}} \ge 6$ (with $t_{\text{last}} = -\infty$ initially). Thus an alert at hour $t^*$ suppresses notifications during $\{t^*+1, \dots, t^*+5\}$ and permits the next alert at hour $t^* + 6$. Suppressed threshold crossings do not reset the cooldown timer. Alert burden is defined exclusively over the set $N$ of non-septic stays:

$$\text{FA/day} = \frac{\sum_{i \in N} \sum_{t=1}^{T_i} a_{i,t}}{\sum_{i \in N} T_i / 24}$$

On the validation split, $\tau$ is selected to maximise $U_{\text{norm}}$ subject to $\text{FA/day} \le 0.20$, a research operating constraint that local clinical leaders would replace in practice (Section 9).

To evaluate stay-level early warning without conflating censored stays, we formally define two stay-level metrics over *eligible* septic stays—excluding both *left-censored* stays (where `SepsisLabel == 1` on the first recorded hour, making true onset unknowable) and *right-censored* stays (where the stay terminates before inferred onset, i.e., `onset_hour > max_hour`, fewer than six hours after the first positive label):

* **Early-detection recall:** the fraction of eligible septic stays receiving at least one cooldown-filtered alert event ($a_{i,t} = 1$) inside the half-open 12-hour pre-onset window $[t_{\text{sepsis}} - 12,\, t_{\text{sepsis}})$, equivalently $[t_{\text{label}} - 6,\, t_{\text{label}} + 6)$ relative to the first positive `SepsisLabel` hour.
* **Median lead time:** the median of $t_{\text{sepsis}} - t_{\text{first}}$, where $t_{\text{first}}$ is the earliest alert event inside $[t_{\text{sepsis}} - 12,\, t_{\text{sepsis}})$, computed strictly conditional on detected eligible stays.

Both left- and right-censored stays are retained in all hourly metrics and in $U_{\text{norm}}$.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">4.3. Data Isolation and Pipeline Overview</h3>

Stays are partitioned deterministically (random seed 42, stratified by stay-level sepsis outcome). Hospital A (20,336 stays) is divided into training (55%), calibration (15%), validation (15%), and internal test (15%) splits. Hospital B (20,000 stays) serves exclusively as an external test cohort and is never used for model fitting, hyperparameter tuning, calibration, or threshold selection. Summary-level exploratory comparison between the Hospital A training split and Hospital B (Section 5.3) was conducted strictly to characterise cross-site prevalence and missingness differences, motivate per-site reporting, and test missingness dependence—not to tune features, models, or thresholds.

<figure class="report-figure" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0; padding: 6.5pt 8pt 5.5pt 8pt; border: 0.75pt solid #cbd5e1; border-radius: 5px; background: #ffffff;">
  <img src="pipeline.png" alt="End-to-end early sepsis warning pipeline" style="display: block; width: 88%; height: auto; margin: 0 auto;" />
  <figcaption style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.9pt; line-height: 1.36; color: #334155; margin-top: 5.5pt; padding-top: 4.5pt; border-top: 0.5pt solid #e2e8f0; text-align: justify;">
    <strong style="color: #1b365d;">Fig. 1.</strong> End-to-end early sepsis warning pipeline. Stages to the left of the dashed freeze boundary use Hospital A development data only (training, calibration, and validation splits). Stages to the right use the frozen, SHA-256-verified model bundle on held-out test splits and in FastAPI/ECS serving.
  </figcaption>
</figure>

As illustrated in Fig. 1, a candidate model crosses the dashed freeze boundary only after clearing automated MLflow promotion gates and receiving sign-off from a named reviewer. The frozen bundle is then scored once on the Hospital A internal test split and once on Hospital B. Both offline scoring and online API inference invoke the same causal feature module so the live API computes identical features to offline training (preventing training–serving skew).

<h2 class="section-heading" style="page-break-after: avoid; break-after: avoid;">5. Data Description</h2>

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">5.1. Source and Splits</h3>

We used version 1.0.0 of the PhysioNet/CinC Challenge 2019 dataset (Reyna et al., 2019), consisting of 40,336 pipe-separated files (one per ICU stay) totalling 1,552,210 hourly rows. Raw files are verified against SHA-256 manifests, consolidated into a single Parquet file, and tracked locally with Data Version Control (DVC). Raw patient data are never committed to Git. Table 1 summarises the five splits. Stay-level sepsis prevalence is uniform across all four Hospital A partitions (8.78%–8.82%), confirming stratification integrity. Because the dataset lacks patient identifiers, each file represents an ICU stay rather than a guaranteed unique individual.

<div class="table-wrap" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0;">
  <div class="table-caption" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.3pt; margin-bottom: 3.5pt;"><strong style="color: #1b365d;">Table 1.</strong> Data partitions used in this study</div>
  <table class="academic-table" style="width: 100%; border-collapse: collapse; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.6pt; border-top: 1.5pt solid #1b365d; border-bottom: 1.5pt solid #1b365d;">
    <thead>
      <tr style="background: #f1f5f9;">
        <th class="txt" style="padding: 4pt 4.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Split</th>
        <th class="num" style="padding: 4pt 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Hospital</th>
        <th class="num" style="padding: 4pt 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">ICU stays</th>
        <th class="num" style="padding: 4pt 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Septic stays (%)</th>
        <th class="num" style="padding: 4pt 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Hourly rows</th>
        <th class="num" style="padding: 4pt 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Positive hours (%)</th>
        <th class="txt" style="padding: 4pt 4.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Role</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="txt">Train</td>
        <td class="num">A</td>
        <td class="num">11,183</td>
        <td class="num nowrap">984 (8.80)</td>
        <td class="num">435,449</td>
        <td class="num nowrap">9,417 (2.16)</td>
        <td class="txt">Preprocessing, tuning, model fitting</td>
      </tr>
      <tr>
        <td class="txt">Calibration</td>
        <td class="num">A</td>
        <td class="num">3,051</td>
        <td class="num nowrap">269 (8.82)</td>
        <td class="num">117,195</td>
        <td class="num nowrap">2,564 (2.19)</td>
        <td class="txt">Platt scaling</td>
      </tr>
      <tr>
        <td class="txt">Validation</td>
        <td class="num">A</td>
        <td class="num">3,051</td>
        <td class="num nowrap">268 (8.78)</td>
        <td class="num">118,668</td>
        <td class="num nowrap">2,578 (2.17)</td>
        <td class="txt">Threshold, model selection, subgroup audit</td>
      </tr>
      <tr>
        <td class="txt">Internal test</td>
        <td class="num">A</td>
        <td class="num">3,051</td>
        <td class="num nowrap">269 (8.82)</td>
        <td class="num">118,903</td>
        <td class="num nowrap">2,577 (2.17)</td>
        <td class="txt">Single frozen evaluation</td>
      </tr>
      <tr>
        <td class="txt">External test</td>
        <td class="num">B</td>
        <td class="num">20,000</td>
        <td class="num nowrap">1,142 (5.71)</td>
        <td class="num">761,995</td>
        <td class="num nowrap">10,780 (1.41)</td>
        <td class="txt">Single frozen evaluation</td>
      </tr>
      <tr class="row-total" style="background: #f1f5f9; font-weight: 700;">
        <td class="txt" style="border-top: 1pt solid #64748b;">Total</td>
        <td class="num" style="border-top: 1pt solid #64748b;">A + B</td>
        <td class="num" style="border-top: 1pt solid #64748b;">40,336</td>
        <td class="num nowrap" style="border-top: 1pt solid #64748b;">2,932 (7.27)</td>
        <td class="num" style="border-top: 1pt solid #64748b;">1,552,210</td>
        <td class="num nowrap" style="border-top: 1pt solid #64748b;">27,916 (1.80)</td>
        <td class="txt" style="border-top: 1pt solid #64748b;">Full PhysioNet/CinC 2019 cohort</td>
      </tr>
    </tbody>
  </table>
</div>

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">5.2. Variables and Cleaning</h3>

Each hourly record contains eight vital signs—`HR`, peripheral oxygen saturation (`O2Sat`), `Temp`, systolic blood pressure (`SBP`), mean arterial pressure (`MAP`), diastolic blood pressure (`DBP`), `Resp`, and end-tidal carbon dioxide (`EtCO2`)—together with 26 laboratory assays spanning blood gases, serum chemistry, and haematology, plus four static or time fields: `Age`, `Gender`, `HospAdmTime` (hours between hospital and ICU admission), and `ICULOS` (consecutive hour index within the ICU stay). Administrative ward codes (`Unit1`, `Unit2`) were excluded because they are absent in roughly 39% of rows and risk encoding hospital-specific unit shortcuts.

All 40,336 stays passed automated schema checks confirming required columns, numeric types, absence of infinite values, binary sepsis labels that stay at 1 once sepsis is flagged rather than flipping back to 0, and consecutive hourly `ICULOS` increments. We preserved raw missingness without inserting zeros or physiological defaults, and logged extreme observations without clipping or deletion. In the Hospital A training split (435,449 rows), schema auditing flagged 90 rows with `O2Sat` below 50%, 21 rows with glucose above $800\,\text{mg/dL}$, and 177 rows with `FiO2` below 0.21. Whereas severe hypoxaemia and hyperglycaemia represent plausible clinical extremes, `FiO2` below ambient room air (0.21) is physically impossible and reflects charting or unit-entry errors (such as truncated entries or decimal mis-scaling). We left these entries unaltered so the pipeline reflects the uncleaned data feeds encountered in real ICU charting.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">5.3. Exploratory Comparison of Hospitals A and B</h3>

Summary-level comparison of the Hospital A training split (11,183 stays) against Hospital B (20,000 stays)—keeping Hospital A validation and internal test untouched—highlighted four structural domain shifts (visualised in Appendix A, Figs. A1–A2).

First, sepsis prevalence is substantially lower at Hospital B, while left-censoring is more common. As shown in Fig. A1, septic stays decline from 8.8% in Hospital A training (984 of 11,183 stays) to 5.7% at Hospital B (1,142 of 20,000 stays), and positive-label hours decline from 2.2% to 1.4%. In addition, cohort summary statistics (`reports/figures/hospital_summary.csv`) show that 19.5% of Hospital B septic stays (223 stays) are already positive at their first ICU hour, compared with 12.1% at Hospital A. Although these left-censored stays are excluded from the early-detection recall denominator (Section 4.2), they cannot benefit from pre-onset alerting and still enter hourly utility scoring.

Second, the biggest difference between Hospital A and B lies in measurement missingness across the 34 time-varying variables (Fig. A2). Blood-gas measures (`BaseExcess` and bicarbonate, `HCO3`) and the serum electrolyte `Chloride` are missing in over 99% of Hospital B hours versus 89% to 92% at Hospital A, and `FiO2` is missing in 97.7% of Hospital B hours versus 85.6% at Hospital A. `Resp` is missing twice as often at Hospital B, whereas `DBP` exhibits the opposite pattern (missing in 47.7% of Hospital A hours vs. 13.9% at Hospital B). `EtCO2` is 100% missing at Hospital A, meaning no model trained on Hospital A can learn from it. Because our feature representation includes explicit missingness indicators and tree models route missing values through dedicated bins, these documentation differences directly affect cross-site transfer.

Third, baseline demographics and core vital distributions are broadly comparable—median stay length (39 vs. 38 hours), median age (64.7 vs. 62.0 years), male share (58.0% vs. 53.7%), `HR`, `Temp`, and `Resp` align closely—though Hospital B records higher median `MAP` (84 vs. 77 mmHg) and predominantly even-valued respiratory rates, indicating distinct charting workflows.

Fourth, even the unlearned SIRS rule ($\ge 2$ criteria) behaves differently across hospitals: it fires in 32.9% of hourly rows from non-septic stays at Hospital A versus 24.4% at Hospital B, while firing at closer rates in septic stays (46.7% vs. 44.1%). Cross-site variation therefore reflects underlying clinical and charting differences independent of model overfitting. These observations motivated per-site reporting, explicit auditing of missingness reliance (Section 7.4), and treating the operating threshold as site-specific (Section 9).

<h2 class="section-heading" style="page-break-after: avoid; break-after: avoid;">6. Details of the Solution</h2>

All source code, configuration files, and pipeline scripts are hosted in our public GitHub repository (<https://github.com/low1408/SUTD-PML-team2>). Exact package pins, dataset download instructions, and end-to-end reproduction commands are provided in Appendix B.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">6.1. Causal Feature Engineering</h3>

Training, tuning, frozen evaluation, offline replay, and the live serving API all call one shared function, `build_features(frame, window=6)` in `src/sepsis_warning/features/core.py`. Each stay is sorted by `ICULOS` and verified for consecutive hourly steps. For every one of the 34 time-varying variables, eight forward-only (causal) features are computed at hour $t$ using only records up to $t$ within the same stay:

1. the last observed value (`__last`), forward-filled within the stay with no expiry and remaining `NaN` prior to the first observation;
2. an indicator of whether the current hour is missing (`__missing_now`, 1.0 if raw value is `NaN`, else 0.0);
3. an indicator of whether the variable has never been observed up to hour $t$ (`__never_seen`, 1.0 while `__last` is `NaN`, else 0.0);
4. hours elapsed since the last observation (`__hours_since_seen` = `ICULOS - last_seen_ICULOS`, equal to 0.0 when measured at hour $t$ and `NaN` before the first reading);
5. the trailing six-hour mean, standard deviation (SD), and observation count (3 features) computed over the inclusive window $[t-5, t]$ (shrinking to $[0, t]$ for $t < 5$) on *raw unfilled* measurements; and
6. the six-hour change (`__change_6h`), computed on the forward-filled `__last` series as $\text{last}_t - \text{last}_{t-6}$ (remaining `NaN` for the first six hours of every stay or whenever either endpoint is `NaN`).

A six-hour rolling window aligns with the challenge's peak utility horizon ($t_{\text{sepsis}} - 6$) and captures acute vital-sign dynamics, while `__last`, `__hours_since_seen`, and `__never_seen` preserve longer-horizon information for laboratory tests drawn every 12 to 24 hours. Combining these $34 \times 8 = 272$ dynamic features with the four forward-filled static and time fields (`Age`, `Gender`, `HospAdmTime`, `ICULOS`) yields 276 features per hour.

Missing values that persist after causal feature construction are handled differently by linear and tree-based models, strictly inside each estimator's training fit (and refitted inside every cross-validation fold):

* **Logistic regression (`NumpyLogisticRegression`):** wraps inputs in a training-split `MedianImputer` and `StandardScaler` across all 276 columns. Columns that are 100% missing in training (specifically `EtCO2` at Hospital A) receive median `0.0` and unit scale `1.0`, becoming identically `0.0`.
* **Tree ensembles (`NumpyRandomForest` and `NumpyGradientBoosting`):** do **not** impute missing values. `FeatureBinner` maps non-missing values into up to 255 histogram bins (fitted on the training split) and reserves a dedicated bin exclusively for missing values. At every candidate split, the tree evaluates routing missing values to the left versus right child and selects the direction that maximises split gain. Constant-bin columns such as `EtCO2` are excluded from splitting automatically.

Causal invariance is enforced on every continuous integration build (`tests/test_invariants.py`), verifying that corrupting all rows strictly after hour $t$ leaves features and predictions through hour $t$ bit-for-bit identical, scoring a truncated stay matches scoring the full stay up to that hour, and an intentionally leaky backward fill triggers test failure.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">6.2. Candidate Models and Reference Baselines</h3>

To stay within the classical (non-deep-learning) scope of the project and inspect every step of training and tree splitting directly, we implemented all three candidate classifiers from scratch in NumPy (`src/sepsis_warning/models/numpy/`), evaluated alongside two reference baselines:

* **Constant prior:** predicts the training positive-hour prevalence (0.0216) at every hour.
* **SIRS baseline:** implements the four-criterion score (`Temp` $> 38$ or $< 36\,{}^\circ\text{C}$; `HR` $> 90$ beats/min; `Resp` $> 20$ breaths/min or $\text{PaCO}_2 < 32$ mmHg; `WBC` $> 12$ or $< 4 \times 10^3/\mu\text{L}$), omitting Bone et al.'s (1992) $>10\%$ immature band-form criterion because band counts are absent from PhysioNet 2019. Components are causally forward-filled per stay with no expiry. Never-observed components remain `NaN` and evaluate to `False` (treated as normal). We evaluate standard SIRS ($\ge 2/4$ criteria) and alert-budgeted SIRS, which requires all four criteria ($4/4$) to stay below 0.20 FA/day. Continuous AUROC and average precision (AP) for SIRS are computed on the five-level discrete score $\text{count}/4 \in \{0, 0.25, 0.50, 0.75, 1.0\}$ using scikit-learn's standard AUROC and AP definitions.
* **Logistic regression (`NumpyLogisticRegression`):** L2-regularised binary logistic regression fitted by full-batch Newton–Raphson (iteratively reweighted least squares) with Armijo backtracking line search (`tol=1e-8`) on median-imputed, standardised inputs. It minimises $J(\theta) = \frac{1}{2}\|w\|_2^2 + C \sum_i s_i \ell(y_i, z_i)$ with an unpenalised intercept, where $w$ is the feature-weight vector, $s_i$ is the class-balance sample weight, $z_i$ is the linear logit, and $\ell$ is binary log-loss. On the 435,449 Hospital A training rows ($C=0.01$), it converged in 8 Newton updates (11.1 s).
* **Random forest (`NumpyRandomForest`):** bagged decision trees (Breiman, 2001) on 255-bin histograms with weighted Gini splitting, bootstrap row sampling, per-node feature subsampling, depth and minimum-leaf constraints, and native missing-value bin routing. Fit time was 221.5 s.
* **Gradient boosting (`NumpyGradientBoosting`):** deterministic leaf-wise histogram Newton boosting (Friedman, 2001; Chen & Guestrin, 2016; Ke et al., 2017) that minimises weighted binary log-loss using second-order leaf updates. Trees are regularised with L2 leaf penalties, maximum leaf-count limits, and minimum-leaf size constraints, and route missing values natively through a dedicated histogram bin. Fit time was 342.8 s.

All three NumPy models pass automated numerical parity test suites against scikit-learn (`tests/test_logistic.py`, `tests/test_random_forest.py`, `tests/test_gradient_boosting.py`, and `tests/test_model_config.py`). In a validation-only sanity comparison against an earlier scikit-learn run, validation utilities aligned closely: 0.250, 0.381, and 0.375 for our NumPy logistic regression, random forest, and gradient boosting versus 0.250, 0.379, and 0.383 for scikit-learn.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">6.3. Hyperparameter Tuning</h3>

Hyperparameters were tuned using three-fold cross-validation strictly on the 11,183 Hospital A training stays, grouped by stay and stratified by stay-level sepsis outcome, with fresh preprocessing fitted inside each training fold. Logistic regression was tuned via exhaustive search over all six regularisation values ($C \in \{0.01, 0.03, 0.1, 0.3, 1.0, 3.0\}$). Random forest and gradient boosting each evaluated a hand-picked reference configuration plus six random draws from their search spaces (seven configurations total). Selection optimised mean cross-validated AP, and all trials were logged to MLflow (Table 2). Tuning yielded the largest gain for the random forest (CV AP 0.0808 to 0.0920), modest gains for gradient boosting (0.1025 to 0.1079), and negligible change for logistic regression (0.0851 to 0.0855). Across-fold standard deviations were comparable in magnitude to these improvements. All three canonical models were trained with `class_weight="balanced"`, a choice revisited in Section 7.3.

<div class="table-wrap" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0;">
  <div class="table-caption" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.3pt; margin-bottom: 3.5pt;"><strong style="color: #1b365d;">Table 2.</strong> Hyperparameter search spaces and tuning results (3-fold stay-grouped CV on Hospital A training stays)</div>
  <table class="academic-table" style="width: 100%; border-collapse: collapse; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.5pt; border-top: 1.5pt solid #1b365d; border-bottom: 1.5pt solid #1b365d;">
    <thead>
      <tr style="background: #f1f5f9;">
        <th class="txt" style="width: 14%; padding: 4pt; text-align: left; border-bottom: 1pt solid #1b365d;">Model</th>
        <th class="txt" style="width: 35%; padding: 4pt; text-align: left; border-bottom: 1pt solid #1b365d;">Search space (trials)</th>
        <th class="txt" style="width: 21%; padding: 4pt; text-align: left; border-bottom: 1pt solid #1b365d;">Reference setting (CV AP &plusmn; SD)</th>
        <th class="txt" style="width: 16%; padding: 4pt; text-align: left; border-bottom: 1pt solid #1b365d;">Selected setting</th>
        <th class="num" style="width: 14%; padding: 4pt; text-align: center; border-bottom: 1pt solid #1b365d;">Tuned CV AP (&plusmn; SD)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="txt">Logistic regression</td>
        <td class="txt"><em>C</em> &isin; {0.01, 0.03, 0.1, 0.3, 1.0, 3.0} (6, exhaustive)</td>
        <td class="txt"><em>C</em> = 0.3 (0.0851 &plusmn; 0.0070)</td>
        <td class="txt"><em>C</em> = 0.01</td>
        <td class="num nowrap">0.0855 &plusmn; 0.0072</td>
      </tr>
      <tr>
        <td class="txt">Random forest</td>
        <td class="txt">trees &isin; {60, 100, 150}; depth &isin; {6, 8, 10, 12}; min leaf &isin; {10, 20, 40}; max features &isin; {sqrt, 83} (7: ref + 6 random)</td>
        <td class="txt">80 trees, depth 8, min leaf 20, max features sqrt (0.0808 &plusmn; 0.0136)</td>
        <td class="txt">100 trees, depth 8, min leaf 40, max features 83</td>
        <td class="num nowrap">0.0920 &plusmn; 0.0112</td>
      </tr>
      <tr>
        <td class="txt">Gradient boosting</td>
        <td class="txt">lr &isin; {0.03, 0.06, 0.1}; iterations &isin; {100, 150, 200}; leaves &isin; {7, 15, 31}; min leaf &isin; {20, 50, 100}; L2 &isin; {0.5, 2, 8} (7: ref + 6 random)</td>
        <td class="txt">lr 0.06, 100 iter., 15 leaves, min leaf 20, L2 2.0 (0.1025 &plusmn; 0.0172)</td>
        <td class="txt">lr 0.03, 200 iter., 7 leaves, min leaf 50, L2 2.0</td>
        <td class="num nowrap">0.1079 &plusmn; 0.0188</td>
      </tr>
    </tbody>
  </table>
  <div class="table-note" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.5pt; color: #475569; margin-top: 3.5pt;">
    <em>Note.</em> For the 276-feature random forest, <code>sqrt</code> corresponds to &lfloor;&radic;276&rfloor; = 16 features per split and <code>83</code> corresponds to round(0.3 &times; 276).
  </div>
</div>

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">6.4. Probability Calibration, Budgeted Threshold Selection, and Model Choice</h3>

Balanced class weights assign $w_1 = N / (2 N_1) = 23.120$ to positive hours and $w_0 = N / (2 N_0) = 0.511$ to negative hours on the Hospital A training split ($N = 435{,}449$, $N_1 = 9{,}417$), weighting positives $45.2\times$ relative to negatives. Consequently, raw model probabilities are strongly overconfident: pre-calibration validation Brier scores were 0.133 (random forest), 0.158 (gradient boosting), and 0.172 (logistic regression), far worse than the constant prior's 0.0213. Holding each trained estimator frozen, we fitted two-parameter Platt scaling $\sigma(a z + b)$ (Platt, 1999) via Newton's method with Platt's regularised target smoothing on the separate Hospital A calibration split. For the input score $z$, we used raw logits for logistic regression and gradient boosting, and clipped log-odds of averaged leaf probabilities (bounded to $[10^{-6}, 1 - 10^{-6}]$) for the random forest. Post-calibration validation Brier scores improved below the constant prior for all three models: 0.0201 (random forest), 0.0199 (gradient boosting), and 0.0204 (logistic regression).

On the Hospital A validation split, each calibrated model was swept across thresholds in steps of 0.01 with the six-hour cooldown active, retaining the threshold maximising $U_{\text{norm}}$ subject to $\text{FA/day} \le 0.20$. Uncertainty was estimated via 200 whole-stay bootstrap resamples at the fixed threshold (preserving within-stay correlation). Model selection followed the one-standard-error (1-SE) rule (Hastie et al., 2009) over a predefined complexity ordering (logistic regression $<$ random forest $<$ gradient boosting). The random forest achieved the highest validation utility (0.3808, SE 0.0258, threshold 0.05, 0.147 FA/day). Gradient boosting followed at 0.3753 (threshold 0.06), while logistic regression reached 0.2502 (below the 1-SE cut-off of 0.3550). Because the random forest held both the highest point estimate and lower structural complexity than gradient boosting, it was selected under the 1-SE rule.

The canonical frozen model was produced by AWS pipeline run `c25799fb` (commit `9d43e6e8`), registered in MLflow as `models:/sepsis-warning@production` (version 9), verified against automated promotion gates (exceeding constant prior and budgeted SIRS utility, satisfying the 0.20 FA/day budget, and beating the prior Brier score), and approved by a team reviewer before any test split was scored. Its binary bundle is verified by SHA-256 checksum (recorded in Appendix B). In accordance with repository data-governance rules, binary model weights are excluded from Git and can be deterministically reproduced from commit `9d43e6e8` using seed 42 (Appendix B).

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">6.5. Production Engineering and Monitoring Architecture</h3>

MLflow logs dataset SHA-256 hashes, Git commit identifiers, training loss histories, and threshold sweeps without storing patient records, and the serving loader verifies bundle checksums prior to deserialisation. A containerised FastAPI service running as a non-root user exposes health, model-card, and scoring endpoints, rejects payloads containing `SepsisLabel`, and decouples model artifacts from the container image. GitHub Actions continuous integration runs unit tests, Ruff linting, mypy type checking on serving modules, dependency vulnerability audits, and Docker smoke tests. In AWS (`infra/cloudformation/`), Step Functions orchestrate data preparation, tuning, training, human approval, and publication (`pipeline-ecs.yaml`), whereas scheduled drift monitoring is triggered independently by an Amazon EventBridge rule (`DriftScheduleRule`, defaulting to daily execution in `observability.yaml`). Automated retraining on drift (`RetrainOnDriftRule`) is opt-in and disabled by default (`RetrainImageTag == ""`). Even if explicitly enabled, any resulting candidate still halts at the human approval gate before promotion.

We benchmarked serving overhead on a two-vCPU Docker container using a lightweight synthetic demonstration model (Appendix C, Table C1). Median latency for a single client ranged from 41 ms (24-hour stay) to 49 ms (336-hour stay), rising to 564 ms under eight concurrent clients. Because these measurements reflect the demonstration model rather than the 100-tree NumPy random forest and full 276-feature computation on live traffic, they quantify API container overhead only and do not establish production latency capacity for the frozen model.

Post-deployment monitoring follows a two-speed offline design (`src/sepsis_warning/monitoring/offline.py`) to account for delayed sepsis label adjudication: label-free checks (schema violations, missingness shifts, Population Stability Index [PSI] feature/score drift, and alert rate) evaluate every 2,000 patient-hours, while label-dependent checks (calibration, AUROC, utility, early recall, FA/day, and subgroup gaps) evaluate every 20,000 patient-hours once at least 300 stays and 20 septic stays have settled. Separately, an ECS Evidently drift test (`evidently_job.py`, logged in `reports/results/monitoring/metrics.json`) compared 2,301 incoming rows against the Hospital A validation reference across 38 monitored columns (model outputs and per-variable missingness flags). Each column was flagged as drifted if its distance exceeded 0.1—using normed Wasserstein distance for numeric outputs and Jensen–Shannon distance for binary flags. Executed on an earlier pre-freeze bundle rather than the final frozen model, the test flagged drift in 13 of 38 columns (34.2%, below the 50% dataset-drift trigger)—primarily predicted probabilities and missingness rates for `DBP`, `FiO2`, and blood-gas variables, corroborating Section 5.3.

<h2 class="section-heading" style="page-break-after: avoid; break-after: avoid;">7. Evaluation</h2>

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">7.1. Validation Performance and Model Selection</h3>

Table 3 compares all baselines and candidate models on the Hospital A validation split (3,051 stays, 118,668 hours, 268 septic stays, of which 244 are eligible for stay-level early-detection metrics). All confidence intervals in this report use the canonical 200-resample whole-stay bootstrap from `model-report` (seed 42).

<div class="table-wrap" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0;">
  <div class="table-caption" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.3pt; margin-bottom: 3.5pt;"><strong style="color: #1b365d;">Table 3.</strong> Validation performance on Hospital A (95% stay-bootstrap CIs in parentheses)</div>
  <table class="academic-table compact" style="width: 100%; border-collapse: collapse; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.35pt; border-top: 1.5pt solid #1b365d; border-bottom: 1.5pt solid #1b365d;">
    <thead>
      <tr style="background: #f1f5f9;">
        <th class="txt" style="padding: 3.5pt 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Model (threshold)</th>
        <th class="num" style="padding: 3.5pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Prec.</th>
        <th class="num" style="padding: 3.5pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Recall</th>
        <th class="num" style="padding: 3.5pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">F1</th>
        <th class="num" style="padding: 3.5pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">AP</th>
        <th class="num" style="padding: 3.5pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">AUROC</th>
        <th class="num" style="padding: 3.5pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Brier</th>
        <th class="num" style="padding: 3.5pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Early recall (lead)</th>
        <th class="num" style="padding: 3.5pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">FA/day</th>
        <th class="num" style="padding: 3.5pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Utility (95% CI)</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="txt">Constant prior</td>
        <td class="num">0.000</td>
        <td class="num">0.000</td>
        <td class="num">0.000</td>
        <td class="num">0.022</td>
        <td class="num">0.500</td>
        <td class="num">0.0213</td>
        <td class="num">0.0%</td>
        <td class="num">0.000</td>
        <td class="num">0.000</td>
      </tr>
      <tr>
        <td class="txt">SIRS, budget (4/4)</td>
        <td class="num">0.056</td>
        <td class="num">0.033</td>
        <td class="num">0.042</td>
        <td class="num">0.032</td>
        <td class="num">0.615</td>
        <td class="num">&mdash;</td>
        <td class="num nowrap">10.2% (7 h)</td>
        <td class="num">0.099</td>
        <td class="num nowrap">0.018 (0.004&ndash;0.032)</td>
      </tr>
      <tr>
        <td class="txt">SIRS, standard (&ge;&nbsp;2/4)</td>
        <td class="num">0.033</td>
        <td class="num">0.536</td>
        <td class="num">0.063</td>
        <td class="num">0.032</td>
        <td class="num">0.615</td>
        <td class="num">&mdash;</td>
        <td class="num nowrap">77.9% (8 h)</td>
        <td class="num">1.982</td>
        <td class="num">0.084</td>
      </tr>
      <tr>
        <td class="txt">Logistic regression (0.06)</td>
        <td class="num">0.123</td>
        <td class="num">0.307</td>
        <td class="num">0.176</td>
        <td class="num">0.105</td>
        <td class="num">0.796</td>
        <td class="num">0.0204</td>
        <td class="num nowrap">47.1% (8 h)</td>
        <td class="num">0.149</td>
        <td class="num nowrap">0.250 (0.204&ndash;0.292)</td>
      </tr>
      <tr class="row-highlight" style="background: #eff6ff; font-weight: 700;">
        <td class="txt">Random forest (0.05), selected</td>
        <td class="num">0.132</td>
        <td class="num">0.456</td>
        <td class="num">0.205</td>
        <td class="num">0.122</td>
        <td class="num">0.820</td>
        <td class="num">0.0201</td>
        <td class="num nowrap">57.4% (9 h)</td>
        <td class="num">0.147</td>
        <td class="num nowrap">0.381 (0.329&ndash;0.435)</td>
      </tr>
      <tr>
        <td class="txt">Gradient boosting (0.06)</td>
        <td class="num">0.128</td>
        <td class="num">0.455</td>
        <td class="num">0.200</td>
        <td class="num">0.135</td>
        <td class="num">0.830</td>
        <td class="num">0.0199</td>
        <td class="num nowrap">52.9% (9 h)</td>
        <td class="num">0.147</td>
        <td class="num nowrap">0.375 (0.324&ndash;0.431)</td>
      </tr>
    </tbody>
  </table>
</div>

Enforcing the false-alert budget exposes the severe limitations of SIRS. As shown in Fig. 2, standard SIRS ($\ge 2/4$ criteria) generates 1.982 FA/day—nearly ten times the 0.20 FA/day budget—at an hourly precision of 3.3% (40,107 false-alarm hours), yielding a utility of only 0.084. Meeting the 0.20 FA/day limit forces SIRS to require all four criteria ($4/4$, 0.099 FA/day), where early-detection recall collapses to 10.2% and utility drops to 0.018. Under the same budget, the selected random forest achieves 21 times the utility (0.381) and 5.6 times the early recall (57.4%) of budgeted SIRS, while clearly outperforming logistic regression (0.250).

<figure class="report-figure" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0; padding: 6.5pt 8pt 5.5pt 8pt; border: 0.75pt solid #cbd5e1; border-radius: 5px; background: #ffffff;">
  <img src="../figures/08_sirs_threshold_tradeoff.png" alt="SIRS precision-recall and six-hour cooldown alarm burden trade-off on Hospital A validation" style="display: block; width: 86%; height: auto; margin: 0 auto;" />
  <figcaption style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.9pt; line-height: 1.36; color: #334155; margin-top: 5.5pt; padding-top: 4.5pt; border-top: 0.5pt solid #e2e8f0; text-align: justify;">
    <strong style="color: #1b365d;">Fig. 2.</strong> SIRS operating trade-off on Hospital A validation across criterion thresholds (&ge;&nbsp;1 to 4 criteria). (Left) Hourly precision versus recall relative to the 0.022 base rate. (Right) Cooldown-filtered false alerts per non-septic patient-day against the 0.20 FA/day budget line.
  </figcaption>
</figure>

The hourly confusion matrices in Appendix A (Fig. A3) clarify this contrast. At its budgeted threshold ($\tau = 0.05$), the random forest flags 6.7% of non-septic hours (7,725 false positives) while capturing 45.6% of septic hours (1,176 true positives). Budgeted SIRS flags only 1.2% of non-septic hours (1,445 false positives), but misses 96.7% of septic hours (86 true positives). Under 2.17% positive-hour prevalence, absolute false-positive hour counts remain large for any sensitive classifier, so suppressing repeat alerts during a cooldown window is essential to avoid overwhelming clinicians.

Fig. 3 displays full hourly precision–recall (PR) curves and post-Platt reliability diagrams across candidate models. Both tree ensembles achieve substantially higher AP (0.122 for random forest, 0.135 for gradient boosting) than logistic regression (0.105) and SIRS (0.032), and dominate across nearly all operational recall levels. Two visual interpolation artifacts on the PR plot require qualification. Because `constant_prior` assigns an identical score to every hour, linear interpolation between its two endpoints draws a straight diagonal from $(0, 1.0)$ to $(1.0, 0.022)$ that sits visually above the learned curves, even though its actual operating point lies at $(0, 0)$. Similarly, the coarse five-level `sirs_rule` connects $(0, 1.0)$ linearly to $(0.033, 0.056)$, causing it to cross above the tree curves at recall below 0.02. On the calibration diagram, Platt scaling aligns all three learned models closely along the diagonal across probability quantiles.

<figure class="report-figure" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0; padding: 6.5pt 8pt 5.5pt 8pt; border: 0.75pt solid #cbd5e1; border-radius: 5px; background: #ffffff;">
  <div class="fig-grid-2" style="display: flex; gap: 8pt; align-items: center; justify-content: space-between;">
    <img src="fig_pr_curves.png" alt="Hourly precision-recall curves on Hospital A validation" style="width: 50%; max-width: 50%; height: auto; margin: 0;" />
    <img src="../results/fig_calibration.png" alt="Post-Platt calibration curves on Hospital A validation" style="width: 46%; max-width: 46%; height: auto; margin: 0;" />
  </div>
  <figcaption style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.9pt; line-height: 1.36; color: #334155; margin-top: 5.5pt; padding-top: 4.5pt; border-top: 0.5pt solid #e2e8f0; text-align: justify;">
    <strong style="color: #1b365d;">Fig. 3.</strong> Validation discrimination and calibration on Hospital A. (Left) Hourly precision&ndash;recall curves with markers at each model's budgeted operating point. Straight segments for <code>constant_prior</code> and low-recall <code>sirs_rule</code> reflect two-point linear interpolation of discrete or constant scores rather than superior precision. (Right) Post-Platt reliability diagram on a symlog probability scale across 10 quantile bins.
  </figcaption>
</figure>

Training-time optimisation trajectories recorded on Hospital A training data (Appendix A, Fig. A4) showed smooth, monotonic convergence for both iterative candidates. Logistic regression reduced its penalised sum objective $J(\theta)$ from 3,018.30 to 2,315.84 across 8 Newton updates, while gradient boosting reduced mean weighted binary log-loss smoothly from 0.693 to 0.483 over 200 boosting rounds.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">7.2. Frozen Evaluation on Held-Out Data</h3>

Table 4 reports the single frozen evaluation of the promoted random forest ($\tau = 0.05$, six-hour cooldown) alongside standard SIRS ($\ge 2$ criteria) on the Hospital A internal test split and external Hospital B cohort. Eligible denominators for early-detection recall reflect both left-censoring and right-censoring exclusions (Section 4.2): 244 of 268 septic stays on validation (24 left-censored, 0 right-censored), 245 of 269 on internal test (23 left-censored, 1 right-censored), and 906 of 1,142 on Hospital B (223 left-censored, 13 right-censored).

<div class="table-wrap" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0;">
  <div class="table-caption" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.3pt; margin-bottom: 3.5pt;"><strong style="color: #1b365d;">Table 4.</strong> Frozen evaluation of the selected random forest compared with standard SIRS (&ge;&nbsp;2 criteria)</div>
  <table class="academic-table compact" style="width: 100%; border-collapse: collapse; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.4pt; border-top: 1.5pt solid #1b365d; border-bottom: 1.5pt solid #1b365d;">
    <thead>
      <tr style="background: #f1f5f9;">
        <th class="txt" style="width: 24%; padding: 4pt 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Metric</th>
        <th class="num" style="width: 14%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Validation, RF (A)</th>
        <th class="num" style="width: 15%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Internal test, RF (A)</th>
        <th class="num" style="width: 15%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Internal test, SIRS (A)</th>
        <th class="num" style="width: 16%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">External test, RF (B)</th>
        <th class="num" style="width: 16%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">External test, SIRS (B)</th>
      </tr>
    </thead>
    <tbody>
      <tr class="row-tint" style="background: #eff6ff;">
        <td class="txt">Normalised utility</td>
        <td class="num">0.381</td>
        <td class="num"><strong>0.351</strong></td>
        <td class="num">0.087</td>
        <td class="num"><strong>0.174</strong></td>
        <td class="num">&minus;0.014</td>
      </tr>
      <tr>
        <td class="txt">False alerts per non-septic day</td>
        <td class="num">0.147</td>
        <td class="num">0.145</td>
        <td class="num">1.972</td>
        <td class="num">0.084</td>
        <td class="num">1.518</td>
      </tr>
      <tr>
        <td class="txt">Total alert events</td>
        <td class="num">1,916</td>
        <td class="num">1,872</td>
        <td class="num">10,114</td>
        <td class="num">6,127</td>
        <td class="num">50,469</td>
      </tr>
      <tr>
        <td class="txt">Early-detection recall</td>
        <td class="num">57.4% (140/244)</td>
        <td class="num">53.9% (132/245)</td>
        <td class="num">75.9% (186/245)</td>
        <td class="num">35.4% (321/906)</td>
        <td class="num">75.5% (684/906)</td>
      </tr>
      <tr>
        <td class="txt">Median lead time</td>
        <td class="num">9 h</td>
        <td class="num">9 h</td>
        <td class="num">8 h</td>
        <td class="num">9 h</td>
        <td class="num">8 h</td>
      </tr>
      <tr>
        <td class="txt">AUROC</td>
        <td class="num">0.820</td>
        <td class="num">0.812</td>
        <td class="num">0.624</td>
        <td class="num">0.780</td>
        <td class="num">0.665</td>
      </tr>
      <tr>
        <td class="txt">Average precision (base rate)</td>
        <td class="num">0.122 (0.022)</td>
        <td class="num">0.107 (0.022)</td>
        <td class="num">0.033 (0.022)</td>
        <td class="num">0.059 (0.014)</td>
        <td class="num">0.028 (0.014)</td>
      </tr>
      <tr>
        <td class="txt">Brier score</td>
        <td class="num">0.0201</td>
        <td class="num">0.0202</td>
        <td class="num">&mdash;</td>
        <td class="num">0.0136</td>
        <td class="num">&mdash;</td>
      </tr>
      <tr>
        <td class="txt">Hourly precision / recall</td>
        <td class="num">0.132 / 0.456</td>
        <td class="num">0.126 / 0.432</td>
        <td class="num">0.033 / 0.529</td>
        <td class="num">0.083 / 0.242</td>
        <td class="num">0.028 / 0.511</td>
      </tr>
      <tr>
        <td class="txt">Hourly F1</td>
        <td class="num">0.205</td>
        <td class="num">0.196</td>
        <td class="num">0.063</td>
        <td class="num">0.123</td>
        <td class="num">0.052</td>
      </tr>
      <tr>
        <td class="txt">Hourly TP / FP / FN / TN</td>
        <td class="num">1,176 / 7,725 / 1,402 / 108,365</td>
        <td class="num">1,114 / 7,695 / 1,463 / 108,631</td>
        <td class="num">1,364 / 39,476 / 1,213 / 76,850</td>
        <td class="num">2,612 / 28,909 / 8,168 / 722,306</td>
        <td class="num">5,511 / 193,933 / 5,269 / 557,282</td>
      </tr>
    </tbody>
  </table>
</div>

On Hospital A internal test stays, performance tracks validation closely: normalised utility is 0.351 (inside the validation CI of 0.329–0.435), alert burden is virtually unchanged (0.145 vs. 0.147 FA/day), AUROC shifts minimally (0.820 to 0.812), and median lead time remains 9 hours. This consistency rules out severe overfitting to the validation split, though it cannot by itself exclude data-level overlap shared across splits (such as unlinked patient readmissions, discussed in Section 10).

External evaluation on Hospital B reveals substantial cross-site degradation. The random forest still outperforms standard SIRS—whose negative utility ($-0.014$) indicates worse net clinical value than never alerting—and remains well below the alert cap at 0.084 FA/day. Standard SIRS achieves higher early recall (75.9% on A, 75.5% on B) solely by generating 13.6 times as many false alerts per non-septic patient-day as the random forest at Hospital A (1.972 vs. 0.145) and 18.1 times as many at Hospital B (1.518 vs. 0.084). Nevertheless, random forest utility halves from 0.351 to 0.174, hourly recall falls from 43.2% to 24.2%, and early-detection recall drops from 53.9% to 35.4%, even though AUROC declines only moderately (0.812 to 0.780).

Two subtle statistical features of Table 4 merit clarification. First, Hospital B's lower raw Brier score (0.0136 vs. 0.0202 on Hospital A internal test) does not indicate better calibration. Instead, it reflects Hospital B's lower positive-hour base rate ($p = 0.01415$, giving a constant-prior Brier score $p(1-p) = 0.01395$ vs. $0.02120$ on Hospital A internal test). Measured by the Brier Skill Score ($\text{BSS} = 1 - \text{Brier} / \text{Brier}_{\text{prior}}$), probabilistic skill declines by more than half, from 5.7% on Hospital A validation and 4.9% on Hospital A internal test to 2.3% on Hospital B. Second, the drop in FA/day from 0.145 to 0.084 is not caused by Hospital B's lower sepsis prevalence—because FA/day conditions strictly on non-septic stays $N$—but rather by covariate and missingness shift in $P(X \mid Y = 0)$. Specifically, when `FiO2`, blood gases, and related labs go unrecorded at Hospital B, the random forest routes them into missing-value bins and activates missingness indicators associated with lower predicted risk during Hospital A training, making the frozen 0.05 threshold overly conservative.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">7.3. Post-Freeze Validation Sensitivity and Ablation Analyses</h3>

Following the frozen evaluation, we conducted two validation-only sensitivity experiments (never loading or scoring the internal or external test sets) to test whether richer temporal representations or revised training and thresholding choices would improve validation utility.

In the first experiment, adapting Morrill et al. (2019), we tested two causal feature families built from four plausibility-filtered vital signs (`HR`, `MAP`, `Resp`, `O2Sat`): three forward-filtered state probabilities from a three-state diagonal-Gaussian hidden Markov model (HMM) fitted on training data (Baum–Welch, 25 iterations, 52 s), and 15 depth-2 trailing six-hour log-signature features (5 increments and 10 Lévy areas over scaled time and the four standardised vitals). We evaluated three augmented feature arms—HMM only, log-signatures only, and both combined—across all three models (nine paired-bootstrap comparisons using 1,000 stay resamples each). Only two comparisons showed validation AP gains whose 95% intervals excluded zero (logistic regression with HMM: $+0.0012$, CI $0.0001$–$0.0023$; random forest with both: $+0.0133$, CI $0.0036$–$0.0247$). None improved gradient boosting, none improved normalised utility, and feature extraction added 0.6 s (HMM) to 1.1 s (log-signatures) per 1,000 stays. We therefore retained the simpler 276-feature representation.

In the second experiment, inspecting the frozen validation sweep showed that both tree ensembles utilised only 74% of the 0.20 FA/day budget (0.147 FA/day). Because balanced class weights compressed post-Platt probabilities into a narrow range, stepping the operating threshold by 0.01 jumped directly from well under the 0.20 FA/day cap to above it. Repeating validation training with `class_weight=None` and a 0.001-step threshold grid produced models that were well calibrated even prior to Platt scaling (Brier 0.0199–0.0200). On validation data, unweighted gradient boosting reached a normalised utility of 0.4035 (95% CI 0.353–0.450) at 0.193 FA/day, with AP 0.143, AUROC 0.831, and 60.2% early recall, while unweighted random forest reached 0.3903. Notably, under the 1-SE selection rule, that run still selected the random forest (utility difference $0.0132 < \text{SE}\;0.0255$). Because the frozen release had already been scored on held-out test data, we did not replace it. Swapping candidates after inspecting test outcomes would invalidate held-out evaluation.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">7.4. Feature Importance and Clinical Sense-Check</h3>

We assessed feature reliance on Hospital A validation using grouped permutation importance, shuffling all eight features derived from each physiological variable together (or all features of a given kind) across three repeats and measuring the resulting drop in AP from the 0.1224 baseline (Fig. 4; full numeric breakdown in Appendix A, Table A1). Because physiological signals and missingness indicators are strongly correlated, group-level drops are **non-additive** and must not be summed as independent shares of model performance. Furthermore, dividing $\Delta\text{AP}$ by raw baseline AP (0.1224) treats zero—rather than the 0.0217 constant-prior base rate—as the uninformative floor. Measured against AP lift above chance ($0.1224 - 0.0217 = 0.1007$), the `ICULOS` drop of 0.0729 accounts for 72.4% of that lift. Unrestricted marginal permutation also creates physically implausible combinations—such as pairing short `ICULOS` (early in a stay) with long `hours_since_seen`—which can inflate apparent importance relative to conditional methods (Hooker et al., 2021). Finally, lower-ranked groups exhibit wide three-repeat variance (for example, `Phosphate`: $0.0061 \pm 0.0040$), so exact ordering below the top five variables is unstable.

<figure class="report-figure" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0; padding: 6.5pt 8pt 5.5pt 8pt; border: 0.75pt solid #cbd5e1; border-radius: 5px; background: #ffffff;">
  <img src="../results/fig_feature_importance.png" alt="Grouped permutation importance on Hospital A validation across top 15 measurement groups and feature kinds" style="display: block; width: 88%; height: auto; margin: 0 auto;" />
  <figcaption style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.9pt; line-height: 1.36; color: #334155; margin-top: 5.5pt; padding-top: 4.5pt; border-top: 0.5pt solid #e2e8f0; text-align: justify;">
    <strong style="color: #1b365d;">Fig. 4.</strong> Grouped permutation importance on Hospital A validation, reporting the drop in average precision when each feature group is permuted (error bars: &plusmn;1 SD over three repeats). (Left) Top 15 measurement groups (<code>ICULOS</code> through <code>pH</code>). (Right) Feature families grouped by kind (<code>static</code> [static and time fields], <code>measured_values</code>, and <code>measurement_pattern</code>). Full numeric table in Appendix A (Table A1).
  </figcaption>
</figure>

Clinically plausible markers—including `Lactate`, `Temp`, `HR`, `BUN`, and `Resp`—appear among the top predictors. Yet the single largest permutation drop belongs to `ICULOS` (0.0729), far exceeding the entire 136-feature measured-values family (0.0496), while the 136 measurement-pattern features produce a non-trivial drop (0.0134). `FiO2` ranks second overall (0.0186) yet is unrecorded in 97.7% of Hospital B hours versus 85.6% at Hospital A, directly linking feature reliance to cross-hospital degradation (Section 8.2).

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">7.5. Subgroup Analysis and Age-Disparity Exploration</h3>

We audited the frozen random forest on Hospital A validation across recorded sex and four age strata using 200 whole-stay bootstrap resamples (Table 5).

<div class="table-wrap" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0;">
  <div class="table-caption" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.3pt; margin-bottom: 3.5pt;"><strong style="color: #1b365d;">Table 5.</strong> Subgroup performance on Hospital A validation (95% stay-bootstrap CIs)</div>
  <table class="academic-table compact" style="width: 100%; border-collapse: collapse; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.45pt; border-top: 1.5pt solid #1b365d; border-bottom: 1.5pt solid #1b365d;">
    <thead>
      <tr style="background: #f1f5f9;">
        <th class="txt" style="padding: 4pt 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Attribute</th>
        <th class="txt" style="padding: 4pt 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Subgroup</th>
        <th class="num" style="padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Stays</th>
        <th class="num" style="padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Septic</th>
        <th class="num" style="padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Hourly recall (95% CI)</th>
        <th class="num" style="padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Hourly precision (95% CI)</th>
        <th class="num" style="padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Utility (95% CI)</th>
        <th class="num" style="padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">FA/day</th>
      </tr>
    </thead>
    <tbody>
      <tr class="row-total" style="background: #f1f5f9;">
        <td class="txt">Overall</td>
        <td class="txt">All</td>
        <td class="num">3,051</td>
        <td class="num">268</td>
        <td class="num nowrap">0.456 (0.404&ndash;0.515)</td>
        <td class="num nowrap">0.132 (0.117&ndash;0.148)</td>
        <td class="num nowrap">0.381 (0.329&ndash;0.435)</td>
        <td class="num">0.147</td>
      </tr>
      <tr>
        <td class="txt"><strong>Sex</strong></td>
        <td class="txt">Female</td>
        <td class="num">1,299</td>
        <td class="num">119</td>
        <td class="num nowrap">0.453 (0.380&ndash;0.550)</td>
        <td class="num nowrap">0.129 (0.106&ndash;0.154)</td>
        <td class="num nowrap">0.372 (0.301&ndash;0.452)</td>
        <td class="num">0.147</td>
      </tr>
      <tr>
        <td class="txt"></td>
        <td class="txt">Male</td>
        <td class="num">1,752</td>
        <td class="num">149</td>
        <td class="num nowrap">0.458 (0.376&ndash;0.530)</td>
        <td class="num nowrap">0.135 (0.113&ndash;0.157)</td>
        <td class="num nowrap">0.388 (0.319&ndash;0.451)</td>
        <td class="num">0.146</td>
      </tr>
      <tr>
        <td class="txt"><strong>Age</strong></td>
        <td class="txt">&lt;&nbsp;45</td>
        <td class="num">432</td>
        <td class="num">41</td>
        <td class="num nowrap">0.462 (0.285&ndash;0.586)</td>
        <td class="num nowrap">0.162 (0.120&ndash;0.203)</td>
        <td class="num nowrap">0.407 (0.244&ndash;0.521)</td>
        <td class="num">0.194</td>
      </tr>
      <tr>
        <td class="txt"></td>
        <td class="txt">45&ndash;64</td>
        <td class="num">1,134</td>
        <td class="num">87</td>
        <td class="num nowrap">0.521 (0.421&ndash;0.622)</td>
        <td class="num nowrap">0.141 (0.117&ndash;0.173)</td>
        <td class="num nowrap">0.440 (0.348&ndash;0.524)</td>
        <td class="num">0.143</td>
      </tr>
      <tr>
        <td class="txt"></td>
        <td class="txt">65&ndash;79</td>
        <td class="num">1,054</td>
        <td class="num">98</td>
        <td class="num nowrap">0.434 (0.351&ndash;0.531)</td>
        <td class="num nowrap">0.120 (0.097&ndash;0.146)</td>
        <td class="num nowrap">0.350 (0.283&ndash;0.431)</td>
        <td class="num">0.148</td>
      </tr>
      <tr class="row-warn" style="background: #fffbeb;">
        <td class="txt"></td>
        <td class="txt"><strong>80+</strong></td>
        <td class="num">431</td>
        <td class="num">42</td>
        <td class="num nowrap">0.367 (0.231&ndash;0.510)</td>
        <td class="num nowrap">0.115 (0.088&ndash;0.157)</td>
        <td class="num nowrap">0.301 (0.183&ndash;0.418)</td>
        <td class="num">0.110</td>
      </tr>
    </tbody>
  </table>
</div>

Point estimates for female and male patients are closely aligned (utility 0.372 vs. 0.388; hourly recall 0.453 vs. 0.458; FA/day 0.147 vs. 0.146), though wide subgroup CIs ($\pm 0.07$) preclude claiming exact equivalence. Across age strata, point estimates peak at ages 45–64 (utility 0.440, recall 0.521) and reach their lowest values at age 80+ (utility 0.301, recall 0.367), a point-estimate gap of 0.139 accompanied by the lowest false-alert rate (0.110 FA/day). This pattern is clinically plausible, as older adults frequently exhibit blunted febrile and tachycardic responses to infection (Norman, 2000; Girard et al., 2005).

Care is required when evaluating the statistical uncertainty of this age gap. The reporting pipeline summarises multi-group spread via the per-draw bootstrap range $\max_g U_g - \min_g U_g$, which yields a 95% interval of 0.068–0.296 across the four age bands. Because $\max - \min$ is non-negative on every resample, this order-statistic estimator is upward-biased and strictly positive even when no true gap exists—for instance, the small 0.016 sex difference receives a strictly positive $\max - \min$ CI of 0.002–0.111. Because the ages 45–64 and 80+ subgroups are disjoint, combining their marginal CIs (0.348–0.524 and 0.183–0.418) yields an approximate signed-difference 95% CI of $[-0.008, +0.286]$, which straddles zero because only 42 septic stays fall in the 80+ band. We therefore do not claim that the 80+ disparity is statistically distinguishable from zero. Rather, we treat the 0.139 point-estimate gap and low alerting rate as an operationally meaningful signal warranting diagnostic investigation and prospective monitoring.

To probe mechanisms behind the 80+ under-alerting, we ran an exploratory validation-only study (`scripts/age_bias_ablation.py`, outputs reproducible via Appendix B and not committed under `reports/`). Diagnostic checks on Hospital A validation suggested two contributing factors. First, although mean predicted probability in the 80+ group matched observed prevalence (2.19% vs. 2.31%), upper-tail probabilities were compressed alongside lower septic heart rates (mean 86 beats/min in septic 80+ stays vs. 95 beats/min in septic $<45$ stays). Second, discrimination itself was lower (80+ AUROC 0.780 vs. 0.820–0.838 in younger strata).

We compared five mitigation variants—fitting all calibrators and thresholds strictly on the calibration split and evaluating on validation without touching test splits (full metrics in Appendix A, Table A2):

* **Post-processing on the frozen model:** `M1A` tunes a separate threshold strictly for the 80+ group (0.043, retaining 0.050 for ages $<80$); `M1B` tunes a separate budgeted threshold for each of the four age bands (0.051, 0.049, 0.047, and 0.043); and `M2` fits separate Platt calibrators per age band followed by a single global threshold (0.048).
* **Training-time interventions (refitting the random forest on Hospital A training data):** `M3` assigns $3\times$ sample weight to stays aged 80+ (global threshold 0.047); and `M4` adds forward-only early-stay (hours 1–6) vital-sign baseline deltas plus age-by-vital interaction terms (global threshold 0.048).

Table A2 must be interpreted cautiously because of a grid-resolution confound: the frozen baseline was evaluated at its original coarse-grid threshold (0.050, overall FA/day 0.147, 80+ FA/day 0.110), whereas `M1A`–`M4` tuned thresholds on the fine 0.001 grid, raising overall alert utilisation to 0.159–0.178 FA/day and raising 80+ FA/day by 77% (to 0.195) under `M1A`/`M1B`. Because no single fine-grid global baseline row was evaluated alongside `M1A`–`M4`, part of the observed gain reflects reclaiming unused alert budget rather than subgroup-specific thresholding alone. Subject to that caveat, post-processing thresholds in the spirit of Hardt et al. (2016) (`M1A`, `M1B`) raised 80+ point-estimate recall (0.367 to 0.430) and utility (0.301 to 0.340) while keeping every age band below 0.20 FA/day, whereas training-time interventions (`M3`, `M4`) did not improve 80+ AUROC (0.780 and 0.776). Confidence intervals before and after mitigation continue to overlap given the 42-stay sample size. Substantially improving discrimination in patients aged 80+ will likely require larger older cohorts and clinical inputs absent from PhysioNet, such as beta-blocker exposure and mental-status or delirium assessments.

Several important protected and clinical attributes—ethnicity, language, insurance status, comorbidities, and admission diagnosis—are absent from the dataset. Intersectional strata such as women aged 80 and over are present in the cohort but were not audited separately because subgroup septic counts are too small for stable inference. The largest disparity observed across the entire study remains institutional: a 0.176 drop in normalised utility from Hospital A internal test (0.3505) to Hospital B (0.1741).

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">7.6. Aggregate Error and Failure-Mode Analysis</h3>

On Hospital A validation, combinations of elevated `HR`, tachypnoea (`Resp`), and abnormal `WBC` accounted for 73% of standard SIRS's 40,107 false-alarm hours, reflecting its non-specific stress response. Standard SIRS missed 46.4% of septic hours. Among the 54 eligible septic stays missed prior to onset, most had a recorded `WBC` measurement before onset yet met a median of only one SIRS criterion. SIRS sensitivity was also weakest during the first six ICU hours (39.5% vs. 57.0% after hour 48), when laboratory results remain sparse.

Aggregate error analysis of the frozen random forest reveals four recurring failure modes. First, on Hospital A validation, the model issued no pre-onset alert for 104 of 244 eligible septic stays (42.6%), while another 24 validation stays (and 223 at Hospital B) were already positive at hour 1, precluding early warning. Sparse early-stay measurements combined with strong positive reliance on `ICULOS` tend to suppress predicted risk during early ICU hours. Second, at Hospital B, the model missed 75.8% of septic hours while using only 42% of its alert budget (0.084 FA/day): because `FiO2` and blood-gas assays are rarely charted there, the random forest routes those features into its missing-value bins and activates missingness indicators associated with lower risk during Hospital A training, pulling predicted probabilities below the frozen 0.05 threshold. Third, prolonged non-septic stays with persistent vital-sign abnormalities or repeated blood-gas and lactate ordering accumulate false alerts. Across never-septic stays, the model triggered 629 of 1,916 total cooldown-separated alert events on Hospital A validation, 622 of 1,872 on internal test, and 2,429 of 6,127 on Hospital B, keeping hourly precision between 8.3% and 13.2% (roughly one septic hour per 8 to 12 flagged hours). Fourth, as examined in Section 7.5, patients aged 80 and over exhibited the lowest point-estimate hourly recall (36.7%) and lowest false-alert rate (0.110 FA/day), consistent with attenuated physiological responses and lower discrimination (AUROC 0.780).

<h2 class="section-heading" style="page-break-after: avoid; break-after: avoid;">8. Discussion</h2>

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">8.1. Value of Budgeted Alerting and Frozen Evaluation</h3>

Evaluating models under an explicit false-alert budget reframes the comparison between learned classifiers and bedside rules. Without an alarm cap, SIRS appears competitive on stay-level early recall (75.5%–75.9%) only by flooding clinicians with 13.6 to 18.1 times as many false alerts per non-septic patient-day and achieving negative net utility at Hospital B ($-0.014$). Constrained to the same 0.20 FA/day budget, SIRS loses nearly all clinical utility (0.018 vs. 0.381). Implementing all three classifiers from scratch in NumPy matched scikit-learn's validation utilities closely while allowing direct inspection of missing-value bin routing, regularisation scaling, and calibration behaviour. Isolating calibration, validation selection, and a single frozen test evaluation also prevented iterative tuning against the test sets.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">8.2. Care-Process Reliance, Transfer Shift, and Modelling Trade-Offs</h3>

A central finding of this study is how heavily performance depends on care-process signals rather than pure physiology. Consistent with Morrill et al. (2020), who also found `ICULOS` to be the single most informative feature on PhysioNet 2019, `ICULOS` produced by far the largest permutation AP drop (0.0729), while `FiO2` (0.0186) and measurement-pattern indicators (0.0134) ranked prominently. Because `ICULOS` is never missing and captures both how long a patient has remained in the ICU and how sepsis risk accumulates over the stay, and because blood-gas or `FiO2` orders reflect clinician concern, the model partly depends on human clinicians' ordering behaviour rather than providing a purely independent physiological assessment. When transported to Hospital B—where `FiO2` is missing in 97.7% of hours and blood gases are missing in over 99%—those missing-value bins and indicators pull scores downward, cutting utility in half even though rank discrimination declines modestly (AUROC 0.812 to 0.780). Simply stripping measurement-pattern columns would not eliminate this coupling: `ICULOS` remains dominant, native missing-value bins still encode test absence directly inside tree splits, and the `SepsisLabel` itself is anchored to clinician-ordered cultures and antibiotics.

Two secondary modelling lessons emerged from our post-freeze validation ablations. First, gradient boosting's initially puzzling lag behind the random forest on validation utility (0.375 vs. 0.381 despite superior AUROC 0.830 and AP 0.135) stemmed from an operational interaction between balanced class weights and the coarse 0.01 threshold grid, which left a quarter of the alert budget unused. Removing class weights and refining the grid to 0.001 raised gradient boosting validation utility to 0.4035. Second, appending forward-filtered HMM states and six-hour depth-2 log-signatures yielded no validation utility gain over our 276 trailing-window features. This result should not be overgeneralised against path signatures overall: Morrill et al. (2019, 2020) computed multi-scale and cumulative signatures without a 0.20 FA/day budget or 0.01 threshold grid. Within our constrained six-hour window and budgeted operating regime, however, simpler rolling statistics captured comparable predictive signal at lower computational cost.

<h3 class="subsection-heading" style="page-break-after: avoid; break-after: avoid;">8.3. Scope of Statistical Inference</h3>

Whole-stay bootstrap intervals ($\approx \pm 0.05$ overall, $\approx \pm 0.12$ in smaller age bands) place clear boundaries on what these experiments support. Both tree ensembles reliably outperform the constant prior, budgeted SIRS, and logistic regression. Between the random forest and gradient boosting on the canonical validation split, marginal CIs overlap almost completely (0.329–0.435 vs. 0.324–0.431). Formally testing whether two models evaluated on the same stays differ requires a paired stay-bootstrap difference interval rather than inspecting marginal CI overlap, though here the random forest already held both the higher point estimate (0.3808 vs. 0.3753) and lower complexity under the 1-SE rule. For subgroups, avoiding the upward-biased $\max - \min$ range estimator is critical: while the 0.139 point-estimate gap between ages 45–64 and 80+ is clinically salient enough to warrant monitoring and local calibration checks, its approximate signed-difference CI straddles zero ($[-0.008, +0.286]$). Similarly, wide overlapping CIs between women and men show no evidence of a large sex disparity, but do not establish strict statistical equivalence.

<h2 class="section-heading" style="page-break-after: avoid; break-after: avoid;">9. Deployment Recommendations</h2>

Before any hospital deploys an alert-budgeted early sepsis warning system in clinical care, five governance and validation gates should be satisfied:

1. **Co-design the target definition and alert budget with clinicians.** Replace retrospective benchmark proxies with a locally audited clinical definition of sepsis onset. ICU leadership should define acceptable false-alert rates, cooldown intervals, minimum actionable lead times, and escalation protocols. Notifications must prompt bedside reassessment rather than trigger automated diagnostic or treatment orders.
2. **Recalibrate and re-tune thresholds locally.** Our Hospital B evaluation demonstrates that transferring a frozen operating threshold across sites can cut early recall to 35.4% while leaving more than half the alert budget unused. Each receiving hospital should recalibrate probabilities and re-tune thresholds on local historical data. Combining unweighted training, a 0.001-step threshold grid, and age-stratified thresholds (constrained so every age group respects the local budget) is a candidate protocol worth testing based on our validation ablations, though this joint combination has not yet been evaluated on Hospital A or tested on Hospital B and requires local validation first.
3. **Conduct a silent shadow trial.** Run the verified scoring container in shadow mode against live hospital feeds for several months without surfacing alerts to clinicians. Audit laboratory turnaround delays—the gap between when a blood sample is drawn and when the result enters the electronic record—alongside unit consistency, missingness profiles, and calibration across units and age bands, paying particular attention to patients aged 80 and older.
4. **Operate two-speed drift monitoring with human governance.** Monitor label-free inputs, missingness rates, score distributions, and alert burden continuously on a fast cadence (every 2,000 patient-hours—roughly two to three days in a 30-bed ICU), and audit label-based utility, calibration, recall, and subgroup metrics once diagnoses settle (every 20,000 patient-hours—roughly three to four weeks in a 30-bed ICU, subject to minimum septic-stay counts). Route drift alarms to designated clinical and engineering owners to diagnose feed outages or charting changes before authorising retraining.
5. **Complete clinical-grade infrastructure and validation readiness.** Place authentication, TLS, and private hospital networking in front of the scoring API; keep automated retraining disabled by default in deployment templates so human review remains mandatory; report operating thresholds to three decimal places; benchmark live latency using the full production random forest; and run the pipeline's test-set bootstrap and subgroup reporting routines on every prospective validation cohort.

<h2 class="section-heading" style="page-break-after: avoid; break-after: avoid;">10. Limitations</h2>

Six structural and methodological limitations constrain the conclusions that can be drawn from this study.

First, the benchmark outcome is a retrospective proxy label. Because sepsis has no definitive confirmatory test, PhysioNet onset timestamps derive from blood culture and antibiotic orders (Reyna et al., 2020). Unrecognised clinical cases penalise valid early alerts as false positives, while empirical treatment of non-infectious illness penalises appropriate silence as false negatives. Strong retrospective utility therefore does not establish clinical mortality benefit.

Second, the public cohort covers only two anonymous US hospital systems and contains no patient identifiers. Readmitted individuals may span Hospital A splits, potentially inflating internal test consistency slightly, and two hospitals are insufficient to characterise generalisation across diverse international ICUs.

Third, predictive performance remains heavily coupled to care-process signals. Prominent permutation drops for `ICULOS` (0.0729, or 72.4% of AP lift above chance), `FiO2` availability (0.0186), and measurement-pattern indicators (0.0134)—which overlap through shared columns and feature correlation—tie model output to local ordering and length-of-stay practices, limiting portability across sites.

Fourth, demographic and held-out uncertainty coverage are incomplete. The dataset excludes ethnicity, language, insurance status, comorbidities, medications, mental status, and admission diagnosis, preventing comprehensive equity auditing. Furthermore, although our reporting code supports test-set bootstrap intervals and subgroup tables, our frozen test evaluation recorded point estimates only (without CIs or subgroup breakdowns on Hospital A internal test or Hospital B).

Fifth, serving latency and drift replay were evaluated under synthetic conditions. Appendix C benchmarked a lightweight demonstration model under synthetic HTTP load instead of the 100-tree production random forest on live HL7/FHIR feeds, and offline drift replay simulated an abrupt Hospital A-to-B transition because the public records carry no calendar timestamps to model gradual temporal drift.

Sixth, public PhysioNet documentation references both CC BY 4.0 and ODbL licence notices for the 2019 Challenge dataset. Consequently, raw patient files and trajectory-level outputs are kept strictly local and excluded from version control.

<h2 class="section-heading" style="page-break-after: avoid; break-after: avoid;">11. Future Research Directions</h2>

Building on our validation ablations and limitations, six engineering and research directions warrant further study.

First, a subsequent candidate release should evaluate unweighted training paired with a 0.001-step threshold grid (which raised validation gradient boosting utility to 0.403), alongside utility-weighted training objectives, on newly governed external critical care cohorts such as MIMIC-IV (Johnson et al., 2023) and the eICU Collaborative Research Database (Pollard et al., 2018), avoiding repeated reuse of Hospital B.

Second, reducing care-process coupling requires jointly ablating or regularising `ICULOS` and measurement-pattern indicators, applying random measurement masking during training to simulate cross-site lab sparsity, and evaluating sensitivity specifically on hours preceding clinical suspicion ($t < t_{\text{suspicion}}$) to isolate genuine physiological warning before clinicians have already ordered cultures or antibiotics.

Third, integrating aggregate TreeSHAP summaries (Lundberg et al., 2020) would enable richer auditing of feature interactions without exposing individual stays, while external cohorts recording medication exposure (such as beta-blockers) and mental-status scores are needed to address the discrimination deficit in patients aged 80 and older.

Fourth, whereas classical tabular models were required within the present project scope, future studies can benchmark causal neural sequence architectures—including recurrent networks, temporal convolutional networks, state-space models, and neural controlled differential equations—that ingest irregular laboratory sampling directly without forward-fill assumptions.

Fifth, multi-site domain generalisation methods such as invariant risk minimisation (Arjovsky et al., 2019) and cross-centre domain adaptation could help separate stable physiological deterioration from site-specific charting practices. Because invariant risk minimisation requires multiple distinct training environments, applying it necessitates multi-centre training cohorts (such as eICU) rather than Hospital A alone.

Sixth, uncertainty-aware and context-adaptive alerting policies could strengthen clinical usability: conformal prediction can flag hours when too few measurements are available to make a reliable risk estimate (such as early ICU hours or sites without blood-gas charting), while formulating alerting as a constrained sequential decision problem could adapt thresholds dynamically to ICU workload, patient frailty, and prior clinician responses.

<h2 class="section-heading" style="page-break-after: avoid; break-after: avoid;">Member Contributions</h2>

<div class="table-wrap" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0;">
  <table class="academic-table" style="width: 100%; border-collapse: collapse; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.6pt; line-height: 1.34; border-top: 1.5pt solid #1b365d; border-bottom: 1.5pt solid #1b365d;">
    <thead>
      <tr style="background: #f1f5f9;">
        <th class="txt" style="width: 24%; padding: 4.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Member</th>
        <th class="txt" style="width: 22%; padding: 4.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Main area</th>
        <th class="txt" style="width: 54%; padding: 4.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Key contributions</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="txt"><strong>Edwin Wong Bo Wen</strong> <span style="color: #475569; font-size: 7.1pt;">(1012554)</span></td>
        <td class="txt">Data engineering, exploration, clinical baseline</td>
        <td class="txt">Data download and Parquet preparation with checksums; DVC versioning; schema validation; stay-level splitting; Hospital A vs. B analysis; SIRS baseline and failure analysis; local NumPy validation run</td>
      </tr>
      <tr>
        <td class="txt"><strong>Jawad Bin Joha</strong> <span style="color: #475569; font-size: 7.1pt;">(1012081)</span></td>
        <td class="txt">Causal features and utility metric</td>
        <td class="txt">Shared causal feature builder (276 features); leakage and prefix-invariance tests; implementation of the normalised utility score; feature contract across training, replay and serving</td>
      </tr>
      <tr>
        <td class="txt"><strong>Low Kai Yuan</strong> <span style="color: #475569; font-size: 7.1pt;">(1012265)</span></td>
        <td class="txt">NumPy models, calibration, alert policy</td>
        <td class="txt">NumPy logistic regression, random forest and gradient boosting with parity tests; Platt calibration; budgeted threshold selection with cooldown and 1-SE rule; subgroup checks; fine-grid and class-weight ablation; report synthesis</td>
      </tr>
      <tr>
        <td class="txt"><strong>Chen Wen Hong, Josh</strong> <span style="color: #475569; font-size: 7.1pt;">(1012082)</span></td>
        <td class="txt">Temporal features and ablation</td>
        <td class="txt">Causal HMM state features; log-signature features; four-arm paired-bootstrap ablation study</td>
      </tr>
      <tr>
        <td class="txt"><strong>Savari Muthu Leo Rajesh Kumar</strong> <span style="color: #475569; font-size: 7.1pt;">(1012552)</span></td>
        <td class="txt">MLOps, tuning, serving, cloud</td>
        <td class="txt">MLflow tracking, registry and promotion gates; hyperparameter tuning; frozen evaluation and report generation; FastAPI service; Docker packaging and latency tests; continuous integration/deployment; AWS pipeline that produced the frozen release (<code>c25799fb</code>)</td>
      </tr>
      <tr>
        <td class="txt"><strong>Mohamad Aklamash Mohamad Shafiq</strong> <span style="color: #475569; font-size: 7.1pt;">(1011180)</span></td>
        <td class="txt">Cross-hospital replay, monitoring, governance</td>
        <td class="txt">Hospital B replay and stay-level bootstrap evaluation; two-speed drift monitoring and runbook; test-split guardrails; model card; risk register; presentation coordination</td>
      </tr>
    </tbody>
  </table>
</div>

<h2 class="section-heading new-page" style="page-break-before: always; break-before: page; page-break-after: avoid; break-after: avoid;">References</h2>

<div class="ref-list">
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Arjovsky, M., Bottou, L., Gulrajani, I., &amp; Lopez-Paz, D. (2019). Invariant risk minimization. <em>arXiv preprint arXiv:1907.02893</em>.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Bone, R. C., Balk, R. A., Cerra, F. B., Dellinger, R. P., Fein, A. M., Knaus, W. A., Schein, R. M. H., &amp; Sibbald, W. J. (1992). Definitions for sepsis and organ failure and guidelines for the use of innovative therapies in sepsis. <em>Chest</em>, 101(6), 1644&ndash;1655.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Breiman, L. (2001). Random forests. <em>Machine Learning</em>, 45(1), 5&ndash;32.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Chen, T., &amp; Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In <em>Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining</em> (pp. 785&ndash;794). New York, NY: ACM. <a href="https://doi.org/10.1145/2939672.2939785">https://doi.org/10.1145/2939672.2939785</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Desautels, T., Calvert, J., Hoffman, J., Jay, M., Kerem, Y., Shieh, L., Shimabukuro, D., Chettipally, U., Feldman, M. D., Barton, C., Wales, D. J., &amp; Das, R. (2016). Prediction of sepsis in the intensive care unit with minimal electronic health record data: A machine learning approach. <em>JMIR Medical Informatics</em>, 4(3), e28.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. <em>The Annals of Statistics</em>, 29(5), 1189&ndash;1232. <a href="https://doi.org/10.1214/aos/1013203451">https://doi.org/10.1214/aos/1013203451</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Girard, T. D., Opal, S. M., &amp; Ely, E. W. (2005). Insights into severe sepsis in older patients: From epidemiology to evidence-based management. <em>Clinical Infectious Diseases</em>, 40(5), 719&ndash;727.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Hardt, M., Price, E., &amp; Srebro, N. (2016). Equality of opportunity in supervised learning. In <em>Advances in Neural Information Processing Systems 29</em> (pp. 3315&ndash;3323).</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Hastie, T., Tibshirani, R., &amp; Friedman, J. (2009). <em>The elements of statistical learning: Data mining, inference, and prediction</em> (2nd ed.). New York, NY: Springer.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Hooker, G., Mentch, L., &amp; Zhou, S. (2021). Unrestricted permutation forces extrapolation: Variable importance requires at least one more model, or there is no free variable importance. <em>Statistics and Computing</em>, 31(6), 82. <a href="https://doi.org/10.1007/s11222-021-10057-z">https://doi.org/10.1007/s11222-021-10057-z</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Johnson, A. E. W., Bulgarelli, L., Shen, L., Gayles, A., Shammout, A., Horng, S., Pollard, T. J., Hao, S., Moody, B., Gow, B., Lehman, L.-W. H., Celi, L. A., &amp; Mark, R. G. (2023). MIMIC-IV, a freely accessible electronic health record dataset. <em>Scientific Data</em>, 10, 1. <a href="https://doi.org/10.1038/s41597-022-01899-x">https://doi.org/10.1038/s41597-022-01899-x</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Kaukonen, K.-M., Bailey, M., Pilcher, D., Cooper, D. J., &amp; Bellomo, R. (2015). Systemic inflammatory response syndrome criteria in defining severe sepsis. <em>New England Journal of Medicine</em>, 372(17), 1629&ndash;1638. <a href="https://doi.org/10.1056/NEJMoa1415236">https://doi.org/10.1056/NEJMoa1415236</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., &amp; Liu, T.-Y. (2017). LightGBM: A highly efficient gradient boosting decision tree. In <em>Advances in Neural Information Processing Systems 30</em> (pp. 3149&ndash;3157).</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Lundberg, S. M., Erion, G., Chen, H., DeGrave, A., Prutkin, J. M., Nair, B., Katz, R., Himmelfarb, J., Bansal, N., &amp; Lee, S.-I. (2020). From local explanations to global understanding with explainable AI for trees. <em>Nature Machine Intelligence</em>, 2(1), 56&ndash;67. <a href="https://doi.org/10.1038/s42256-019-0138-9">https://doi.org/10.1038/s42256-019-0138-9</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Morrill, J., Kormilitzin, A., Nevado-Holgado, A., Swaminathan, S., Howison, S., &amp; Lyons, T. (2019). The signature-based model for early detection of sepsis from electronic health records in the intensive care unit. In <em>2019 Computing in Cardiology (CinC)</em> (Vol. 46, pp. 1&ndash;4). Piscataway, NJ: IEEE. <a href="https://doi.org/10.22489/CinC.2019.014">https://doi.org/10.22489/CinC.2019.014</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Morrill, J. H., Kormilitzin, A., Nevado-Holgado, A. J., Swaminathan, S., Howison, S. D., &amp; Lyons, T. J. (2020). Utilization of the signature method to identify the early onset of sepsis from multivariate physiological time series in critical care monitoring. <em>Critical Care Medicine</em>, 48(10), e976&ndash;e981.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Nemati, S., Holder, A., Razmi, F., Stanley, M. D., Clifford, G. D., &amp; Buchman, T. G. (2018). An interpretable machine learning model for accurate prediction of sepsis in the ICU. <em>Critical Care Medicine</em>, 46(4), 547&ndash;553.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Norman, D. C. (2000). Fever in the elderly. <em>Clinical Infectious Diseases</em>, 31(1), 148&ndash;151.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Platt, J. C. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. In A. J. Smola, P. Bartlett, B. Sch&ouml;lkopf, &amp; D. Schuurmans (Eds.), <em>Advances in large margin classifiers</em> (pp. 61&ndash;74). Cambridge, MA: MIT Press.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Pollard, T. J., Johnson, A. E. W., Raffa, J. D., Celi, L. A., Mark, R. G., &amp; Badawi, O. (2018). The eICU Collaborative Research Database, a freely available multi-center database for critical care research. <em>Scientific Data</em>, 5, 180178. <a href="https://doi.org/10.1038/sdata.2018.178">https://doi.org/10.1038/sdata.2018.178</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Reyna, M., Josef, C., Jeter, R., Shashikumar, S., Moody, B., Westover, M. B., Sharma, A., Nemati, S., &amp; Clifford, G. D. (2019). Early prediction of sepsis from clinical data: The PhysioNet/Computing in Cardiology Challenge 2019 (version 1.0.0) [Data set]. PhysioNet. <a href="https://doi.org/10.13026/v64v-d857">https://doi.org/10.13026/v64v-d857</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Reyna, M. A., Josef, C. S., Jeter, R., Shashikumar, S. P., Westover, M. B., Nemati, S., Clifford, G. D., &amp; Sharma, A. (2020). Early prediction of sepsis from clinical data: The PhysioNet/Computing in Cardiology Challenge 2019. <em>Critical Care Medicine</em>, 48(2), 210&ndash;217.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Rudd, K. E., Johnson, S. C., Agesa, K. M., Shackelford, K. A., Tsoi, D., Kievlan, D. R., Colombara, D. V., Ikuta, K. S., Kissoon, N., Finfer, S., Fleischmann-Struzek, C., Machado, F. R., Reinhart, K. K., Rowan, K., Seymour, C. W., Watson, R. S., West, T. E., Marinho, F., Hay, S. I., &hellip; Naghavi, M. (2020). Global, regional, and national sepsis incidence and mortality, 1990&ndash;2017: Analysis for the Global Burden of Disease Study. <em>The Lancet</em>, 395(10219), 200&ndash;211. <a href="https://doi.org/10.1016/S0140-6736(19)32989-7">https://doi.org/10.1016/S0140-6736(19)32989-7</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Seymour, C. W., Gesten, F., Prescott, H. C., Friedrich, M. E., Iwashyna, T. J., Phillips, G. S., Lemeshow, S., Osborn, T., Terry, K. M., &amp; Levy, M. M. (2017). Time to treatment and mortality during mandated emergency care for sepsis. <em>New England Journal of Medicine</em>, 376(23), 2235&ndash;2244. <a href="https://doi.org/10.1056/NEJMoa1703058">https://doi.org/10.1056/NEJMoa1703058</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Singer, M., Deutschman, C. S., Seymour, C. W., Shankar-Hari, M., Annane, D., Bauer, M., Bellomo, R., Bernard, G. R., Chiche, J.-D., Coopersmith, C. M., Hotchkiss, R. S., Levy, M. M., Marshall, J. C., Martin, G. S., Opal, S. M., Rubenfeld, G. D., van der Poll, T., Vincent, J.-L., &amp; Angus, D. C. (2016). The third international consensus definitions for sepsis and septic shock (Sepsis-3). <em>JAMA</em>, 315(8), 801&ndash;810.</p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Wong, A., Otles, E., Donnelly, J. P., Krumm, A., McCullough, J., DeTroyer-Cooley, O., Pestrue, J., Phillips, M., Konye, J., Penoza, C., Ghous, M., &amp; Singh, K. (2021). External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients. <em>JAMA Internal Medicine</em>, 181(8), 1065&ndash;1070. <a href="https://doi.org/10.1001/jamainternmed.2021.2626">https://doi.org/10.1001/jamainternmed.2021.2626</a></p>
  <p style="font-size: 8.4pt; line-height: 1.4; padding-left: 18pt; text-indent: -18pt; margin: 0 0 4.5pt 0; text-align: left;">Yang, M., Liu, C., Wang, X., Li, Y., Gao, H., Liu, X., &amp; Li, J. (2020). An explainable artificial intelligence predictor for early detection of sepsis. <em>Critical Care Medicine</em>, 48(11), e1091&ndash;e1096.</p>
</div>

<h2 class="section-heading new-page" style="page-break-before: always; break-before: page; page-break-after: avoid; break-after: avoid;">Appendix A. Supplementary Figures, Detailed Tables, and Figure Provenance</h2>

This appendix collects the supplementary diagnostic figures referenced in Sections 5.3 and 7.1 (Figs. A1–A4), the full grouped permutation importance breakdown referenced in Section 7.4 (Table A1), the exploratory age-disparity mitigation table referenced in Section 7.5 (Table A2), and complete file-and-command provenance for every figure embedded in this report and committed to the repository (Table A3). Individual patient trajectory plots are excluded from version control in accordance with dataset licensing and governance rules (Section 10).

<figure class="report-figure" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0; padding: 6.5pt 8pt 5.5pt 8pt; border: 0.75pt solid #cbd5e1; border-radius: 5px; background: #ffffff;">
  <img src="../figures/01_cohort_prevalence.png" alt="Label prevalence and cohort size for Hospital A training split and Hospital B" style="display: block; width: 92%; height: auto; margin: 0 auto;" />
  <figcaption style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.9pt; line-height: 1.36; color: #334155; margin-top: 5.5pt; padding-top: 4.5pt; border-top: 0.5pt solid #e2e8f0; text-align: justify;">
    <strong style="color: #1b365d;">Fig. A1.</strong> Comparison of the Hospital A training split (11,183 stays) and Hospital B (20,000 stays), referenced in Section 5.3. (Left) Stay-level sepsis prevalence and hourly positive-label rate. (Right) Total ICU stays and septic stay counts.
  </figcaption>
</figure>

<figure class="report-figure" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0; padding: 6.5pt 8pt 5.5pt 8pt; border: 0.75pt solid #cbd5e1; border-radius: 5px; background: #ffffff;">
  <img src="../figures/04_missingness.png" alt="Missingness rates across all 34 time-varying variables at Hospitals A and B" style="display: block; max-height: 142mm; width: auto; max-width: 100%; margin: 0 auto;" />
  <figcaption style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.9pt; line-height: 1.36; color: #334155; margin-top: 5.5pt; padding-top: 4.5pt; border-top: 0.5pt solid #e2e8f0; text-align: justify;">
    <strong style="color: #1b365d;">Fig. A2.</strong> Percentage of hourly rows without a recorded measurement across all 34 time-varying vital-sign and laboratory variables in Hospital A (training split) and Hospital B, referenced in Section 5.3.
  </figcaption>
</figure>

<figure class="report-figure" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0; padding: 6.5pt 8pt 5.5pt 8pt; border: 0.75pt solid #cbd5e1; border-radius: 5px; background: #ffffff;">
  <img src="fig_confusion.png" alt="Hourly confusion matrices for the selected random forest and budgeted SIRS on Hospital A validation" style="display: block; width: 88%; height: auto; margin: 0 auto;" />
  <figcaption style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.9pt; line-height: 1.36; color: #334155; margin-top: 5.5pt; padding-top: 4.5pt; border-top: 0.5pt solid #e2e8f0; text-align: justify;">
    <strong style="color: #1b365d;">Fig. A3.</strong> Hourly confusion matrices on Hospital A validation (118,668 hours) for the selected random forest (left) and alert-budgeted SIRS (right), referenced in Section 7.1. Percentages are normalised within each actual class.
  </figcaption>
</figure>

<figure class="report-figure" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0; padding: 6.5pt 8pt 5.5pt 8pt; border: 0.75pt solid #cbd5e1; border-radius: 5px; background: #ffffff;">
  <img src="fig_loss_curves.png" alt="Training optimisation curves for logistic regression and gradient boosting on Hospital A training data" style="display: block; width: 92%; height: auto; margin: 0 auto;" />
  <figcaption style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.9pt; line-height: 1.36; color: #334155; margin-top: 5.5pt; padding-top: 4.5pt; border-top: 0.5pt solid #e2e8f0; text-align: justify;">
    <strong style="color: #1b365d;">Fig. A4.</strong> Training optimisation curves on Hospital A training data (435,449 hourly rows), referenced in Section 7.1. (Left) Penalised sum objective for <code>NumpyLogisticRegression</code> over the initial point (<em>&theta;</em> = 0) and 8 Newton updates. (Right) Mean weighted binary log-loss for <code>NumpyGradientBoosting</code> over 200 boosting iterations.
  </figcaption>
</figure>

<div class="table-wrap" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0;">
  <div class="table-caption" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.3pt; margin-bottom: 3.5pt;"><strong style="color: #1b365d;">Table A1.</strong> Grouped permutation importance on Hospital A validation (baseline AP 0.1224; constant-prior floor 0.0217; companion to Fig. 4, Section 7.4)</div>
  <table class="academic-table compact" style="width: 100%; border-collapse: collapse; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.3pt; border-top: 1.5pt solid #1b365d; border-bottom: 1.5pt solid #1b365d;">
    <thead>
      <tr style="background: #f1f5f9;">
        <th class="num" style="width: 6%; padding: 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Rank</th>
        <th class="txt" style="width: 17%; padding: 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Group</th>
        <th class="num" style="width: 9%; padding: 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Features</th>
        <th class="num" style="width: 15%; padding: 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">AP drop (SD)</th>
        <th class="num" style="width: 13%; padding: 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Drop / baseline AP</th>
        <th class="txt" style="width: 40%; padding: 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Clinical and operational interpretation</th>
      </tr>
    </thead>
    <tbody>
      <tr class="row-subhead" style="background: #e2e8f0; font-weight: 700; font-style: italic; color: #1b365d;">
        <td colspan="6" style="padding: 2.8pt 4.5pt;">By variable (top 10)</td>
      </tr>
      <tr>
        <td class="num">1</td>
        <td class="txt"><code>ICULOS</code></td>
        <td class="num">1</td>
        <td class="num nowrap">0.0729 (0.0004)</td>
        <td class="num">59.6%</td>
        <td class="txt">Hours since ICU admission; care-process timing signal</td>
      </tr>
      <tr>
        <td class="num">2</td>
        <td class="txt"><code>FiO2</code></td>
        <td class="num">8</td>
        <td class="num nowrap">0.0186 (0.0007)</td>
        <td class="num">15.2%</td>
        <td class="txt">Supplemental oxygen; missing in 97.7% of Hospital B hours</td>
      </tr>
      <tr>
        <td class="num">3</td>
        <td class="txt"><code>Lactate</code></td>
        <td class="num">8</td>
        <td class="num nowrap">0.0130 (0.0029)</td>
        <td class="num">10.6%</td>
        <td class="txt">Perfusion marker, frequently ordered upon sepsis suspicion</td>
      </tr>
      <tr>
        <td class="num">4</td>
        <td class="txt"><code>Calcium</code></td>
        <td class="num">8</td>
        <td class="num nowrap">0.0118 (0.0004)</td>
        <td class="num">9.6%</td>
        <td class="txt">Common derangement in critical illness; bundled in lab panels</td>
      </tr>
      <tr>
        <td class="num">5</td>
        <td class="txt"><code>Temp</code></td>
        <td class="num">8</td>
        <td class="num nowrap">0.0117 (0.0011)</td>
        <td class="num">9.5%</td>
        <td class="txt">Core physiological indicator of infection</td>
      </tr>
      <tr>
        <td class="num">6</td>
        <td class="txt"><code>Phosphate</code></td>
        <td class="num">8</td>
        <td class="num nowrap">0.0061 (0.0040)</td>
        <td class="num">5.0%</td>
        <td class="txt">Metabolic/renal assay drawn in sicker patients (high repeat variance)</td>
      </tr>
      <tr>
        <td class="num">7</td>
        <td class="txt"><code>Magnesium</code></td>
        <td class="num">8</td>
        <td class="num nowrap">0.0054 (0.0027)</td>
        <td class="num">4.4%</td>
        <td class="txt">Serum electrolyte linked to repeated laboratory monitoring</td>
      </tr>
      <tr>
        <td class="num">8</td>
        <td class="txt"><code>HR</code></td>
        <td class="num">8</td>
        <td class="num nowrap">0.0038 (0.0003)</td>
        <td class="num">3.1%</td>
        <td class="txt">Tachycardia; core inflammatory response</td>
      </tr>
      <tr>
        <td class="num">9</td>
        <td class="txt"><code>BUN</code></td>
        <td class="num">8</td>
        <td class="num nowrap">0.0034 (0.0010)</td>
        <td class="num">2.8%</td>
        <td class="txt">Blood urea nitrogen; renal dysfunction marker</td>
      </tr>
      <tr>
        <td class="num">10</td>
        <td class="txt"><code>Resp</code></td>
        <td class="num">8</td>
        <td class="num nowrap">0.0032 (0.0002)</td>
        <td class="num">2.6%</td>
        <td class="txt">Tachypnoea; missing twice as often at Hospital B</td>
      </tr>
      <tr class="row-subhead" style="background: #e2e8f0; font-weight: 700; font-style: italic; color: #1b365d;">
        <td colspan="6" style="padding: 2.8pt 4.5pt;">By feature kind</td>
      </tr>
      <tr>
        <td class="num">&mdash;</td>
        <td class="txt">Static and time fields</td>
        <td class="num">4</td>
        <td class="num nowrap">0.0735 (0.0006)</td>
        <td class="num">60.1%</td>
        <td class="txt">Dominated by <code>ICULOS</code></td>
      </tr>
      <tr>
        <td class="num">&mdash;</td>
        <td class="txt">Measured values</td>
        <td class="num">136</td>
        <td class="num nowrap">0.0496 (0.0015)</td>
        <td class="num">40.5%</td>
        <td class="txt">Carried-forward levels, 6 h means, SDs, and deltas</td>
      </tr>
      <tr>
        <td class="num">&mdash;</td>
        <td class="txt">Measurement pattern</td>
        <td class="num">136</td>
        <td class="num nowrap">0.0134 (0.0013)</td>
        <td class="num">10.9%</td>
        <td class="txt">Missingness flags, observation counts, and recency</td>
      </tr>
    </tbody>
  </table>
  <div class="table-note" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.5pt; color: #475569; margin-top: 3.5pt;">
    <em>Note.</em> Variable-level and kind-level drops are non-additive across correlated groups and overlap because each 8-feature variable group contains both measured-value and measurement-pattern columns.
  </div>
</div>

<div class="table-wrap" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0;">
  <div class="table-caption" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.3pt; margin-bottom: 3.5pt;"><strong style="color: #1b365d;">Table A2.</strong> Exploratory mitigation variants for the 80+ age band (calibrators and thresholds fitted on calibration split, evaluated on Hospital A validation; referenced in Section 7.5)</div>
  <table class="academic-table compact" style="width: 100%; border-collapse: collapse; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.45pt; border-top: 1.5pt solid #1b365d; border-bottom: 1.5pt solid #1b365d;">
    <thead>
      <tr style="background: #f1f5f9;">
        <th class="txt" style="width: 38%; padding: 4pt 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Variant (threshold)</th>
        <th class="num" style="width: 9%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">80+ AUROC</th>
        <th class="num" style="width: 9%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">80+ recall</th>
        <th class="num" style="width: 9%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">80+ utility</th>
        <th class="num" style="width: 9%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">80+ FA/day</th>
        <th class="num" style="width: 15%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Overall utility (FA/day)</th>
        <th class="num" style="width: 11%; padding: 4pt 3.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Max&ndash;min age utility gap</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="txt">Frozen baseline (single coarse threshold 0.050)</td>
        <td class="num">0.780</td>
        <td class="num">0.367</td>
        <td class="num">0.301</td>
        <td class="num">0.110</td>
        <td class="num nowrap">0.381 (0.147)</td>
        <td class="num">0.139</td>
      </tr>
      <tr>
        <td class="txt">M1A: separate 80+ threshold (0.043 / 0.050)</td>
        <td class="num">0.780</td>
        <td class="num">0.430</td>
        <td class="num">0.340</td>
        <td class="num">0.195</td>
        <td class="num nowrap">0.387 (0.159)</td>
        <td class="num">0.100</td>
      </tr>
      <tr>
        <td class="txt">M1B: per-age-band thresholds (0.051/0.049/0.047/0.043)</td>
        <td class="num">0.780</td>
        <td class="num">0.430</td>
        <td class="num">0.340</td>
        <td class="num">0.195</td>
        <td class="num nowrap">0.391 (0.174)</td>
        <td class="num">0.104</td>
      </tr>
      <tr>
        <td class="txt">M2: per-age-band Platt recalibration (0.048)</td>
        <td class="num">0.780</td>
        <td class="num">0.402</td>
        <td class="num">0.319</td>
        <td class="num">0.166</td>
        <td class="num nowrap">0.391 (0.176)&dagger;</td>
        <td class="num">0.124</td>
      </tr>
      <tr>
        <td class="txt">M3: 3&times; sample weight for 80+, retrained (0.047)</td>
        <td class="num">0.780</td>
        <td class="num">0.374</td>
        <td class="num">0.312</td>
        <td class="num">0.079</td>
        <td class="num nowrap">0.387 (0.168)</td>
        <td class="num">0.128</td>
      </tr>
      <tr>
        <td class="txt">M4: early-stay deltas + age &times; vital terms, retrained (0.048)</td>
        <td class="num">0.776</td>
        <td class="num">0.367</td>
        <td class="num">0.297</td>
        <td class="num">0.129</td>
        <td class="num nowrap">0.392 (0.178)</td>
        <td class="num">0.154</td>
      </tr>
    </tbody>
  </table>
  <div class="table-note" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.5pt; color: #475569; margin-top: 3.5pt;">
    <em>Note.</em> &dagger; Under <code>M2</code>, the &lt;&nbsp;45 group exceeded the alert budget at 0.261 FA/day, whereas under <code>M1B</code>, all four age bands remained below 0.20 FA/day (0.177, 0.157, 0.182, and 0.195). Because <code>M1A</code>&ndash;<code>M4</code> tuned thresholds on a 0.001 grid whereas the frozen baseline used the 0.01 grid, overall and 80+ alert-budget utilisation rose simultaneously (Section 7.5).
  </div>
</div>

<div class="table-wrap" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0;">
  <div class="table-caption" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.3pt; margin-bottom: 3.5pt;"><strong style="color: #1b365d;">Table A3.</strong> Embedded report figures and supplementary diagnostic plots</div>
  <table class="academic-table fixed-wrap" style="table-layout: fixed; width: 100%; border-collapse: collapse; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.35pt; border-top: 1.5pt solid #1b365d; border-bottom: 1.5pt solid #1b365d;">
    <thead>
      <tr style="background: #f1f5f9;">
        <th class="txt" style="width: 19%; padding: 4pt 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Plot</th>
        <th class="txt" style="width: 27%; padding: 4pt 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Description</th>
        <th class="txt" style="width: 36%; padding: 4pt 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Committed file</th>
        <th class="txt" style="width: 18%; padding: 4pt 3.5pt; text-align: left; border-bottom: 1pt solid #1b365d;">Generating command</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="txt">Pipeline diagram (Fig. 1)</td>
        <td class="txt">Development vs. frozen evaluation and serving workflow</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/final/pipeline.png</code></td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">scripts/generate_pipeline_diagram.py</code></td>
      </tr>
      <tr>
        <td class="txt">SIRS threshold trade-off (Fig. 2)</td>
        <td class="txt">SIRS precision&ndash;recall and 6 h cooldown FA/day (&ge;&nbsp;1 to 4)</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/figures/08_sirs_threshold_tradeoff.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">baseline</code></td>
      </tr>
      <tr>
        <td class="txt">Precision&ndash;recall curves (Fig. 3, left)</td>
        <td class="txt">Hourly validation PR curves with budgeted operating points</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/final/fig_pr_curves.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">model-report</code></td>
      </tr>
      <tr>
        <td class="txt">Calibration curves (Fig. 3, right)</td>
        <td class="txt">Post-Platt observed vs. predicted risk (Brier 0.0201)</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/results/fig_calibration.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">model-report</code></td>
      </tr>
      <tr>
        <td class="txt">Feature importance (Fig. 4)</td>
        <td class="txt">Grouped permutation AP drop (top 15 variables and feature kinds)</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/results/fig_feature_importance.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">model-report</code></td>
      </tr>
      <tr>
        <td class="txt">Cohort prevalence (Fig. A1)</td>
        <td class="txt">Label prevalence and stay counts (Hospital A train vs. B)</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/figures/01_cohort_prevalence.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">compare-hospitals</code></td>
      </tr>
      <tr>
        <td class="txt">Missingness shift (Fig. A2)</td>
        <td class="txt">Missingness across all 34 dynamic variables (A vs. B)</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/figures/04_missingness.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">compare-hospitals</code></td>
      </tr>
      <tr>
        <td class="txt">Confusion matrices (Fig. A3)</td>
        <td class="txt">Hourly validation confusion matrices (RF vs. budgeted SIRS)</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/final/fig_confusion.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">model-report</code></td>
      </tr>
      <tr>
        <td class="txt">Training curves (Fig. A4)</td>
        <td class="txt">LR Newton objective (8 updates) and GBDT log-loss (200 rounds)</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/final/fig_loss_curves.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">model-report</code></td>
      </tr>
      <tr>
        <td class="txt">Threshold trade-off (repo only)</td>
        <td class="txt">RF precision, recall, and F1 across thresholds (&tau; = 0.05 marked)</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/results/fig_threshold_tradeoff.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">model-report</code></td>
      </tr>
      <tr>
        <td class="txt">Tuning trials (repo only)</td>
        <td class="txt">3-fold CV AP across all LR (6), RF (7), and GBDT (7) configs</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/results/fig_tuning.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">model-report --tuning</code></td>
      </tr>
      <tr>
        <td class="txt">Vital-sign distributions (repo only)</td>
        <td class="txt"><code>HR</code>, <code>MAP</code>, <code>Temp</code>, and <code>Resp</code> distributions at Hospitals A and B</td>
        <td class="txt" style="overflow-wrap: anywhere;"><code style="font-size: 6.6pt; overflow-wrap: anywhere; word-break: break-word;">reports/figures/05_vital_signs.png</code></td>
        <td class="txt"><code style="font-size: 6.6pt;">compare-hospitals</code></td>
      </tr>
    </tbody>
  </table>
</div>

<h2 class="section-heading new-page" style="page-break-before: always; break-before: page; page-break-after: avoid; break-after: avoid;">Appendix B. Repository Provenance and Full Reproduction Commands</h2>

All source code and committed aggregate reports are hosted at <https://github.com/low1408/SUTD-PML-team2>. The canonical frozen evaluation reported in Sections 6 and 7 corresponds to AWS pipeline run `c25799fb` (MLflow model version 9, Git commit `9d43e6e8`), using Python 3.12 on Linux (8 vCPUs), `numpy 2.5.4`, `pandas 3.1.1`, `scikit-learn 1.7.2`, `scipy 1.18.1`, `matplotlib 3.11.2`, `joblib 1.6.0`, `pyarrow 24.0.0`, and global random seed 42. Raw dataset files come from PhysioNet/CinC Challenge 2019 v1.0.0 (<https://physionet.org/content/challenge-2019/1.0.0/>). Binary model weights (SHA-256 <code class="hash" style="font-size: 7.2pt; word-break: break-all;">09426145f04b096d515944f8d478b240e5ee95b7298ce116fa73847225b5c0b0</code>) are excluded from Git and deterministically reproducible from commit `9d43e6e8` using the steps below. An interactive walkthrough notebook (`notebooks/run_full_project.ipynb`) is also provided. By default, it runs a fast synthetic smoke test (`DATA_MODE="synthetic"`, 400 stays, scikit-learn models, 3 tuning trials, 100 bootstrap draws) and displays the committed AWS frozen release metrics for comparison.

Steps 1 to 3 below use Hospital A development splits exclusively. Step 4 executes only after model freezing and promotion.

```bash
# 1. Clone and install (check out 9d43e6e8 to reproduce the canonical 0.01 threshold grid;
#    HEAD uses the 0.001 fine grid over [0.000, 0.153])
git clone https://github.com/low1408/SUTD-PML-team2.git && cd SUTD-PML-team2
git checkout 9d43e6e8  # optional: exact canonical release grid
python -m pip install -e ".[checks,tracking,serve]"

# 2. Download full cohort (--limit 0), build Parquet, split BEFORE validate
python scripts/download_data.py --limit 0 --seed 42 --output data/physionet
python -m sepsis_warning prepare --data data/physionet --output data/physionet/combined.parquet
python -m sepsis_warning split --data data/physionet/combined.parquet \
    --output data/physionet/splits.csv --seed 42
python -m sepsis_warning validate --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv --output artifacts/data_checks

# 3. Exploration, SIRS baseline, tuning, training/selection, and validation report
python -m sepsis_warning compare-hospitals --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv --output artifacts/figures
python -m sepsis_warning baseline --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv --output artifacts/baseline \
    --figures artifacts/baseline/figures
python -m sepsis_warning tune --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv --output artifacts/tuning \
    --numpy-models-only --trials 6 --folds 3 --mlflow-uri sqlite:///artifacts/mlflow.db
python -m sepsis_warning train --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv --output artifacts/real \
    --models-config artifacts/tuning/tuned_models.toml --numpy-models-only \
    --mlflow-uri sqlite:///artifacts/mlflow.db --register-model
python -m sepsis_warning model-report --run artifacts/real --output artifacts/report_val \
    --tuning artifacts/tuning --bootstrap 200
```

```bash
# 4. After freezing and promotion only: single held-out test evaluation
python -m sepsis_warning promote --version 1 --reviewed-by <reviewer> \
    --mlflow-uri sqlite:///artifacts/mlflow.db --require-real-data
python -m sepsis_warning evaluate --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv --model-uri models:/sepsis-warning@production \
    --mlflow-uri sqlite:///artifacts/mlflow.db --output artifacts/evaluation
python -m sepsis_warning model-report --run artifacts/real --output artifacts/report_test \
    --tuning artifacts/tuning --evaluation artifacts/evaluation --bootstrap 200

# 5. Post-freeze ablations, offline drift replay, tests, Docker smoke test, and latency benchmark
python scripts/fit_hmm.py --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv --output artifacts/hmm/hmm_model.json
python scripts/h03_ablation.py --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv --hmm artifacts/hmm/hmm_model.json \
    --model logistic --output artifacts/h03_lr  # repeat for random_forest, gradient_boosting
python -m sepsis_warning train --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv --output artifacts/train_unweighted \
    --models-config reports/2026-12-04-numpy-unweighted-run/run/models_numpy_rf_gb_unweighted.toml \
    --numpy-models-only --importance-repeats 0
python scripts/age_bias_ablation.py --data data/physionet/combined.parquet \
    --splits data/physionet/splits.csv
python -m sepsis_warning monitor-setup --data data/physionet/combined.parquet \
    --model artifacts/real/model.joblib --output artifacts/monitoring/reference
python -m sepsis_warning monitor-replay --data data/physionet/combined.parquet \
    --model artifacts/real/model.joblib \
    --reference artifacts/monitoring/reference/monitoring_reference.json \
    --split external_test --after-freeze --output artifacts/monitoring/replay
MPLBACKEND=Agg python -m unittest discover -s tests -v
bash scripts/docker_smoke_test.sh
python scripts/latency.py --url http://127.0.0.1:8000 --output artifacts/latency.json

# 6. Regenerate pipeline architecture diagram (writes reports/final/pipeline.png)
python scripts/generate_pipeline_diagram.py
```

<h2 class="section-heading new-page" style="page-break-before: always; break-before: page; page-break-after: avoid; break-after: avoid;">Appendix C. Serving Latency Benchmark</h2>

Table C1 summarises synthetic HTTP latency measurements collected against the FastAPI scoring container allocated two vCPUs. Because these runs scored a lightweight synthetic demonstration model rather than the 100-tree NumPy random forest over 276 features, they measure web-service and serialisation overhead only and cannot be used to certify production throughput for the frozen model. Under single-client load, expanding payload length fourteen-fold from 24 hours to 336 hours added 8 ms to median latency (41 ms to 49 ms). Under eight concurrent clients on 336-hour stays, median latency rose to 564 ms (exceeding $8 \times 49\;\text{ms} = 392\;\text{ms}$) and aggregate throughput fell 26% (from 18.8 to 13.9 requests/s), reflecting single-worker request queueing and CPU contention on two vCPUs. Production deployment would require benchmarking the frozen random forest directly and scaling worker replicas horizontally.

<div class="table-wrap" style="page-break-inside: avoid; break-inside: avoid; margin: 7.5pt 0 9pt 0;">
  <div class="table-caption" style="font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 8.3pt; margin-bottom: 3.5pt;"><strong style="color: #1b365d;">Table C1.</strong> Serving latency (Docker, 2 vCPU, synthetic demonstration model, 200 requests per row)</div>
  <table class="academic-table" style="width: 100%; border-collapse: collapse; font-family: 'Open Sans', 'Noto Sans', sans-serif; font-size: 7.9pt; border-top: 1.5pt solid #1b365d; border-bottom: 1.5pt solid #1b365d;">
    <thead>
      <tr style="background: #f1f5f9;">
        <th class="num" style="padding: 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Stay length (h)</th>
        <th class="num" style="padding: 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Concurrent clients</th>
        <th class="num" style="padding: 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">p50 (ms)</th>
        <th class="num" style="padding: 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">p95 (ms)</th>
        <th class="num" style="padding: 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">p99 (ms)</th>
        <th class="num" style="padding: 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Throughput (req/s)</th>
        <th class="num" style="padding: 4.5pt; text-align: center; border-bottom: 1pt solid #1b365d;">Failures</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td class="num">24</td>
        <td class="num">1</td>
        <td class="num">41</td>
        <td class="num">67</td>
        <td class="num">116</td>
        <td class="num">21.7</td>
        <td class="num">0</td>
      </tr>
      <tr>
        <td class="num">72</td>
        <td class="num">1</td>
        <td class="num">41</td>
        <td class="num">72</td>
        <td class="num">121</td>
        <td class="num">21.7</td>
        <td class="num">0</td>
      </tr>
      <tr>
        <td class="num">336</td>
        <td class="num">1</td>
        <td class="num">49</td>
        <td class="num">75</td>
        <td class="num">121</td>
        <td class="num">18.8</td>
        <td class="num">0</td>
      </tr>
      <tr>
        <td class="num">336</td>
        <td class="num">8</td>
        <td class="num">564</td>
        <td class="num">680</td>
        <td class="num">941</td>
        <td class="num">13.9</td>
        <td class="num">0</td>
      </tr>
    </tbody>
  </table>
</div>
