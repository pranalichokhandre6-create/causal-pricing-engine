
# Double Machine Learning (DML) Analysis Report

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

The analysis estimates the average treatment effect on these product-level changes.

## 4. Covariates

The following observed characteristics are used as model features:

- Base price
- Base demand
- Pre-treatment average price
- Pre-treatment average units sold
- Pre-treatment average revenue
- Product category

Post-treatment variables are excluded from the feature set to reduce the risk of controlling for treatment-affected variables.

## 5. DML Methodology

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

## 9. Bootstrap Inference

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

## 10. Bootstrap Results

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

However, treatment and control products have observable baseline differences. Treatment assignment is not randomized, and the dataset is simulated.

Therefore, the estimates should be interpreted as model-based exploratory causal estimates within the simulated environment rather than verified real-world marketplace effects.

## 12. Limitations

The analysis has the following limitations:

1. The dataset is synthetic and does not represent actual marketplace transactions.
2. Treatment assignment is non-random.
3. Baseline differences exist between treated and control products.
4. Common support is incomplete.
5. The sample contains only 100 products.
6. Bootstrap confidence intervals do not eliminate unobserved confounding.
7. The estimates depend on the selected nuisance models and covariates.
8. The bootstrap procedure does not capture every possible source of model uncertainty.
9. Revenue represents gross sales value, not profit.

## 13. Conclusion

The Double Machine Learning analysis estimates positive changes in revenue and units sold following the simulated pricing intervention.

The estimated effects are approximately 33,829.39 revenue units and 24.49 additional units sold per product.

Common-support sensitivity analysis and product-level bootstrap inference provide additional evidence of numerical stability.

The results demonstrate the application of Double Machine Learning in a simulated multi-marketplace pricing environment.

Further interpretation should consider the non-random treatment assignment, baseline imbalance, incomplete common support and synthetic nature of the dataset.
