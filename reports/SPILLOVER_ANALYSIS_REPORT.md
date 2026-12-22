# Spillover Analysis and Formal Causal Identification Report

**Project:** Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Prepared by:** Project Team Leader

**Validation date:** 22 December 2026

**Status:** Technically validated with methodological limitations

## 1. Objective

Evaluate separate cross-marketplace spillover effects
associated with the simulated Flipkart pricing intervention.

Complement the existing SCM and DML direct-treatment
estimators with separate spillover diagnostics and formal
causal identification assessments.

## 2. Research Design

The synthetic research environment contains 100 products,
four marketplaces and 365 days.

Twenty products receive the Flipkart pricing intervention
from day 240.

The same products experience spillover exposure across
Amazon India, Meesho and Myntra.

There are 7560 spillover product-day observations.

The marketplace exposures are not independently randomized.

## 3. Estimation Method

Calculate product-level pre-intervention and post-intervention
mean outcomes for demand, units sold and revenue.

Compare the changes between assigned and unassigned products.

Adjusted regression includes baseline price, baseline demand,
pre-intervention outcome mean and category indicators.

HC3 standard errors and normal-approximation intervals
are reported as exploratory uncertainty summaries.

## 4. Estimated Spillover Effects

| Marketplace | Demand | Units Sold | Revenue (INR) |
|---|---:|---:|---:|
| Amazon India | -6.407641 | -6.407641 | -26448.70 |
| Meesho | -7.194360 | -7.194360 | -27477.94 |
| Myntra | -5.298580 | -5.298580 | -24446.93 |

All quantities represent adjusted per-product daily
change contrasts.

The negative estimates are consistent with the simulated
cross-marketplace exposure mechanism.

These results do not independently establish real-world
causal effects.

## 5. Expected Ground-Truth Comparison

| Marketplace | Expected demand effect | Expected revenue benchmark (INR) | Absolute revenue difference (INR) |
|---|---:|---:|---:|
| Amazon India | -6.615025 | -23506.63 | 2942.07 |
| Meesho | -7.681230 | -23858.67 | 3619.27 |
| Myntra | -5.537501 | -20601.13 | 3845.80 |

Expected units sold and revenue benchmarks account
for the validated daily inventory-replenishment design.

They do not represent independently simulated realized
counterfactual outcomes.

Pre-intervention placebo contrasts are included as
descriptive falsification diagnostics.

## 6. Formal DoWhy Identification

The assumed causal graphs relate baseline covariates,
category, assignment and outcome changes.

Backdoor identification and additive linear regression
are applied to nine marketplace-outcome models.

ATT is requested as the target units.

| Marketplace | DoWhy demand effect | DoWhy revenue effect (INR) |
|---|---:|---:|
| Amazon India | -6.361284 | -15772.22 |
| Meesho | -7.158597 | -16838.33 |
| Myntra | -5.547766 | -14913.20 |

DoWhy demand and units-sold estimates agree for the
current synthetic realization.

All nine formal estimates match independent regression
reconstruction using their selected adjustment sets.

Differences from the adjusted spillover estimates reflect
distinct model adjustment specifications.

## 7. Refutation Assessment

Thirty random common-cause simulations were executed
for each of the nine models.

A total of 270 refutation simulations were completed.

Introducing an unobserved common cause to the assumed
causal graph prevents backdoor identification.

Random covariate stability does not rule out actual
unobserved confounding.

## 8. Reproducibility

Execute the following commands from the repository root
using the project virtual environment:

    python run_analysis_pipeline.py
    python evaluation/spillover_effect_analysis.py
    python causal_analysis/spillover_dowhy_analysis.py
    python tests/test_spillover_analysis.py

The standalone diagnostic modules produce seven artifacts
inside reports/spillover_diagnostics/.

They remain outside the original 18-stage pipeline
validation and rollback contracts.

## 9. Technical Validation

| Component | Result |
|---|---|
| Spillover regression tests | 33/33 |
| Total regression tests | 122/122 |
| Automated pipeline | 18/18 |
| Managed artifacts | 30/30 |
| Existing processed CSVs | 28/28 |
| New spillover artifacts | 7/7 |
| DoWhy models | 9/9 |
| Independent regression reconstruction | PASS |
| Raw dataset protection | PASS |
| EDA artifact preservation | PASS |
| Dashboard compatibility | PASS |

## 10. Limitations

- All data are synthetic.
- Exposure depends on shared product-level treatment assignment.
- Marketplace exposures are not independently randomized.
- Product observations across marketplaces are dependent.
- Exploratory intervals do not fully account for interference.
- Identification depends on the assumed causal graph.
- Unobserved confounding cannot be excluded.
- Synthetic expected benchmarks are not realized counterfactuals.
- A general interference-aware ATT has not been established.

## 11. Conclusion

Separate exploratory spillover estimation and formal
graph-based identification workflows have been
implemented and technically validated.

The analysis provides interpretable synthetic spillover
diagnostics without establishing unconditional causal validity.

AUD-18 remains formally open with implemented mitigation.

Refer to the Pipeline Corrective Action Report for
complete validation evidence.
