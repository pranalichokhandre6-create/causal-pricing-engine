# Assignment Design Sensitivity Report

**Project:** Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Date:** 28 December 2026

**Scope:** Supplementary synthetic assignment-design diagnostics.

## 1. Objective

Assess the implications of the known synthetic treatment
assignment mechanism for measured covariate balance,
weight concentration and treatment-effect sensitivity.

## 2. Assignment Design

The generator selects four products without replacement
within each category of twenty products.

Relative selection weights are calculated using base demand
divided by base price, rounded to eight decimal places.

These relative weights are not treatment probabilities.

The diagnostic module calculates first-order inclusion
probabilities through exact enumeration of the sequential
weighted assignment design, holding the generated catalog fixed.

This is a synthetic design sensitivity exercise rather than
a verified real-world treatment assignment model.

## 3. Probability Validation

| Metric | Result |
|---|---:|
| Products | 100 |
| Categories | 5 |
| Expected treated count | 20 |
| Sum of inclusion probabilities | 20.0 |
| Minimum inclusion probability | 0.013783 |
| Maximum inclusion probability | 0.965670 |
| Maximum independent reconstruction difference | 6.44e-15 |

Independent ordered-selection enumeration confirmed the
calculated inclusion probabilities for all five categories.

## 4. Covariate Balance

| Covariate | Absolute SMD before | Absolute SMD after |
|---|---:|---:|
| Base price | 0.751841 | 0.039609 |
| Base demand | 0.943996 | 0.727070 |
| Pretreatment average price | 0.752609 | 0.038798 |
| Pretreatment average units sold | 0.948469 | 0.735089 |
| Pretreatment average revenue | 0.139203 | 0.475112 |

Four of five selected covariates improved.
Two achieved an absolute SMD below 0.10.

Pretreatment revenue balance deteriorated.
Substantial demand and units-sold imbalance remains.

The results do not establish conditional exchangeability.

## 5. Effective Sample Size

| Group | Original products | Effective sample size |
|---|---:|---:|
| Treated | 20 | 11.128449 |
| Control | 80 | 76.353352 |

The maximum observed treated inverse probability weight
is approximately 17.77.

The reduced treated effective sample size indicates
weight concentration and sensitivity to individual products.

## 6. Supplementary Revenue Contrasts

All values below measure daily revenue changes per product
in the synthetic panel.

| Marketplace | Unadjusted difference | Horvitz-Thompson contrast | Hajek contrast |
|---|---:|---:|---:|
| Amazon India | -10114.84 | -55221.13 | -70820.84 |
| Flipkart | 38881.34 | 8341.69 | 111.15 |
| Meesho | -12199.16 | -58075.95 | -74091.62 |
| Myntra | -10583.90 | -49768.86 | -63780.57 |

These supplementary estimates differ substantially from
existing model-based treatment-effect estimates.

The estimators use different adjustment specifications and
should not be treated as interchangeable evidence.

The results indicate specification sensitivity rather than
independent recovery of the true causal revenue effect.

## 7. Methodological Limitations

- The product catalog is held fixed in the assignment analysis.
- The dataset contains only 100 independent product units.
- Inclusion probabilities do not eliminate realized imbalance.
- Extremely unequal probabilities may produce unstable weights.
- Dependent assignment and interference are not fully addressed.
- No general interference-aware causal estimand is identified.
- No design-based confidence interval is asserted.
- No real-world pricing recommendation follows from these results.

The existing SCM, DML, ATE, CATE, ATT and DoWhy implementations
remain unchanged.

## 8. Technical Validation

| Validation | Result |
|---|---:|
| New regression tests | 25/25 |
| Complete execution groups | 12/12 |
| Core analytical stages | 18/18 |
| Managed analytical artifacts | 116/116 |
| Regression suites | 14/14 |
| Total regression tests | 285/285 |
| Previous analytical artifacts preserved or reproduced | 112/112 |
| Raw datasets preserved | 3/3 |
| Unexpected reproducibility differences | 0 |
| Execution time in review environment | 222.528 seconds |

Of the existing artifacts, 102 were byte-identical,
nine were numerically equivalent and one execution report
contained updated timestamps only.

## 9. Audit Assessment

AUD-13, AUD-14 and AUD-18 receive additional diagnostic evidence.

However, all three findings retain their formally open status
because residual imbalance, limited effective support and
interference-aware identification remain unresolved.

The original formal audit resolution remains 12 of 18
findings (66.67 percent).

## 10. Reproduction

Run:

    python evaluation/assignment_design_diagnostics.py

Regression tests:

    python tests/test_assignment_design.py

The diagnostic module is also integrated into
the complete project execution runner.

## 11. Analytical Artifacts

- [Inclusion probabilities](assignment_diagnostics/assignment_inclusion_probabilities.csv)
- [Weight diagnostics](assignment_diagnostics/assignment_weight_diagnostics.csv)
- [Covariate balance](assignment_diagnostics/assignment_covariate_balance.csv)
- [Supplementary effect estimates](assignment_diagnostics/assignment_effect_estimates.csv)

## 12. Conclusion

The implemented synthetic assignment-design calculations
are numerically validated and provide additional evidence
about treatment-effect sensitivity.

They do not establish complete covariate balance, causal
certainty or real-world marketplace effects.
