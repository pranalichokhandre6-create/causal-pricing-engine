# Causal Inference & Synthetic Control Engine for Algorithmic Pricing


## Latest Requirements Alignment Validation (Batch 8)

The project was extended with authorized external-data ingestion
capability, marketplace-level SCM diagnostics and extended DML
feature sensitivity analysis.

| Current validation metric | Result |
|---|---:|
| Complete execution groups | 11/11 |
| Core analytical stages | 18/18 |
| Managed analytical artifacts | 112/112 |
| Regression suites | 13/13 |
| Automated regression tests | 260/260 |
| Dashboard navigation sections | 8/8 |
| Raw datasets preserved | 3/3 |
| Unexpected reproducibility differences | 0 |

The earlier validation counts in this README describe historical
implementation milestones.

Current data scope remains synthetic. External dataset ingestion
capability is implemented and fixture-tested, but observed datasets
have not been ingested.

Public dashboard deployment is complete. [Live Dashboard](https://causal-pricing-engine-iznmiy955bb55zgskj37js.streamlit.app/). Project-owner data-scope confirmation remains pending.

- [Internship Requirements Compliance Report](reports/INTERNSHIP_REQUIREMENTS_COMPLIANCE.md)
- [External Data Ingestion Guide](reports/EXTERNAL_DATA_INGESTION_GUIDE.md)
- [Executive Causal Pricing Report](reports/EXECUTIVE_CAUSAL_PRICING_REPORT.md)
- [Independent DoWhy Review Report](reports/DOWHY_INDEPENDENT_REVIEW_REPORT.md)


## 1. Project Overview

The **Causal Inference & Synthetic Control Engine for Algorithmic Pricing** is a research-oriented project designed to estimate the causal impact of algorithmic price changes in an interconnected e-commerce marketplace environment.

Traditional A/B testing may not fully capture the effects of pricing interventions when multiple marketplaces influence each other's demand. This project explores the use of **Synthetic Control Methods (SCM)** and **Double Machine Learning (DML)** to estimate direct pricing effects and cross-marketplace spillover effects.

The project uses a synthetic Indian e-commerce environment to simulate pricing interventions and evaluate their impact on demand and revenue.

## 2. Project Objectives

- Estimate the causal impact of price changes on product demand and revenue.
- Study direct treatment effects on the treated marketplace.
- Analyse spillover effects across competing marketplaces.
- Apply Synthetic Control Methods to construct counterfactual comparisons.
- Explore Double Machine Learning for causal estimation with multiple confounding variables.
- Evaluate model performance using pre-treatment fit and causal effect metrics.

## 3. Simulated Marketplace Environment

The project simulates four e-commerce marketplaces:

- Amazon India
- Flipkart
- Meesho
- Myntra

**Important:** These marketplace names represent simulated environments. The dataset does not contain actual transaction or pricing records collected from these companies.

## 4. Dataset Configuration

| Parameter | Configuration |
|---|---|
| Dataset type | Synthetic / Simulated |
| Geographic scope | India |
| Products | 100 |
| Marketplaces | 4 |
| Categories | 5 |
| Observation period | 365 days |
| Start date | 2025-01-01 |
| End date | 2025-12-31 |
| Observation frequency | Daily |
| Total panel observations | 146,000 |
| Random seed | 42 |

### Product Categories

1. Electronics
2. Fashion
3. Home & Kitchen
4. Beauty & Personal Care
5. Grocery & Daily Essentials

Each category contains 20 products.

## 5. Treatment and Spillover Design

The project simulates a pricing intervention on Flipkart.

- Treatment marketplace: Flipkart
- Treated products: 20
- Control products: 80
- Treatment allocation: Category-stratified, covariate-dependent weighted sampling without replacement
- Treated products per category: 4
- Control products per category: 16
- Treatment assignment weights depend on base demand and base price; assignment is not completely randomized.
- Intervention date: 2025-08-28
- Pre-treatment period: 2025-01-01 to 2025-08-27
- Post-treatment period: 2025-08-28 to 2025-12-31

### Direct Treatment Effect

The selling price of treated products on Flipkart is reduced by 10% relative to their untreated price.

### Spillover Effect

The simulation applies a 5% reduction in expected demand for the same treated products on the other three marketplaces after the intervention.

This represents a simulated cross-marketplace competitive effect.

## 6. Methodology

The project follows these main stages:

1. Synthetic data generation
2. Data validation and preprocessing
3. Causal assumptions and Directed Acyclic Graph (DAG) design
4. Treatment and control group analysis
5. Synthetic Control Method implementation
6. Double Machine Learning implementation
7. Direct treatment effect estimation and simulated spillover analysis
8. Model evaluation and comparison

### Techniques

**Synthetic Control Method (SCM)**

Used to construct a weighted counterfactual comparison for estimating the effect of the pricing intervention.

The project evaluates three SCM approaches:

- Original realized-revenue SCM.
- Expected-revenue diagnostic using original SCM weights.
- Independently optimized expected-revenue SCM.

Expected-revenue approaches use simulated expected demand and are intended as synthetic research benchmarks, not directly deployable real-world estimators.

**Double Machine Learning (DML)**

Used to estimate treatment effects while accounting for observed confounding variables through machine learning-based nuisance models.

The project implements two separate DML estimators:

- **Original partially linear regression (PLR):** Five-fold cross-fitting with Ridge regression and logistic regression. Retained as the original analytical baseline.
- **ATT-specific DML:** Cross-fitted doubly robust estimation of the average treatment effect on treated Flipkart products, using changes in average daily revenue and units sold.

The ATT-specific estimator uses untreated outcome regression, propensity score estimation and five-fold cross-fitting.

Existing bootstrap and common support sensitivity analyses relate to the original PLR estimator. ATT confidence intervals currently use an exploratory normal approximation.

**Causal DAGs**

Used to represent relationships between treatment, outcomes and potential confounding variables.

## 7. Data Generation and Structure

The synthetic dataset is generated using Python scripts.

### Main Dataset Files

**products.csv**

Contains product-level information, including:

- Product ID and name
- Product category
- Base price
- Base demand
- Treatment group
- Treatment assignment

**daily_marketplace_panel.csv**

Contains daily product-marketplace observations, including:

- Date and marketplace
- Product and category
- Selling price and untreated price
- Competitor average price
- Promotion and festival indicators
- Demand and units sold
- Inventory information
- Revenue
- Direct treatment, spillover treatment and post-treatment indicators

**ground_truth_effects.csv**

Contains theoretical expected-outcome benchmarks for:

- No-intervention scenario
- Direct treatment effect
- Spillover effect

These benchmarks are intended for evaluating estimated effects against the known simulation design.


## 8. Repository Structure

Selected project files and directories:

    causal-pricing-engine/
    ├── analysis/
    │   ├── exploratory_data_analysis.py
    │   └── covariate_balance_diagnostics.py
    ├── causal_analysis/
    │   └── spillover_dowhy_analysis.py
    ├── dashboard/
    │   └── app.py
    ├── data/
    │   ├── raw/
    │   ├── processed/
    │   ├── DATA_DICTIONARY.md
    │   └── DATA_SOURCES.md
    ├── data_generation/
    │   ├── generation_config.json
    │   ├── product_generator.py
    │   └── daily_panel_generator.py
    ├── dml/
    │   ├── dml_data_preparation.py
    │   ├── dml_model.py
    │   ├── dml_plr_core.py
    │   ├── dml_att_model.py
    │   ├── dml_propensity_diagnostics.py
    │   ├── dml_common_support_analysis.py
    │   ├── dml_bootstrap_inference.py
    │   └── dml_balance_overlap_diagnostics.py
    ├── evaluation/
    │   ├── scm_methodology_diagnostics.py
    │   ├── spillover_effect_analysis.py
    │   └── Other validation and evaluation scripts
    ├── preprocessing/
    ├── reports/
    │   ├── balance_figures/
    │   ├── balance_tables/
    │   ├── dml_balance_diagnostics/
    │   ├── eda_figures/
    │   ├── eda_tables/
    │   ├── scm_diagnostics/
    │   ├── spillover_diagnostics/
    │   ├── INSTALLATION_GUIDE.md
    │   ├── COVARIATE_BALANCE_REPORT.md
    │   ├── COMPLETE_PROJECT_EXECUTION_REPORT.md
    │   ├── DML_ANALYSIS_REPORT.md
    │   ├── SCM_DML_COMPARISON.md
    │   ├── SPILLOVER_ANALYSIS_REPORT.md
    │   ├── PIPELINE_CORRECTIVE_ACTION_REPORT.md
    │   └── Other research and validation reports
    ├── synthetic_control/
    ├── tests/
    ├── project_config.py
    ├── generator_validation.py
    ├── pipeline_validation.py
    ├── validation_contracts.json
    ├── complete_project_contracts.json
    ├── project_run_status.py
    ├── run_analysis_pipeline.py
    ├── run_complete_project.py
    ├── main.py
    ├── requirements.txt
    ├── README.md
    └── .gitignore

The complete execution entry point is
`run_complete_project.py`.

The core 18-stage analytical pipeline can also be
executed independently using `run_analysis_pipeline.py`.

The integrated Streamlit dashboard is available in
`dashboard/app.py`.

`main.py` provides the central interactive project launcher.

```bash
python main.py
```

The launcher provides four options:

1. Run Core Analysis Pipeline.
2. Run Complete Project Validation.
3. Launch Streamlit Dashboard on localhost.
4. Exit.

Existing direct execution entry points remain available.
The tree above is intentionally abbreviated.

## 9. Installation and Setup

For detailed setup, execution and troubleshooting
instructions, see the
[Installation and Setup Guide](reports/INSTALLATION_GUIDE.md).


### Prerequisites

- Python 3.12 (recommended and tested)
- Git
- Visual Studio Code (recommended)

### Step 1: Clone the Repository

```bash
git clone https://github.com/pranalichokhandre6-create/causal-pricing-engine.git
```

### Step 2: Open the Project Folder

```bash
cd causal-pricing-engine
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows using Git Bash:

```bash
source .venv/Scripts/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

## 10. Data Generation

Run the following scripts from the project root directory in the specified order:

```bash
python data_generation/product_generator.py
```

```bash
python data_generation/daily_panel_generator.py
```

The scripts generate the product-level dataset and daily marketplace panel, along with the ground-truth effects file.

The generated files are stored in `data/raw/`.

## 11. Data Validation

The generated dataset has passed the following structural and integrity checks:

- Correct product and category counts
- Correct treatment allocation
- No duplicate panel records
- Correct direct treatment count
- Correct spillover treatment count
- No negative inventory
- Units sold do not exceed starting inventory
- Correct revenue calculation
- No duplicate ground-truth records
- Matching panel and ground-truth keys

**Validation result:** All 10 implemented checks passed.

Refer to `reports/DATA_VALIDATION_REPORT.md` for details.

## 12. Important Research Limitations

- The dataset is synthetic and does not represent actual marketplace transactions.
- Ground-truth expected revenue is a theoretical benchmark and is not inventory-capped realized revenue.
- The current generator does not implement paired counterfactual simulations with identical exogenous conditions and separately evolving inventory paths.
- Post-treatment variables such as competitor average price and inventory may be affected by treatment. They must be handled carefully during causal modelling.
- SCM donor units must be screened for spillover exposure and pre-treatment fit.
- Passing structural validation checks does not establish causal validity or guarantee accurate model estimates.
- Covariate-dependent treatment allocation creates baseline treatment-control imbalance.
- High pre-treatment trend correlation does not independently establish parallel trends.
- Weighted Monte Carlo reassignment reproduces the simulated treatment assignment mechanism. Inference remains conditional on the assumed sharp no-effect null, assignment validity and interference assumptions; it is not exhaustive randomization inference.
- SCM sensitivity specifications use untreated training windows and actual post-treatment evaluation windows. Different evaluation horizons must be interpreted separately.
- The original PLR estimator is retained separately from the ATT-specific estimator.
- ATT inference currently relies on exploratory normal-approximation intervals rather than ATT-specific bootstrap inference.
- Four of the 20 treated products fall outside the empirical common-support interval.
- ATT weighting improves measured covariate balance but does not eliminate baseline imbalance.
- Causal interpretation of outcome-change estimates depends on conditional parallel trends, overlap, no anticipation and appropriate interference assumptions.
- Expected-revenue SCM uses synthetic generator information and must be interpreted as a simulation benchmark.
- Limited propensity score overlap and small treated sample size require careful interpretation of causal estimates.

## 13. Project Status

The following components have been implemented and tested:

- Synthetic dataset design and generation
- Product-level and daily marketplace panel generation
- Direct treatment and cross-marketplace spillover simulation
- Research design and causal DAG documentation
- Data dictionary and data source documentation
- Dataset structural validation
- Treatment and control group analysis
- Pre-treatment trend analysis
- SCM donor screening and category-level synthetic control implementation
- Placebo-in-time and placebo-in-space analysis
- SCM statistical significance and robustness checks
- Original partially linear DML implementation for direct treatment effects
- Cross-fitted doubly robust ATT-specific DML estimation
- ATT propensity, overlap and weight diagnostics
- Dashboard comparison of original PLR and ATT-specific estimates
- Propensity score diagnostics and common support analysis
- Original PLR bootstrap inference with 300 successful iterations
- Structured bootstrap exception logging and strict completion validation
- Atomic publication of validated bootstrap numerical results
- JSON execution reporting with per-outcome iteration accounting
- Shared PLR estimation framework for main and bootstrap analyses
- Repeated-product grouped cross-fitting and leakage safeguards
- Exact original-sample baseline consistency between main PLR and bootstrap analyses
- Automated analysis pipeline containing 18 scripts with failure exit-status handling
- Research reports and system architecture documentation
- Independent expected-revenue SCM implementation
- Expected-revenue ground-truth comparison
- Three-model SCM comparison
- Initial Streamlit dashboard application
- Internal pipeline validation and numerical reproducibility audit

### Original Pipeline Validation

The internal pipeline validation conducted on 18 December 2026 recorded:

| Validation component | Result |
|---|---|
| Automated analysis scripts | 14/14 successful |
| Additional SCM scripts | 3/3 successful |
| Total analysis scripts executed | 17/17 successful |
| Processed CSV structural validation | 25/25 passed |
| Numerical reproducibility checks | 7/7 passed |
| Consolidated audit findings | 18 |
| Audit status | PASS WITH TECHNICAL AND METHODOLOGICAL LIMITATIONS |

Refer to [Pipeline Validation Report](reports/PIPELINE_VALIDATION_REPORT.md) for the complete internal technical self-review.

### First Corrective Action Validation

Corrective actions for AUD-01 and AUD-02 were implemented and technically validated on 19 December 2026.

| Validation component | Result |
|---|---|
| Automated analysis scripts | 17/17 successful |
| Controlled pipeline tests | 3/3 passed |
| Successful process exit code | 0 |
| Missing script failure exit code | 1 |
| Failed subprocess exit code | 1 |
| Pipeline execution time | 190.91 seconds |
| Processed CSV files validated | 25/25 passed |
| Byte-identical CSV files | 18 |
| Numerically equivalent CSV files | 7 |
| Raw datasets unchanged | 3/3 |
| Propensity overlap plot | Byte identical |
| Audit findings resolved | AUD-01 and AUD-02 |
| Remaining audit findings | 16 |

Numerical comparisons used a relative tolerance of 1e-9 and an absolute tolerance of 1e-6.

Validation was conducted in an isolated Git worktree without modifying the original datasets or baseline analysis outputs.

Successful pipeline execution and numerical reproducibility do not independently establish causal validity.

Refer to the [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md) for implementation details, testing evidence, reproducibility results and the remaining audit findings.

### Second Corrective Action Validation

The second corrective action cycle addressed AUD-04 on 19 December 2026.

The actual intervention remains fixed at Day 240. Robustness
specifications now vary training cutoffs and post-treatment
evaluation windows without post-treatment training contamination.

| Specification | Training days | Evaluation days |
|---|---|---|
| Early training cutoff (230) | 1-229 | 240-365 |
| Original intervention (240) | 1-239 | 240-365 |
| Delayed post evaluation (250) | 1-239 | 250-365 |

| Validation component | Result |
|---|---|
| Automated analysis scripts | 17/17 successful |
| Full pipeline execution time | 268.69 seconds |
| Pipeline exit code | 0 |
| Processed CSV validation | 25/25 passed |
| Byte-identical CSV files | 17 |
| Numerically equivalent CSV files | 7 |
| Intentionally corrected CSV files | 1 |
| Corrected robustness output | 30 rows, 19 columns |
| Day-240 baseline configurations preserved | 10/10 |
| Maximum Day-240 numerical difference | 0 |
| Post-treatment training contamination | 0 |
| Untreated days in post-treatment evaluation | 0 |
| Raw datasets unchanged | 3/3 |
| Dashboard smoke test | PASS |
| Dashboard runtime exceptions | 0 |
| Resolved audit findings | AUD-01, AUD-02, AUD-04 |
| Remaining audit findings | 15 |

The robustness dashboard now presents categorical sensitivity
specifications with explicit training and evaluation window details.

Numerical validation used relative tolerance 1e-9 and absolute
tolerance 1e-6.

Different evaluation windows must not be interpreted as identical
causal estimands. Successful execution and numerical reproducibility
do not independently establish causal validity.

### Third Corrective Action Validation

The third corrective action cycle addressed AUD-03 on
20 December 2026.

The corrected placebo-in-space procedure reproduces the original
category-stratified weighted treatment assignment mechanism.

Each Monte Carlo draw selects four pseudo-treated products from
all 20 eligible products in the category and uses the remaining
16 products as donors.

Repeated assignments across draws are retained.

| Randomization configuration | Value |
|---|---|
| Categories | 5 |
| Eligible products per category | 20 |
| Pseudo-treated products per draw | 4 |
| Complementary donor products | 16 |
| Monte Carlo draws per category | 500 |
| Total Monte Carlo draws | 2500 |
| Unique assignments across categories | 1553 |
| Observed assignment draws | 12 |
| Random seed | 314159 |

#### Corrected Statistical Significance Results

| Category | Monte Carlo p-value | Holm-adjusted p-value | Significant at 5% after Holm adjustment |
|---|---:|---:|---|
| Beauty & Personal Care | 0.011976 | 0.039920 | Yes |
| Electronics | 0.009980 | 0.039920 | Yes |
| Fashion | 0.011976 | 0.039920 | Yes |
| Grocery & Daily Essentials | 0.077844 | 0.077844 | No |
| Home & Kitchen | 0.007984 | 0.039920 | Yes |

Four of the five categories satisfy the implemented Holm-adjusted
significance threshold.

Failure to reject the null hypothesis for Grocery & Daily Essentials
does not establish a zero treatment effect.

#### Technical Validation Results

| Validation component | Result |
|---|---|
| Automated analysis scripts | 17/17 successful |
| Full pipeline execution time | 109.36 seconds |
| Pipeline exit code | 0 |
| Weighted assignment replay | 2500/2500 passed |
| Observed SCM RMSPE ratios preserved | 5/5 |
| Monte Carlo p-values verified | 5/5 |
| Holm-adjusted p-values verified | 5/5 |
| Processed CSV files validated | 25/25 |
| Byte-identical CSV files | 15 |
| Numerically equivalent CSV files | 7 |
| Intentionally corrected CSV files | 3 |
| Targeted and full pipeline corrected outputs | 3/3 matched |
| Raw datasets unchanged | 3/3 |
| Unexpected output differences under applied checks | 0 |
| Dashboard smoke test | PASS |
| Dashboard visual verification | PASS |
| Dashboard runtime exceptions | 0 |
| Holm-significant categories | 4/5 |
| Audit findings technically resolved | AUD-01, AUD-02, AUD-03, AUD-04 |
| Remaining audit findings | 14 |
| Audit correction progress | 22.22% |

Numerical validation used relative tolerance 1e-9 and absolute
tolerance 1e-6.

The corrected analysis was executed in an isolated Git worktree.
Only the three validated corrected CSV files were transferred
to the original repository.

The dashboard now presents weighted randomization analysis,
Monte Carlo p-values, Holm-adjusted p-values and the associated
inferential assumptions.

The statistical reference distribution assumes a sharp no-effect
null. Interpretation depends on the assignment design and
appropriate interference assumptions.

The Monte Carlo procedure is not exhaustive enumeration.
Statistical rejection does not independently establish causal
effect magnitude or real-world marketplace effectiveness.

The AUD-03 correction resolves the documented technical
assignment-mechanism and donor-pool mismatch. Broader causal
identification and spillover estimation remain separate
research tasks.

The audit correction percentage is not an overall project
completion percentage.

Refer to the [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for the complete implementation and validation evidence.

The original pipeline validation and causal research review reports
are retained as historical assessments. Their earlier placebo
findings should not be interpreted as the latest results.

### Fourth Corrective Action Validation

The fourth corrective action cycle addressed AUD-05 on
20 December 2026. Documentation was updated on
21 December 2026.

An explicit cross-fitted doubly robust ATT estimator was
implemented while preserving the original PLR baseline
and its existing analysis outputs.

#### ATT-Specific DML Results

| Outcome | Estimated ATT | Standard error | Exploratory 95% interval |
|---|---:|---:|---|
| Daily revenue per treated product (INR) | 32,208.22 | 4,636.22 | 23,121.22 to 41,295.22 |
| Daily units sold per treated product | 24.95 | 1.39 | 22.22 to 27.68 |

The estimator uses product-level changes in average daily
realized outcomes, with Days 1-239 as the pre-treatment
period and Days 240-365 as the post-treatment period.

#### Original PLR and ATT Comparison

| Outcome | Original PLR | Doubly robust ATT | ATT minus PLR |
|---|---:|---:|---:|
| Daily revenue change (INR) | 33,289.64 | 32,208.22 | -1,081.42 |
| Daily units sold change | 24.32 | 24.95 | 0.63 |

The numerical differences are descriptive comparisons
between estimators that may target different causal parameters.
They are not measures of estimation error.

#### ATT Overlap and Balance Diagnostics

| Diagnostic | Result |
|---|---|
| Total products | 100 |
| Treated products | 20 |
| Control products | 80 |
| Cross-fitting folds | 5 |
| Treated products within empirical common support | 16/20 |
| Control products within empirical common support | 57/80 |
| Empirical common-support interval | 0.099019 to 0.484909 |
| Effective control sample size | 46.38 |
| Clipped propensity scores | 0 |
| Continuous covariates with improved balance | 5/5 |
| Continuous covariates within absolute SMD of 0.1 | 0/5 |

No products were removed from the primary ATT estimator.

Residual covariate imbalance and limited empirical overlap
remain important methodological limitations.

#### Technical Validation Results

| Validation component | Result |
|---|---|
| Controlled ATT estimator tests | 10/10 passed |
| Independent ATT score reconstruction | 2/2 passed |
| Product-outcome diagnostic records validated | 200/200 |
| Independent propensity prediction replay | 100/100 matched |
| Independent untreated outcome prediction replay | 200/200 matched |
| Automated analysis scripts | 18/18 successful |
| Full pipeline execution time | 186.76 seconds |
| Pipeline exit code | 0 |
| Existing processed CSV files validated | 25/25 |
| Byte-identical existing CSV files | 18 |
| Numerically equivalent existing CSV files | 7 |
| New validated ATT output files | 2/2 |
| Total processed CSV validation | 27/27 |
| Targeted and full pipeline ATT outputs | 2/2 matched |
| Raw datasets unchanged | 3/3 |
| Existing propensity overlap plot | Byte identical |
| Unexpected output differences under applied checks | 0 |
| Dashboard smoke test | PASS |
| Dashboard visual verification | PASS |
| Dashboard runtime exceptions | 0 |
| Technically resolved audit findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05 |
| Remaining audit findings | 13 |
| Audit correction progress | 27.78% |

Validation was conducted in an isolated Git worktree.

Numerical comparisons used relative tolerance 1e-9
and absolute tolerance 1e-6.

The dashboard now presents ATT-specific estimates,
exploratory confidence intervals, overlap diagnostics
and comparisons with the original PLR baseline.

The existing bootstrap inference remains specific to PLR.

ATT confidence intervals are exploratory normal-approximation
intervals and do not independently establish formal
causal identification or account for every source of uncertainty.

Limited overlap, residual covariate imbalance, small treated
sample size and interference assumptions require further assessment.

AUD-05 is technically resolved with respect to implementation
of an explicit ATT-specific estimator. Other methodological
and inference findings remain open.

The audit correction percentage is not an overall project
completion percentage.

Refer to the [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for complete implementation and validation evidence.

### Fifth Corrective Action Validation

The fifth corrective action cycle addressed AUD-07 on
21 December 2026.

The original main PLR and bootstrap estimation scripts
now use the shared estimator module
`dml/dml_plr_core.py`.

The shared estimator retains StratifiedKFold for
unique-product samples and uses StratifiedGroupKFold
for samples containing repeated product identifiers.

This preserves the original main PLR estimation path
and grouped bootstrap leakage safeguards.

#### Corrected PLR Bootstrap Baseline

| Outcome | Previous bootstrap baseline | Corrected bootstrap baseline | Main PLR |
|---|---:|---:|---:|
| Daily revenue change (INR) | 33,829.39 | 33,289.64 | 33,289.64 |
| Daily units sold change | 24.4947 | 24.3224 | 24.3224 |

Both corrected bootstrap original-sample estimates
exactly match the main PLR estimates.

The original main PLR results remain byte identical.

#### Preserved Bootstrap Distribution Statistics

| Outcome | Bootstrap mean | Standard error | Lower 95% bound | Upper 95% bound |
|---|---:|---:|---:|---:|
| Revenue change | 34,316.87 | 5,701.58 | 23,381.03 | 45,838.07 |
| Units sold change | 24.8402 | 1.5969 | 21.5153 | 27.7644 |

The bootstrap distribution summary statistics and
iteration counts remain unchanged.

Only the two original_effect entries in the
bootstrap results CSV were intentionally corrected.

#### Technical Validation Results

| Validation component | Result |
|---|---|
| Controlled shared PLR estimator tests | 12/12 passed |
| Original cross-fitting fold compatibility | 5/5 matched |
| Tested grouped bootstrap fold compatibility | 5/5 matched |
| Repeated-product leakage in tested folds | 0 |
| Main PLR output | Byte identical |
| Main and bootstrap baseline consistency | 2/2 exact matches |
| Maximum baseline difference | 0 |
| Valid bootstrap iterations per outcome | 300/300 |
| Failed bootstrap iterations per outcome | 0 |
| Bootstrap distribution summary preservation | PASS |
| Automated analysis scripts | 18/18 successful |
| Full pipeline execution time | 129.50 seconds |
| Pipeline exit code | 0 |
| Targeted and full pipeline DML outputs | 2/2 matched |
| Total processed CSV validation | 27/27 |
| Byte-identical CSV files | 19 |
| Numerically equivalent CSV files | 7 |
| Intentionally corrected CSV files | 1 |
| ATT outputs unchanged | 2/2 byte identical |
| Raw datasets unchanged | 3/3 |
| Propensity overlap plot | Byte identical |
| Unexpected output differences under applied checks | 0 |
| Dashboard smoke test | PASS |
| Corrected bootstrap dashboard table | PASS |
| ATT dashboard metric preservation | 5/5 |
| Dashboard runtime exceptions | 0 |
| Technically resolved audit findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07 |
| Remaining audit findings | 12 |
| Audit correction progress | 33.33% |

Validation was conducted in an isolated Git worktree
based on commit b5ea81f.

Numerical comparisons used relative tolerance 1e-9
and absolute tolerance 1e-6.

Only the corrected bootstrap results CSV was
transferred from the regenerated analysis outputs.

The existing dashboard correctly displays the updated
bootstrap baseline without source-code modifications.

The shared estimator is an imported module rather than
an additional pipeline stage. The pipeline continues
to contain 18 executed analysis scripts and 27
processed CSV outputs.

The ATT-specific estimator and its outputs remain
unchanged.

At the conclusion of AUD-07, individual bootstrap
estimates had not yet been exported. Aggregate distribution
summary preservation did not independently verify every
bootstrap draw. Individual estimate export was subsequently
implemented and validated under AUD-15.

Bootstrap failure reporting was subsequently corrected
under AUD-08, and individual estimate export under AUD-15.
Limited overlap and formal causal identification remain
separate research and corrective action tasks.

AUD-07 is technically resolved with respect to the
documented main and bootstrap original-sample
estimation inconsistency.

The audit correction percentage does not represent
overall project completion or causal research validity.

Refer to the [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for full implementation and validation evidence.

### Sixth Corrective Action Validation

The sixth corrective action cycle addressed AUD-08 on
21 December 2026.

The PLR bootstrap implementation now records failed
iteration details, validates completion requirements
and publishes numerical results only after successful
output validation.

#### Bootstrap Failure Handling

| Component | Implemented behavior |
|---|---|
| Failed iteration logging | Iteration, outcome, seed, exception type, message and traceback |
| Completion policy | All 300 iterations must succeed per outcome |
| Expected bootstrap estimates | 600 across two outcomes |
| Incomplete results | Rejected |
| Invalid numerical estimates | Rejected |
| Result publication | Atomic file replacement after validation |
| Failed execution | Non-zero process exit status |
| Execution reporting | Structured JSON run report |

The strict completion requirement is a project
quality-control policy rather than a universal
statistical requirement.

The new execution report is stored at:

`data/processed/dml_bootstrap_run_report.json`

The JSON report records the latest execution status,
timestamps, iteration counts, publication status and
available failure details.

#### Technical Validation Results

| Validation component | Result |
|---|---|
| Controlled failure-injection tests | 13/13 passed |
| Actual bootstrap samples | 300 |
| Successful bootstrap estimation calls | 600/600 |
| Failed bootstrap estimation calls | 0 |
| Targeted bootstrap execution time | 72.17 seconds |
| Existing bootstrap CSV | Byte identical |
| Main PLR baseline consistency | 2/2 exact matches |
| Automated analysis scripts | 18/18 successful |
| Full pipeline execution time | 103.85 seconds |
| Pipeline exit code | 0 |
| Existing processed CSV files validated | 27/27 |
| Byte-identical CSV files | 20 |
| Numerically equivalent CSV files | 7 |
| Intentionally changed numerical CSV files | 0 |
| New JSON execution report | 1/1 validated |
| Stable JSON field reproducibility | PASS |
| Execution timestamp updates | PASS |
| JSON-to-CSV iteration consistency | PASS |
| ATT outputs unchanged | 2/2 byte identical |
| Raw datasets unchanged | 3/3 |
| Propensity overlap visualization | Byte identical |
| Unexpected differences under applied checks | 0 |
| Dashboard compatibility test | PASS |
| Dashboard runtime exceptions | 0 |
| Technically resolved audit findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07, AUD-08 |
| Remaining audit findings | 11 |
| Audit correction progress | 38.89% |

Validation was conducted in an isolated Git worktree
based on commit d99d291.

Existing PLR and ATT estimates, bootstrap distribution
statistics, confidence intervals and numerical analysis
outputs were preserved.

Numerical comparisons used relative tolerance 1e-9
and absolute tolerance 1e-6.

Only the new validated JSON execution report was
transferred from the regenerated analysis outputs.

#### Execution Status and Result Safety

Users should inspect the pipeline exit status and
bootstrap JSON report after each execution.

A failed bootstrap run preserves previously validated
results when failure occurs before publication.

A retained CSV therefore does not independently
establish that the latest execution was successful.

The existing dashboard displays numerical results
but does not yet display the latest JSON run status.

The JSON report represents the latest execution
snapshot rather than a complete historical run archive.

Individual successful bootstrap estimate export was
pending at the conclusion of AUD-08 and was subsequently
implemented under AUD-15.

Failure reports containing local tracebacks or error
messages should be reviewed before repository commits.

The correction does not independently establish the
statistical validity of the bootstrap procedure.

The automated pipeline continues to contain 18 analysis
scripts and 27 processed CSV outputs, with one additional
JSON execution report.

AUD-08 is technically resolved with respect to the
documented bootstrap exception reporting and incomplete
result validation issues.

The audit correction percentage does not represent
overall project completion or causal research validity.

Refer to the [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for complete implementation and validation evidence.

### Seventh Corrective Action Validation

The seventh corrective action cycle addressed AUD-15 on
22 December 2026.

Individual PLR bootstrap estimates are now exported to:

`data/processed/dml_bootstrap_individual_estimates.csv`

The output contains 600 successful estimation records:
300 revenue-change estimates and 300 units-sold-change
estimates.

#### Individual Bootstrap Export

| Field | Description |
|---|---|
| iteration | Bootstrap iteration number |
| outcome | Outcome under estimation |
| random_seed | Iteration-specific cross-fitting seed |
| estimated_effect | Individual PLR effect estimate |
| status | Successful estimation status |

The original bootstrap sampling seed remains 42. The
iteration-specific cross-fitting seeds range from 43
to 342.

Individual estimates are validated for completeness,
unique iteration-outcome identifiers, expected seeds,
successful status and finite numerical values.

The published bootstrap mean, sample standard deviation
and percentile confidence intervals can be reconstructed
from the exported estimates.

#### Technical Validation Results

| Validation component | Result |
|---|---|
| Controlled validation tests | 15/15 passed |
| Targeted bootstrap execution time | 115.06 seconds |
| Individual bootstrap estimates | 600/600 |
| Revenue estimates | 300/300 |
| Units sold estimates | 300/300 |
| Failed estimation calls | 0 |
| Independent summary reconstruction | 8/8 matched |
| Existing bootstrap results CSV | Byte identical |
| Main PLR baseline consistency | 2/2 matched |
| Automated analysis scripts | 18/18 successful |
| Full pipeline execution time | 161.45 seconds |
| Pipeline exit code | 0 |
| Existing processed CSV files validated | 27/27 |
| Byte-identical existing CSV files | 20 |
| Numerically equivalent existing CSV files | 7 |
| New individual estimate CSV | 1/1 validated |
| Total processed CSV validation | 28/28 |
| Targeted and full pipeline bootstrap CSVs | 2/2 byte identical |
| Updated JSON execution report | PASS |
| Pandas compatibility correction | PASS |
| Raw datasets unchanged | 3/3 |
| ATT outputs unchanged | 2/2 byte identical |
| Propensity overlap visualization | Byte identical |
| Unexpected output differences under applied checks | 0 |
| Dashboard smoke test | PASS |
| Dashboard runtime exceptions | 0 |
| Technically resolved audit findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07, AUD-08, AUD-15 |
| Remaining audit findings | 10 |
| Audit correction progress | 44.44% |

The controlled tests were completed before removal of the
deprecated Pandas float_precision parameters. The final
compatibility correction was subsequently validated by
full pipeline execution and output reconstruction.

Validation was conducted in an isolated Git worktree
based on commit ddfb71f.

#### Execution Reporting and Limitations

The updated JSON execution report remains available at:

`data/processed/dml_bootstrap_run_report.json`

The report now also records individual export publication
status, individual estimate count, rollback failure status
and the existence of a previous individual export.

Both numerical CSV files are staged and validated before
publication. Handled publication failures trigger rollback
attempts. This mechanism is not a multi-file transactional
guarantee against abrupt interruption or rollback failure.

The individual estimates represent PLR bootstrap inference,
not ATT-specific bootstrap inference.

The existing dashboard continues to display the aggregate
bootstrap results. Dashboard communication of failed or
stale execution results remains pending.

The current automated pipeline contains 18 executed
analysis scripts, 28 processed CSV outputs and one
bootstrap JSON execution report.

AUD-15 is technically resolved with respect to individual
bootstrap estimate export and summary reconstruction.

The audit correction percentage is not an overall project
completion percentage or a demonstration of causal validity.

Refer to the [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for the complete implementation and validation evidence.

### Eighth Corrective Action Validation

The eighth corrective action cycle addressed AUD-09
on 22 December 2026.

The PLR common-support sensitivity analysis now
correctly distinguishes absolute effect differences
from signed percentage differences.

#### Corrected Common-Support Sensitivity Results

| Outcome | Full-sample PLR | Common-support PLR | Absolute difference | Signed percentage difference |
|---|---:|---:|---:|---:|
| Revenue change | 33289.635950 | 33334.948934 | 45.312984 | +0.136117% |
| Units sold change | 24.322370 | 24.124986 | 0.197384 | -0.811533% |

The previous absolute difference of -0.197384 for
units sold was corrected to 0.197384.

The negative percentage difference is preserved
because the common-support estimate remains lower
than the full-sample estimate.

The correction does not modify the underlying
PLR estimator or common-support sample selection.

#### Technical Validation Results

| Validation component | Result |
|---|---|
| Controlled calculation tests | 6/6 passed |
| Targeted execution time | 3.61 seconds |
| Targeted integration test | PASS |
| Automated analysis scripts | 18/18 successful |
| Full pipeline execution time | 170.98 seconds |
| Pipeline exit code | 0 |
| Total processed CSV files validated | 28/28 |
| Byte-identical CSV files | 20 |
| Numerically equivalent CSV files | 7 |
| Intentionally corrected CSV files | 1 |
| Intentionally corrected numerical cells | 1 |
| Bootstrap individual estimates preserved | 600/600 |
| Bootstrap JSON stable fields | PASS |
| ATT outputs unchanged | 2/2 |
| Raw datasets unchanged | 3/3 |
| Propensity overlap visualization | Byte identical |
| Dashboard smoke test | PASS |
| Dashboard runtime exceptions | 0 |
| Unexpected differences under applied checks | 0 |
| Technically resolved audit findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07, AUD-08, AUD-09, AUD-15 |
| Remaining audit findings | 9 |
| Audit correction progress | 50.00% |

Validation was conducted in an isolated Git worktree
based on commit 38896ef.

Numerical comparisons used relative tolerance 1e-9
and absolute tolerance 1e-6.

The automated pipeline retains 18 executed analysis
scripts, 28 processed CSV files and one bootstrap
JSON execution report.

Only the validated common-support analysis script
and corrected results CSV were transferred
to the main repository.

The existing dashboard correctly displays the
corrected absolute difference without source changes.

The correction does not resolve limited propensity
overlap, residual covariate imbalance or broader
causal identification limitations.

The audit correction percentage does not represent
overall project completion or causal research validity.

Refer to the [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for complete implementation and validation evidence.

### Ninth Corrective Action Validation

The ninth corrective action cycle addressed AUD-12
on 22 December 2026.

The automated analysis pipeline now implements
centralized input and output validation contracts,
preflight checks, stage-level output regeneration
checks and failed-stage output restoration.

#### Validation Infrastructure

| Component | Implementation |
|---|---|
| Centralized validator | pipeline_validation.py |
| Schema and stage contracts | validation_contracts.json |
| Automated pipeline | run_analysis_pipeline.py |
| Regression test suite | tests/test_pipeline_validation.py |
| Raw dataset contracts | 3 |
| Processed CSV contracts | 28 |
| Additional PNG and JSON contracts | 2 |
| Managed analysis stages | 18 |

The original analysis scripts and numerical
estimation methods remain unchanged.

#### Technical Validation Results

| Validation component | Result |
|---|---|
| Controlled regression tests | 24/24 passed |
| Pipeline failure integration tests | 7/7 passed |
| Combined controlled and integration tests | 31/31 passed |
| Invalid raw input rejection | 4/4 |
| Failed-stage output restoration | 3/3 |
| Non-zero failure exit status | 7/7 |
| Raw dataset preflight | PASS |
| Validated analysis stages | 18/18 |
| Full pipeline execution time | 122.37 seconds |
| Pipeline exit code | 0 |
| Managed output artifacts validated | 30/30 |
| Processed CSV files validated | 28/28 |
| Byte-identical CSV files | 21 |
| Numerically equivalent CSV files | 7 |
| Intentionally changed numerical CSV files | 0 |
| Individual bootstrap estimates preserved | 600/600 |
| ATT outputs preserved | 2/2 |
| Raw datasets preserved | 3/3 |
| EDA tables preserved | 26/26 |
| EDA figures preserved | 22/22 |
| Dashboard compatibility | PASS |
| Unexpected differences under applied checks | 0 |
| Technically resolved audit findings | AUD-01, AUD-02, AUD-03, AUD-04, AUD-05, AUD-07, AUD-08, AUD-09, AUD-12, AUD-15 |
| Remaining audit findings | 8 |
| Audit correction progress | 55.56% |

Validation was conducted in an isolated Git worktree
based on commit ab45cea.

Numerical comparisons used relative tolerance 1e-9
and absolute tolerance 1e-6.

No regenerated numerical analysis files were
transferred to the main repository.

#### Validation and Execution Safety

The automated pipeline rejects invalid inputs
before executing analysis scripts.

A stage is accepted only after successful execution
and validation of its declared output files.

On failure, previously available declared stage
outputs are restored where rollback succeeds.

Output regeneration checks use file metadata
and SHA-256 signatures.

These safeguards do not constitute a whole-pipeline
transaction or guarantee protection against concurrent
execution and abrupt process termination.

The current contracts describe the existing
validated simulation design. Configuration changes
require corresponding contract review.

Standalone scripts retain their original validation
behavior. Centralized checks are enforced by
the automated pipeline runner.

#### Running the Validation Regression Tests

From the project root, with the virtual
environment activated, execute:

    python tests/test_pipeline_validation.py

The test suite includes schema validation,
numerical checks, stale output rejection,
failed-stage restoration and validation of
existing project artifacts.

The correction improves technical reproducibility
and execution safety, not independent causal validity.

Refer to the [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for full implementation and validation evidence.

### Tenth Corrective Action Validation

The tenth corrective action cycle addressed AUD-16 and AUD-17
on 22 December 2026.

Research configuration was centralized for the migrated analysis
and generator parameters. Dataset validation before publication
was strengthened using staged output validation and rollback
safeguards.

#### Configuration and Generator Validation Files

- `data_generation/generation_config.json`
- `project_config.py`
- `generator_validation.py`
- `pipeline_validation.py`
- `tests/test_config_generator.py`

#### Latest Technical Validation Results

| Validation component | Result |
|---|---|
| Existing pipeline regression tests | 24/24 PASS |
| Configuration and generator tests | 17/17 PASS |
| Total automated regression tests | 41/41 PASS |
| Additional placebo-window tests | 3/3 PASS |
| Regenerated raw datasets | 3/3 byte identical |
| Automated analysis stages | 18/18 successful |
| Validated output artifacts | 30/30 |
| Processed CSV validation | 28/28 |
| Byte-identical CSV files | 21 |
| Numerically equivalent CSV files | 7 |
| Bootstrap individual records | 600/600 preserved |
| EDA tables preserved | 26/26 |
| EDA figures preserved | 22/22 |
| Dashboard compatibility | PASS |
| Pipeline execution time | 116.04 seconds |
| Pipeline exit code | 0 |
| Technically resolved audit findings | 12/18 |
| Remaining audit findings | 6 |
| Audit correction progress | 66.67% |

The original numerical outputs and research design were preserved.

Configuration changes must remain compatible with the versioned
validation contracts. EDA and dashboard configuration migration
is outside the current corrective scope.

Generator publication safeguards protect existing outputs in
the tested scenarios but do not provide a complete three-file
transactional guarantee.

The correction percentage does not represent overall project
completion or established causal research validity.

Refer to the [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md)
for the complete validation evidence.

### Eleventh Corrective Action Validation

On 22 December 2026, SCM methodology diagnostics were
implemented for AUD-06, AUD-10 and AUD-11.

| Validation component | Result |
|---|---|
| Total regression tests | 68/68 PASS |
| SCM methodology tests | 27/27 PASS |
| Daily replenishment records | 146000 |
| Placebo-window evaluations | 15 |
| New diagnostic artifacts | 4/4 |
| Existing analysis stages | 18/18 PASS |
| Existing processed CSV files | 28/28 preserved |
| Dashboard integration | PASS |
| Formally resolved findings | 12/18 |
| Additional assessed findings | 3 |
| Formal audit resolution | 66.67% |
| Correction or assessment coverage | 83.33% |

Expected-revenue SCM models are generator-assisted diagnostics.
Non-zero placebo gaps remain methodological limitations.

The inventory-constrained benchmark is conditional on the
current verified daily replenishment configuration.

The three assessed findings remain formally open.

Run the standalone methodology diagnostics using:

    python evaluation/scm_methodology_diagnostics.py
    python tests/test_scm_methodology.py

Outputs are stored in reports/scm_diagnostics/.

The existing validated 18-stage pipeline remains unchanged.

See reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md, Section 20,
for complete validation evidence.

### Batch 3 Validation: DML Balance and Overlap

On 22 December 2026, alternative DML weighting and common-support
diagnostics were implemented for AUD-13 and AUD-14.

| Validation component | Result |
|---|---|
| Total automated regression tests | 89/89 |
| New balance and overlap tests | 21/21 |
| Full analysis pipeline | 18/18 PASS |
| Existing managed artifacts | 30/30 |
| Existing processed CSV validation | 28/28 |
| New balance diagnostic files | 5/5 |
| Full-sample measured covariates balanced | 5/5 |
| Common-support measured covariates balanced | 5/5 |
| Full-sample minimum-dispersion control ESS | 33.60 |
| Common-support minimum-dispersion control ESS | 44.09 |
| Dashboard validation | PASS |
| Existing ATT metrics preserved | 5/5 |
| Formal audit resolution | 66.67% |
| Correction or assessment coverage | 94.44% |

The alternative weighting results are exploratory sensitivity
diagnostics and do not replace the validated doubly robust ATT.

Limited overlap and unobserved confounding remain limitations.

Run the standalone diagnostics using the project virtual
environment:

    python dml/dml_balance_overlap_diagnostics.py
    python tests/test_dml_balance_overlap.py

Diagnostic outputs are stored in reports/dml_balance_diagnostics/.

Refer to Section 21 of the Pipeline Corrective Action Report
for complete implementation and validation evidence.

### Batch 4 Validation: Spillover and Formal Identification

On 22 December 2026, separate exploratory spillover
estimation and DoWhy formal identification workflows
were implemented and technically validated.

The analysis covers Amazon India, Meesho and Myntra
across demand, units sold and revenue.

| Validation component | Result |
|---|---|
| Regression tests | 122/122 |
| Analysis pipeline stages | 18/18 |
| Managed output artifacts | 30/30 |
| Existing processed CSV files | 28/28 |
| Previous diagnostic artifacts | 9/9 |
| New spillover artifacts | 7/7 |
| Formal DoWhy assessments | 9/9 |
| Refutation simulations | 270 |
| Independent regression reconstruction | PASS |
| Raw dataset preservation | PASS |
| EDA artifact preservation | PASS |
| Dashboard compatibility | PASS |
| Technically resolved audit findings | 12/18 |
| Open findings assessed | 6/6 |
| Pending initial assessment | 0 |
| Formal audit resolution | 66.67% |
| Correction or assessment coverage | 100.00% |

The spillover diagnostics remain separate from
the existing validated 18-stage automated pipeline.

After executing the main pipeline, run the following
commands using the project virtual environment:

    python evaluation/spillover_effect_analysis.py
    python causal_analysis/spillover_dowhy_analysis.py
    python tests/test_spillover_analysis.py

The dashboard includes separate spillover estimates,
exploratory intervals, expected benchmark comparisons,
DoWhy identification, an assumed causal DAG and
refutation assessments.

AUD-06, AUD-10, AUD-11, AUD-13, AUD-14 and AUD-18
remain formally open with methodological assessments.

Assessment coverage does not establish overall project
completion or independent causal research validity.

Refer to:

- [Spillover Analysis Report](reports/SPILLOVER_ANALYSIS_REPORT.md)
- [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md)

### System Integration Validation (22 December 2026)

On 22 December 2026, the complete project execution
workflow was implemented and technically validated.

The consolidated runner coordinates EDA, the existing
18-stage analytical pipeline, SCM methodology diagnostics,
DML balance diagnostics, separate spillover estimation
and DoWhy formal identification.

| Validation component | Result |
|---|---|
| Complete execution stages | 6/6 |
| Core analysis stages | 18/18 |
| Existing core artifacts | 30/30 |
| Standalone analytical artifacts | 65/65 |
| Total analytical artifacts | 95/95 |
| Automated regression test suites | 7/7 |
| Regression tests | 156/156 |
| Artifact SHA-256 verification | 95/95 |
| Raw dataset SHA-256 verification | 3/3 |
| Byte-identical analytical artifacts | 86 |
| Numerically equivalent analytical artifacts | 8 |
| Execution metadata updates | 1 |
| Complete execution duration | 231.624 seconds |
| Complete execution exit code | 0 |
| Dashboard execution-status metrics | 6/6 |
| Failed execution handling | PASS |
| Missing report handling | PASS |
| Changed artifact detection | PASS |
| Existing dashboard navigation | PASS |

#### Running the Complete Project

From the project root, use the project virtual environment:

    python run_complete_project.py

For Windows Git Bash, the virtual environment interpreter
can also be invoked explicitly:

    ./.venv/Scripts/python.exe run_complete_project.py

The runner automatically performs the complete analytical
workflow and executes all seven regression test suites.

Existing raw datasets are preserved. Data generation
remains a separate explicitly requested workflow.

The original 18-stage pipeline remains independently
available through run_analysis_pipeline.py.

#### Integrated Execution Files

- run_complete_project.py: complete workflow orchestration.
- complete_project_contracts.json: standalone artifact contracts.
- project_run_status.py: execution and fingerprint verification.
- tests/test_complete_project.py: 22 integration tests.
- tests/test_project_run_status.py: 12 execution-status tests.

#### Execution Reports and Dashboard

Run-specific logs, execution reports and the latest
execution status are stored locally in:

    .complete_project_runs/

These machine-specific runtime files are excluded from Git.

The dashboard Project Overview includes System Execution
Status and SHA-256 fingerprint verification.

A fresh repository without a local execution report shows
NOT_RUN. Failed, interrupted, missing-report or changed-file
states do not establish current successful results.

Successful fingerprint comparisons verify stored output
and raw dataset consistency, not model source-code
provenance or causal research validity.

Standalone stages support controlled failed-stage rollback.
The complete workflow is not a single atomic transaction.

The formal audit resolution remains 66.67%, with all
18 audit findings corrected or initially assessed.

See the following documentation for details:

- [Complete Project Execution Report](reports/COMPLETE_PROJECT_EXECUTION_REPORT.md)
- [System Architecture](reports/system_architecture.md)
- [Pipeline Corrective Action Report](reports/PIPELINE_CORRECTIVE_ACTION_REPORT.md)

### ATE and CATE Integration Validation (23 December 2026)

Explicit cross-fitted doubly robust ATE and category-level CATE
estimation have been implemented alongside direct-effect DoWhy
identification, DAG visualization and refutation.

| Validation | Result |
|---|---|
| Execution groups | 8/8 |
| Existing core pipeline stages | 18/18 |
| Managed analytical artifacts | 103/103 |
| Regression suites | 9/9 |
| Regression tests | 185/185 |
| Artifact fingerprints | 103/103 |
| Raw dataset preservation | 3/3 |
| Dashboard sections | 7/7 |
| Unexpected reproducibility differences | 0 |

The previous 95 analytical artifacts were independently compared:
86 were byte-identical, eight were numerically equivalent, and
one contained execution metadata updates only.

The supplementary seven balance artifacts remain outside the
managed execution inventory and were preserved.

The ATE revenue estimate is INR 21,471.52 per product per day.
The units-sold ATE is 19.40 units per product per day.
Category-specific estimates and exploratory uncertainty are
available in the dashboard.

These results are conditional on the synthetic research design
and identification assumptions. They are not learned effects
of arbitrary pricing changes.

See [ATE and CATE Analysis Report](reports/ATE_CATE_ANALYSIS_REPORT.md).

Formal resolution of the original audit remains 12/18 (66.67%).
All 18 original findings have received corrective action or assessment.

### Latest System Integration Validation: What-If Pricing Simulator

On 23 December 2026, the counterfactual pricing scenario engine
and interactive Streamlit controls were technically validated.

The simulator explores configurable price reductions, assumed
demand elasticity and competitor spillovers while accounting
for daily inventory capacity.

| Validation | Result |
|---|---|
| Complete execution groups | 9/9 |
| Existing core pipeline | 18/18 |
| Managed analytical artifacts | 105/105 |
| Regression suites | 10/10 |
| Regression tests | 210/210 |
| Artifact fingerprints | 105/105 |
| Raw dataset preservation | 3/3 |
| Dashboard sections | 8/8 |
| Unexpected reproducibility differences | 0 |

The existing 103 artifacts were preserved through independent
reproducibility validation, together with all seven supplementary
balance artifacts.

To generate the configured default scenario:

    python evaluation/pricing_scenario_simulator.py

For interactive scenarios, launch the dashboard and select
What-If Pricing Simulator.

    python -m streamlit run dashboard/app.py

The simulator is generator-informed. It does not estimate a
continuous causal price-response relationship or recommend
commercially optimal prices.

See [Pricing Scenario Analysis Report](reports/PRICING_SCENARIO_ANALYSIS_REPORT.md).

### Executive Causal Pricing and Revenue Lift Report

The executive report consolidates the validated SCM, DML,
ATE, ATT, CATE, spillover, DoWhy and pricing scenario findings
into a management-oriented interpretation.

It includes category-specific experimental priorities,
eight illustrative pricing scenarios, robustness evidence,
research limitations and a proposed controlled experiment
and decision framework.

The results support synthetic research and experimental planning,
not independently established real-world commercial pricing decisions.

See [Executive Causal Pricing Report](reports/EXECUTIVE_CAUSAL_PRICING_REPORT.md).

### Supplementary Covariate Balance Diagnostics

On 23 December 2026, Siddhi's independent ATT
covariate-balance and common-support diagnostics
were reviewed, reproduced and merged through PR #9.

The standalone module uses stored product-level
covariates, ATT propensity scores and control weights.

Run from the repository root:

    python analysis/covariate_balance_diagnostics.py

The module provides seven supplementary files:

- Three diagnostic CSV tables.
- Three diagnostic PNG figures.
- One generated Markdown report.

The independent reproduction confirmed numerical
equivalence for all three CSV files. The source
and report content were preserved. Original and
regenerated figures were visually reviewed.

| Diagnostic | Result |
|---|---:|
| Products evaluated | 100 |
| Continuous covariates improved | 5/5 |
| Continuous covariates within the 0.10 threshold | 0/5 |
| Effective control sample size | 46.379087 |
| Treated products within support | 16/20 |
| Control products within support | 57/80 |

These diagnostics do not refit the ATT estimator,
trim products or replace the existing DML balance
and overlap analysis.

The additional files remain outside the consolidated
runner's current 105 managed analytical artifacts and the
210-test regression suite.

See the
[Covariate Balance Report](reports/COVARIATE_BALANCE_REPORT.md).

### Running the Analysis Pipeline

From the project root, activate the virtual environment and run:

```bash
python run_analysis_pipeline.py
```

The automated pipeline executes all 18 analysis scripts, including the three additional SCM analyses and the ATT-specific DML estimator.

The pipeline returns exit code 0 on successful completion and exit code 1 if a script is missing or execution fails.

### Running the Dashboard

```bash
python -m streamlit run dashboard/app.py
```

The dashboard has been integrated with the validated analytical outputs and local execution-status reporting. A separate fresh GitHub clone and newly created Python 3.12.10 environment were successfully validated at commit `f02727e`. That execution passed all 95 managed artifact checks and 156 regression tests. External cross-machine verification remains pending.

### Current Limitations and Future Work

- DoWhy estimation and refutation workflows are implemented under assumed causal graphs.
- Separate exploratory spillover estimation is implemented; interference-aware inference remains a limitation.
- Paired counterfactual simulations with independently evolving inventory paths are not implemented.
- Further dashboard usability improvements, external deployment and cross-machine testing remain future enhancements.
- Integration of the three additional SCM scripts into the automated pipeline has been completed and validated (AUD-01).
- Pipeline failure exit-status handling has been implemented and validated (AUD-02).
- SCM robustness training contamination has been corrected and validated (AUD-04).
- The placebo assignment-mechanism and donor-pool mismatch has been technically corrected and validated (AUD-03).
- Explicit ATT-specific DML estimation has been implemented and technically validated (AUD-05).
- ATT-specific inference, covariate balance and limited overlap require further methodological assessment.
- Main PLR and bootstrap original-sample estimation consistency has been corrected and validated (AUD-07).
- Bootstrap exception logging, strict completion validation and safe result publication have been implemented and validated (AUD-08).
- Individual PLR bootstrap estimate export and independent summary reconstruction have been implemented and validated (AUD-15).
- ATT-specific bootstrap inference and complete run-history retention remain future work.
- Dashboard communication of failed or stale bootstrap execution results remains a future enhancement.
- The absolute-difference reporting inconsistency in PLR common-support sensitivity analysis has been corrected and validated (AUD-09).
- Centralized input and output validation, pipeline preflight checks and failed-stage output restoration have been implemented and validated (AUD-12).
- Centralized configuration for the migrated analysis and generator parameters has been implemented and validated (AUD-16).
- Generator validation before dataset publication and tested rollback safeguards have been implemented and validated (AUD-17).
- All 18 audit findings have been corrected or initially assessed. Six methodological findings remain formally open.
- Independent verification of the internal technical review remains pending.
- Further improvements to treatment-control balance and causal identification assumptions are required.

All generated marketplace data is synthetic and should not be interpreted as actual commercial marketplace evidence.

## 14. Team and Repository

**Repository:** [Causal Pricing Engine](https://github.com/pranalichokhandre6-create/causal-pricing-engine)

This project is developed as a collaborative research project focused on causal inference, synthetic control methods and algorithmic pricing in e-commerce marketplaces.

## Dashboard Deployment and Validation

A dashboard-specific Python dependency environment is available
at `dashboard/requirements.txt`.

All eight dashboard sections and interactive scenario checks
passed in a fresh minimal-dependency environment.

The complete research workflow and root dependency configuration
remain unchanged.

Public dashboard deployment has been completed and verified.

See the [Streamlit Deployment Guide](reports/DEPLOYMENT_GUIDE.md).


## Assignment Design Sensitivity - 28 December 2026

Supplementary exact inclusion-probability diagnostics evaluate
the configured synthetic weighted assignment mechanism.

The latest isolated execution validated 116 managed artifacts
and passed 285 regression tests across 14 suites.

All three raw datasets and existing primary analytical models
were preserved. The complete runner executes 12 groups,
including the original 18-stage core pipeline.

The new findings highlight remaining imbalance and sensitivity
of revenue estimates. The original formal audit resolution
remains 12/18 (66.67 percent).

See [Assignment Design Sensitivity Report](reports/ASSIGNMENT_DESIGN_SENSITIVITY_REPORT.md).


## Final SCM Methodology Assessment - 28 December 2026

An equal-duration comparison shows that the actual first
60-day mean SCM gap exceeds the maximum absolute mean
placebo gap in all five product categories.

This is descriptive sensitivity evidence, not a new
formal causal significance test.

See [Final SCM Methodology Assessment](reports/SCM_FINAL_METHODOLOGY_ASSESSMENT.md).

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
