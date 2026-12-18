# CAUSAL RESEARCH REVIEW

## Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Prepared by:** Project Team Leader

**Review Type:** Internal Causal Research Review

**Review Date:** 18 December 2026

**Review Status:** PASS WITH METHODOLOGICAL AND CAUSAL IDENTIFICATION LIMITATIONS

---

## 1. Research Objective

The objective of this project is to develop a causal inference framework for estimating the impact of algorithmic pricing interventions in a simulated multi-marketplace e-commerce environment.

The primary research objectives are:

- Estimate the impact of pricing interventions on revenue.
- Estimate the impact on product demand and units sold.
- Construct counterfactual outcomes using Synthetic Control Methods (SCM).
- Estimate adjusted product-level effects using Double Machine Learning (DML).
- Investigate cross-marketplace spillover effects.
- Evaluate causal estimates using simulation-generated benchmarks.
- Assess the robustness and limitations of the implemented methodologies.

This report evaluates the existing implementation, research design, causal assumptions, statistical results and methodological limitations.

This is an internal review conducted by the project team leader and should not be represented as an independent third-party audit.

---

## 2. Research Problem Understanding

Traditional pricing analysis may fail to distinguish causal treatment effects from changes caused by product characteristics, seasonality, promotions and other marketplace factors.

The project addresses this problem using a controlled synthetic pricing experiment.

### 2.1 Experimental Configuration

| Parameter | Value |
|---|---|
| Dataset type | Synthetic |
| Products | 100 |
| Marketplaces | 4 |
| Product categories | 5 |
| Products per category | 20 |
| Observation period | 365 days |
| Total panel observations | 146,000 |
| Treated products | 20 |
| Control products | 80 |
| Treated products per category | 4 |
| Control products per category | 16 |
| Treatment marketplace | Flipkart |
| Intervention day | 240 |
| Intervention date | 28 August 2025 |
| Price reduction | 10% |
| Pre-treatment period | 239 days |
| Post-treatment period | 126 days |
| Price elasticity | 1.5 |
| Configured spillover reduction | 5% |
| Random seed | 42 |

The simulated marketplaces are:

- Amazon India
- Flipkart
- Meesho
- Myntra

### 2.2 Direct and Spillover Exposure

| Exposure | Observations |
|---|---:|
| Direct treatment | 2,520 |
| Spillover treatment | 7,560 |
| Unexposed observations | 135,920 |
| Total | 146,000 |

The direct treatment is applied to eligible Flipkart products during the post-intervention period.

Spillover exposure is applied to the same treated products on the three competing marketplaces.

The spillover magnitude is imposed by the simulator and is not independently estimated from actual customer migration.

### 2.3 Theoretical Pricing Effects

Under the configured elasticity model, when the expected-demand floor is not binding:

- Price multiplier: 0.90
- Expected demand multiplier: 0.90^(-1.5) = 1.171214
- Expected revenue multiplier: 0.90 x 1.171214 = 1.054093

The theoretical direct effects are therefore:

- Price reduction: 10%
- Expected demand increase: approximately 17.12%
- Expected revenue increase: approximately 5.41%

These theoretical effects do not directly represent realized inventory-constrained sales.

### 2.4 Research Scope

The current project provides a simulation-based methodological framework.

The dataset does not contain actual marketplace transactions.

Real-world causal generalization is outside the established scope of the current implementation.

---

## 3. Causal DAG Review

The existing causal DAG identifies treatment assignment, baseline product characteristics, pricing intervention, demand, inventory and revenue relationships.

### 3.1 Principal Causal Variables

| Variable | Causal Role |
|---|---|
| Product category | Baseline assignment and outcome predictor |
| Base price | Baseline confounder |
| Base demand | Baseline confounder |
| Treatment assignment | Exposure allocation |
| Post-treatment indicator | Intervention timing |
| Marketplace | Exposure and outcome context |
| Selling price | Treatment mediator |
| Promotion | Outcome predictor |
| Festival | Outcome predictor |
| Seasonality | Outcome predictor |
| Expected demand | Intermediate outcome |
| Realized demand | Intermediate outcome |
| Starting inventory | Sales constraint |
| Units sold | Outcome |
| Revenue | Outcome |
| Competitor average price | Potentially treatment-affected variable |

### 3.2 Direct Exposure Definition

Direct exposure depends on:

- Product treatment assignment.
- Post-intervention timing.
- Membership of the Flipkart marketplace.

The causal DAG should explicitly represent all three exposure conditions.

### 3.3 Spillover Exposure Definition

Spillover exposure depends on:

- Product treatment assignment.
- Post-intervention timing.
- Membership of an affected competing marketplace.
- Enabled spillover configuration.

The spillover mechanism is imposed by the simulation rather than inferred from observed customer substitution.

### 3.4 Candidate Adjustment Set

A candidate baseline adjustment set includes:

- Product category.
- Base price.
- Base demand.

Additional pre-treatment outcome characteristics may improve adjustment and predictive performance.

However, formal sufficiency of the adjustment set has not been established.

The complete category-level covariate pool is also relevant to the weighted treatment allocation mechanism.

### 3.5 DAG Review Findings

The existing DAG provides a useful conceptual representation.

Recommended improvements include:

- Explicit marketplace-specific treatment exposure.
- More detailed spillover exposure representation.
- Separation of untreated price and treatment-adjusted selling price.
- Separation of expected demand and realized demand.
- Explicit inventory constraints.
- Clear distinction between confounders, mediators and outcome predictors.
- Formal adjustment-set assessment.

**Assessment:** PASS WITH METHODOLOGICAL LIMITATIONS.

---

## 4. Treatment and Control Design Review

### 4.1 Treatment Assignment Mechanism

The product generator uses covariate-dependent weighted random sampling without replacement.

The selection weight is based on:

selection_weight = base_demand / base_price

Four products are selected within each category.

This is not uniform randomized treatment assignment.

The selection weight is not equivalent to the final treatment inclusion probability.

The fixed category-level allocation also creates dependence between treatment assignments.

### 4.2 Treatment-Control Distribution

| Category | Treated | Control |
|---|---:|---:|
| Beauty & Personal Care | 4 | 16 |
| Electronics | 4 | 16 |
| Fashion | 4 | 16 |
| Grocery & Daily Essentials | 4 | 16 |
| Home & Kitchen | 4 | 16 |
| Total | 20 | 80 |

Category-level allocation is balanced in terms of group counts.

However, equal category allocation does not establish balance in continuous product characteristics.

### 4.3 Baseline Covariate Balance

Previously verified standardized mean differences are:

| Variable | SMD |
|---|---:|
| Base price | -0.752 |
| Base demand | 0.944 |
| Average pre-treatment selling price | -0.753 |
| Average pre-treatment units sold | 0.948 |
| Average pre-treatment revenue | -0.139 |

All five variables exceed the absolute SMD threshold of 0.1.

Four variables exceed an absolute SMD of 0.5.

These results indicate substantial baseline treatment-control imbalance.

### 4.4 Interpretation

Unadjusted treatment-control comparisons may reflect baseline product differences rather than treatment effects alone.

Covariate adjustment, overlap assessment and sensitivity analysis are therefore necessary.

**Assessment:** PASS WITH SIGNIFICANT BASELINE IMBALANCE.

---

## 5. Confounder Identification

### 5.1 Baseline Confounders

The treatment assignment mechanism depends on base price and base demand.

Product category determines the treatment allocation groups.

These variables are important candidates for confounding adjustment.

### 5.2 Existing DML Features

The current DML implementation uses:

1. Base price.
2. Base demand.
3. Product category.
4. Average pre-treatment selling price.
5. Average pre-treatment units sold.
6. Average pre-treatment revenue.

The reviewed feature set does not contain obvious post-treatment outcome leakage.

Preprocessing is fitted within the cross-fitting training folds.

### 5.3 Additional Available Predictors

Additional pre-treatment variables include:

- Promotion rate.
- Festival rate.
- Average seasonal factor.

Their variation and relevance should be evaluated before inclusion.

Some variables may have limited variation across products.

### 5.4 Mediator and Post-Treatment Variables

Selling price is directly affected by the pricing intervention.

Expected demand, realized demand and units sold are part of the causal outcome pathway.

Competitor average price may also be affected by treatment.

These variables should not automatically be included as post-treatment controls when estimating total treatment effects.

### 5.5 Remaining Limitations

- Formal adjustment-set sufficiency has not been established.
- Out-of-fold nuisance model performance has not been evaluated.
- Hyperparameter sensitivity remains limited.
- Residual imbalance remains after common-support restriction.

**Assessment:** PASS WITH ADJUSTMENT LIMITATIONS.

---

## 6. Parallel Trends Assessment

The existing analysis evaluates treated and control outcomes during the 239-day pre-treatment period.

### 6.1 Pre-Treatment Trend Correlation

| Outcome | Correlation |
|---|---:|
| Units sold | 0.9636 |
| Revenue | 0.9447 |

Both outcomes demonstrate strong positive pre-treatment trend correlations.

### 6.2 Estimated Pre-Treatment Slopes

| Outcome | Treated Slope | Control Slope |
|---|---:|---:|
| Units sold | -0.1335 | -0.0924 |
| Revenue | -449.5652 | -507.1558 |

The slopes are not identical.

### 6.3 Interpretation

High correlation indicates similar temporal movement.

However, high correlation alone does not establish parallel trends.

Shared seasonality and common simulated demand factors may contribute to the observed correlation.

SCM does not require the conventional difference-in-differences parallel trends assumption in exactly the same form, but it requires credible counterfactual relationships.

### 6.4 Recommendations

- Evaluate differential pre-treatment trends.
- Examine category-specific trend patterns.
- Account for serial dependence.
- Perform additional temporal validation.
- Assess stability across alternative pre-treatment windows.

**Assessment:** PASS WITH METHODOLOGICAL LIMITATIONS.

---

## 7. Synthetic Control Methodology Review

### 7.1 Donor Screening

The donor-screening analysis evaluates:

- Revenue correlation.
- Revenue RMSE.
- Normalized RMSE.
- Standardized RMSE.
- Baseline price differences.
- Baseline demand differences.

A total of 320 treated-control comparisons are available.

The screening is diagnostic.

The current weight optimization still uses all 16 same-category control products as candidate donors.

### 7.2 Weight Optimization

The existing SCM implementation uses:

- Category-specific treated daily mean outcomes.
- Same-category control products.
- Non-negative donor weights.
- Donor weights constrained to sum to one.
- Pre-treatment outcome fitting.
- SLSQP optimization.

The optimized weights were previously verified to satisfy the non-negativity and sum-to-one constraints.

### 7.3 Pre-Treatment Fit

| Category | Active Donors | Pre-Treatment NRMSE |
|---|---:|---:|
| Beauty & Personal Care | 15 | 7.1791% |
| Electronics | 14 | 6.8857% |
| Fashion | 13 | 6.3851% |
| Grocery & Daily Essentials | 13 | 8.1551% |
| Home & Kitchen | 12 | 5.3928% |

Total active donors: 67 out of 80 candidate donors.

Average pre-treatment NRMSE: approximately 6.80%.

The results provide supportive evidence of pre-treatment fit.

They do not independently establish post-treatment counterfactual validity.

### 7.4 Estimated Revenue Gaps

| Category | Mean Daily Revenue Gap |
|---|---:|
| Beauty & Personal Care | 26,158.96 |
| Electronics | 24,544.43 |
| Fashion | 35,534.67 |
| Grocery & Daily Essentials | 13,849.06 |
| Home & Kitchen | 40,353.89 |

Overall mean daily revenue gap: approximately 28,088.21.

These values represent daily gaps for the average treated product within each category.

They should not be interpreted as total category revenue effects.

The cumulative gap is the sum of daily average-product gaps rather than the total effect across all treated products.

### 7.5 Placebo-in-Time Assessment

The false intervention date is Day 180.

| Category | Mean Placebo Gap |
|---|---:|
| Beauty & Personal Care | 10,434.93 |
| Electronics | -8,958.62 |
| Fashion | -7,468.75 |
| Grocery & Daily Essentials | -5,378.80 |
| Home & Kitchen | 810.94 |

The placebo-in-time results are mixed.

Several categories exhibit noticeable gaps before the actual intervention.

Additional temporal validation is required.

### 7.6 Placebo-in-Space Assessment

The existing analysis uses:

- 500 unique placebo combinations per category.
- Five product categories.
- 2,500 total placebo simulations.
- Four pseudo-treated products per placebo combination.

Actual treatment allocation uses covariate-dependent weighted sampling.

Placebo groups are sampled from the control products.

The actual and placebo assignment mechanisms are therefore not directly exchangeable.

The actual SCM also has a different candidate donor pool size from the placebo models.

The empirical placebo results should be interpreted as diagnostic evidence rather than exact randomization inference.

### 7.7 Corrected Statistical Significance Results

| Category | Actual RMSPE Ratio | Extreme Placebos | Empirical p-value | Holm-adjusted p-value |
|---|---:|---:|---:|---:|
| Beauty & Personal Care | 1.1945 | 0 | 0.001996 | 0.009980 |
| Electronics | 1.2072 | 0 | 0.001996 | 0.009980 |
| Fashion | 1.2628 | 0 | 0.001996 | 0.009980 |
| Grocery & Daily Essentials | 1.0989 | 8 | 0.017964 | 0.017964 |
| Home & Kitchen | 1.2631 | 0 | 0.001996 | 0.009980 |

The empirical p-value is calculated using:

p = (extreme_placebo_count + 1) / (placebo_runs + 1)

All five adjusted p-values are below the nominal 0.05 threshold.

However, formal inferential validity remains limited by the placebo assignment design.

The stored p-value calculations and Holm adjustment were previously verified.

Extreme placebo counts were not independently reconstructed from every placebo ratio during this review.

### 7.8 Robustness Analysis

The existing robustness analysis evaluates:

- Intervention Day 230.
- Intervention Day 240.
- Intervention Day 250.
- Revenue.
- Units sold.
- Five product categories.

All 30 tested configurations produce positive mean post-treatment gaps.

However:

| Intervention Day | Training Days | Evaluation Days | Limitation |
|---|---:|---:|---|
| 230 | 229 | 136 | Includes 10 untreated evaluation days |
| 240 | 239 | 126 | Correct intervention specification |
| 250 | 249 | 116 | Includes 10 actual treated training days |

The Day-250 specification introduces treatment contamination into the training period.

These results demonstrate directional stability under the tested date-misspecification scenarios.

They do not establish contamination-free robustness.

### 7.9 Three-Model SCM Comparison

Three SCM approaches are currently available:

1. Original realized-revenue SCM.
2. Expected-revenue diagnostic using original SCM weights.
3. Independently optimized expected-revenue SCM.

The original SCM uses observable simulated realized revenue.

The expected-revenue approaches use simulator-generated expected demand.

| Model | MAE | RMSE | Bias | Correlation |
|---|---:|---:|---:|---:|
| Original realized SCM | 29,491.50 | 38,158.97 | 755.32 | 0.2911 |
| Expected-revenue diagnostic | 12,654.20 | 18,884.07 | -618.84 | 0.4856 |
| Independent expected SCM | 12,867.78 | 19,052.95 | -1,206.17 | 0.4725 |

All three models were compared over 630 common category-date observations.

The expected-revenue diagnostic reduces MAE by approximately 57.09%.

The independently optimized expected-revenue SCM reduces MAE by approximately 56.37%.

The independently optimized expected-revenue SCM achieves an average pre-treatment NRMSE of approximately 3.78%.

These improvements must be interpreted cautiously because the expected-revenue models use simulator information and are more closely aligned with the expected-outcome benchmark.

They do not establish superior real-world predictive performance.

### 7.10 Ground-Truth Limitations

The existing simulation ground truth represents expected unconstrained demand and revenue.

Realized revenue includes:

- Poisson demand randomness.
- Inventory constraints.
- Price rounding.

A paired inventory-constrained realized counterfactual is not currently available.

Consequently, comparisons between realized SCM outcomes and expected ground truth are not fully estimand-aligned.

### 7.11 SCM Final Assessment

The SCM implementation is operational and produces reproducible category-level counterfactual estimates.

Important limitations remain in donor sensitivity, counterfactual stability, placebo inference, robustness design and ground-truth alignment.

**Assessment:** PASS WITH METHODOLOGICAL AND INFERENCE LIMITATIONS.

---

## 8. Double Machine Learning Review

### 8.1 Product-Level Data Preparation

The DML implementation uses:

- Flipkart marketplace observations.
- 100 product-level records.
- 20 treated products.
- 80 control products.
- Pre-treatment daily average outcomes.
- Post-treatment daily average outcomes.

The outcome variables are:

- Revenue change.
- Units sold change.

Each change is calculated as the post-treatment daily average minus the pre-treatment daily average.

### 8.2 Existing DML Implementation

The main implementation uses:

- Ridge Regression for outcome prediction.
- Logistic Regression for propensity estimation.
- Numerical feature scaling.
- Categorical feature encoding.
- Five-fold stratified cross-fitting.
- Orthogonal residualization.
- Propensity clipping between 0.01 and 0.99.

The observed cross-fitted propensity range did not require active clipping.

### 8.3 Estimand Assessment

The current estimator is a partially linear DML residualized treatment coefficient.

It is not explicitly an ATT-specific estimator.

Under suitable identification assumptions and a constant treatment effect, the coefficient may identify an average causal effect.

Under heterogeneous treatment effects, its interpretation may involve overlap-related weighting.

The current estimates should therefore be reported as partially linear DML estimated treatment effects.

### 8.4 Primary DML Results

| Outcome | Estimate | Standard Error | 95% CI Lower | 95% CI Upper |
|---|---:|---:|---:|---:|
| Revenue change | 33,289.64 | 4,628.68 | 24,217.42 | 42,361.85 |
| Units sold change | 24.3224 | 1.5413 | 21.3013 | 27.3434 |

Both nominal confidence intervals exclude zero.

These intervals depend on the implemented variance estimator and its underlying assumptions.

They do not establish unconditional causal validity.

### 8.5 Bootstrap Inference

The bootstrap implementation uses:

- Stratified product-level resampling.
- 300 bootstrap iterations.
- Treatment-group sample sizes preserved.
- Group-aware cross-fitting to prevent duplicate-product leakage.

| Metric | Revenue Change | Units Sold Change |
|---|---:|---:|
| Bootstrap-specific original estimate | 33,829.39 | 24.4947 |
| Bootstrap mean | 34,316.87 | 24.8402 |
| Bootstrap standard error | 5,701.58 | 1.5969 |
| 95% CI lower | 23,381.03 | 21.5153 |
| 95% CI upper | 45,838.07 | 27.7644 |
| Valid bootstrap runs | 300 | 300 |
| Reported failed runs | 0 | 0 |

The main DML implementation and bootstrap procedure use different cross-fitting splitters.

The bootstrap-specific original estimate should not be described as a refined or superior model estimate.

Individual bootstrap estimates are not currently exported.

The bootstrap procedure does not establish exact confidence interval coverage or remove confounding bias.

### 8.6 SCM and DML Comparison

| Method | Revenue Effect or Gap | Units Sold Effect or Gap |
|---|---:|---:|
| Original SCM | 28,088.21 | Approximately 26.13 |
| Primary DML | 33,289.64 | 24.3224 |
| Bootstrap-specific DML baseline | 33,829.39 | 24.4947 |

Both approaches produce positive estimated effects.

However, SCM and DML use different estimators, aggregation procedures and statistical targets.

Their numerical differences do not establish that one method is more accurate than the other.

### 8.7 DML Limitations

- Explicit ATT estimation is not implemented.
- Product-level sample size is limited.
- Formal adjustment sufficiency is not established.
- Nuisance model predictive performance has not been evaluated.
- Treatment-effect heterogeneity has not been explicitly assessed.
- Main and bootstrap cross-fitting strategies differ.
- Bootstrap failure handling requires improvement.
- Individual bootstrap estimates are unavailable.
- Estimand-aligned ground-truth comparison remains pending.

**Assessment:** PASS WITH ESTIMAND AND INFERENCE LIMITATIONS.

---

## 9. Propensity Score and Common Support Review

### 9.1 Propensity Score Distribution

The diagnostic propensity model is fitted using the full product sample.

These in-sample diagnostic scores are different from the cross-fitted propensity predictions used in the main DML estimator.

| Group | Count | Mean | Minimum | Maximum |
|---|---:|---:|---:|---:|
| Control | 80 | 0.167575 | 0.026283 | 0.500809 |
| Treated | 20 | 0.329740 | 0.104609 | 0.585302 |

The common-support interval is approximately:

0.104609 to 0.500809.

### 9.2 Common-Support Sample

| Group | Full Sample | Retained | Excluded |
|---|---:|---:|---:|
| Control | 80 | 52 | 28 |
| Treated | 20 | 16 | 4 |
| Total | 100 | 68 | 32 |

The restriction retains 68% of the original sample.

### 9.3 Effect Stability

| Outcome | Full Sample | Common Support | Percentage Difference |
|---|---:|---:|---:|
| Revenue change | 33,289.64 | 33,334.95 | +0.1361% |
| Units sold change | 24.3224 | 24.1250 | -0.8115% |

Both numerical differences are below 1% in absolute magnitude.

This indicates numerical stability under the particular restriction.

It does not establish that confounding has been eliminated.

### 9.4 Covariate Balance After Restriction

| Variable | Full Sample SMD | Common Support SMD |
|---|---:|---:|
| Base price | -0.7518 | -0.1558 |
| Base demand | 0.9440 | 0.3141 |
| Pre-treatment average price | -0.7526 | -0.1565 |
| Pre-treatment average units sold | 0.9485 | 0.3208 |
| Pre-treatment average revenue | -0.1392 | -0.0099 |

Mean absolute SMD before restriction: approximately 0.7072.

Mean absolute SMD after restriction: approximately 0.1914.

Relative reduction: approximately 72.9%.

All five measured covariates improve.

However, four out of five remain above the absolute SMD threshold of 0.1.

### 9.5 Category-Level Common Support

| Category | Retained Control | Retained Treated | Total Retained |
|---|---:|---:|---:|
| Beauty & Personal Care | 10 | 4 | 14 |
| Electronics | 9 | 4 | 13 |
| Fashion | 9 | 2 | 11 |
| Grocery & Daily Essentials | 13 | 2 | 15 |
| Home & Kitchen | 11 | 4 | 15 |
| Total | 52 | 16 | 68 |

Fashion and Grocery & Daily Essentials each lose 50% of their treated products.

The restriction changes the target population and category composition.

### 9.6 Remaining Limitations

- In-sample propensity diagnostics may be optimistic.
- Min-max common support does not establish adequate local overlap.
- Residual covariate imbalance remains.
- Common-support uncertainty intervals are unavailable.
- Formal positivity is not established by the empirical overlap interval.

**Assessment:** PASS WITH LIMITED OVERLAP AND RESIDUAL IMBALANCE.

---

## 10. Causal Identification Assumptions

### 10.1 Conditional Exchangeability

The known treatment allocation mechanism uses baseline product characteristics and fixed category-level allocation.

Conditional exchangeability is plausible under the specified simulation mechanism and an adequate adjustment set.

However, the sufficiency of the implemented adjustment set has not been formally established.

### 10.2 Positivity

The weighted sampling design permits alternative treatment allocations when selection weights are valid and strictly positive.

However, empirical overlap is limited.

Only 68 of 100 products remain within the implemented common-support interval.

Structural positivity and empirical overlap should be distinguished.

### 10.3 Consistency

The intervention is explicitly defined as a configured 10% reduction relative to the untreated Flipkart price.

The simulator implements explicit treatment and spillover indicators.

Consistency is supported by the specified simulation design and exposure definitions.

### 10.4 No Anticipation

Direct treatment and spillover are activated only from Day 240.

The implemented outcome equations do not activate these interventions during the pre-treatment period.

No anticipation is therefore supported by the simulation design.

### 10.5 Interference and SUTVA

The complete product-marketplace panel intentionally includes cross-marketplace spillover.

The conventional marketplace-level no-interference assumption is therefore not satisfied.

Cross-product substitution is not explicitly modeled.

An exposure mapping that distinguishes direct treatment and spillover is more appropriate than a single binary marketplace-level treatment indicator.

### 10.6 SCM Identification

The SCM implementation provides supportive pre-treatment fit and constrained donor weights.

However:

- Counterfactual stability is not formally established.
- Donor sensitivity remains incomplete.
- Placebo assignment mechanisms differ.
- Robustness training contamination remains.

### 10.7 DML Identification

The DML implementation provides cross-fitting and orthogonal residualization.

However:

- Formal adjustment sufficiency is not established.
- Residual imbalance remains.
- Nuisance model adequacy is not independently evaluated.
- Explicit ATT estimation is unavailable.
- Dependence and treatment heterogeneity require additional assessment.

### 10.8 Formal Causal Identification Implementation

The causal_analysis directory contains no visible implementation file.

A repository-wide search of tracked Python files for DoWhy imports and identification or refutation functions did not identify a DoWhy implementation.

The identified estimate_effect references belong to a custom DML function.

Formal DoWhy-based identification and refutation remain proposed development tasks.

The absence of DoWhy does not automatically invalidate SCM or DML.

Similarly, implementing DoWhy would not independently prove causal validity.

### 10.9 Final Identification Assessment

| Assumption | Assessment |
|---|---|
| Well-defined treatment | Supported by design |
| Consistency | Supported by design |
| No anticipation | Supported by design |
| Unconditional exchangeability | Not justified |
| Conditional exchangeability | Plausible under simulation assumptions |
| Positivity | Limited empirical support |
| Marketplace-level no interference | Violated by design |
| Cross-product no interference | Consistent with modeled equations |
| Sufficient adjustment set | Not established |
| SCM counterfactual stability | Not established |
| DML nuisance model adequacy | Not established |
| Formal inference validity | Not established |
| Real-world generalization | Not established |

**Assessment:** COMPLETED WITH CAUSAL IDENTIFICATION LIMITATIONS.

---

## 11. Research Limitations

The following limitations apply to the current project:

1. The dataset is synthetic and does not represent actual marketplace transactions.
2. Treatment allocation is covariate-dependent rather than uniformly randomized.
3. Treatment-control baseline imbalance is substantial.
4. Fixed category allocation creates dependence between treatment assignments.
5. Empirical common support is incomplete.
6. Residual imbalance remains after common-support restriction.
7. Common-support restriction changes the target population.
8. High pre-treatment correlation does not establish parallel trends.
9. SCM donor screening is diagnostic rather than integrated into optimization.
10. SCM counterfactual stability is not formally established.
11. Placebo-in-time results contain noticeable pre-intervention gaps.
12. Actual and placebo treatment assignment mechanisms differ.
13. Day-250 robustness training includes treated observations.
14. Alternative intervention specifications use unequal evaluation windows.
15. The current DML estimator is not explicitly ATT-specific.
16. DML nuisance model predictive performance has not been evaluated.
17. Main and bootstrap cross-fitting procedures differ.
18. Bootstrap confidence interval coverage has not been independently established.
19. Individual bootstrap estimates are not exported.
20. Expected-revenue SCM uses simulator-generated information.
21. Expected ground truth differs from realized inventory-constrained outcomes.
22. Paired realized counterfactual outcomes are unavailable.
23. Marketplace-level interference is intentionally present.
24. Separate spillover causal estimation remains pending.
25. Formal causal identification and refutation implementation remains pending.
26. Some existing research documents contain outdated numerical or methodological descriptions.
27. The review is an internal self-assessment rather than an independent audit.

These limitations should be disclosed when presenting the project results.

---

## 12. Issues Identified

The following consolidated issue register incorporates the existing technical audit findings and additional research review findings.

Related findings have been grouped to reduce duplication.

### 12.1 High-Priority Issues

| Issue ID | Finding | Reference |
|---|---|---|
| CRR-01 | Covariate-dependent assignment and baseline imbalance | AUD-13 |
| CRR-02 | Limited common support, residual imbalance and changed target population | AUD-14 |
| CRR-03 | Formal causal identification and sufficient adjustment set not established | AUD-18 |
| CRR-04 | Separate cross-marketplace spillover estimation pending | AUD-18 |
| CRR-05 | Actual and placebo assignment mechanism mismatch | AUD-03 |
| CRR-06 | Intervention-date robustness training contamination | AUD-04 |
| CRR-07 | DML estimand not explicitly ATT-specific | AUD-05 |
| CRR-08 | Expected-revenue SCM depends on simulator information | AUD-06 |
| CRR-09 | Expected ground truth and realized outcomes mismatch | AUD-11 |
| CRR-10 | SCM counterfactual relationship stability not established | Task 3 |
| CRR-11 | Bootstrap exception handling and inference validation insufficient | AUD-08 |
| CRR-12 | SCM donor screening not integrated into optimization | Task 3 |
| CRR-13 | Outdated statistical significance results in research reports | Task 3 |
| CRR-14 | SCM aggregation and primary DML estimate interpretation require correction | Task 3 |
| CRR-15 | Three additional SCM scripts not integrated into automated pipeline | AUD-01 |

### 12.2 Medium-Priority Issues

| Issue ID | Finding | Reference |
|---|---|---|
| CRR-16 | Main and bootstrap cross-fitting inconsistency | AUD-07 |
| CRR-17 | Parallel trend assessment insufficient | Task 3 |
| CRR-18 | Noticeable placebo-in-time gaps | AUD-10 |
| CRR-19 | DML nuisance model performance not evaluated | Task 3 |
| CRR-20 | Common-support uncertainty intervals missing | Task 3 |
| CRR-21 | Treatment assignment dependence not addressed in inference | Task 3 |
| CRR-22 | Individual bootstrap estimates not exported | AUD-15 |
| CRR-23 | Input and output validation safeguards insufficient | AUD-12 |
| CRR-24 | Pipeline failure exit status missing | AUD-02 |
| CRR-25 | Hardcoded configuration parameters | AUD-16 |
| CRR-26 | Data-generation outputs saved before final validation | AUD-17 |
| CRR-27 | Research design, DAG and comparative documentation incomplete | Task 3 |
| CRR-28 | Treatment-effect heterogeneity not explicitly assessed | Task 3 |

### 12.3 Low-Priority Issues

| Issue ID | Finding | Reference |
|---|---|---|
| CRR-29 | absolute_difference stores signed differences | AUD-09 |
| CRR-30 | Minor documentation, variable naming and code organization issues | Task 3 |

### 12.4 Issue Summary

| Priority | Count |
|---|---:|
| High | 15 |
| Medium | 13 |
| Low | 2 |
| Total | 30 |

These are consolidated issue groups rather than 30 independent software defects.

The priorities represent the internal reviewer's assessment.

The issues remain outstanding unless separately corrected and verified.

### 12.5 Previously Corrected Documentation

The README was previously corrected to:

- Remove unrelated Amazon dataset report content.
- Clarify covariate-dependent treatment assignment.
- Update dashboard implementation information.
- Include expected-revenue SCM approaches.
- Clarify the partially linear DML estimator.
- Update the project structure.
- Improve research limitation disclosures.

These corrected README findings are not separately counted as outstanding issue groups.

---

## 13. Recommendations

### 13.1 Methodological Recommendations

| ID | Recommendation | Related Issues |
|---|---|---|
| REC-01 | Implement DAG-based causal identification and appropriate refutation tests | CRR-03 |
| REC-02 | Implement explicit estimand-aligned ATT estimation | CRR-07 |
| REC-03 | Improve covariate balance and overlap diagnostics | CRR-01, CRR-02 |
| REC-04 | Develop assignment-aligned placebo methodology | CRR-05 |
| REC-05 | Implement contamination-free robustness checks | CRR-06 |
| REC-06 | Develop separate cross-marketplace spillover estimation | CRR-04 |
| REC-07 | Develop inventory-constrained counterfactual benchmarks | CRR-09 |
| REC-08 | Evaluate SCM donor sensitivity and temporal stability | CRR-10, CRR-12, CRR-18 |
| REC-09 | Improve bootstrap inference safeguards | CRR-11, CRR-21 |
| REC-10 | Separate observable-outcome models from simulator-dependent benchmarks | CRR-08 |

### 13.2 Technical and Documentation Recommendations

| ID | Recommendation | Related Issues |
|---|---|---|
| REC-11 | Integrate all 17 existing analysis scripts into the automated pipeline | CRR-15 |
| REC-12 | Return a non-zero process exit status when pipeline execution fails | CRR-24 |
| REC-13 | Align main and bootstrap cross-fitting procedures | CRR-16 |
| REC-14 | Export individual bootstrap estimates and failure logs | CRR-11, CRR-22 |
| REC-15 | Add comprehensive input and output validation | CRR-23 |
| REC-16 | Centralize intervention and configuration parameters | CRR-25 |
| REC-17 | Validate generated datasets before saving | CRR-26 |
| REC-18 | Evaluate out-of-fold nuisance model performance | CRR-19 |
| REC-19 | Calculate common-support uncertainty intervals | CRR-20 |
| REC-20 | Assess differential pre-treatment trends | CRR-17 |
| REC-21 | Evaluate treatment-effect heterogeneity | CRR-28 |
| REC-22 | Correct outdated statistical significance results | CRR-13 |
| REC-23 | Update research design and causal DAG documentation | CRR-27 |
| REC-24 | Correct SCM aggregation and DML estimand terminology | CRR-14 |
| REC-25 | Correct minor column naming and code organization issues | CRR-29, CRR-30 |

### 13.3 Proposed Implementation Roadmap

| Target Date | Development Phase |
|---|---|
| 18-19 December 2026 | Complete causal research review |
| 20 December 2026 | Complete and review EDA deliverables |
| 21-23 December 2026 | Advanced SCM, DML and identification improvements |
| 24-26 December 2026 | Spillover estimation and counterfactual evaluation |
| 27-29 December 2026 | Dashboard integration and system testing |
| 30 December 2026 - 2 January 2027 | Final research documentation |
| 3-4 January 2027 | Presentation, demonstration and viva preparation |
| 5 January 2027 | Final project submission |

This roadmap is proposed and remains subject to implementation feasibility, verification and team approval.

Existing baseline models and datasets should be preserved.

Methodological changes should be implemented and tested separately before acceptance.

---

## 14. Final Conclusion

### 14.1 Technical Evidence

The previous internal pipeline validation established:

- 14 automated pipeline scripts executed successfully.
- Three additional SCM scripts executed successfully.
- 17 total successful script executions.
- 25 expected processed CSV outputs were available and reviewed.
- Detailed SCM and DML structural validations were performed.
- No reported bootstrap failures across 300 iterations.
- Reproducibility checks supported numerical consistency within the tested tolerances.

The 17 scripts are not yet integrated into a single automated pipeline.

The previous reproducibility checks established numerical consistency rather than byte-identical outputs.

### 14.2 Research Evidence

The existing implementation demonstrates:

- Explicit simulation-based treatment and spillover exposure.
- Category-level synthetic counterfactual estimation.
- Positive estimated post-treatment SCM revenue gaps.
- Positive partially linear DML estimates.
- Supportive pre-treatment SCM fit.
- Numerical stability under the tested common-support restriction.
- Bootstrap uncertainty estimation.
- Comparative expected-revenue SCM diagnostics.

### 14.3 Outstanding Methodological Requirements

Important requirements remain:

- Formal causal identification.
- Explicit ATT estimation.
- Improved overlap and covariate balance assessment.
- Assignment-aligned placebo inference.
- Contamination-free robustness analysis.
- Separate spillover causal estimation.
- Estimand-aligned counterfactual evaluation.
- Improved bootstrap and pipeline safeguards.
- Research documentation corrections.

### 14.4 Final Research Assessment

The Causal Inference & Synthetic Control Engine for Algorithmic Pricing provides an operational simulation-based framework for exploring causal pricing effects.

The implemented SCM and DML methods produce supportive methodological results, but these results depend on the simulation design, estimator assumptions and available validation procedures.

The current evidence does not establish unconditional causal validity or real-world marketplace effectiveness.

The project is suitable for continued methodological development and academic evaluation when its assumptions and limitations are clearly disclosed.

### 14.5 Final Review Status

**PASS WITH METHODOLOGICAL AND CAUSAL IDENTIFICATION LIMITATIONS**

The internal causal research review is complete at the document preparation stage.

Final file verification, repository submission and any required independent review remain separate acceptance steps.

No existing model implementation or raw dataset was modified during preparation of this report.

### 14.6 Evidence Sources

The review is based on the existing project files and previously verified terminal outputs, including:

- README.md
- reports/research_design.md
- reports/causal_dag.md
- reports/TREATMENT_CONTROL_VALIDATION.md
- reports/DML_ANALYSIS_REPORT.md
- reports/SCM_DML_COMPARISON.md
- reports/PIPELINE_VALIDATION_REPORT.md
- data_generation/generation_config.json
- data_generation/product_generator.py
- data_generation/daily_panel_generator.py
- evaluation/pre_treatment_trend_analysis.py
- evaluation/scm_donor_screening.py
- synthetic_control/scm_weight_optimization.py
- synthetic_control/expected_revenue_scm.py
- evaluation/scm_placebo_in_time.py
- evaluation/scm_placebo_in_space.py
- evaluation/scm_statistical_significance.py
- evaluation/scm_robustness_checks.py
- evaluation/scm_ground_truth_comparison.py
- evaluation/expected_scm_ground_truth_comparison.py
- evaluation/compare_three_scm_models.py
- dml/dml_data_preparation.py
- dml/dml_model.py
- dml/dml_propensity_diagnostics.py
- dml/dml_common_support_analysis.py
- dml/dml_bootstrap_inference.py
- data/processed/ analysis outputs

Not every stored metric was independently reconstructed from raw observations during this review.

No raw dataset regeneration was performed.

---

**End of Internal Causal Research Review**
