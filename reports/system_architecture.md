# System Architecture

## 1. System Overview

The Causal Inference and Synthetic Control Engine for
Algorithmic Pricing is a Python-based research platform
for studying simulated pricing interventions across
interconnected e-commerce marketplaces.

The system combines synthetic data generation, data
validation, descriptive analytics, causal estimation,
methodological diagnostics and interactive reporting.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| Data processing | Pandas, NumPy |
| Statistical analysis | SciPy, Statsmodels |
| Machine learning | Scikit-learn |
| Causal identification | DoWhy |
| Additional causal dependency | EconML |
| Static visualization | Matplotlib, Seaborn |
| Interactive dashboard | Streamlit, Plotly |
| Causal graph visualization | Graphviz |
| Version control | Git and GitHub |

## 3. High-Level Architecture

    Research Configuration
            |
    Explicit Dataset Generation
            |
    Validated Raw Datasets
            |
    Complete Project Execution Runner
            |
            +-- Exploratory Data Analysis
            |
            +-- Validated 18-Stage Analysis Pipeline
            |       |
            |       +-- Synthetic Control Analysis
            |       +-- Double Machine Learning
            |       +-- ATT Estimation
            |       +-- Bootstrap Inference
            |
            +-- SCM Methodology Diagnostics
            +-- DML Balance and Overlap Diagnostics
            +-- Separate Spillover Estimation
            +-- Spillover DoWhy Identification
            +-- Cross-Fitted ATE and CATE
            +-- Direct DoWhy Identification
            +-- Counterfactual Pricing Scenario Simulation
            +-- Automated Regression Tests
            |
    Analytical Artifacts and Execution Reports
            |
    Interactive Streamlit Dashboard

Dataset generation is separate from routine complete
analytical execution.

## 4. Configuration and Data Generation

Main files:

- project_config.py
- data_generation/generation_config.json
- data_generation/product_generator.py
- data_generation/daily_panel_generator.py
- generator_validation.py

The generation framework centralizes research parameters
and validates generated artifacts before publication.

The current synthetic dataset contains:

- 100 products.
- Four marketplaces.
- Five product categories.
- 365 days.
- 146000 marketplace-panel observations.
- 20 assigned products and 80 controls.

The simulation uses a configured random seed of 42.

## 5. Data Storage

Raw datasets:

- data/raw/products.csv
- data/raw/daily_marketplace_panel.csv
- data/raw/ground_truth_effects.csv

Processed analytical outputs are stored in data/processed/.

Supporting artifacts are stored in:

- reports/eda_tables/
- reports/eda_figures/
- reports/scm_diagnostics/
- reports/dml_balance_diagnostics/
- reports/spillover_diagnostics/
- reports/direct_dowhy_diagnostics/
- reports/pricing_scenario_diagnostics/

The complete execution runner does not regenerate raw data.

## 6. Input and Output Validation

The core pipeline uses:

- pipeline_validation.py
- validation_contracts.json

Validation covers required input datasets, schemas,
record counts, numerical restrictions, analysis-stage
output consistency and output regeneration.

Previous stage outputs are protected through controlled
failed-stage rollback.

The additional complete-project validation uses
complete_project_contracts.json.

These contracts describe current standalone artifact
schemas and expected record counts.

## 7. Synthetic Control Analysis

The SCM framework includes:

- Treatment-control validation.
- Pre-intervention trend checks.
- Donor screening.
- Constrained synthetic-control weight optimization.
- Placebo-in-time assessments.
- Weighted randomization assessments.
- Robustness checks.
- Expected-revenue diagnostic comparisons.
- Conditional inventory benchmark assessments.

Generator-informed expected-revenue models are explicitly
distinguished from observed-outcome SCM estimates.

## 8. Double Machine Learning

The DML framework includes:

- Product-level data preparation.
- Shared cross-fitted PLR estimation.
- ATT-specific estimation.
- Cross-fitted AIPW ATE and category-level CATE estimation.
- Propensity and overlap diagnostics.
- Common-support sensitivity analysis.
- Individual bootstrap estimate export.
- Alternative covariate balancing diagnostics.

PLR, ATT, ATE and CATE estimands and their associated uncertainty
summaries are retained as separate analytical results.

## 9. Existing Core Pipeline

The run_analysis_pipeline.py entry point executes
18 validated SCM and DML analysis stages.

It preflights raw datasets, validates each stage's
declared outputs and stops on execution or validation
failure.

The pipeline manages:

- 28 CSV files.
- One PNG visualization.
- One bootstrap execution JSON report.

The original 18-stage core pipeline remains unchanged
by the consolidated workflow.

## 10. Extended Research Diagnostics

Separate modules provide:

- EDA.
- Multiple SCM placebo-window diagnostics.
- Synthetic inventory benchmark comparison.
- DML balance and overlap analysis.
- Separate cross-marketplace spillover estimates.
- DoWhy graph-based identification and refutation.

DoWhy formal identification remains conditional on
the assumed causal graph and model specification.

Spillover inference remains exploratory because
cross-marketplace exposure and treatment assignments
are dependent.

### Supplementary ATT Balance Diagnostics

The independently reviewed module
`analysis/covariate_balance_diagnostics.py` supplements
the existing DML balance and overlap analysis.

It reads stored product-level and ATT diagnostic outputs
and produces three CSV tables, three PNG figures and one
Markdown report.

Run separately after the core analysis:

    python analysis/covariate_balance_diagnostics.py

The module does not modify the primary estimator,
treatment assignment or existing analysis outputs.

Its seven supplementary files are not managed by the
105-artifact consolidated execution contract.

Documentation:

- [Covariate Balance Report](COVARIATE_BALANCE_REPORT.md)
- [Installation Guide](INSTALLATION_GUIDE.md)

## 11. Consolidated Execution Layer

Main file: run_complete_project.py

Entry point:

    python run_complete_project.py

| Execution group | Artifacts |
|---|---:|
| Exploratory data analysis | 49 |
| Existing 18-stage core pipeline | 30 |
| SCM methodology diagnostics | 4 |
| DML balance and overlap diagnostics | 5 |
| Separate spillover estimation | 5 |
| Spillover DoWhy formal identification | 2 |
| Cross-fitted ATE and CATE | 4 |
| Direct DoWhy formal identification | 4 |
| Counterfactual pricing scenario simulation | 2 |
| Total | 105 |

The runner executes ten automated regression suites
containing 210 tests.

The complete runner uses the invoking Python interpreter.

Execution failure produces a non-zero process exit code.

## 12. Execution Protection and Reporting

The consolidated framework includes:

- Preflight validation.
- Standalone artifact schema validation.
- Missing and stale output rejection.
- Controlled failed-stage rollback.
- Raw dataset preservation checks.
- Per-run execution logs.
- Atomic JSON status report replacement.
- Artifact and raw dataset SHA-256 fingerprints.
- A lock preventing overlapping complete-run invocations.

The original core pipeline retains its own stage-level
validation and failure-reporting behavior.

The complete workflow is not a single atomic transaction.

Abrupt process termination may require manual recovery.
The lock does not prevent independently launched
standalone analysis scripts.

Runtime logs and reports are stored locally under:

    .complete_project_runs/

The runtime directory is excluded from Git.

## 13. Dashboard and Execution Status

Main dashboard file: dashboard/app.py

Dashboard launch:

    python -m streamlit run dashboard/app.py

Dashboard sections include:

- Project Overview.
- Treatment vs Control.
- Synthetic Control.
- DML Analysis.
- ATE, CATE and Causal Identification.
- Spillover and Robustness.
- What-If Pricing Simulator.
- Model Diagnostics.

The Project Overview includes System Execution Status.

project_run_status.py verifies the latest local run report
against recorded analytical artifact and raw dataset
fingerprints.

Supported status conditions include:

- NOT_RUN.
- SUCCESS.
- FAILED.
- RUNNING.
- ACTIVE_OR_INTERRUPTED.
- INVALID_REPORT.

File integrity is displayed separately as MATCH, CHANGED
or UNVERIFIED.

A repository clone without a local execution report
displays NOT_RUN.

Fingerprint matches verify file consistency but do not
independently verify model source-code provenance or
causal validity.

### Interactive Pricing Scenario Layer

The scenario engine is implemented in
evaluation/pricing_scenario_simulator.py.

It uses stored synthetic no-intervention expected demand and
configurable incremental elasticity and spillover assumptions.

Expected inventory-constrained Poisson sales are calculated
analytically.

The dashboard provides scenario controls, revenue and sales
trajectories, marketplace comparisons and CSV downloads.

Interactive requests do not overwrite stored analytical artifacts.
Only the configured default scenario is included in the consolidated
execution inventory.

See [Pricing Scenario Analysis Report](PRICING_SCENARIO_ANALYSIS_REPORT.md).

## 14. Automated Testing

| Test suite | Tests |
|---|---:|
| Pipeline validation | 24 |
| Configuration and generator | 17 |
| SCM methodology | 27 |
| DML balance and overlap | 21 |
| Spillover analysis | 33 |
| Complete project integration | 22 |
| Execution-status verification | 12 |
| ATE and CATE analysis | 16 |
| Direct DoWhy analysis | 13 |
| Pricing scenario simulation | 25 |
| Total | 210 |

All 210 regression tests passed in the validated
complete execution environment using Python 3.12.10.

## 15. Remaining Limitations

- Synthetic data are not observed marketplace evidence.
- Treatment assignment is dependent.
- Empirical propensity overlap remains limited.
- Residual and unobserved confounding cannot be ruled out.
- Spillover uncertainty is not fully interference-aware.
- Independent paired realized counterfactual simulations
  are not implemented.
- Complete crash recovery and multi-file transactional
  publication are not comprehensively established.
- Independent installation and methodological verification
  remain necessary.

## 16. Conclusion

The modular architecture integrates validated data,
analytical pipelines, research diagnostics and interactive
reporting within one complete execution workflow.

The technical integration preserves existing analytical
results and improves reproducibility while retaining
explicit research and operational limitations.

## Extended Requirements Alignment Architecture (Batch 8)

The current complete-project runner includes 11 execution groups,
112 managed artifacts and 13 regression suites containing 260 tests.

Additional modules:

- `preprocessing/external_data_ingestion.py`: on-demand authorized
  external-data validation and matching, outside the synthetic pipeline.
- `evaluation/scm_market_level_diagnostics.py`: supplementary
  marketplace-level control-cohort SCM and temporal holdout evaluation.
- `dml/dml_extended_feature_sensitivity.py`: cross-fitted sensitivity
  analysis using 18 numerical pretreatment features and category.

The existing 18-stage core pipeline remains unchanged.

The dashboard retains eight navigation sections and incorporates
the supplementary SCM and extended DML diagnostics.

See the [Requirements Compliance Report](INTERNSHIP_REQUIREMENTS_COMPLIANCE.md).

Earlier architecture inventories describe historical milestones.
