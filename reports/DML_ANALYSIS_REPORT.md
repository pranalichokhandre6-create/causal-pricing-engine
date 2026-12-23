
# Double Machine Learning (DML) Analysis Report

> **Corrective Action Update (21 December 2026 - AUD-05):**
> Sections 1-13 preserve the original partially linear
> regression (PLR) analysis and its historical results.
> Section 14 documents the newly implemented cross-fitted
> doubly robust ATT estimator.
>
> Original PLR estimates, common-support sensitivity
> results and bootstrap intervals must not be interpreted
> as ATT-specific estimates or inference.

## 1. Objective

The objective of this analysis is to estimate the impact of an algorithmic pricing intervention on product revenue and units sold in a simulated Indian multi-marketplace e-commerce environment.

Double Machine Learning (DML) is used to estimate treatment effects while adjusting for observed product-level characteristics.

## 2. Dataset

The analysis uses the product-level dataset generated from the synthetic e-commerce marketplace panel.

Dataset configuration:

- Total products: 100
- Treated products: 20
- Control products: 80
- Treatment marketplace: Flipkart
- Pre-treatment period: Day 1–239
- Post-treatment period: Day 240–365
- Data type: Synthetic / Simulated

Each row represents one product.

The treatment variable is binary:

- 1 = Product received the pricing intervention.
- 0 = Product did not receive the pricing intervention.

## 3. Treatment and Outcomes

The intervention applies a 10% price reduction to treated products on the Flipkart marketplace from Day 240.

Two outcome variables are analysed:

1. Revenue Change:
   Difference between average post-treatment revenue and average pre-treatment revenue.

2. Units Sold Change:
   Difference between average post-treatment units sold and average pre-treatment units sold.

The original PLR analysis estimates an adjusted
treatment-effect coefficient for these product-level changes.

This coefficient is not explicitly an ATT-specific estimand.

## 4. Covariates

The following observed characteristics are used as model features:

- Base price
- Base demand
- Pre-treatment average price
- Pre-treatment average units sold
- Pre-treatment average revenue
- Product category

Post-treatment variables are excluded from the feature set to reduce the risk of controlling for treatment-affected variables.

## 5. Original PLR DML Methodology

The implementation uses an orthogonalized Double Machine Learning estimation approach.

The methodology consists of:

1. Estimating the outcome model to predict the outcome using observed covariates.
2. Estimating the propensity model to predict treatment assignment.
3. Using five-fold stratified cross-fitting to generate out-of-fold predictions.
4. Calculating residuals for the treatment and outcome variables.
5. Estimating the treatment effect using the residualized variables.

The nuisance models are:

- Outcome model: Ridge Regression with alpha = 10.
- Propensity model: Logistic Regression with C = 0.1.
- Cross-validation: 5-fold StratifiedKFold.
- Propensity score clipping: 0.01 to 0.99.

The orthogonalized treatment effect is calculated as:

\[
\hat{\theta} =
\frac{\sum_i (T_i-\hat{e}(X_i))(Y_i-\hat{m}(X_i))}
{\sum_i (T_i-\hat{e}(X_i))^2}
\]

Where:

- T represents treatment assignment.
- Y represents the outcome.
- e(X) represents the estimated propensity score.
- m(X) represents the predicted outcome.

## 6. Initial DML Results

The initial cross-fitted DML model produced the following estimates:

| Outcome | Estimated Effect |
|---|---:|
| Revenue Change | 33,289.64 |
| Units Sold Change | 24.32 |

These are exploratory adjusted treatment-effect estimates.

## 7. Propensity Score Diagnostics

The propensity score analysis evaluated treatment and control group overlap.

| Group | Products | Mean Propensity |
|---|---:|---:|
| Control | 80 | 0.1676 |
| Treated | 20 | 0.3297 |

Common support range:

0.1046 to 0.5008

Products within common support:

- Control products: 52
- Treated products: 16
- Total: 68

The results indicate partial overlap between treatment and control groups. Four treated products and 28 control products fall outside the identified common-support interval.

## 8. Common-Support Sensitivity Analysis

DML estimation was repeated using the common-support sample.

| Outcome | Full Sample | Common Support |
|---|---:|---:|
| Revenue Change | 33,289.64 | 33,334.95 |
| Units Sold Change | 24.32 | 24.13 |

Percentage differences:

- Revenue effect: 0.14%
- Units sold effect: -0.81%

The estimates remain numerically stable after restricting the sample to the common-support region.

This stability does not eliminate potential selection bias.

## 9. Original PLR Bootstrap Inference

A stratified product-level bootstrap procedure was used to assess the variability of DML estimates.

Configuration:

- Bootstrap iterations: 300
- Treated products sampled per iteration: 20
- Control products sampled per iteration: 80
- Cross-fitting folds: 5
- Random seed: 42
- Successful iterations: 300
- Failed iterations: 0

Sampling was performed separately within treatment and control groups.

Repeated copies of the same original product were kept in the same cross-fitting group to avoid product-level leakage between training and testing folds.

## 10. Historical PLR Bootstrap Results

> **Corrective Action Update (21 December 2026 - AUD-07):**
> The original-sample bootstrap baseline values below
> belong to the historical estimation implementation.
> They have subsequently been corrected to match the
> original main PLR estimates.
>
> The bootstrap means, standard errors, confidence intervals
> and iteration counts remain unchanged.
> Refer to Section 15 for the current corrected results.

### Revenue Change

| Metric | Value |
|---|---:|
| Original DML Effect | 33,829.39 |
| Bootstrap Mean | 34,316.87 |
| Bootstrap Standard Error | 5,701.58 |
| 95% CI Lower Bound | 23,381.03 |
| 95% CI Upper Bound | 45,838.07 |
| Valid Iterations | 300 |

### Units Sold Change

| Metric | Value |
|---|---:|
| Original DML Effect | 24.4947 |
| Bootstrap Mean | 24.8402 |
| Bootstrap Standard Error | 1.5969 |
| 95% CI Lower Bound | 21.5153 |
| 95% CI Upper Bound | 27.7644 |
| Valid Iterations | 300 |

Both bootstrap confidence intervals exclude zero, indicating positive estimated effects under the implemented model and resampling procedure.

These intervals quantify sampling variability under the specified bootstrap design. They do not account for all sources of uncertainty, including unobserved confounding and model misspecification.

## 11. Interpretation

The DML analysis produces positive estimated treatment effects for both revenue change and units sold change.

The common-support analysis shows that the estimates are numerically stable after excluding products outside the overlap region.

The bootstrap analysis further indicates that the estimated effects remain positive across the resampled datasets.

However, treatment and control products have observable baseline differences. Treatment assignment follows a covariate-dependent
weighted random assignment mechanism, and the dataset is simulated.

Therefore, the estimates should be interpreted as model-based exploratory causal estimates within the simulated environment rather than verified real-world marketplace effects.

## 12. Limitations

The analysis has the following limitations:

1. The dataset is synthetic and does not represent actual marketplace transactions.
2. Treatment assignment is covariate-dependent and does not follow uniform random allocation.
3. Baseline differences exist between treated and control products.
4. Common support is incomplete.
5. The sample contains only 100 products.
6. Bootstrap confidence intervals do not eliminate unobserved confounding.
7. The estimates depend on the selected nuisance models and covariates.
8. The bootstrap procedure does not capture every possible source of model uncertainty.
9. Revenue represents gross sales value, not profit.

## 13. Historical PLR Conclusion

The Double Machine Learning analysis estimates positive changes in revenue and units sold following the simulated pricing intervention.

The estimated effects are approximately 33,829.39 revenue units and 24.49 additional units sold per product.

Common-support sensitivity analysis and product-level bootstrap inference provide additional evidence of numerical stability.

The results demonstrate the application of Double Machine Learning in a simulated multi-marketplace pricing environment.

Further interpretation should consider the covariate-dependent
treatment assignment, baseline imbalance, incomplete common support
and synthetic nature of the dataset.

## 14. ATT-Specific Doubly Robust DML Estimation

**Corrective action:** AUD-05

**Technical validation date:** 20 December 2026

**Documentation update:** 21 December 2026

### 14.1 Objective and Estimand

The new estimator explicitly targets the average treatment
effect on the treated (ATT) for directly treated Flipkart products.

ATT is defined as:

\[
ATT = E[Y(1)-Y(0)\mid T=1]
\]

The implementation uses changes in average daily realized
revenue and average daily units sold as its outcome variables.

The original PLR estimator is retained as a separate
analytical baseline.

### 14.2 Analysis Configuration

| Parameter | Configuration |
|---|---|
| Marketplace | Flipkart |
| Products | 100 |
| Treated products | 20 |
| Control products | 80 |
| Intervention | 10% price reduction |
| Pre-treatment days | 1-239 |
| Post-treatment days | 240-365 |
| Cross-fitting folds | 5 |
| Random seed | 42 |
| Outcome model | Ridge regression, alpha = 10 |
| Propensity model | Logistic regression, C = 0.1 |
| Propensity clipping | 0.01 to 0.99 |

Only baseline and pre-treatment covariates are used.

The untreated outcome model is trained using control
observations within each training fold.

The propensity model is trained using both treatment
groups within each training fold.

Preprocessing is fitted using the corresponding training
data to prevent leakage into held-out observations.

Every product receives out-of-fold predictions.

### 14.3 Doubly Robust ATT Score

The implemented estimator is:

\[
\widehat{ATT} =
\frac{
\sum_i
\left[
T_i-(1-T_i)\frac{\hat e(X_i)}{1-\hat e(X_i)}
\right]
\left[
\Delta Y_i-\hat g_0(X_i)
\right]
}{
\sum_i T_i
}
\]

Where:

- T is the binary treatment indicator.
- Delta Y is the change in average daily outcome.
- e(X) is the estimated treatment propensity.
- g0(X) is the estimated untreated outcome change.

The denominator is the observed treated sample size.

Control observations receive inverse-odds weights.

Control-weight normalization is used for balance diagnostics,
not for the primary ATT point estimate.

Doubly robust estimation does not remove the need for
valid causal identification assumptions.

### 14.4 ATT Estimation Results

| Outcome | Estimated ATT | Standard error | Lower 95% bound | Upper 95% bound |
|---|---:|---:|---:|---:|
| Daily revenue per treated product (INR) | 32,208.22 | 4,636.22 | 23,121.22 | 41,295.22 |
| Daily units sold per treated product | 24.95 | 1.39 | 22.22 | 27.68 |

The intervals are exploratory influence-function-based
normal-approximation intervals.

They are not ATT-specific bootstrap confidence intervals.

### 14.5 Comparison with Original PLR Estimates

| Outcome | Original PLR | New ATT | ATT minus PLR |
|---|---:|---:|---:|
| Daily revenue change (INR) | 33,289.64 | 32,208.22 | -1,081.42 |
| Daily units sold change | 24.32 | 24.95 | 0.63 |

The estimators may target different causal quantities.

Their numerical differences are descriptive comparisons,
not measures of estimation error.

The historical bootstrap baseline differed from the
original PLR point estimator. This original-sample
cross-fitting inconsistency was corrected and technically
validated under AUD-07 on 21 December 2026.

Refer to Section 15 for the corrected PLR bootstrap results.

### 14.6 Propensity and Weight Diagnostics

| Diagnostic | Value |
|---|---:|
| Minimum out-of-fold propensity | 0.032162 |
| Maximum out-of-fold propensity | 0.531510 |
| Mean out-of-fold propensity | 0.198823 |
| Clipped propensity scores | 0 |
| Sum of control weights | 18.667987 |
| Maximum control weight | 0.941404 |
| Effective control sample size | 46.38 |
| Empirical common-support lower bound | 0.099019 |
| Empirical common-support upper bound | 0.484909 |
| Treated products within support | 16/20 |
| Control products within support | 57/80 |

No products were excluded from the primary ATT estimator.

Four treated products remain outside the empirical
common-support interval, creating extrapolation concerns.

### 14.7 Covariate Balance

| Covariate | Original SMD | Weighted SMD |
|---|---:|---:|
| Base price | -0.7518 | -0.3014 |
| Base demand | 0.9440 | 0.3135 |
| Pre-treatment average price | -0.7526 | -0.3021 |
| Pre-treatment average units sold | 0.9485 | 0.3225 |
| Pre-treatment average revenue | -0.1392 | -0.1177 |

All five continuous covariates show improved absolute
standardized mean differences after weighting.

However, none of the five covariates satisfies the
absolute SMD threshold of 0.1 after weighting.

Residual baseline imbalance therefore remains an
important research limitation.

### 14.8 Technical Validation

| Validation component | Result |
|---|---|
| Controlled ATT estimator tests | 10/10 passed |
| Independent ATT score reconstruction | 2/2 passed |
| Product-outcome diagnostic records | 200/200 validated |
| Product fold assignments | 100/100 verified |
| Propensity prediction replay | 100/100 matched |
| Untreated outcome prediction replay | 200/200 matched |
| Pipeline execution | 18/18 successful |
| Pipeline exit code | 0 |
| Total processed CSV validation | 27/27 |
| Existing processed CSV validation | 25/25 |
| New ATT CSV validation | 2/2 |
| Raw datasets unchanged | 3/3 |
| Dashboard runtime exceptions | 0 |
| Dashboard smoke test | PASS |

### 14.9 Implementation and Output Files

- `dml/dml_att_model.py`
- `data/processed/dml_att_results.csv`
- `data/processed/dml_att_diagnostics.csv`

The results file contains two outcome-level records.

The diagnostics file contains 200 product-outcome records
with cross-fitted predictions and ATT score components.

The ATT model is integrated into the automated analysis
pipeline and Streamlit research dashboard.

### 14.10 Research Limitations

The ATT estimates remain conditional on:

1. Conditional parallel trends for untreated outcome changes.
2. Valid treatment definition and appropriate interference assumptions.
3. No anticipation of treatment.
4. Sufficient propensity overlap.
5. Adequate nuisance model estimation.

Additional limitations include the small treated sample,
residual covariate imbalance and exploratory uncertainty
quantification.

The existing bootstrap analysis cannot be reused as
ATT-specific inference.

The simulation's expected-revenue ground truth is not
an inventory-constrained realized-revenue ATT benchmark.

### 14.11 Updated Conclusion

The new estimator explicitly targets the ATT for treated
Flipkart products and produces positive estimated effects
for realized revenue and units sold.

AUD-05 is technically resolved through implementation
and validation of the explicit ATT estimator.

This does not independently establish causal identification
or demonstrate real-world marketplace effectiveness.

Refer to [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for complete corrective action and validation evidence.

## 15. Shared PLR Estimation and Bootstrap Consistency

**Corrective action:** AUD-07

**Correction and validation date:** 21 December 2026

### 15.1 Original Implementation Issue

The original main PLR estimator used StratifiedKFold,
while the original bootstrap estimator used
StratifiedGroupKFold for both the original sample
and bootstrap resamples.

The different cross-fitting assignments resulted in
inconsistent original-sample point estimates.

### 15.2 Shared Estimator Implementation

The corrected scripts use the shared estimation module:

`dml/dml_plr_core.py`

The shared implementation centralizes preprocessing,
nuisance models, cross-fitting, propensity clipping
and residualized PLR estimation.

Unique-product samples use StratifiedKFold.

Samples containing repeated product identifiers use
StratifiedGroupKFold to prevent repeated-product
leakage between training and testing folds.

Both original-sample estimation procedures now use
the same shared PLR estimation path.

### 15.3 Corrected Original-Sample Estimates

| Outcome | Historical bootstrap baseline | Corrected bootstrap baseline | Original main PLR |
|---|---:|---:|---:|
| Daily revenue change (INR) | 33,829.39 | 33,289.64 | 33,289.64 |
| Daily units sold change | 24.4947 | 24.3224 | 24.3224 |

The corrected bootstrap baseline estimates exactly
match the original main PLR estimates.

The original main PLR output remains byte identical.

### 15.4 Current PLR Bootstrap Results

| Outcome | Original effect | Bootstrap mean | Bootstrap SE | Lower 95% bound | Upper 95% bound |
|---|---:|---:|---:|---:|---:|
| Revenue change | 33,289.64 | 34,316.87 | 5,701.58 | 23,381.03 | 45,838.07 |
| Units sold change | 24.3224 | 24.8402 | 1.5969 | 21.5153 | 27.7644 |

Both outcomes retain 300 valid bootstrap iterations
and zero failed iterations in the validated run.

Only the original_effect values were corrected.

The existing bootstrap distribution summary
statistics remain unchanged.

### 15.5 Technical Validation

| Validation | Result |
|---|---|
| Controlled shared estimator tests | 12/12 passed |
| Original main PLR numerical preservation | PASS |
| Main and bootstrap baseline consistency | 2/2 exact matches |
| Maximum baseline difference | 0 |
| Repeated-product leakage in tested folds | 0 |
| Full pipeline execution | 18/18 successful |
| Full pipeline execution time | 129.50 seconds |
| Processed CSV validation | 27/27 |
| Byte-identical CSV files | 19 |
| Numerically equivalent CSV files | 7 |
| Intentionally corrected CSV files | 1 |
| ATT output preservation | 2/2 byte identical |
| Raw datasets preserved | 3/3 |
| Dashboard smoke test | PASS |
| Corrected dashboard bootstrap table | PASS |

### 15.6 Interpretation and Remaining Limitations

The corrected bootstrap baseline resolves the
documented original-sample estimation inconsistency.

The original PLR estimator and ATT-specific estimator
remain separate analytical methods.

The ATT estimates and exploratory normal-approximation
intervals remain unchanged.

Existing PLR bootstrap intervals must not be interpreted
as ATT-specific bootstrap inference.

At the conclusion of AUD-07, individual bootstrap
estimates had not yet been exported. Aggregate statistic
preservation alone did not establish individual-draw
reproducibility. Individual estimate export was subsequently
implemented and validated under AUD-15.

Detailed bootstrap failure reporting and completion
validation were subsequently corrected under AUD-08.
Individual estimate export was subsequently resolved under AUD-15.

Refer to Section 16 for the latest bootstrap execution
validation and result-publication safeguards.

The correction does not independently establish
causal identification or the validity of every
bootstrap uncertainty assumption.

Refer to [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for complete AUD-07 implementation and validation evidence.

## 16. Bootstrap Failure Handling and Execution Validation

**Corrective action:** AUD-08

**Correction and validation date:** 21 December 2026

### 16.1 Implementation Improvements

The previous bootstrap implementation suppressed
detailed iteration exception information and could
save incomplete outcome results.

The corrected implementation records failed iteration
details, validates input and output data, rejects
non-finite estimates and enforces strict completion.

For the current reference analysis, each outcome must
complete all 300 requested bootstrap iterations
successfully before new results are published.

Validated numerical outputs are published using
atomic file replacement.

Failed executions return a non-zero exit status
and retain previously validated results when
failure occurs before publication.

### 16.2 Structured Execution Report

The execution report is generated at:

`data/processed/dml_bootstrap_run_report.json`

The report contains UTC timestamps, execution status,
estimator information, per-outcome iteration accounting,
failure records, fatal error details and result
publication status.

The validated reference run recorded:

| Outcome | Attempted | Successful | Failed |
|---|---:|---:|---:|
| Revenue change | 300 | 300 | 0 |
| Units sold change | 300 | 300 | 0 |

The execution status was SUCCESS.

The result publication status was true.

### 16.3 Numerical Result Preservation

The existing PLR bootstrap result CSV remained
byte identical after the correction.

| Outcome | Original effect | Bootstrap mean | Bootstrap SE | 95% interval |
|---|---:|---:|---:|---|
| Revenue change | 33,289.64 | 34,316.87 | 5,701.58 | 23,381.03 to 45,838.07 |
| Units sold change | 24.3224 | 24.8402 | 1.5969 | 21.5153 to 27.7644 |

The main PLR and ATT-specific estimates remained
unchanged.

### 16.4 Technical Validation

| Validation | Result |
|---|---|
| Controlled failure-injection tests | 13/13 passed |
| Actual bootstrap estimates | 600/600 successful |
| Failed bootstrap estimates | 0 |
| Targeted execution time | 72.17 seconds |
| Full pipeline execution | 18/18 successful |
| Full pipeline execution time | 103.85 seconds |
| Pipeline exit code | 0 |
| Existing CSV validation | 27/27 |
| Byte-identical CSV files | 20 |
| Numerically equivalent CSV files | 7 |
| New JSON report validation | PASS |
| Dashboard compatibility | PASS |

### 16.5 Remaining Limitations

The strict completion policy is a technical
quality-control requirement for this project.

It does not independently establish the statistical
validity of the bootstrap design.

Existing PLR bootstrap intervals must not be treated
as ATT-specific bootstrap intervals.

Individual successful bootstrap estimates were not
exported at the conclusion of AUD-08. This limitation
was subsequently addressed under AUD-15. See Section 17.

The JSON report represents the latest execution
snapshot rather than a historical execution archive.

The existing dashboard may continue displaying
previous validated CSV results after a failed run.
Users should inspect the latest JSON execution status.

Abrupt termination, concurrent execution and
multi-file transactional guarantees were not
comprehensively validated.

AUD-08 is technically resolved with respect to
the documented exception logging and incomplete
result validation issues.

Refer to [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for complete validation and failure-injection evidence.

## 17. Individual Bootstrap Estimate Export

**Corrective action:** AUD-15

**Correction and validation date:** 22 December 2026

### 17.1 Implementation

The existing PLR bootstrap procedure now exports individual
successful estimates to:

`data/processed/dml_bootstrap_individual_estimates.csv`

The CSV contains 600 records and five columns:

- iteration
- outcome
- random_seed
- estimated_effect
- status

Each outcome has 300 successful bootstrap estimates.
The original sampling procedure and PLR estimator are
preserved.

### 17.2 Independent Summary Reconstruction

| Outcome | Mean | Standard error | 95% lower | 95% upper |
|---|---:|---:|---:|---:|
| Revenue change | 34,316.867104 | 5,701.584302 | 23,381.028733 | 45,838.074357 |
| Units sold change | 24.840212 | 1.596911 | 21.515330 | 27.764400 |

All eight reconstructed statistics matched the published
bootstrap summary under rtol=1e-12 and atol=1e-9.

### 17.3 Execution Safety and Validation

| Validation | Result |
|---|---|
| Controlled validation tests | 15/15 passed |
| Targeted execution time | 115.06 seconds |
| Actual individual estimates | 600/600 |
| Failed bootstrap estimates | 0 |
| Full pipeline execution | 18/18 successful |
| Full pipeline execution time | 161.45 seconds |
| Existing processed CSV validation | 27/27 |
| Total processed CSV validation | 28/28 |
| Original bootstrap summary | Byte identical |
| Targeted vs full pipeline bootstrap CSVs | 2/2 byte identical |
| ATT outputs preserved | 2/2 |
| JSON execution report | VALIDATED |
| Dashboard compatibility | PASS |

The JSON execution report now includes individual
export publication status, record count, rollback
failure status and previous individual output existence.

Both numerical outputs are staged and validated before
publication. Handled publication failures trigger rollback
attempts. Multi-file transactional guarantees are not
established.

### 17.4 Interpretation and Limitations

The individual estimates represent the existing PLR
bootstrap procedure, not ATT-specific bootstrap inference.

The export improves reproducibility of the aggregate
distribution statistics. It does not independently
validate the bootstrap design or establish causal
identification.

Complete bootstrap sample membership, immutable run
history, dashboard freshness indicators and comprehensive
interruption recovery remain possible future improvements.

AUD-15 is technically resolved and validated.

Refer to the [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for complete implementation and validation evidence.

## 18. Common-Support Difference Reporting Correction

**Corrective action:** AUD-09

**Correction and validation date:** 22 December 2026

### 18.1 Implementation

The common-support sensitivity analysis previously
stored signed differences in the absolute_difference
column.

The corrected implementation stores the absolute
magnitude of the difference while preserving
signed percentage differences.

The percentage calculation retains the existing
denominator threshold of 1e-10.

This reporting correction does not modify nuisance
models, cross-fitting, propensity scores, sample
selection or treatment-effect estimates.

### 18.2 Corrected Results

| Outcome | Full-sample PLR | Common-support PLR | Absolute difference | Signed percentage difference |
|---|---:|---:|---:|---:|
| Revenue change | 33289.635950 | 33334.948934 | 45.312984 | +0.136117% |
| Units sold change | 24.322370 | 24.124986 | 0.197384 | -0.811533% |

The full-sample analysis contains 100 products.
The common-support analysis retains 68 products,
including 16 treated and 52 control products.

Exactly one numerical cell was intentionally corrected.

The original negative difference of -0.197384
for units sold now has a correctly reported
absolute magnitude of 0.197384.

The negative signed percentage remains unchanged.

### 18.3 Validation Evidence

| Validation component | Result |
|---|---|
| Controlled tests | 6/6 passed |
| Targeted execution | PASS |
| Full pipeline execution | 18/18 successful |
| Targeted vs full pipeline output | Byte identical |
| Total processed CSV validation | 28/28 |
| Existing PLR point estimates | Preserved |
| ATT outputs | 2/2 byte identical |
| Individual bootstrap estimates | 600/600 preserved |
| Dashboard corrected table | PASS |
| Dashboard runtime exceptions | 0 |

### 18.4 Interpretation and Limitations

The absolute difference describes the magnitude
of sensitivity to common-support restriction.

The signed percentage difference describes the
direction and relative magnitude of the change.

These comparisons concern the PLR estimator.
They should not be interpreted as ATT-specific
sensitivity results or independent estimation errors.

The correction does not improve empirical overlap
or eliminate remaining covariate imbalance.

AUD-09 is technically resolved and validated.

Refer to the [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for complete validation evidence.

## Balance and Common-Support Sensitivity Assessment

**Assessment date:** 22 December 2026

Additional diagnostics were implemented for AUD-13 and AUD-14.

Four weighting approaches were evaluated across the full
sample and ATT empirical common-support sample.

Minimum-dispersion balancing achieves absolute SMD within
0.1 for all five measured continuous covariates and exact
category balance within numerical tolerance.

The full-sample effective control sample size is 33.596293,
compared with 46.379087 under existing ATT propensity weighting.

The restricted-sample minimum-dispersion effective control
sample size is 44.086907.

The restricted sample contains 16 treated and 57 control
products and therefore differs from the full ATT population.

Alternative weighted change contrasts remain exploratory.

Existing doubly robust ATT, PLR, SCM and bootstrap numerical
results are preserved.

All 21 new balance and overlap tests and all 89 cumulative
regression tests passed.

AUD-13 and AUD-14 remain formally open with documented and
validated methodological mitigations.

Refer to Section 21 of PIPELINE_CORRECTIVE_ACTION_REPORT.md
for complete validation evidence.

## Extension: Explicit ATE and CATE Analysis

On 23 December 2026, a separate cross-fitted AIPW estimator
was implemented for ATE and category-level CATE.

The overall revenue ATE is INR 21,471.52 per product per day,
with an exploratory interval of INR 13,060.02 to 29,883.02.

The units-sold ATE is 19.40 units per product per day,
with an exploratory interval of 17.42 to 21.39.

Each category contains 20 products, including four treated products.
Category estimates should not be interpreted as confirmed
differences in causal effects without appropriate heterogeneity
and uncertainty assessment.

Previous PLR, ATT and bootstrap estimators remain unchanged.

Detailed estimates, nuisance prediction diagnostics and
direct DoWhy assessments are documented in the
[ATE and CATE Analysis Report](ATE_CATE_ANALYSIS_REPORT.md).
