# Treatment and Control Group Validation Report

## 1. Objective

The objective of this analysis is to evaluate whether the treated and control product groups have comparable pre-treatment characteristics before applying causal inference methods.

## 2. Group Distribution

- Total products: 100
- Treated products: 20
- Control products: 80

Each of the five product categories contains 4 treated products and 16 control products.

## 3. Pre-Treatment Balance Results

| Variable | Treated Mean | Control Mean | SMD |
|---|---:|---:|---:|
| Base Price | 3277.834 | 5377.628 | -0.752 |
| Base Demand | 147.900 | 104.912 | 0.944 |
| Average Selling Price | 3210.770 | 5269.547 | -0.753 |
| Average Units Sold | 176.853 | 125.147 | 0.948 |
| Average Revenue | 598072.682 | 674673.495 | -0.139 |

## 4. Findings

1. Category-wise treatment allocation is balanced.
2. Base price shows substantial imbalance between treated and control products.
3. Base demand also shows substantial imbalance.
4. Average pre-treatment selling price and units sold reflect similar baseline differences.
5. Average revenue has comparatively smaller imbalance.

## 5. Conclusion

The initial treatment and control groups are category-balanced but are not sufficiently balanced in terms of baseline product characteristics.

These differences may introduce selection bias into causal effect estimation if they are not appropriately addressed.

The existing treatment assignment will therefore be retained for further investigation, while baseline imbalance and donor comparability will be considered during the SCM and DML design.

## 6. Next Steps

- Investigate treatment selection and baseline differences.
- Examine pre-treatment trends.
- Identify comparable control products.
- Evaluate suitable SCM donor pools.
- Finalize appropriate covariates for DML.
## 7. Pre-Treatment Trend Analysis

### Observation Period

1 January 2025 to 27 August 2025.

Only Flipkart marketplace observations were considered.

### Results

| Metric | Units Sold | Revenue |
|---|---:|---:|
| Treated average | 176.85 | 598072.68 |
| Control average | 125.15 | 674673.49 |
| Trend correlation | 0.9636 | 0.9447 |
| Treated slope | -0.1335 | -449.5652 |
| Control slope | -0.0924 | -507.1558 |

### Findings

1. Units sold show a strong positive trend correlation of 0.9636.
2. Revenue shows a strong positive trend correlation of 0.9447.
3. Both groups exhibit decreasing average trends during the pre-treatment period.
4. The treated and control groups have different baseline outcome levels.
5. The trend slopes are not identical, indicating that further trend analysis is required.

### Conclusion

The high correlations indicate that treated and control groups share similar daily movements during the pre-treatment period. However, these correlations do not establish the parallel trends assumption or confirm SCM donor suitability.

Further analysis is required at the individual product level, including pre-treatment fit, category matching and baseline characteristic comparisons.

## 8. SCM Donor Pool Screening

### Objective

The objective of donor screening is to identify suitable control products for constructing synthetic counterfactuals for treated Flipkart products.

### Screening Configuration

- Treated products: 20
- Control products: 80
- Category-matched candidates: 16 per treated product
- Total candidate comparisons: 320
- Observation period: 1 January to 27 August 2025
- Marketplace: Flipkart

### Screening Metrics

The following metrics were calculated:

- Revenue correlation
- Normalized RMSE
- Standardized RMSE
- Base price difference
- Base demand difference

### Overall Results

| Metric | Mean |
|---|---:|
| Revenue correlation | 0.436 |
| Normalized RMSE | 23.901 |
| Standardized RMSE | 1.057 |
| Base price difference (%) | 385.772 |
| Base demand difference (%) | 46.107 |

### Findings

1. The average revenue correlation indicates relatively weak individual donor trend similarity.
2. Significant differences exist between treated and control products in baseline price and demand.
3. Some candidates have relatively better trend similarity but substantial baseline characteristic differences.
4. Standardized RMSE and correlation are mathematically related when both series are standardized, so they should not be interpreted as independent fit measures.
5. Individual donor ranking alone is insufficient to establish synthetic control suitability.

### Conclusion

The initial category-matched donor pool does not demonstrate strong individual product-level comparability.

However, individual donor screening does not determine whether a weighted combination of multiple donor products can reproduce the treated product's pre-treatment outcome trajectory.

Therefore, the next stage will evaluate optimized synthetic control weights and pre-treatment Mean Squared Prediction Error (MSPE).

No final donor products have been selected at this stage.
## 9. Category-Level Synthetic Control Model Results

### Model Configuration

- Marketplace: Flipkart
- Treatment products: 20
- Control products: 80
- Categories: 5
- Treated products per category: 4
- Control donors per category: 16
- Pre-treatment period: 1 January – 27 August 2025
- Post-treatment period: 28 August – 31 December 2025
- Optimization: SLSQP
- Weight constraints: Non-negative weights summing to 1

### Results

| Category | Pre-treatment RMSE | Normalized RMSE | Active Donors |
|---|---:|---:|---:|
| Beauty & Personal Care | 38,912.03 | 7.18% | 15 |
| Electronics | 33,336.62 | 6.89% | 14 |
| Fashion | 47,462.68 | 6.39% | 13 |
| Grocery & Daily Essentials | 29,641.32 | 8.16% | 13 |
| Home & Kitchen | 46,237.75 | 5.39% | 12 |

### Mean Post-Treatment Revenue Gap

| Category | Mean Daily Revenue Gap |
|---|---:|
| Beauty & Personal Care | 26,158.96 |
| Electronics | 24,544.43 |
| Fashion | 35,534.67 |
| Grocery & Daily Essentials | 13,849.06 |
| Home & Kitchen | 40,353.89 |

### Findings

1. All five category-level SCM models executed successfully.
2. Pre-treatment normalized RMSE ranged from 5.39% to 8.16%.
3. Between 12 and 15 control donors received positive weights in each category.
4. All five categories showed positive mean post-treatment revenue gaps.
5. The results indicate promising preliminary counterfactual fit, but do not independently establish causal effects.

### Limitations

- The model uses category-level average revenue rather than individual product-level treatment effects.
- Post-treatment gaps may contain stochastic variation and residual confounding.
- Donor-weight distribution and pre-treatment fit require further diagnostic testing.
- Placebo tests and comparison against simulated ground truth are required before drawing causal conclusions.

### Conclusion

The initial category-level Synthetic Control Models have been constructed successfully. The next stage is placebo validation and ground-truth comparison to assess whether the estimated treatment effects are credible within the simulated research environment.
## 10. Placebo-in-Time Validation

### Objective

A placebo-in-time test was conducted to examine whether the Synthetic Control Model detects revenue gaps during a period when no actual intervention had occurred.

### Configuration

- Actual intervention day: 240
- Fake intervention day: 180
- Fake pre-treatment period: Days 1–179
- Fake post-treatment period: Days 180–239
- Fake post-treatment observations: 60 days
- Marketplace: Flipkart

### Results

| Category | Pre-period RMSE | Mean Placebo Gap |
|---|---:|---:|
| Beauty & Personal Care | 37,226.98 | 10,434.93 |
| Electronics | 34,586.31 | -8,958.62 |
| Fashion | 49,415.53 | -7,468.75 |
| Grocery & Daily Essentials | 30,969.77 | -5,378.80 |
| Home & Kitchen | 47,063.90 | 810.94 |

### Findings

1. Placebo gaps were observed in all five categories.
2. Four categories showed noticeable placebo gaps relative to their actual estimated post-treatment revenue gaps.
3. Home & Kitchen showed a comparatively small placebo gap.
4. The direction of placebo gaps varied across categories.
5. These results indicate that pre-existing differences and model instability may influence some estimated treatment effects.

### Conclusion

The placebo-in-time test provides mixed validation evidence. The current category-level SCM estimates should be treated as preliminary rather than definitive causal estimates.

Further validation against the simulation's known ground-truth effects and additional placebo diagnostics is required.
## 11. Ground-Truth Comparison

### Objective

The estimated Synthetic Control Model (SCM) revenue gaps were compared with the theoretical ground-truth effects generated by the simulation.

The comparison includes only:
- Flipkart marketplace
- Treated products
- Direct intervention effects
- Post-intervention period (Days 240–365)

Both outcomes were aggregated at category and daily levels using average revenue per treated product.

### Category-wise Results

| Category | Mean SCM Gap | Mean Ground-Truth Gap | Normalized MAE |
|---|---:|---:|---:|
| Beauty & Personal Care | 26,158.96 | 24,789.40 | 121.84% |
| Electronics | 24,544.43 | 22,230.70 | 113.75% |
| Fashion | 35,534.67 | 33,937.37 | 107.90% |
| Grocery & Daily Essentials | 13,849.06 | 16,505.36 | 136.65% |
| Home & Kitchen | 40,353.89 | 39,201.57 | 83.66% |

### Overall Evaluation

- Total category-day observations: 630
- Mean Absolute Error (MAE): 29,491.50
- Root Mean Squared Error (RMSE): 38,158.97
- Overall bias: 755.32

### Findings

1. The average SCM revenue gap was relatively close to the theoretical ground-truth gap in all five categories.
2. The overall bias was comparatively small, indicating limited average overestimation across all observations.
3. Daily estimation errors were substantial, as shown by the MAE and RMSE.
4. Daily correlations between SCM estimates and ground truth were weak, ranging from approximately 0.24 to 0.34.
5. Normalized MAE exceeded 80% in every category, indicating that daily prediction errors were large relative to the average absolute ground-truth effect.

### Limitations

The ground-truth values
## 12. Placebo-in-Space Validation

> **Corrective Action Update (20 December 2026 - AUD-03):**
>
> This section records the historical placebo-in-space implementation.
> The original assignment mechanism and donor-pool mismatch identified
> in the pipeline audit has subsequently been technically corrected.
>
> The latest procedure uses weighted sampling without replacement
> within each assignment, selecting four pseudo-treated products
> from all 20 eligible products per category.
>
> The remaining 16 products form the complementary donor pool.
> A total of 500 Monte Carlo draws per category are generated,
> retaining repeated assignments across draws.
>
> The total number of Monte Carlo draws is 2500.
> All 2500 assignments were independently reconstructed and verified.
>
> Historical numerical results below should not be interpreted
> as the current corrected reference distribution.
>
> Refer to Section 12 of the
> [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
> and the corrected `data/processed/scm_placebo_in_space.csv`
> and `data/processed/scm_placebo_in_space_summary.csv` files.

### Objective

Placebo-in-space validation was performed to examine whether similar revenue gaps could be detected among products that did not receive the actual pricing intervention.

### Configuration

- Marketplace: Flipkart
- Actual treated products per category: 4
- Control products per category: 16
- Pseudo-treated products per simulation: 4
- Donor products per simulation: 12
- Placebo simulations: 20 per category
- Total simulations: 100
- Pre-treatment period: Days 1–239
- Post-treatment period: Days 240–365
- Random seed: 42

### Category-wise Results

| Category | Mean Absolute Placebo Gap | Actual SCM Gap |
|---|---:|---:|
| Beauty & Personal Care | 6,173.45 | 26,158.96 |
| Electronics | 4,840.49 | 24,544.43 |
| Fashion | 4,453.12 | 35,534.67 |
| Grocery & Daily Essentials | 4,468.63 | 13,849.06 |
| Home & Kitchen | 4,293.03 | 40,353.89 |

### Findings

1. Actual SCM revenue gaps were larger than the average absolute placebo gaps across all five categories.
2. Placebo gaps varied in both positive and negative directions.
3. One Electronics placebo simulation produced a gap larger than the actual category estimate.
4. Placebo simulations also showed variation in pre-treatment fit quality.
5. These findings are encouraging but do not independently establish statistical significance.

### Conclusion

The placebo-in-space test provides preliminary evidence that the estimated revenue gaps are larger than typical placebo gaps. However, additional inference using post-treatment to pre-treatment RMSPE ratios and empirical placebo p-values is required before drawing stronger causal conclusions.
## 13. Statistical Significance Testing

> **Corrective Action Update (20 December 2026 - AUD-03):**
>
> The historical statistical results below have been superseded
> by the weighted Monte Carlo randomization analysis.
>
> | Category | Monte Carlo p-value | Holm-adjusted p-value |
> |---|---:|---:|
> | Beauty & Personal Care | 0.011976 | 0.039920 |
> | Electronics | 0.009980 | 0.039920 |
> | Fashion | 0.011976 | 0.039920 |
> | Grocery & Daily Essentials | 0.077844 | 0.077844 |
> | Home & Kitchen | 0.007984 | 0.039920 |
>
> Four of the five categories satisfy the implemented
> 5 percent Holm-adjusted significance threshold.
>
> Grocery & Daily Essentials does not satisfy the threshold.
> This does not prove that the treatment effect is zero.
>
> The observed SCM RMSPE ratios remain unchanged.
> The revised p-values reflect the corrected assignment
> reference distribution.
>
> Interpretation remains conditional on the assumed sharp
> no-effect null, assignment validity and interference assumptions.
>
> The Monte Carlo analysis does not eliminate estimation bias
> or independently establish causal identification.
>
> Refer to Section 12 of the
> [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
> and `data/processed/scm_statistical_significance.csv`
> for the current validated results.

### Objective

Statistical significance testing was performed using the post-treatment to pre-treatment RMSPE ratio. The actual SCM results were compared against 500 unique placebo-in-space simulations per category.

### Results

| Category | Actual RMSPE Ratio | Placebo Median RMSPE Ratio | Actual / Placebo Median | Empirical p-value |
|---|---:|---:|---:|---:|
| Beauty & Personal Care | 1.4269 | 0.9749 | 1.4636 | 0.002 |
| Electronics | 1.4574 | 0.8582 | 1.6982 | 0.002 |
| Fashion | 1.5947 | 0.9798 | 1.6275 | 0.002 |
| Grocery & Daily Essentials | 1.2077 | 0.9151 | 1.3197 | 0.002 |
| Home & Kitchen | 1.5954 | 0.8906 | 1.7914 | 0.002 |

### Findings

1. A total of 500 unique placebo combinations were evaluated for each category.
2. Overall, 2,500 placebo simulations were completed without duplicate combinations within categories.
3. The actual RMSPE ratio exceeded all 500 placebo ratios in every category.
4. All five categories produced an empirical placebo p-value of 0.002.
5. The lowest actual-to-placebo median ratio was 1.3197 for Grocery & Daily Essentials, while the highest was 1.7914 for Home & Kitchen.

### Interpretation

The results indicate that the actual post-intervention divergence from the synthetic counterfactual is unusual relative to the generated placebo distribution.

However, statistical significance of the RMSPE ratio does not independently establish a positive causal treatment effect. Treatment allocation was not randomized, and the placebo simulations use products from the same synthetic data-generating process.

### Limitations

The empirical p-values are based on 500 placebo simulations and have a minimum possible corrected value of approximately 0.002. The findings should be interpreted as placebo-based statistical evidence rather than definitive causal proof.

### Conclusion

All five categories show statistically unusual post-intervention divergence relative to their placebo distributions at the 5% significance level. Additional robustness checks and methodological validation are required before drawing strong causal conclusions.
## 14. Robustness and Sensitivity Analysis

### Objective


> **Corrective Action Update (19 December 2026 - AUD-04):**
> The robustness results below represent the historical implementation.
> The Day-250 training contamination and Day-230 untreated evaluation
> observations have subsequently been corrected.
> The actual intervention remains fixed at Day 240.
> The Day-240 baseline results remain numerically unchanged.
> For the current sensitivity specifications and validated results, refer to
> [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
> and `data/processed/scm_robustness_results.csv`.

Robustness testing was performed to examine whether the SCM estimates remain consistent under alternative intervention dates and outcome variables.

Two outcomes were evaluated:

- Revenue
- Units Sold

Three intervention-date specifications were tested:

- Day 230
- Day 240 (original intervention date)
- Day 250

### Revenue Results

| Category | Day 230 | Day 240 | Day 250 |
|---|---:|---:|---:|
| Beauty & Personal Care | 24,234.36 | 26,158.96 | 24,479.83 |
| Electronics | 23,186.69 | 24,544.43 | 24,214.02 |
| Fashion | 30,185.93 | 35,534.67 | 33,704.87 |
| Grocery & Daily Essentials | 11,200.32 | 13,849.06 | 13,758.75 |
| Home & Kitchen | 35,798.84 | 40,353.89 | 40,210.25 |

All 15 category-date revenue estimates were positive.

### Units-Sold Results

| Category | Day 230 | Day 240 | Day 250 |
|---|---:|---:|---:|
| Beauty & Personal Care | 21.36 | 22.67 | 21.66 |
| Electronics | 21.17 | 22.87 | 22.61 |
| Fashion | 30.86 | 33.87 | 32.94 |
| Grocery & Daily Essentials | 22.65 | 24.54 | 23.66 |
| Home & Kitchen | 24.48 | 26.71 | 26.20 |

All 15 category-date units-sold estimates were positive.

### Findings

1. Positive average post-treatment gaps were observed across all categories for both outcome variables.
2. Revenue estimates remained reasonably consistent across the three tested intervention-date specifications.
3. The original Day 240 specification generally produced the largest revenue and units-sold gaps.
4. Units-sold RMSPE ratios were higher than revenue RMSPE ratios, indicating greater post-intervention divergence relative to pre-intervention fit.
5. The results provide preliminary evidence of sensitivity stability across the tested specifications.

### Limitations

Alternative intervention dates change the pre-treatment and post-treatment observation windows. Day 230 and Day 250 are sensitivity specifications, not actual intervention dates.

The analysis does not independently calculate statistical significance for each robustness specification. Positive SCM gaps and higher RMSPE ratios should not be interpreted as definitive causal proof.

### Conclusion

The SCM estimates remained positive across all five categories, three intervention-date specifications, and two outcome variables. Revenue estimates showed comparatively consistent patterns across the tested dates. These findings support the robustness of the observed patterns within the simulated dataset, subject to the limitations of the data-generating process and SCM design.
## 15. DML Bootstrap Inference

### Objective

Bootstrap inference was performed to evaluate the uncertainty and stability of the Double Machine Learning (DML) treatment-effect estimates.

### Methodology

- Bootstrap unit: Individual product.
- Original sample: 100 products.
- Treated products: 20.
- Control products: 80.
- Bootstrap iterations: 300.
- Sampling method: Stratified sampling with replacement, preserving the treatment and control group sizes.
- Cross-fitting: 5-fold Stratified Group K-Fold.
- Confidence interval: 95% percentile bootstrap interval.

### Results

> **Corrective Action Update (21 December 2026 - AUD-07):**
> The original DML estimate row in the following table
> records the historical bootstrap baseline.
> The corrected PLR bootstrap baseline is 33,289.64 for
> daily revenue change and 24.3224 for daily units sold change.
> These values exactly match the original main PLR estimates.
>
> Bootstrap means, standard errors, confidence intervals
> and iteration counts remain unchanged.
> The separately implemented ATT estimates are not covered
> by these PLR bootstrap confidence intervals.
>
> Refer to [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
> for the complete correction and validation evidence.

| Metric | Revenue Change | Units Sold Change |
|---|---:|---:|
| Original DML estimate | 33,829.39 | 24.49 |
| Bootstrap mean | 34,316.87 | 24.84 |
| Bootstrap standard error | 5,701.58 | 1.60 |
| 95% CI lower | 23,381.03 | 21.52 |
| 95% CI upper | 45,838.07 | 27.76 |
| Valid bootstrap runs | 300 | 300 |

### Findings

1. All 300 bootstrap iterations completed successfully for both outcomes.
2. The bootstrap mean estimates were close to the original DML estimates.
3. Both 95% bootstrap confidence intervals were entirely positive.
4. The results indicate that the estimated positive treatment effects are reasonably stable under product-level resampling.
5. The revenue outcome shows greater uncertainty than the units-sold outcome.

### Limitations

- The treatment assignment was not randomized.
- The analysis contains only 100 product-level observations.
- Bootstrap inference does not eliminate unobserved confounding or model misspecification.
- The confidence intervals should be interpreted as exploratory uncertainty estimates rather than definitive causal evidence.

### Conclusion

The bootstrap analysis supports the numerical stability of the DML estimates. The estimated treatment effects are positive for both revenue change and units-sold change, with 95% bootstrap confidence intervals excluding zero. Further validation and comparison with Synthetic Control Model (SCM) results are required before drawing stronger causal conclusions.