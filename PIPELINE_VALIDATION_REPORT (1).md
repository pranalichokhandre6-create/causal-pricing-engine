# Pipeline Validation Report

**Project:** Causal Inference & Synthetic Control Engine for Algorithmic Pricing  
**Auditor:** Deelip  
**Repository:** `https://github.com/pranalichokhandre6-create/causal-pricing-engine`  
**Audit date:** 18 December 2026  
**Environment:** Windows PowerShell, project virtual environment `.venv`, Python 3.12.10  
**Audit status:** Execution completed; code and output review recorded below. Some causal-validity limitations remain.

## 1. Objective

Inspect the data-generation, DML preprocessing and estimation, Synthetic Control Method (SCM), evaluation, and automated pipeline implementation. Confirm environment readiness, input-data structure, pipeline execution, and generation of expected outputs. This is a validation audit; successful execution is not equivalent to proof that causal assumptions hold.

## 2. Environment Details

| Item | Observed value |
|---|---|
| Operating system / shell | Windows, PowerShell (from terminal path and prompt) |
| Python version | Python 3.12.10 |
| Virtual environment | `.venv` activated; prompt displayed `(.venv)` |
| Dependency installation | `python -m pip install -r requirements.txt` completed |
| Dependency consistency | `python -m pip check` returned `No broken requirements found.` |
| Repository branch | Not recorded |
| Audit date | 18 December 2026 |

Commands used:

```powershell
py -V:3.12 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install -r requirements.txt
python -m pip check
```

**Environment conclusion:** Python 3.12.10 was used in the activated virtual environment. Requirements installation completed and pip reported no broken requirements.

## 3. Data Generation Code Review

Files reviewed: `data_generation/product_generator.py`, `data_generation/daily_panel_generator.py`, and `data_generation/generation_config.json`.

### Configuration observed

| Setting | Configured value |
|---|---|
| Random seed | 42 |
| Start date / duration | 2025-01-01 / 365 days |
| Products | 100 |
| Marketplaces | 4: Amazon India, Flipkart, Meesho, Myntra |
| Categories | 5, with 20 products per category |
| Treatment marketplace | Flipkart |
| Treated / control products | 20 / 80 (4 treated and 16 controls per category) |
| Intervention day | 240 (date 2025-08-28, using day 1 as 2025-01-01) |
| Direct price reduction | 10% |
| Spillover | Enabled; affected marketplaces Amazon India, Meesho, Myntra; configured demand reduction 5% |
| Demand distribution | Poisson |
| Inventory constraint / replenishment | Enabled |
| Configured output files | `products.csv`, `daily_marketplace_panel.csv`, `ground_truth_effects.csv` |
| Expected daily panel / ground-truth rows | 100 × 4 × 365 = 146,000 each |

### Product generator review

- Creates product identifiers and product attributes using the configured categories, prices, demand, and elasticity.
- Uses a seeded random generator and weighted sampling without replacement to select treated products.
- Checks configured category/product counts and treated/control allocation. The validation comparing treated plus control allocation to the minimum category size assumes equal category sizes; the current configuration has equal category sizes, so it is consistent with the supplied configuration.

### Daily panel generator review

- Generates product × marketplace × date observations, applies marketplace price/demand factors, direct treatment and configured spillovers, and records revenue and treatment indicators.
- Checks product count, unique product IDs, category counts, treated count, expected panel size, and duplicate date/product/marketplace combinations.
- Competitor average price is calculated from other marketplaces, including marketplaces affected by spillovers; it should not automatically be treated as an uncontaminated pre-treatment confounder.
- Ground-truth expected revenue is based on expected demand, whereas observed panel revenue is based on inventory-capped units sold. These can differ when inventory constraints bind.
- Inventory replenishment resets inventory to a target under the enabled replenishment assumption; this assumption should be described clearly.
- Festival dates are hardcoded in the generator rather than fully parameterized in the configuration.

**Review conclusion:** The generation logic is consistent with the current 100-product, four-marketplace, 365-day configuration. The inventory/ground-truth distinction, spillover-contaminated competitor price, and hardcoded festival calendar are limitations to document when interpreting results.

## 4. Input Data and Preprocessing Validation

### Raw input files

All three required files were present in `data/raw/`:

| File | Observed size | Rows × columns | Missing values | Duplicate rows |
|---|---:|---:|---:|---:|
| `products.csv` | 9,241 bytes | 100 × 9 | 0 | 0 |
| `daily_marketplace_panel.csv` | 24,777,121 bytes | 146,000 × 24 | 0 | 0 |
| `ground_truth_effects.csv` | 11,380,431 bytes | 146,000 × 8 | 0 | 0 |

The observed dimensions match the expected product and daily observation counts. Missing-value and full-row duplicate checks returned zero for all three files. These checks do not independently prove every key or business rule is valid.

### `dml/dml_data_preparation.py` review

- Reads the daily marketplace panel and filters to Flipkart.
- Uses days 1–239 as pre-treatment and days 240 onward as post-treatment.
- Aggregates pre- and post-period measures to product level, merges by product ID, constructs a treatment indicator from `treatment_group`, and creates revenue and units-sold change outcomes.
- The reviewed code asserts 100 product rows, 20 treated products, unique product IDs, and no missing values in the resulting DML dataset.
- Pre-treatment features include product attributes and aggregated price, demand, revenue, promotion, festival, and seasonal measures. Inventory availability and competitor prices are not included as explicit covariates, so the confounder set is not exhaustive.
- The outcome is a post-minus-pre change; the DML estimate depends on the validity of the treatment assignment and conditional exchangeability assumptions and is not automatically causal merely because the model executes.

**Preprocessing conclusion:** The aggregation and treatment-period logic match the configured intervention. The generated product-level dataset was produced successfully. Omitted potential confounders and the assumptions behind the change outcome should be acknowledged.

## 5. DML Script Review and Results

Scripts reviewed: `dml/dml_model.py`, `dml/dml_propensity_diagnostics.py`, `dml/dml_common_support_analysis.py`, and `dml/dml_bootstrap_inference.py`.

- Main DML implementation uses preprocessing pipelines, cross-fitting, a Ridge outcome model, logistic-regression propensity model, propensity clipping, and residualization.
- Propensity diagnostics generate propensity scores and an overlap plot. The diagnostics script fits and evaluates propensity scores on the same sample, so the displayed diagnostic can be optimistic compared with out-of-fold predictions.
- Common-support analysis compares the full sample with the restricted overlap sample. The restricted sample contains 68 of 100 products.
- Bootstrap inference uses 300 stratified product-level bootstrap iterations. All 300 iterations succeeded for each outcome. The implementation catches exceptions and counts failed runs; detailed exception messages are not retained in the result output.

### Main DML estimates

| Outcome | Estimated effect | Standard error | 95% confidence interval |
|---|---:|---:|---:|
| Revenue change | 33,289.63595 | 4,628.682669 | [24,217.417919, 42,361.853981] |
| Units-sold change | 24.32237 | 1.541349 | [21.301325, 27.343415] |

### Bootstrap results

| Outcome | Bootstrap mean | Bootstrap SE | Bootstrap 95% CI | Valid runs | Failed runs |
|---|---:|---:|---:|---:|---:|
| Revenue change | 34,316.867104 | 5,701.584302 | [23,381.028733, 45,838.074357] | 300 | 0 |
| Units-sold change | 24.840212 | 1.596911 | [21.515330, 27.764400] | 300 | 0 |

### Common-support results

| Outcome | Full-sample effect | Common-support effect | Full N | Common-support N |
|---|---:|---:|---:|---:|
| Revenue change | 33,289.63595 | 33,334.948934 | 100 | 68 |
| Units-sold change | 24.32237 | 24.124986 | 100 | 68 |

The full-sample and common-support estimates are close in this run. Both main-model and bootstrap confidence intervals exclude zero; interpretation remains conditional on the design and modeling assumptions.

**Reconciliation note:** `dml_results.csv` reports a revenue effect of 33,289.63595, while `dml_bootstrap_results.csv` reports `original_effect` of 33,829.390269. The difference is 539.754319. The units-sold values also differ slightly (24.32237 versus 24.494666). Investigate why the bootstrap script's original estimate is not identical to the main DML output before presenting them as the same estimate.

## 6. SCM Script Review and Results

Scripts reviewed: `synthetic_control/scm_weight_optimization.py`, `evaluation/scm_donor_screening.py`, `evaluation/scm_placebo_in_time.py`, `evaluation/scm_placebo_in_space.py`, `evaluation/scm_ground_truth_comparison.py`, `evaluation/scm_statistical_significance.py`, and `evaluation/scm_robustness_checks.py`.

- SCM implementation aggregates revenue at category/date level for treated Flipkart products and donor control products, fitting donor weights on pre-treatment observations.
- The optimizer constrains weights to be non-negative and sum to one. In the model summary, all five categories have weight sums of 1.0.
- Donor screening uses pre-treatment product-level similarity measures within category. Correlation and distance scores are screening aids, not proof of donor validity. Standardization can be unstable for zero-variance series unless explicitly guarded.
- Placebo-in-time uses a fake intervention before the actual intervention. Placebo-in-space uses 500 placebo groups per category, with four pseudo-treated control products in each group.
- Ground-truth comparison joins category/date SCM estimates with generated ground-truth effects. The ground-truth revenue/inventory distinction described in Section 3 can affect direct comparability.
- Statistical significance uses placebo RMSPE ratios and Holm adjustment across categories.
- Robustness checks test intervention days 230, 240, and 250 for revenue and units sold. This produced 30 category/outcome/date rows.
- Several evaluation scripts hardcode intervention days or settings. Duplicate/zero-variance checks and optimization-failure reporting could be strengthened in some scripts.

### SCM model summary

| Category | Treated products | Control donors | Active donors | Pre-treatment RMSE | Mean post-treatment gap |
|---|---:|---:|---:|---:|---:|
| Beauty & Personal Care | 4 | 16 | 15 | 38,912.034074 | 26,158.959036 |
| Electronics | 4 | 16 | 14 | 33,336.615837 | 24,544.434381 |
| Fashion | 4 | 16 | 13 | 47,462.677208 | 35,534.673382 |
| Grocery & Daily Essentials | 4 | 16 | 13 | 29,641.322374 | 13,849.064156 |
| Home & Kitchen | 4 | 16 | 12 | 46,237.749579 | 40,353.894201 |

All five mean post-treatment gaps are positive. Post-treatment MSPE is higher than pre-treatment MSPE in each category, so pre/post fit deterioration should be considered when interpreting gaps.

### Placebo-based significance results

| Category | Actual post/pre RMSPE ratio | Placebo runs | Empirical p-value | Holm-adjusted p-value | Holm significant at 5% |
|---|---:|---:|---:|---:|---|
| Beauty & Personal Care | 1.194510 | 500 | 0.001996 | 0.009980 | Yes |
| Electronics | 1.207235 | 500 | 0.001996 | 0.009980 | Yes |
| Fashion | 1.262818 | 500 | 0.001996 | 0.009980 | Yes |
| Grocery & Daily Essentials | 1.098936 | 500 | 0.017964 | 0.017964 | Yes |
| Home & Kitchen | 1.263078 | 500 | 0.001996 | 0.009980 | Yes |

These p-values indicate that the implemented post/pre RMSPE ratios are unusually high relative to the sampled placebo distributions. They do not alone establish an unbiased causal effect; assess pre-treatment fit, donor suitability, placebo comparability, and the direction/definition of the gap together.

**SCM conclusion:** SCM optimization, placebo, ground-truth, significance, and robustness outputs were generated. Weight constraints were satisfied in the summary. Positive gaps and placebo results are notable, but causal interpretation requires the stated design assumptions and fit diagnostics.

## 7. Automated Pipeline Review

`run_analysis_pipeline.py` was reviewed. It runs the configured scripts sequentially using the active interpreter (`sys.executable`) and repository-root working directory, checks script paths, and records successful/failed subprocesses. It stops after a failure rather than continuing through all remaining scripts. The current successful run completed all 14 scripts.

| No. | Script | Result |
|---:|---|---|
| 1 | `evaluation/treatment_control_validation.py` | Success |
| 2 | `evaluation/pre_treatment_trend_analysis.py` | Success |
| 3 | `evaluation/scm_donor_screening.py` | Success |
| 4 | `synthetic_control/scm_weight_optimization.py` | Success |
| 5 | `evaluation/scm_placebo_in_time.py` | Success |
| 6 | `evaluation/scm_ground_truth_comparison.py` | Success |
| 7 | `evaluation/scm_placebo_in_space.py` | Success |
| 8 | `evaluation/scm_statistical_significance.py` | Success |
| 9 | `evaluation/scm_robustness_checks.py` | Success |
| 10 | `dml/dml_data_preparation.py` | Success |
| 11 | `dml/dml_model.py` | Success |
| 12 | `dml/dml_propensity_diagnostics.py` | Success |
| 13 | `dml/dml_common_support_analysis.py` | Success |
| 14 | `dml/dml_bootstrap_inference.py` | Success |

### Actual pipeline summary

```text
Total scripts: 14
Successful: 14
Failed: 0
PIPELINE STATUS: ALL SCRIPTS EXECUTED SUCCESSFULLY
Finished: 2026-12-18 19:55:25
```

**Pipeline conclusion:** 14/14 scripts completed successfully with zero reported execution failures in the recorded run.

## 8. Generated Output Verification

The following 14 expected primary outputs were present in `data/processed/` and had non-zero file sizes at the time of inspection:

| Expected output | Verified present and non-empty |
|---|---|
| `dml_product_level_data.csv` | Yes |
| `dml_results.csv` | Yes |
| `dml_propensity_scores.csv` | Yes |
| `dml_common_support_results.csv` | Yes |
| `dml_bootstrap_results.csv` | Yes |
| `scm_model_summary.csv` | Yes |
| `scm_optimized_weights.csv` | Yes |
| `scm_counterfactual_series.csv` | Yes |
| `scm_placebo_in_time.csv` | Yes |
| `scm_placebo_in_space.csv` | Yes |
| `scm_statistical_significance.csv` | Yes |
| `scm_robustness_results.csv` | Yes |
| `pre_treatment_trends.csv` | Yes |
| `treatment_control_comparison.csv` | Yes |

Additional outputs observed: `scm_donor_screening.csv`, `scm_placebo_in_space_summary.csv`, `scm_ground_truth_daily_comparison.csv`, `scm_ground_truth_summary.csv`, and `dml_propensity_overlap.png`. Older `expected_*` and `three_model_*` files were also present with earlier timestamps and were not counted as outputs newly generated by this run.

**Output verification limitation:** File presence and non-zero sizes were verified from the directory listing. Detailed row/column, missing-value, duplicate-key, and schema validation was performed for the three raw input files and selected result files, not exhaustively for every output file. Therefore, do not claim every output has undergone complete schema-level validation.

## 9. Errors and Issues Identified

No execution errors were observed during the recorded pipeline run. The following non-execution issues/limitations were identified during code and result review:

1. Bootstrap `original_effect` values do not exactly match the main DML estimates; reconcile the estimation paths and report the reason.
2. Propensity diagnostics use in-sample fitted scores, which may overstate separation/overlap quality; prefer out-of-fold or cross-fitted diagnostics.
3. Potential confounders such as inventory availability and competitor prices are not fully represented in the DML feature set. Competitor average price may include spillover-affected marketplaces.
4. Generated ground-truth expected revenue is not necessarily identical to inventory-capped observed revenue.
5. SCM post-treatment MSPE exceeds pre-treatment MSPE in all five categories; discuss pre-treatment fit and post-period fit deterioration.
6. Some scripts hardcode intervention dates/settings and could strengthen duplicate, zero-variance, donor-count, and optimizer-failure checks.
7. Bootstrap exception handling records failed counts but suppresses detailed exception messages.

## 10. Recommendations

1. Reconcile the DML main-model and bootstrap `original_effect` calculations and document one consistent estimate definition.
2. Use out-of-fold propensity predictions for diagnostics and report overlap/common-support exclusions transparently.
3. Add or justify relevant pre-treatment confounders, especially inventory/availability and competitor pricing; ensure competitor variables are not contaminated by spillovers.
4. Align ground-truth and observed revenue definitions, or clearly label the difference caused by inventory constraints.
5. Report category-level SCM pre-treatment fit alongside post/pre RMSPE ratios and placebo results; avoid interpreting p-values in isolation.
6. Move intervention dates and simulation/evaluation settings into shared configuration rather than duplicating hardcoded values.
7. Preserve full tracebacks/logs for failed scripts and bootstrap iterations; validate output schemas and key uniqueness automatically after each pipeline stage.
8. Record environment, configuration, random seeds, and output metadata with each run for reproducibility.

## 11. Final Conclusion

**Overall conclusion: Passed with issues.** The environment was configured with Python 3.12.10 and dependency checks passed. The three raw datasets matched expected dimensions and had no missing values or duplicate full rows. The automated pipeline completed all 14 configured scripts with zero reported failures. All 14 expected primary output files were present and non-empty. Selected DML and SCM result files were inspected and contain estimates and diagnostics. However, causal validity is not established by execution success; the DML estimate discrepancy, confounder/overlap limitations, inventory-related ground-truth distinction, and SCM fit diagnostics should be addressed or explicitly documented before strong causal claims are made.

| Metric | Final result |
|---|---|
| Python version | 3.12.10 |
| Dependency check | Passed; no broken requirements |
| Raw input files | 3 present; expected dimensions; zero missing/full-row duplicates |
| Scripts expected | 14 |
| Scripts successful | 14 |
| Scripts failed | 0 |
| Expected primary output files | 14/14 present and non-empty |
| Detailed output schema validation | Partial; not exhaustive for every output |
| Overall conclusion | **Passed with issues** |

## 12. Evidence to Submit

Attach screenshots or saved terminal evidence showing:

1. `python --version` with the `.venv` prompt visible.
2. `python -m pip check` output: `No broken requirements found.`
3. Raw input directory listing and dataset dimension/missing/duplicate checks.
4. Complete pipeline summary showing 14 successful and 0 failed scripts.
5. `data/processed/` listing showing expected outputs.
6. DML, bootstrap, common-support, SCM significance, and robustness result summaries.

**Auditor note:** This report distinguishes successful software execution from statistical/causal validity. The findings above are based on the source-code review and terminal outputs recorded during this audit; retain the corresponding screenshots/logs as supporting evidence.
