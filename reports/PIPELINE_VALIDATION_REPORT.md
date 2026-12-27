# PIPELINE VALIDATION REPORT

## Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Prepared by:** Team Leader\
**Task:** Task 2 – Preprocessing and Pipeline Validation\
**Audit Date:** 18 December 2026\
**Review Type:** Internal Technical Self-Review\
**Repository Branch:** main\
**Baseline Commit:** 63341d8\
**Audit Status:** PASS WITH TECHNICAL AND METHODOLOGICAL LIMITATIONS

---

## 1. Objective

The objective of this pipeline validation is to evaluate the correctness, execution reliability, numerical consistency, and reproducibility of the existing Causal Inference and Synthetic Control Engine for Algorithmic Pricing.

The validation covers:

- Synthetic data generation configuration and implementation.
- Data preprocessing and product-level aggregation.
- Synthetic Control Method (SCM) implementation.
- Double Machine Learning (DML) implementation.
- Automated analysis pipeline execution.
- Generated output structure and mathematical consistency.
- Numerical reproducibility of regenerated outputs.
- Identification of technical and methodological limitations.
- Recommendations for further system improvement.

The review evaluates the existing implementation without rebuilding the system or modifying the underlying research dataset.

This report represents an internal technical self-review conducted by the team leader and does not constitute an independent external audit.

---

## 2. Environment Details

### 2.1 Development Environment

| Component | Details |
|---|---|
| Operating System | Windows |
| Development Environment | Visual Studio Code |
| Terminal | Git Bash |
| Programming Language | Python |
| Python Version | 3.12.10 |
| Virtual Environment | .venv |
| Version Control | Git |
| Repository Branch | main |
| Baseline Commit | 63341d8 |
| Dashboard Framework | Streamlit |
| Dataset Type | Synthetic Indian E-Commerce Marketplace Dataset |

### 2.2 Python Dependencies

The following major dependencies were available in the project environment:

| Library | Verified Version or Status |
|---|---|
| NumPy | 2.4.6 |
| Pandas | 3.1.2 |
| Scikit-learn | 1.9.1 |
| DoWhy | 0.14 |
| Streamlit | 1.68.0 |
| SciPy | Import verified |
| Statsmodels | Import verified |
| EconML | Import verified |
| Plotly | Import verified |

### 2.3 Environment Verification Commands

```bash
source .venv/Scripts/activate
python --version
git status --short
git log -1 --oneline
```

The analysis pipeline was executed using the Python interpreter associated with the project virtual environment.

**Environment Validation Status: PASS**

---

## 3. Data Generation Code Review

### 3.1 Files Reviewed

- data_generation/generation_config.json
- data_generation/product_generator.py
- data_generation/daily_panel_generator.py

### 3.2 Dataset Configuration

| Parameter | Configuration |
|---|---|
| Total products | 100 |
| Marketplaces | 4 |
| Product categories | 5 |
| Products per category | 20 |
| Observation period | 365 days |
| Start date | 1 January 2025 |
| End date | 31 December 2025 |
| Expected panel observations | 146,000 |
| Random seed | 42 |
| Treated marketplace | Flipkart |
| Treated products | 20 |
| Control products | 80 |
| Treated products per category | 4 |
| Control products per category | 16 |
| Intervention day | 240 |
| Intervention date | 28 August 2025 |
| Price reduction | 10% |
| Price elasticity | 1.5 |
| Simulated spillover demand reduction | 5% |
| Demand distribution | Poisson |

The four marketplaces are Amazon India, Flipkart, Meesho, and Myntra.

The five product categories are Electronics, Fashion, Home & Kitchen, Beauty & Personal Care, and Grocery & Daily Essentials.

### 3.3 Product Generation Review

The product generator creates product identifiers, category assignments, base prices, base demand, price elasticity, and treatment assignments.

Treatment assignment is performed using category-stratified weighted sampling without replacement.

The selection weights depend on base demand and base price. Therefore, treatment assignment is covariate-dependent and should not be interpreted as completely randomized assignment.

The configured treatment and control allocation is consistent with the research design.

### 3.4 Daily Marketplace Panel Review

The daily panel generator incorporates:

- Marketplace-specific price and demand factors.
- Daily price variation.
- Promotional activities.
- Festival effects.
- Seasonal demand variation.
- Weekend demand effects.
- Price elasticity.
- Direct pricing interventions.
- Cross-marketplace spillover effects.
- Poisson-distributed realized demand.
- Inventory constraints.
- Revenue calculations.
- Synthetic ground-truth outcomes.

### 3.5 Expected Observation Distribution

| Observation type | Expected records |
|---|---:|
| Total marketplace panel | 146,000 |
| Flipkart observations | 36,500 |
| Direct treatment observations | 2,520 |
| Spillover treatment observations | 7,560 |
| Unexposed observations | 135,920 |

### 3.6 Ground-Truth Generation

The synthetic ground truth contains expected demand and expected revenue under intervention and no-intervention conditions.

Under the configured constant-elasticity demand model, a 10% price reduction with elasticity 1.5 implies an approximately 17.12% increase in expected demand and a 5.41% increase in expected revenue, holding other simulated factors constant.

The spillover mechanism applies a 5% expected demand reduction to affected competing marketplaces.

Ground-truth expected revenue does not represent paired realized revenue outcomes and does not directly incorporate inventory-constrained realized sales.

### 3.7 Identified Limitations

- Treatment assignment is covariate-dependent.
- Output files are saved before some final validation checks.
- Certain marketplace factors and festival dates are hardcoded.
- The inventory constraint configuration is not fully respected as a configurable option.
- Some configuration values, including output paths and generation settings, are not consistently consumed.
- Additional validation of intervention dates, treatment labels, and numerical values is recommended.
- Promotion and festival coefficients operate on a logarithmic demand scale and should not be documented as simple percentage increases.

**Data Generation Review Status: PASS WITH LIMITATIONS**

The data generation code was reviewed without regenerating or modifying the raw dataset.

---

## 4. Preprocessing Code Review

### 4.1 File Reviewed

dml/dml_data_preparation.py

### 4.2 Preprocessing Workflow

The preprocessing script:

1. Loads the daily marketplace panel.
2. Converts date values into the appropriate date format.
3. Filters Flipkart observations.
4. Separates pre-treatment and post-treatment periods.
5. Aggregates observations at the product level.
6. Creates treatment indicators.
7. Calculates average revenue and units sold.
8. Constructs revenue and units-sold change outcomes.
9. Validates and exports the product-level dataset.

### 4.3 Verified Preprocessing Results

| Parameter | Verified result |
|---|---:|
| Raw marketplace observations loaded | 146,000 |
| Flipkart observations | 36,500 |
| Pre-treatment observations | 23,900 |
| Post-treatment observations | 12,600 |
| Product-level observations | 100 |
| Treated products | 20 |
| Control products | 80 |
| Pre-treatment days per product | 239 |
| Post-treatment days per product | 126 |
| Output columns | 19 |
| Missing values | 0 |
| Duplicate product identifiers | 0 |

### 4.4 Data Leakage Assessment

The reviewed DML model uses pre-treatment characteristics as explanatory features.

No obvious direct post-treatment feature leakage was identified in the reviewed implementation.

Post-treatment revenue and units sold are used to construct outcome changes rather than baseline adjustment variables.

### 4.5 Identified Limitations

- Intervention dates and marketplace identifiers are hardcoded.
- Per-product observation counts are calculated but not explicitly enforced within the preprocessing script.
- Additional raw-data schema and duplicate-key validation is required.
- Inner joins may conceal unmatched observations.
- Some validation relies on Python assertions, which may be disabled under optimized execution.

**Preprocessing Review Status: PASS WITH LIMITATIONS**

---

## 5. Double Machine Learning Script Review

### 5.1 DML Model

**File:** dml/dml_model.py

The implementation uses:

- Ridge regression for outcome estimation.
- Logistic regression for treatment propensity estimation.
- Numerical feature scaling.
- Categorical feature encoding.
- Missing-value imputation.
- Five-fold stratified cross-fitting.
- Residualized treatment and outcome estimation.
- Standard error estimation.
- Approximate 95% confidence intervals.

The reviewed explanatory features are:

- Base price.
- Base demand.
- Pre-treatment average price.
- Pre-treatment average units sold.
- Pre-treatment average revenue.
- Product category.

The preprocessing and nuisance models are fitted within the cross-fitting training folds.

### 5.2 Verified DML Results

| Outcome | Estimated effect | Standard error | 95% confidence interval |
|---|---:|---:|---|
| Revenue change | 33,289.64 | 4,628.68 | [24,217.42, 42,361.85] |
| Units-sold change | 24.3224 | 1.5413 | [21.3013, 27.3434] |

The estimated effects are positive for both outcomes.

The implementation is a partially linear residualized DML estimator. It is not explicitly an Average Treatment Effect on the Treated (ATT) estimator.

The precise causal interpretation depends on the identification assumptions, nuisance model quality, overlap, and treatment-effect heterogeneity.

### 5.3 Propensity Score Diagnostics

**File:** dml/dml_propensity_diagnostics.py

| Parameter | Control | Treated |
|---|---:|---:|
| Products | 80 | 20 |
| Mean propensity score | 0.1676 | 0.3297 |
| Minimum propensity score | 0.0263 | 0.1046 |
| Maximum propensity score | 0.5008 | 0.5853 |

The estimated common support interval is approximately:

[0.104609, 0.500809]

The diagnostic propensity scores are estimated using the complete sample and are not identical to the cross-fitted propensity predictions used by the main DML estimator.

### 5.4 Common Support Analysis

**File:** dml/dml_common_support_analysis.py

| Parameter | Full sample | Common support sample |
|---|---:|---:|
| Total products | 100 | 68 |
| Treated products | 20 | 16 |
| Control products | 80 | 52 |

| Outcome | Full sample effect | Common support effect | Percentage difference |
|---|---:|---:|---:|
| Revenue change | 33,289.64 | 33,334.95 | +0.1361% |
| Units-sold change | 24.3224 | 24.1250 | -0.8115% |

The estimated effects remain numerically similar after restricting the sample to common support.

However, the restricted sample represents a different population, and the similarity does not independently establish causal identification.

The column named absolute_difference currently stores signed differences rather than absolute differences.

### 5.5 Bootstrap Inference

**File:** dml/dml_bootstrap_inference.py

| Parameter | Result |
|---|---:|
| Bootstrap iterations | 300 |
| Valid revenue estimates | 300 |
| Valid units-sold estimates | 300 |
| Failed estimates | 0 |

| Outcome | Bootstrap mean | Bootstrap standard error | 95% percentile interval |
|---|---:|---:|---|
| Revenue change | 34,316.87 | 5,701.58 | [23,381.03, 45,838.07] |
| Units-sold change | 24.8402 | 1.5969 | [21.5153, 27.7644] |

The bootstrap implementation uses grouped cross-fitting to prevent repeated product identifiers from appearing in both training and validation folds.

### 5.6 Identified DML Limitations

- The main estimator is not explicitly ATT-specific.
- The sample contains only 100 products and 20 treated products.
- Propensity diagnostics use in-sample predictions.
- Nuisance model predictive performance is not reported.
- Post-restriction covariate balance is not evaluated.
- Main DML and bootstrap cross-fitting strategies differ.
- Bootstrap exceptions are not adequately logged.
- Individual bootstrap estimates are not exported.
- Non-finite bootstrap estimates require stronger validation.
- Cross-product dependence and marketplace interference require further assessment.
- Confidence intervals should be interpreted subject to the estimator assumptions and limited sample size.

**DML Review Status: PASS WITH METHODOLOGICAL LIMITATIONS**

---

## 6. Synthetic Control Method Script Review

### 6.1 Donor Screening

**File:** evaluation/scm_donor_screening.py

The donor screening procedure evaluates potential control products using pre-treatment revenue patterns and product characteristics.

| Parameter | Verified result |
|---|---:|
| Treated products | 20 |
| Potential donors per treated product | 16 |
| Total donor comparisons | 320 |
| Duplicate treated-control pairs | 0 |

Donor screening is currently a diagnostic procedure. The main SCM optimizer uses all eligible same-category control products rather than restricting donors to the highest-ranked screening results.

### 6.2 Synthetic Control Weight Optimization

**File:** synthetic_control/scm_weight_optimization.py

The SCM implementation constructs category-level synthetic controls using constrained numerical optimization.

The donor weights satisfy:

- Non-negative weight constraints.
- Category-wise weight sums equal to one.
- Pre-treatment outcome fitting.
- Same-category control donor selection.

| Category | Active donors | Pre-treatment normalized RMSE | Mean post-treatment revenue gap |
|---|---:|---:|---:|
| Beauty & Personal Care | 15 | 7.18% | 26,158.96 |
| Electronics | 14 | 6.89% | 24,544.43 |
| Fashion | 13 | 6.39% | 35,534.67 |
| Grocery & Daily Essentials | 13 | 8.16% | 13,849.06 |
| Home & Kitchen | 12 | 5.39% | 40,353.89 |

All five categories contain 16 potential donor weights.

All category-wise weight sums equal one, and no negative weights were detected.

The reported revenue gaps represent average daily revenue differences per treated product within each category, rather than total category revenue.

### 6.3 Placebo-in-Time Analysis

**File:** evaluation/scm_placebo_in_time.py

| Parameter | Result |
|---|---:|
| Fake intervention day | 180 |
| Fake pre-treatment days | 179 |
| Fake post-treatment days | 60 |
| Categories evaluated | 5 |

| Category | Mean placebo gap |
|---|---:|
| Beauty & Personal Care | 10,434.93 |
| Electronics | -8,958.62 |
| Fashion | -7,468.75 |
| Grocery & Daily Essentials | -5,378.80 |
| Home & Kitchen | 810.94 |

Noticeable placebo gaps exist in several categories before the actual intervention.

The script executes successfully, but the results do not establish the absence of pre-intervention estimation bias.

Additional fake intervention dates and normalized placebo diagnostics are recommended.

### 6.4 Placebo-in-Space Analysis

**File:** evaluation/scm_placebo_in_space.py

| Parameter | Verified result |
|---|---:|
| Placebo runs per category | 500 |
| Categories | 5 |
| Total placebo runs | 2,500 |
| Duplicate category-run pairs | 0 |
| Duplicate placebo assignments within categories | 0 |

The placebo procedure constructs pseudo-treated groups from eligible control products.

The actual treatment assignment is covariate-dependent, while the placebo assignments are sampled differently. The actual and placebo donor-pool sizes also differ.

Consequently, the placebo results should be interpreted as diagnostic evidence rather than exact randomization inference.

### 6.5 Ground-Truth Comparison

**File:** evaluation/scm_ground_truth_comparison.py

| Metric | Result |
|---|---:|
| Evaluation observations | 630 |
| Overall MAE | 29,491.50 |
| Overall RMSE | 38,158.97 |
| Overall bias | 755.32 |
| Overall correlation | 0.291113 |

The original SCM estimates are compared against synthetic expected-revenue ground truth.

Because realized revenue contains stochastic demand variation and may reflect inventory constraints, this comparison combines estimation error with differences between realized and expected outcomes.

### 6.6 Statistical Significance

**File:** evaluation/scm_statistical_significance.py

The statistical significance procedure uses post-treatment to pre-treatment RMSPE ratios and Holm multiple-testing correction.

| Category | Actual RMSPE ratio | Empirical p-value | Holm-adjusted p-value |
|---|---:|---:|---:|
| Beauty & Personal Care | 1.1945 | 0.001996 | 0.009980 |
| Electronics | 1.2072 | 0.001996 | 0.009980 |
| Fashion | 1.2628 | 0.001996 | 0.009980 |
| Grocery & Daily Essentials | 1.0989 | 0.017964 | 0.017964 |
| Home & Kitchen | 1.2631 | 0.001996 | 0.009980 |

All five categories satisfy the implemented significance threshold of 0.05 after Holm adjustment.

The RMSPE ratio calculations, empirical p-value formula using stored extreme counts, Holm adjustment, and significance flags were verified.

The extreme placebo counts were not independently reconstructed during this review.

The results remain subject to limitations arising from non-exchangeable treatment and placebo assignment mechanisms.

### 6.7 Robustness Analysis

**File:** evaluation/scm_robustness_checks.py

The robustness analysis evaluates:

- Intervention day 230.
- Intervention day 240.
- Intervention day 250.
- Revenue outcomes.
- Units-sold outcomes.
- Five product categories.

Total evaluated configurations: 30.

Positive mean treatment gaps were observed across the evaluated configurations.

However, the day-250 specification includes ten actual post-intervention days in its training period. The day-230 specification includes ten untreated days in its evaluation period.

These results should therefore be interpreted as intervention-date misspecification sensitivity rather than uncontaminated causal robustness evidence.

### 6.8 Independent Expected-Revenue SCM

**File:** synthetic_control/expected_revenue_scm.py

The independent expected-revenue SCM constructs synthetic controls using expected revenue calculated from selling price and simulated expected demand.

| Category | Active donors | Pre-treatment normalized RMSE | Mean post-treatment gap |
|---|---:|---:|---:|
| Beauty & Personal Care | 14 | 4.2061% | 22,996.49 |
| Electronics | 11 | 3.4761% | 22,589.37 |
| Fashion | 12 | 3.8706% | 31,736.81 |
| Grocery & Daily Essentials | 13 | 4.1803% | 15,584.16 |
| Home & Kitchen | 10 | 3.1714% | 37,726.74 |

All donor weight constraints were satisfied.

The expected-revenue SCM uses internal synthetic generator information and is therefore a research benchmark rather than a directly deployable real-world estimation model.

### 6.9 Expected SCM Ground-Truth Comparison

**File:** evaluation/expected_scm_ground_truth_comparison.py

| Metric | Result |
|---|---:|
| Observations | 630 |
| Overall MAE | 12,867.78 |
| Overall RMSE | 19,052.95 |
| Overall bias | -1,206.17 |
| Overall correlation | 0.472478 |

The expected-revenue model produces lower benchmark errors than the original realized-revenue model.

This improvement does not independently establish real-world causal estimation superiority.

### 6.10 Three-Model SCM Comparison

**File:** evaluation/compare_three_scm_models.py

Three SCM approaches were evaluated using the same 630 category-date observations.

| Metric | Original Realized SCM | Expected Revenue Diagnostic | Independent Expected SCM |
|---|---:|---:|---:|
| Observations | 630 | 630 | 630 |
| Mean estimated gap | 28,088.21 | 26,714.04 | 26,126.71 |
| Mean ground-truth gap | 27,332.88 | 27,332.88 | 27,332.88 |
| MAE | 29,491.50 | 12,654.20 | 12,867.78 |
| RMSE | 38,158.97 | 18,884.07 | 19,052.95 |
| Bias | 755.32 | -618.84 | -1,206.17 |
| Normalized MAE | 107.90% | 46.30% | 47.08% |
| Correlation | 0.291113 | 0.485620 | 0.472478 |

The Expected Revenue Diagnostic achieves the lowest overall MAE and RMSE and the highest overall correlation.

Relative to the original realized SCM:

- Expected Revenue Diagnostic reduces MAE by approximately 57.09%.
- Independent Expected SCM reduces MAE by approximately 56.37%.

The proposed research interpretation is:

- Original Realized SCM: Primary operational estimation approach.
- Expected Revenue Diagnostic: Synthetic noise-reduction benchmark.
- Independent Expected SCM: Alternative synthetic sensitivity analysis.
- DML: Complementary product-level estimation approach.

Final methodological selection remains subject to the causal research review.

**SCM Review Status: PASS WITH METHODOLOGICAL LIMITATIONS**

---

## 7. Automated Pipeline Execution

### 7.1 Pipeline File

run_analysis_pipeline.py

The automated pipeline executes analysis scripts sequentially using the active Python interpreter.

The implementation checks script availability, executes subprocesses, records execution status, and stops after a detected script failure.

### 7.2 Execution Command

```bash
python run_analysis_pipeline.py
```

### 7.3 Execution Environment

| Parameter | Result |
|---|---|
| Execution date | 18 December 2026 |
| Start time | 13:07:31 |
| End time | 13:09:40 |
| Execution duration | 129 seconds |
| Python environment | Project virtual environment |
| Configured scripts | 14 |

### 7.4 Additional SCM Execution

The following scripts were executed separately:

```bash
python synthetic_control/expected_revenue_scm.py
python evaluation/expected_scm_ground_truth_comparison.py
python evaluation/compare_three_scm_models.py
```

All three additional scripts completed successfully.

### 7.5 Pipeline Limitations

The automated pipeline currently includes 14 scripts rather than all 17 analysis scripts.

The three expected-revenue and model-comparison scripts require integration into the automated execution workflow.

The pipeline also requires explicit non-zero process exit status when a script fails.

---

## 8. Pipeline Execution Results

### 8.1 Automated Analysis Scripts

| No. | Script | Result |
|---:|---|---|
| 1 | evaluation/treatment_control_validation.py | SUCCESS |
| 2 | evaluation/pre_treatment_trend_analysis.py | SUCCESS |
| 3 | evaluation/scm_donor_screening.py | SUCCESS |
| 4 | synthetic_control/scm_weight_optimization.py | SUCCESS |
| 5 | evaluation/scm_placebo_in_time.py | SUCCESS |
| 6 | evaluation/scm_ground_truth_comparison.py | SUCCESS |
| 7 | evaluation/scm_placebo_in_space.py | SUCCESS |
| 8 | evaluation/scm_statistical_significance.py | SUCCESS |
| 9 | evaluation/scm_robustness_checks.py | SUCCESS |
| 10 | dml/dml_data_preparation.py | SUCCESS |
| 11 | dml/dml_model.py | SUCCESS |
| 12 | dml/dml_propensity_diagnostics.py | SUCCESS |
| 13 | dml/dml_common_support_analysis.py | SUCCESS |
| 14 | dml/dml_bootstrap_inference.py | SUCCESS |

### 8.2 Additional Analysis Scripts

| No. | Script | Result |
|---:|---|---|
| 15 | synthetic_control/expected_revenue_scm.py | SUCCESS |
| 16 | evaluation/expected_scm_ground_truth_comparison.py | SUCCESS |
| 17 | evaluation/compare_three_scm_models.py | SUCCESS |

### 8.3 Combined Execution Summary

| Parameter | Result |
|---|---:|
| Automated scripts | 14 |
| Additional scripts | 3 |
| Total analysis scripts executed | 17 |
| Successful analysis scripts | 17 |
| Failed analysis scripts | 0 |
| Observed execution success rate | 100% |

The observed execution success rate applies to the reviewed execution run and does not guarantee successful execution under every possible configuration.

**Pipeline Execution Status: PASS**

---

## 9. Generated Output Verification

### 9.1 CSV File Validation

All 25 expected analysis CSV files were inspected.

| Output file | Verified shape |
|---|---|
| treatment_control_comparison.csv | 100 × 12 |
| pre_treatment_trends.csv | 239 × 8 |
| scm_donor_screening.csv | 320 × 10 |
| scm_optimized_weights.csv | 80 × 4 |
| scm_counterfactual_series.csv | 1,825 × 7 |
| scm_model_summary.csv | 5 × 11 |
| scm_placebo_in_time.csv | 5 × 9 |
| scm_ground_truth_daily_comparison.csv | 630 × 14 |
| scm_ground_truth_summary.csv | 5 × 11 |
| scm_placebo_in_space.csv | 2,500 × 9 |
| scm_placebo_in_space_summary.csv | 5 × 7 |
| scm_statistical_significance.csv | 5 × 10 |
| scm_robustness_results.csv | 30 × 14 |
| dml_product_level_data.csv | 100 × 19 |
| dml_results.csv | 2 × 8 |
| dml_propensity_scores.csv | 100 × 21 |
| dml_common_support_results.csv | 2 × 7 |
| dml_bootstrap_results.csv | 2 × 8 |
| expected_scm_optimized_weights.csv | 80 × 4 |
| expected_scm_counterfactual_series.csv | 1,825 × 7 |
| expected_scm_model_summary.csv | 5 × 11 |
| expected_scm_ground_truth_daily_comparison.csv | 630 × 14 |
| expected_scm_ground_truth_summary.csv | 5 × 11 |
| three_model_scm_daily_comparison.csv | 630 × 6 |
| three_model_scm_comparison.csv | 18 × 10 |

### 9.2 Structural Validation Results

| Parameter | Result |
|---|---|
| Expected CSV files available | 25/25 |
| Empty CSV files | 0 |
| Incorrect file shapes | 0 |
| Missing values | 0 |
| Duplicate complete rows | 0 |
| Non-finite values in detailed numerical checks | 0 |

### 9.3 Mathematical Consistency

The following checks were successfully completed:

- SCM donor weight non-negativity.
- Category-wise donor weight sums.
- Counterfactual observation counts.
- Original and expected-revenue gap calculations.
- Expected SCM mean and total post-treatment gaps.
- Product-level DML outcome change calculations.
- Treatment and control allocation.
- Propensity score ranges.
- Common support membership.
- Main DML confidence interval calculations.
- Bootstrap run counts and confidence interval ordering.
- SCM RMSPE ratio calculations.
- Empirical p-value calculations using stored extreme counts.
- Holm multiple-testing adjustment.
- Three-model bias calculations.
- Ground-truth and comparison key consistency.
- RMSE and MAE ordering.
- Correlation range validation.

The review did not independently reconstruct every reported performance metric from individual daily observations or independently reproduce the complete bootstrap distribution.

### 9.4 Visualization Output

The following visualization file was available:

dml_propensity_overlap.png

Verified file size: 69,772 bytes.

File existence and non-empty status were confirmed. Detailed visual correctness was not independently evaluated.

### 9.5 Numerical Reproducibility

Seven regenerated additional SCM CSV files were compared against their previously committed versions.

The comparison used:

- Relative tolerance: 1e-8.
- Absolute tolerance: 1e-6.

These thresholds were selected for numerical reproducibility screening and are not universal scientific acceptance criteria.

| Output file | Maximum absolute difference |
|---|---:|
| expected_scm_counterfactual_series.csv | 1.047738e-09 |
| expected_scm_ground_truth_daily_comparison.csv | 5.149841e-05 |
| expected_scm_ground_truth_summary.csv | 9.313226e-09 |
| expected_scm_model_summary.csv | 3.576279e-06 |
| expected_scm_optimized_weights.csv | 9.617307e-15 |
| three_model_scm_comparison.csv | 6.693881e-10 |
| three_model_scm_daily_comparison.csv | 9.313226e-10 |

### 9.6 Reproducibility Summary

| Parameter | Result |
|---|---:|
| Files compared | 7 |
| Numerically equivalent files | 7 |
| Structural discrepancies | 0 |
| Files requiring further numerical investigation | 0 |

The largest absolute difference occurred in a squared-error column. The corresponding underlying estimation error differences were approximately 7.02e-10.

The observed differences are consistent with floating-point numerical precision.

The exact software or solver-level cause was not independently isolated.

### 9.7 Repository Cleanup

The seven numerically equivalent regenerated CSV files were restored to their committed versions.

No source code or raw dataset modifications were reported during the analysis rerun.

The Git working tree was verified as clean before creation of this report.

**Generated Output Verification Status: PASS**

---

## 10. Errors and Issues Identified

### 10.1 Runtime and Validation Errors

No runtime failures occurred in the 17 executed analysis scripts.

A temporary KeyError occurred in an auxiliary validation command because original SCM column names were incorrectly used to inspect the expected-revenue SCM output.

The correct expected-revenue columns are:

- treated_expected_revenue
- synthetic_expected_revenue
- expected_revenue_gap

The auxiliary validation command was corrected and executed successfully.

No project source code modification was required to resolve this validation-command error.

### 10.2 Consolidated Audit Findings

| Issue ID | Description | Priority |
|---|---|---|
| AUD-01 | Three additional SCM scripts are not integrated into the automated pipeline | High |
| AUD-02 | Pipeline failure does not explicitly return a non-zero process exit status | Medium |
| AUD-03 | Actual and placebo treatment assignment mechanisms are not exchangeable | High |
| AUD-04 | Day-250 robustness specification includes actual treated observations in training | High |
| AUD-05 | DML estimator is not explicitly ATT-specific | High |
| AUD-06 | Expected-revenue SCM depends on synthetic generator information | High |
| AUD-07 | Main DML and bootstrap cross-fitting strategies differ | Medium |
| AUD-08 | Bootstrap exceptions are insufficiently logged and validated | High |
| AUD-09 | absolute_difference stores signed differences | Low |
| AUD-10 | Placebo-in-time analysis contains noticeable pre-intervention gaps | Medium |
| AUD-11 | Expected ground truth differs from realized revenue outcomes | High |
| AUD-12 | Input and output validation safeguards require improvement | Medium |
| AUD-13 | Baseline treatment-control covariate imbalance exists | High |
| AUD-14 | Propensity score common support is limited | Medium |
| AUD-15 | Individual bootstrap estimates are not exported | Medium |
| AUD-16 | Some configuration values and intervention parameters are hardcoded | Medium |
| AUD-17 | Some data-generation outputs are saved before final validation | Medium |
| AUD-18 | Separate spillover causal estimation and formal identification assessment require further development | High |

### 10.3 Baseline Covariate Imbalance

| Variable | Standardized mean difference |
|---|---:|
| Base price | -0.752 |
| Base demand | 0.944 |
| Pre-treatment average selling price | -0.753 |
| Pre-treatment average units sold | 0.948 |
| Pre-treatment average revenue | -0.139 |

The observed imbalance is consistent with the covariate-dependent treatment assignment mechanism.

### 10.4 Pre-Treatment Trend Assessment

| Outcome | Treated-control trend correlation |
|---|---:|
| Units sold | 0.9636 |
| Revenue | 0.9447 |

The observed correlations indicate similar aggregate temporal movement but do not establish parallel trends or eliminate confounding.

### 10.5 Issue Classification

The identified issues include implementation improvements, statistical limitations, and research interpretation concerns.

The priority classifications represent internal recommendations rather than independently certified severity ratings.

No identified issue was corrected in the source code during this audit.

---

## 11. Recommendations

### 11.1 High-Priority Recommendations

1. Integrate the three additional SCM scripts into the automated analysis pipeline.
2. Evaluate placebo procedures that better reflect the actual treatment assignment mechanism.
3. Restrict robustness model training to uncontaminated pre-intervention observations.
4. Clarify the causal estimand of the current DML implementation.
5. Evaluate an ATT-specific estimator if required by the research objectives.
6. Treat expected-revenue SCM as a synthetic benchmark rather than a directly deployable operational model.
7. Improve bootstrap exception logging and finite-value validation.
8. Explicitly document expected versus realized revenue distinctions.
9. Strengthen covariate balance and causal identification diagnostics.
10. Develop and validate a separate cross-marketplace spillover estimation approach.

### 11.2 Medium-Priority Recommendations

1. Implement explicit pipeline failure exit codes.
2. Standardize the main and bootstrap DML estimation procedures.
3. Evaluate multiple fake intervention dates.
4. Improve input and output schema validation.
5. Enforce expected category and observation counts.
6. Evaluate covariate balance after common support restriction.
7. Export individual bootstrap estimates for reproducibility.
8. Centralize intervention and marketplace configuration.
9. Validate generated datasets before saving output files.
10. Evaluate nuisance model performance and hyperparameter sensitivity.
11. Independently reconstruct reported error metrics from daily observations.
12. Evaluate dependence between products and marketplace observations.

### 11.3 Low-Priority Recommendations

1. Correct the naming or calculation of absolute_difference.
2. Remove unused variables and imports.
3. Reduce duplicated estimator implementation.
4. Improve script documentation and logging consistency.
5. Standardize propensity histogram bin boundaries.
6. Add consistent main execution guards where required.

### 11.4 Recommended Implementation Approach

Corrective changes should be implemented incrementally after the audit report is reviewed.

Each correction should be followed by targeted validation, complete pipeline execution, output comparison, and Git change inspection.

The current validated implementation should be preserved as a reproducible baseline.

---

## 12. Final Conclusion

The existing Causal Inference and Synthetic Control Engine for Algorithmic Pricing has successfully completed the planned internal pipeline execution and output validation.

### Final Audit Summary

| Validation component | Status |
|---|---|
| Python environment | PASS |
| Data generation code review | PASS WITH LIMITATIONS |
| Preprocessing review | PASS WITH LIMITATIONS |
| SCM implementation review | PASS WITH LIMITATIONS |
| DML implementation review | PASS WITH LIMITATIONS |
| Automated pipeline execution | 14/14 SUCCESS |
| Additional SCM execution | 3/3 SUCCESS |
| Total analysis script execution | 17/17 SUCCESS |
| CSV structural validation | 25/25 PASS |
| Numerical reproducibility | 7/7 PASS |
| Visualization file existence | PASS |
| Technical and methodological issue identification | COMPLETED |
| Corrective implementation | PENDING |
| Independent causal research review | PENDING |

The reviewed system is operational under the tested environment and produces numerically reproducible analysis outputs.

However, successful execution does not independently establish causal identification, statistical validity, or real-world deployment readiness.

The identified methodological limitations must be considered when interpreting SCM and DML treatment-effect estimates.

The three additional SCM scripts remain outside the automated pipeline, and the recommended corrective actions have not yet been implemented.

The present review establishes a verified technical baseline for subsequent research development, methodological improvements, spillover analysis, dashboard integration, and final project evaluation.

**Final Audit Status: PASS WITH TECHNICAL AND METHODOLOGICAL LIMITATIONS**

**Review Classification: Internal Team Leader Self-Review**

**Audit Date: 18 December 2026**

---

**End of Report**

## Subsequent Independent Review Status - 27 December 2026

The historical pending-review status recorded above is
superseded for the independent DoWhy review deliverable
by the acceptance of pull request #13.

The completed review covers direct and spillover causal
identification, reported execution evidence, regression
comparisons, adjustment sets, refutation checks and
methodological limitations.

See [Independent DoWhy Review Report](DOWHY_INDEPENDENT_REVIEW_REPORT.md).

This update does not alter the original validation evidence,
resolve all methodological findings, or establish real-world
causal validity.
