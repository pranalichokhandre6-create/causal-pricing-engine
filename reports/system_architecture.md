
# System Architecture

## 1. Overview

The Causal Inference and Synthetic Control Engine for Algorithmic Pricing is a Python-based research framework designed to study the direct and cross-marketplace effects of simulated pricing interventions.

The system uses synthetic e-commerce data and applies Synthetic Control Method (SCM), Double Machine Learning (DML), and multiple validation techniques.

## 2. Technology Stack

- Programming Language: Python 3.12
- Data Processing: Pandas, NumPy
- Statistical Analysis: SciPy, Statsmodels
- Machine Learning: Scikit-learn
- Causal Inference Dependencies: DoWhy, EconML
- Visualization: Matplotlib, Seaborn
- Version Control: Git and GitHub

## 3. High-Level Architecture

The system consists of the following layers:

1. Data Generation Layer
2. Data Storage Layer
3. Data Validation and Preparation Layer
4. Synthetic Control Analysis Layer
5. Double Machine Learning Layer
6. Evaluation and Validation Layer
7. Reporting Layer

## 4. Data Generation Layer

The data generation layer creates a simulated Indian multi-marketplace e-commerce environment.

Main files:

- `data_generation/generation_config.json`
- `data_generation/product_generator.py`
- `data_generation/daily_panel_generator.py`

The generated datasets include:

- Product metadata
- Daily product-marketplace observations
- Theoretical expected-outcome benchmarks

The generated data is stored in `data/raw/`.

## 5. Data Storage Layer

The system maintains separate directories for raw and processed data.

### Raw Data

Location: `data/raw/`

Files:

- `products.csv`
- `daily_marketplace_panel.csv`
- `ground_truth_effects.csv`

### Processed Data

Location: `data/processed/`

This directory stores analysis outputs, including:

- Treatment-control comparisons
- Pre-treatment trends
- SCM donor screening results
- Synthetic counterfactual series
- Optimized SCM weights
- Placebo test results
- Robustness results
- DML estimates
- Propensity score diagnostics
- Bootstrap inference results

## 6. Data Validation and Preparation Layer

This layer evaluates the treatment-control structure and prepares datasets for causal analysis.

Main scripts:

- `evaluation/treatment_control_validation.py`
- `evaluation/pre_treatment_trend_analysis.py`
- `dml/dml_data_preparation.py`

The validation process checks treatment allocation, baseline characteristics, pre-treatment trends, and data consistency.

## 7. Synthetic Control Analysis Layer

The SCM layer constructs synthetic counterfactual outcomes using weighted combinations of untreated products.

Main script:

- `synthetic_control/scm_weight_optimization.py`

Supporting evaluation scripts:

- `evaluation/scm_donor_screening.py`
- `evaluation/scm_placebo_in_time.py`
- `evaluation/scm_placebo_in_space.py`
- `evaluation/scm_ground_truth_comparison.py`
- `evaluation/scm_statistical_significance.py`
- `evaluation/scm_robustness_checks.py`

The current SCM implementation estimates category-level effects using aggregated treated-product revenue and eligible control products.

## 8. Double Machine Learning Layer

The DML layer estimates direct treatment effects using product-level pre-treatment and post-treatment outcome changes.

Main scripts:

- `dml/dml_data_preparation.py`
- `dml/dml_model.py`
- `dml/dml_propensity_diagnostics.py`
- `dml/dml_common_support_analysis.py`
- `dml/dml_bootstrap_inference.py`

The implementation uses cross-fitting, outcome modelling, propensity modelling, common-support diagnostics, and bootstrap inference.

The current DML analysis estimates direct effects using Flipkart observations. A separate spillover DML model is not yet implemented.

## 9. Automated Analysis Pipeline

The main analysis execution script is:

`run_analysis_pipeline.py`

It executes 14 analysis scripts sequentially.

Execution order:

1. Treatment-control validation
2. Pre-treatment trend analysis
3. SCM donor screening
4. SCM weight optimization
5. Placebo-in-time analysis
6. Ground-truth comparison
7. Placebo-in-space analysis
8. Statistical significance testing
9. SCM robustness checks
10. DML data preparation
11. DML model estimation
12. Propensity diagnostics
13. Common-support analysis
14. Bootstrap inference

The pipeline uses the currently active Python interpreter and stops when a script fails.

The data-generation scripts are executed separately before running the analysis pipeline.

## 10. Reporting Layer

The system stores research documentation and analysis reports in `reports/`.

Important files include:

- `research_design.md`
- `causal_dag.md`
- `DATA_VALIDATION_REPORT.md`
- `TREATMENT_CONTROL_VALIDATION.md`
- `DML_ANALYSIS_REPORT.md`
- `SCM_DML_COMPARISON.md`
- `system_architecture.md`

These documents describe the research assumptions, methodology, validation results, limitations, and system design.

## 11. Dashboard Layer

The `dashboard/` directory is reserved for future dashboard development.

An interactive dashboard is not currently integrated into the automated analysis pipeline.

## 12. Execution Workflow

The overall execution workflow is:

1. Configure the synthetic data generation parameters.
2. Generate product metadata.
3. Generate the daily marketplace panel and ground-truth benchmarks.
4. Store generated datasets in the raw data directory.
5. Run the automated analysis pipeline.
6. Perform SCM and DML analyses.
7. Execute validation and robustness checks.
8. Store processed results.
9. Review reports and interpret the estimated effects.

## 13. Reproducibility and Version Control

The project uses a fixed random seed of 42 in the simulation design.

Git tracks source code, configuration files, research documentation, and selected analysis outputs.

The GitHub repository provides version control and collaboration support.

## 14. Current Implementation Status

Implemented:

- Synthetic product and marketplace data generation
- Treatment and spillover simulation
- Data validation
- Category-level Synthetic Control analysis
- Product-level direct-effect DML analysis
- Placebo and robustness evaluation
- Bootstrap inference
- Automated analysis execution pipeline
- Research and analysis documentation

Not yet implemented:

- Separate spillover DML estimation
- Interactive dashboard
- Full DoWhy estimation and refutation workflow
- Paired realized counterfactual simulation paths

## 15. Conclusion

The architecture provides a modular and reproducible framework for studying algorithmic pricing interventions in a simulated multi-marketplace e-commerce environment.

The separation of data generation, causal analysis, evaluation, and reporting supports maintainability, experimentation, and future extensions.
