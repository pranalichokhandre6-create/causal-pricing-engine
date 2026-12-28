# Internship Requirements Compliance Report

**Project:** Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Assessment date:** 23 December 2026

**Assessment scope:** Original four-week internship project specification.

**Current status:** Technically validated synthetic research engine with verified public dashboard deployment. External observed-data ingestion and data-scope confirmation remain outstanding.

## 1. Objective

This report compares the original internship deliverables with the
implemented system and distinguishes verified functionality from
research assumptions and outstanding requirements.

## 2. Week 1: Data and Causal Research Design

| Original requirement | Status | Evidence |
|---|---|---|
| Regional market transaction dataset ingestion | PARTIAL | External ingestion adapter implemented and fixture-tested; no actual regional transaction dataset ingested |
| Competitor pricing telemetry ingestion | PARTIAL | Canonical telemetry ingestion and matching implemented; observed telemetry unavailable |
| DoWhy causal DAG construction and confounder identification | IMPLEMENTED | Direct and spillover DoWhy graphs, adjustment sets and conditional identification |
| Pretreatment and intervention-period separation | VALIDATED | Days 1-239 pretreatment and days 240-365 post-intervention |

The analytical system currently uses 146,000 simulated observations
across 100 products, four marketplaces and 365 days.

No observed marketplace transaction dataset has been represented as
real data. The project owner must confirm whether a synthetic research
environment satisfies the internship scope.

DAG structure remains an assumed causal representation rather than
an empirically proven causal graph.

## 3. Week 2: Synthetic Control and Double Machine Learning

| Original requirement | Status | Evidence |
|---|---|---|
| Synthetic Control optimization | IMPLEMENTED | Nonnegative normalized donor weights and pretreatment optimization |
| Weighted donor pool markets | IMPLEMENTED IN SIMULATED SCOPE | Supplementary marketplace-level control-cohort SCM |
| DML adjustment for confounding | IMPLEMENTED | Cross-fitted PLR, ATT and doubly robust ATE/CATE |
| High-dimensional confounding adjustment | PARTIAL | Expanded specification with 18 numerical features and product category; limited independent sample size |
| Pretreatment MSPE validation | VALIDATED | MSPE, RMSE, normalized RMSE and temporal holdout diagnostics |

The original product-donor SCM remains the primary analysis.

The supplementary marketplace-level model uses unexposed
control-product cohorts from Amazon India, Meesho and Myntra.

It does not estimate the causal effect on entire marketplaces.

### Marketplace-level model comparison

| category                   | specification               |   holdout_nrmse |   full_pre_nrmse |   product_scm_pre_nrmse |   mean_post_gap |
|:---------------------------|:----------------------------|----------------:|-----------------:|------------------------:|----------------:|
| Beauty & Personal Care     | raw_marketplace_convex      |          0.4558 |           0.4709 |                  0.0718 |    -182445.6440 |
| Beauty & Personal Care     | pre_period_level_calibrated |          0.0843 |           0.0700 |                  0.0718 |      23966.1302 |
| Electronics                | raw_marketplace_convex      |          0.0601 |           0.0648 |                  0.0689 |      23107.0929 |
| Electronics                | pre_period_level_calibrated |          0.0596 |           0.0644 |                  0.0689 |      24032.9600 |
| Fashion                    | raw_marketplace_convex      |          0.1802 |           0.1884 |                  0.0639 |     142176.9343 |
| Fashion                    | pre_period_level_calibrated |          0.0587 |           0.0624 |                  0.0639 |      32774.4976 |
| Grocery & Daily Essentials | raw_marketplace_convex      |          0.2871 |           0.2673 |                  0.0816 |     -60780.9100 |
| Grocery & Daily Essentials | pre_period_level_calibrated |          0.0781 |           0.0793 |                  0.0816 |      15644.3943 |
| Home & Kitchen             | raw_marketplace_convex      |          0.2907 |           0.2928 |                  0.0539 |     246382.2686 |
| Home & Kitchen             | pre_period_level_calibrated |          0.0481 |           0.0467 |                  0.0539 |      40913.7781 |

The temporal holdout uses training days 1-179 and validation
days 180-239. The final specification is refitted using only
pretreatment observations.

Raw convex marketplace donors exhibit weak fit for several
categories. Pretreatment level calibration improves fit but
introduces an additional modeling assumption.

### Extended DML specification

| specification                   | outcome           |   estimated_effect |   treated_within_support |   controls_within_support |
|:--------------------------------|:------------------|-------------------:|-------------------------:|--------------------------:|
| primary_feature_reference       | revenue_change    |         21471.5220 |                       16 |                        57 |
| primary_feature_reference       | units_sold_change |            19.4049 |                       16 |                        57 |
| extended_pre_treatment_features | revenue_change    |         21343.2734 |                       15 |                        55 |
| extended_pre_treatment_features | units_sold_change |            19.6782 |                       15 |                        55 |

The extended model expands five numerical features to eighteen,
plus categorical encoding, while preserving the original
cross-fitting assignments.

Three numerical features are constant. The independent sample
contains only 100 products, including 20 treated products.

Revenue prediction improves, but empirical common support
decreases from 16 treated and 57 controls to 15 treated and
55 controls.

The extended analysis is a feature-scope sensitivity diagnostic,
not proof of successful high-dimensional causal identification.

## 4. Week 3: Treatment Effects and Robustness

| Original requirement | Status | Evidence |
|---|---|---|
| Average Treatment Effect (ATE) | IMPLEMENTED | Cross-fitted doubly robust ATE estimates |
| Conditional Average Treatment Effect (CATE) | IMPLEMENTED | Five product-category estimates for two outcomes |
| Sensitivity and robustness checks | VALIDATED WITH LIMITATIONS | Placebos, intervention-window sensitivity, balance, overlap, bootstrap and alternative DAG diagnostics |
| Cross-validation | IMPLEMENTED | Five-fold product-level cross-fitting, out-of-fold nuisance metrics and SCM temporal holdout |

The original estimates are preserved.

Exploratory intervals and simulation diagnostics do not eliminate
unobserved confounding, interference, selection bias or limited
empirical overlap.

## 5. Week 4: Dashboard and Executive Reporting

| Original requirement | Status | Evidence |
|---|---|---|
| Interactive Streamlit pricing dashboard | LOCALLY VALIDATED | Eight functional navigation sections |
| Counterfactual what-if pricing scenarios | IMPLEMENTED | Adjustable discount, elasticity and spillover assumptions |
| Observed versus synthetic revenue diagnostics | IMPLEMENTED | Revenue trajectories and counterfactual comparisons |
| Executive report translating ATE and CATE into strategies | IMPLEMENTED | Executive pricing report and controlled-pilot decision framework |
| Deployed causal pricing dashboard | COMPLETED | Public Streamlit deployment and live smoke checks passed |
| Final algorithmic pricing lift report | IMPLEMENTED | Executive causal pricing and revenue lift report |

The what-if simulator is generator-informed and assumption-driven.
Its scenario parameters are not independently learned causal
responses to arbitrary real-world price interventions.

## 6. Latest Technical Validation

| Metric | Result |
|---|---:|
| Complete execution groups | 11/11 |
| Original core pipeline stages | 18/18 |
| Managed analytical artifacts | 112/112 |
| Regression suites | 13/13 |
| Regression tests | 260/260 |
| Existing artifacts preserved or numerically equivalent | 105/105 |
| New analytical artifacts | 7/7 |
| Raw datasets preserved | 3/3 |
| Dashboard sections | 8/8 |
| Unexpected reproducibility differences | 0 |
| Full execution duration in validated review environment | 187.725 seconds |

Of the 105 existing artifacts, 95 were byte-identical, nine were
numerically equivalent within the validation tolerance, and one
contained updated execution metadata.

## 7. Original Audit Findings

The existing audit scope remains unchanged.

- Technically resolved findings: 12/18.
- Formally open but assessed findings: 6/18.
- Formal audit resolution: 66.67%.
- Correction or assessment coverage: 100%.

The new diagnostic implementations do not independently resolve
the retained causal research limitations.

## 8. Outstanding Deliverables

1. Obtain project-owner confirmation of the permitted data scope.
2. If observed data are mandatory, acquire authorized transaction
   and competitor telemetry datasets.
3. If observed data are supplied, establish their suitability,
   intervention metadata and identification assumptions before
   adapting and validating the analytical models.
4. Maintain the deployed application and preserve deployment evidence.
5. The independent DoWhy review has been completed and accepted. Complete the remaining methodological follow-up and internship handover.

## 9. Final Assessment

The synthetic research engine implements the major specified
analytical, diagnostic, interactive and reporting capabilities.

Full compliance with every original internship requirement
cannot yet be claimed because observed-data scope confirmation
and dashboard deployment remain outstanding.

The project is not a validated commercial pricing recommendation
system.

## 10. Supporting Documentation

- [Data Sources](../data/DATA_SOURCES.md)
- [External Data Ingestion Guide](EXTERNAL_DATA_INGESTION_GUIDE.md)
- [Research Design](research_design.md)
- [Assumed Causal DAG](causal_dag.md)
- [ATE and CATE Analysis](ATE_CATE_ANALYSIS_REPORT.md)
- [Pricing Scenario Analysis](PRICING_SCENARIO_ANALYSIS_REPORT.md)
- [Executive Causal Pricing Report](EXECUTIVE_CAUSAL_PRICING_REPORT.md)
- [Complete Project Execution Report](COMPLETE_PROJECT_EXECUTION_REPORT.md)
- [Pipeline Corrective Action Report](PIPELINE_CORRECTIVE_ACTION_REPORT.md)
- [Installation Guide](INSTALLATION_GUIDE.md)

## Independent DoWhy Review Acceptance - 27 December 2026

The independent direct and spillover DoWhy review was
submitted by Siddhi and accepted through pull request #13.

- Independent review deliverable: COMPLETED AND ACCEPTED.
- Reported DoWhy estimates checked against committed results: 11/11.
- Raw dataset fingerprints independently checked: 3/3.
- SMD methodology and adjustment-set clarifications: COMPLETED.
- Independent reviewer regression tests: 260/260 reported.
- Original reviewer execution logs: not separately inspected.

The review deliverable is accepted with its documented
methodological limitations.

This acceptance does not establish unconditional causal
validity or real-world marketplace effects.

The original formal audit resolution remains 12/18 (66.67%).
The managed analytical inventory remains 112 artifacts
and 260 regression tests.

Actual observed data ingestion and private cloud deployment
remain separate outstanding requirements.

See [Independent DoWhy Review Report](DOWHY_INDEPENDENT_REVIEW_REPORT.md).


## Assignment Design Sensitivity Update - 28 December 2026

Additional assignment-aware probability and weighting diagnostics
have been implemented and independently reconstructed.

Latest technical validation:

- Execution groups: 12/12.
- Original core pipeline stages: 18/18.
- Managed analytical artifacts: 116/116.
- Regression suites: 14/14.
- Regression tests: 285/285.
- Raw dataset preservation: 3/3.
- Unexpected reproducibility differences: 0.

Residual confounding, limited effective support and
interference-aware identification remain limitations.

Observed external data ingestion and private cloud deployment
remain outstanding.

See [Assignment Design Sensitivity Report](ASSIGNMENT_DESIGN_SENSITIVITY_REPORT.md).


## Final SCM Methodology Assessment Update

The remaining SCM findings AUD-06, AUD-10 and AUD-11
have been further assessed.

All five categories exhibit actual first-60-day absolute
mean SCM gaps exceeding their maximum absolute mean
placebo gaps across the three existing 60-day windows.

The expected inventory benchmark and realized outcomes
remain distinct estimands.

The original audit resolution remains unchanged.

See [Final SCM Methodology Assessment](SCM_FINAL_METHODOLOGY_ASSESSMENT.md).

## Public Dashboard Deployment — 28 December 2026

**Deployment status:** SUCCESS

**Platform:** Streamlit Community Cloud

**Visibility:** Public

**Live URL:** https://causal-pricing-engine-iznmiy955bb55zgskj37js.streamlit.app/

| Live validation | Result |
|---|---|
| Public access without sign-in | PASS |
| Dashboard navigation | 8/8 |
| Default pricing scenario | PASS |
| Zero-intervention scenario | PASS |
| Alternative pricing scenario | PASS |
| Category filtering | PASS |
| Marketplace filtering | PASS |
| CSV download controls visible | PASS |
| Visible runtime errors during checks | 0 |

### Offline analytical validation

| Metric | Count |
|---|---:|
| Execution groups | 12 |
| Core analytical stages | 18 |
| Managed analytical artifacts | 116 |
| Regression tests | 285 |
| Preserved raw datasets | 3 |

These counts refer to the validated offline research workflow.
The complete regression suite was not rerun on the hosted app.

Cloud build logs and downloaded CSV contents were not
independently inspected.

The dashboard uses synthetic marketplace data.
Actual observed regional transactions and competitor telemetry
have not been ingested or validated.

Earlier historical references to pending dashboard deployment
are superseded by this dated deployment status update.
