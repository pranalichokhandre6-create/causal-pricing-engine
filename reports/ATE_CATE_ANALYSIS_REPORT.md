# ATE, CATE and Direct Causal Identification Report

**Date:** 23 December 2026

**Validation status:** TECHNICALLY VALIDATED

## 1. Objective

Estimate explicit average and category-conditional treatment
effects of the simulated 10% Flipkart pricing reduction.

## 2. Estimands and Methodology

- ATE: average treatment effect across the 100 study products.
- CATE: average treatment effect conditional on product category.
- ATT: average treatment effect for the 20 assigned products.
- PLR: separately retained partially linear model estimand.

The outcomes are product-level changes in average daily revenue
and average daily units sold between pre-intervention and
post-intervention periods.

The ATE and CATE estimator uses cross-fitted augmented inverse
probability weighting with treatment-specific outcome models
and estimated propensity scores.

AIPW score = m1(X) - m0(X) + T(Y-m1(X))/e(X)
             - (1-T)(Y-m0(X))/(1-e(X)).

Five stratified folds generate out-of-fold nuisance predictions.
Propensities are bounded between 0.01 and 0.99 for score
construction. No propensity clipping was required in this run.

The primary analysis retains all 100 products.
Category effects are calculated from subgroup AIPW scores.
Their sample-size-weighted average reconstructs the overall ATE.

## 3. Average Treatment Effect Results

| Outcome | Estimated ATE | Exploratory 95% interval |
|---|---:|---|
| revenue_change | 21,471.52 | 13,060.02 to 29,883.02 |
| units_sold_change | 19.40 | 17.42 to 21.39 |

Revenue effects are expressed in INR per product per day;
units-sold effects are expressed in units per product per day.
These are changes attributable to the modeled binary intervention
under the stated identification assumptions, not profit estimates.

## 4. Conditional Average Treatment Effects

| Category | Outcome | Estimated CATE | Exploratory 95% interval |
|---|---|---:|---|
| Beauty & Personal Care | revenue_change | 33,654.77 | 12,445.43 to 54,864.12 |
| Electronics | revenue_change | 16,753.12 | 4,835.65 to 28,670.60 |
| Fashion | revenue_change | 17,865.12 | -4,893.81 to 40,624.04 |
| Grocery & Daily Essentials | revenue_change | 20,599.60 | 2,334.20 to 38,865.00 |
| Home & Kitchen | revenue_change | 18,484.99 | -508.53 to 37,478.52 |
| Beauty & Personal Care | units_sold_change | 21.79 | 18.00 to 25.58 |
| Electronics | units_sold_change | 17.64 | 12.85 to 22.43 |
| Fashion | units_sold_change | 20.58 | 15.94 to 25.21 |
| Grocery & Daily Essentials | units_sold_change | 18.21 | 13.41 to 23.01 |
| Home & Kitchen | units_sold_change | 18.80 | 14.53 to 23.08 |

Each category contains 20 products, including only four treated
products. The revenue intervals for Fashion and Home & Kitchen
include zero. Differences between category estimates do not
independently establish statistically significant heterogeneity.

## 5. Cross-Fitting, Overlap and Reliability

| Diagnostic | Result |
|---|---:|
| Cross-fitting folds | 5 |
| Total products | 100 |
| Treated products | 20 |
| Controls | 80 |
| Treated within full-sample common support | 16/20 |
| Controls within full-sample common support | 57/80 |
| Clipped propensity scores | 0 |
| Out-of-fold propensity ROC AUC | 0.791875 |
| Out-of-fold propensity Brier score | 0.132890 |

Empirical common support is approximately 0.099019 to 0.484909.
Category-level overlap is more restrictive in several categories.
Predictive performance does not establish causal identification.

The reported intervals use an exploratory normal approximation.
Dependent assignments, interference, small subgroup samples and
limited overlap restrict their inferential interpretation.

## 6. Direct DoWhy Identification

The direct-effect assessment uses an assumed reduced-form DAG
and an additive regression specification.

The selected adjustment set includes base price, base demand
and four category indicators.

The analysis requests the ATE target and independently reconstructs
the fitted treatment coefficient using OLS.

| Outcome | DoWhy estimate | Independent OLS | Random-common-cause estimate |
|---|---:|---:|---:|
| revenue_change | 40,004.52 | 40,004.52 | 39,939.34 |
| units_sold_change | 24.70 | 24.70 | 24.70 |

Thirty random-common-cause simulations were performed per outcome.
The fitted additive effect is relatively stable under this
specific perturbation, but the test does not rule out confounding.

The alternative graph containing an unobserved common cause
does not establish backdoor identification.

![Assumed direct-effect DAG](direct_dowhy_diagnostics/direct_assumed_dag.png)

The additive DoWhy estimate differs materially from the AIPW ATE.
Their adjustment and functional-form specifications differ;
agreement between OLS and DoWhy is implementation verification,
not independent confirmation of the true causal effect.

## 7. Existing Estimator Preservation

The previous ATT, PLR, SCM, bootstrap and spillover outputs
remain unchanged in the main repository.

## 8. Analytical Artifacts

- dml_ate_results.csv
- dml_cate_results.csv
- dml_ate_cate_diagnostics.csv
- dml_ate_cate_nuisance_metrics.csv
- direct_dowhy_identification.csv
- direct_assumed_dag.dot
- direct_latent_dag.dot
- direct_assumed_dag.png

## 9. Technical Validation

| Validation | Result |
|---|---|
| New ATE/CATE tests | 16/16 |
| New direct DoWhy tests | 13/13 |
| Complete execution groups | 8/8 |
| Managed analytical artifacts | 103/103 |
| Regression suites | 9/9 |
| Regression tests | 185/185 |
| Artifact fingerprints | 103/103 |
| Raw dataset fingerprints | 3/3 |
| Existing dashboard sections | 7/7 functional |
| Runtime exceptions | 0 |
| Execution exit code | 0 |

## 10. Limitations

All observations represent synthetic marketplace data.
Results do not establish actual commercial marketplace effects.
Exchangeability, positivity, model specification and exposure
assumptions remain necessary for causal interpretation.
The estimated binary effect is not a learned continuous
price-response curve or an optimal pricing recommendation.

Formal resolution of the original audit remains 12/18.
