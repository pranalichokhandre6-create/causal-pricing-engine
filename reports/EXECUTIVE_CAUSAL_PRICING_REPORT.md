# Executive Causal Pricing and Revenue Lift Report

**Project:** Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Prepared by:** Project Team

**Date:** 23 December 2026

**Audience:** Product management, pricing analytics and internship review

**Decision scope:** Synthetic research evidence and controlled experiment planning

## 1. Executive Summary

The project evaluates a simulated 10% pricing reduction on
20 assigned Flipkart products across five categories, with
explicit cross-marketplace spillover exposure.

The research framework combines SCM, cross-fitted DML,
ATE, ATT, category-level CATE, DoWhy identification,
robustness diagnostics and interactive pricing scenarios.

| Executive indicator | Result |
|---|---:|
| Revenue ATE per product per day | INR 21,471.52 |
| Revenue ATT per treated product per day | INR 32,208.22 |
| Descriptive SCM cohort revenue lift | +5.55% |
| SCM cohort post-period revenue gap | INR 70,782,276.68 |
| Holm-adjusted SCM tests passing | 4/5 |
| Default Flipkart expected scenario lift | +5.4093% |
| Default combined marketplace revenue change | INR -102,396,508.78 |
| Default combined marketplace lift | -2.1792% |

The modeled direct intervention is associated with positive
estimated Flipkart revenue effects. However, the configured
competitor spillover assumptions produce a negative combined
marketplace revenue projection.

**Management recommendation:** Do not approve a broad commercial
pricing rollout from synthetic results alone. Prioritize
controlled real-data validation, category-specific pilots
and marketplace-wide impact measurement.

## 2. Business Problem and Research Scope

Independent-unit A/B comparisons may be misleading when a
pricing change affects demand on competing marketplaces.
The engine separates direct exposure from modeled spillovers
and compares observed outcomes with constructed counterfactuals.

| Research parameter | Value |
|---|---|
| Marketplaces | Amazon India, Flipkart, Meesho, Myntra |
| Products | 100 |
| Categories | 5 |
| Daily panel observations | 146,000 |
| Assigned products | 20 |
| Comparison products | 80 |
| Pre-intervention period | 239 days |
| Post-intervention period | 126 days |
| Intervention date | 28 August 2025 |
| Configured discount | 10% |

All data are simulated. Actual regional transaction records
and competitor pricing telemetry have not been ingested.
The data-source deviation requires mentor or project-owner
confirmation against the original internship requirements.

## 3. Synthetic Control Revenue Lift

The implemented SCM builds category-specific synthetic controls
from untreated Flipkart products, rather than entire competitor
marketplaces, because the simulated competitors may be exposed
to spillovers.

The observed treated revenue series is independently verified
as the mean daily revenue of treated products in each category.
Percentage lift is the summed post-intervention revenue gap
divided by summed synthetic revenue.

| Category | Daily mean gap (INR/product) | Lift (%) | Pre NRMSE (%) | Pre MSPE (INR squared) | Holm-adjusted p-value |
|---|---:|---:|---:|---:|---:|
| Beauty & Personal Care | 26,158.96 | +5.72 | 7.18 | 1,514,146,395.81 | 0.0399 |
| Electronics | 24,544.43 | +6.00 | 6.89 | 1,111,329,955.44 | 0.0399 |
| Fashion | 35,534.67 | +5.66 | 6.39 | 2,252,705,727.71 | 0.0399 |
| Grocery & Daily Essentials | 13,849.06 | +4.50 | 8.16 | 878,607,992.08 | 0.0778 |
| Home & Kitchen | 40,353.89 | +5.56 | 5.39 | 2,137,929,486.14 | 0.0399 |

The reconstructed descriptive treated-cohort gap is INR 70,782,276.68
over 126 post-intervention days, equivalent to +5.55%
relative to the weighted synthetic trajectory.

This cohort aggregation multiplies each category's per-product
series by its treated product count. It is not an independently
identified network-wide effect and has no separately established
aggregate confidence interval.

## 4. DML, ATE and ATT Results

| Estimand | Outcome | Effect per product per day | Exploratory 95% interval |
|---|---|---:|---|
| PLR | revenue_change | 33,289.64 | 24,217.42 to 42,361.85 |
| PLR | units_sold_change | 24.32 | 21.30 to 27.34 |
| ATT | revenue_change | 32,208.22 | 23,121.22 to 41,295.22 |
| ATT | units_sold_change | 24.95 | 22.22 to 27.68 |
| ATE | revenue_change | 21,471.52 | 13,060.02 to 29,883.02 |
| ATE | units_sold_change | 19.40 | 17.42 to 21.39 |

Revenue is measured in INR per product per day. The sales
outcome is measured in units per product per day.

ATE targets the full study population. ATT targets assigned
products. PLR is retained as its own model-based estimand.
They should not be treated as interchangeable or summed.

## 5. Category-Specific CATE and Pricing Strategy

| Category | Revenue CATE (INR) | Exploratory 95% interval | Units-sold CATE | Within-category support (treated/control) |
|---|---:|---|---:|---|
| Beauty & Personal Care | 33,654.77 | 12,445.43 to 54,864.12 | 21.79 | 4/4 and 7/16 |
| Electronics | 16,753.12 | 4,835.65 to 28,670.60 | 17.64 | 4/4 and 3/16 |
| Fashion | 17,865.12 | -4,893.81 to 40,624.04 | 20.58 | 1/4 and 8/16 |
| Grocery & Daily Essentials | 20,599.60 | 2,334.20 to 38,865.00 | 18.21 | 2/4 and 14/16 |
| Home & Kitchen | 18,484.99 | -508.53 to 37,478.52 | 18.80 | 4/4 and 1/16 |

Each category has only four treated products. The following
priorities are exploratory pilot-design judgments, not proven
rankings of commercial profitability.

| Category | Suggested management action | Rationale |
|---|---|---|
| Beauty & Personal Care | Candidate for an initial controlled pilot | Largest revenue CATE point estimate, positive exploratory interval and comparatively better within-category treated overlap. |
| Electronics | Candidate for a limited follow-up pilot | Positive exploratory CATE interval and supportive SCM evidence, but only three controls within category-specific overlap. |
| Grocery & Daily Essentials | Collect more comparison evidence before scaling | Positive CATE estimate, but the SCM Holm-adjusted test does not pass and overlap remains limited. |
| Fashion | Investigate demand response before approving revenue-based rollout | Positive point estimate and units-sold response, but the revenue interval includes zero and treated overlap is limited. |
| Home & Kitchen | Improve comparison coverage before commercial testing | Large SCM point gap, but the revenue CATE interval includes zero and only one control is within category-specific overlap. |

These decisions require genuine transaction data, margin
information and sufficient experimental sample sizes before
commercial adoption.

## 6. Cross-Marketplace Spillover Estimates

| Competing marketplace | Adjusted revenue contrast (INR/product/day) | Exploratory 95% interval |
|---|---:|---|
| Amazon India | -26,448.70 | -36,746.94 to -16,150.45 |
| Meesho | -27,477.94 | -39,311.02 to -15,644.85 |
| Myntra | -24,446.93 | -33,933.10 to -14,960.76 |

The exploratory regressions indicate negative spillover
contrasts in the synthetic competing marketplaces.
These are not interference-aware network causal estimates.
They should not be mechanically added to the direct ATE.

## 7. What-If Pricing Scenario Sensitivity

All scenarios retain the originally assigned 20-product
cohort, intervention timing and fixed no-intervention baseline.
The model applies configurable incremental elasticity and
competitor demand reduction with expected inventory-capped sales.

| Scenario | Discount (%) | Elasticity | Spillover reduction (%) | Flipkart lift (%) | Combined lift (%) | Combined revenue change (INR) |
|---|---:|---:|---:|---:|---:|---:|
| No intervention | 0 | 1.5 | 0 | +0.0000 | +0.0000 | 0.00 |
| Smaller discount | 5 | 1.5 | 2.5 | +2.5978 | -1.1185 | -52,558,107.55 |
| Configured intervention | 10 | 1.5 | 5 | +5.4093 | -2.1792 | -102,396,508.78 |
| Larger discount | 15 | 1.5 | 7.5 | +8.4652 | -3.1736 | -149,120,885.89 |
| No competitor spillover | 10 | 1.5 | 0 | +5.4093 | +1.4659 | 68,878,875.70 |
| Lower competitor spillover | 10 | 1.5 | 2 | +5.4093 | +0.0078 | 368,721.91 |
| Lower elasticity | 10 | 0.5 | 5 | -5.1317 | -5.0357 | -236,619,591.10 |
| Higher elasticity | 10 | 2 | 5 | +11.1111 | -0.6340 | -29,791,816.32 |

The alternative combinations are illustrative assumptions.
The 5% and 15% scenarios pair discounts with proportionally
chosen spillover assumptions for sensitivity comparison;
this is not an estimated substitution relationship.

The default 10% experiment is the only configured intervention
evaluated by the existing binary treatment estimators.
Alternative prices are simulated, not independently identified
causal effects or optimal pricing recommendations.

The combined metric sums expected gross revenues across all
four marketplace environments for the assigned cohort.
It is not necessarily the objective of a single marketplace
or merchant and excludes all costs and commissions.

## 8. Reliability, Sensitivity and Identification

| Outcome | PLR bootstrap mean | Exploratory percentile interval | Valid runs |
|---|---:|---|---:|
| revenue_change | 34,316.87 | 23,381.03 to 45,838.07 | 300 |
| units_sold_change | 24.84 | 21.52 to 27.76 | 300 |

The bootstrap intervals apply to PLR rather than ATE or ATT.

| Outcome | PLR full sample | Common-support estimate | Signed difference (%) |
|---|---:|---:|---:|
| revenue_change | 33,289.64 | 33,334.95 | +0.1361 |
| units_sold_change | 24.32 | 24.12 | -0.8115 |

The PLR support comparison retains 68 products. The separate
ATT/AIPW empirical support diagnostics retain 16 treated and
57 control products. These are different diagnostic definitions.

ATT weighting reduces imbalance but leaves the maximum continuous
absolute SMD at 0.3225.
The effective control sample size is 46.38.
Alternative balancing is sensitivity evidence rather than a
replacement validated primary estimator.

Overall realized SCM mean absolute error against the synthetic
unconstrained expected-effect benchmark is INR 29,491.50.
The expected benchmark is generator-informed and is not an
observed paired realized counterfactual.

Revenue SCM gap sensitivity across early training cutoff,
original intervention and delayed evaluation specifications:

| Category | Minimum mean gap (INR) | Maximum mean gap (INR) |
|---|---:|---:|
| Beauty & Personal Care | 25,694.14 | 26,158.96 |
| Electronics | 24,544.43 | 24,922.67 |
| Fashion | 34,762.15 | 35,534.67 |
| Grocery & Daily Essentials | 13,140.04 | 14,049.78 |
| Home & Kitchen | 40,008.18 | 40,850.48 |

The sensitivity specifications do not redefine actual
treatment timing or train on post-treatment observations.

Pre-intervention placebo mean gaps range from INR
-10,403.50 to
20,841.90,
demonstrating residual model discrepancy even without treatment.

Out-of-fold propensity ROC AUC: 0.7919.
Out-of-fold propensity Brier score: 0.1329.
Five-fold cross-fitting improves estimation discipline;
predictive performance does not demonstrate causal identification.

### Direct DoWhy Identification

| Outcome | Additive DoWhy estimate | Random-common-cause estimate |
|---|---:|---:|
| revenue_change | 40,004.52 | 39,939.34 |
| units_sold_change | 24.70 | 24.70 |

Graph-based identification is conditional on the assumed DAG.
The alternative latent-confounding graph does not establish
backdoor identification. The additive DoWhy and AIPW estimates
differ materially, reflecting model-specification sensitivity.

## 9. Recommended Experiment and Decision Framework

| Stage | Management action | Decision evidence |
|---|---|---|
| Data readiness | Acquire authorized transaction, competitor price, cost and inventory data | Verified provenance, schema, coverage and business definitions |
| Eligibility | Define eligible products and stable comparison units | Adequate overlap and pretreatment balance |
| Pilot design | Compare pre-approved discount levels with an unchanged-price control | Prospective power calculation and interference-aware assignment |
| Monitoring | Track revenue, contribution margin, units, inventory and competitor exposure | Prespecified business and risk metrics |
| Evaluation | Estimate direct and spillover effects separately | Uncertainty estimates, sensitivity and fit diagnostics |
| Scaling decision | Expand only if approved performance and risk criteria are satisfied | Real-data evidence and operational review |

Use Beauty & Personal Care as a candidate for initial
experimental planning, not as an automatic deployment choice.
Use the what-if simulator to assess assumptions before choosing
pilot price levels. Establish the actual decision thresholds
with the project owner rather than selecting them retrospectively.

## 10. Project Validation and Delivery Status

| Technical validation | Result |
|---|---|
| Complete execution groups | 9/9 |
| Existing core analysis stages | 18/18 |
| Managed analytical artifacts | 105/105 |
| Regression suites | 10/10 |
| Automated regression tests | 210/210 |
| Dashboard sections | 8/8 |
| Raw dataset preservation | PASS |
| Unexpected reproducibility differences | 0 |
| Original audit formal resolution | 12/18 (66.67%) |

The executive report is a separate management deliverable.
It does not modify or expand the managed analytical inventory.
These technical checks establish reproducibility within the
validated environment, not independently established causal validity.

## 11. Final Executive Conclusion

The synthetic research demonstrates why direct revenue lift
should be considered alongside spillover exposure, category
heterogeneity, uncertainty and inventory constraints.

The engine provides a reproducible research and decision-support
framework, but the current synthetic evidence is insufficient
to authorize real-world commercial pricing rollout.

Final next steps are real-data scope confirmation, independent
methodological review and deployment verification.

## 12. Supporting Documentation

- [SCM and DML Comparison](SCM_DML_COMPARISON.md)
- [ATE and CATE Analysis](ATE_CATE_ANALYSIS_REPORT.md)
- [Spillover Analysis](SPILLOVER_ANALYSIS_REPORT.md)
- [Pricing Scenario Analysis](PRICING_SCENARIO_ANALYSIS_REPORT.md)
- [Complete Execution Report](COMPLETE_PROJECT_EXECUTION_REPORT.md)
- [Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
- [Research Design](research_design.md)
- [SCM numerical results](../data/processed/scm_model_summary.csv)
- [ATE numerical results](../data/processed/dml_ate_results.csv)
- [CATE numerical results](../data/processed/dml_cate_results.csv)
- [Default scenario results](pricing_scenario_diagnostics/pricing_scenario_summary.csv)

## Addendum: Extended Requirements Alignment

The subsequent marketplace SCM and expanded DML sensitivity
analyses preserve the existing primary effect estimates.

Extended revenue ATE is approximately INR 21,343.27 per product
per day, compared with the primary estimate of INR 21,471.52.

Revenue prediction diagnostics improve, while the number of
products inside empirical common support decreases.

Marketplace-level uncalibrated donor cohorts produce weak
pretreatment fits for several categories, reinforcing the need
for model-specification caution.

The latest system validation covers 112 managed artifacts and
260 regression tests. Earlier execution counts in this report
describe the original executive report validation.

The management recommendation remains controlled validation
and category-specific pilot planning, not automatic commercial rollout.

See the [Requirements Compliance Report](INTERNSHIP_REQUIREMENTS_COMPLIANCE.md).
