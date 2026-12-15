# DATA AUDIT REPORT
## Causal Inference & Synthetic Control Engine for Algorithmic Pricing

**Prepared by:** Siddhi  
**Task:** Task 1 – Data Audit  
**Project:** Causal Inference & Synthetic Control Engine for Algorithmic Pricing  
**Audit Status:** PASS WITH DOCUMENTATION CLARIFICATIONS

---

## 1. Objective

The objective of this data audit is to verify whether the synthetic dataset has been generated correctly, whether its structure matches the project design, and whether the data dictionary and data sources documentation accurately describe the datasets.

The audit checks dataset structure, missing values, duplicate records, treatment allocation, intervention effects, ground truth consistency, and documentation.

## 2. Dataset Overview

The project uses a synthetic Indian e-commerce marketplace dataset.

| Dataset | Rows | Columns |
|---|---:|---:|
| Products | 100 | 9 |
| Daily Marketplace Panel | 146,000 | 24 |
| Ground Truth Effects | 146,000 | 8 |

The dataset covers:

- 100 products
- 5 product categories
- 4 marketplaces
- 365 days
- Date range: 1 January 2025 to 31 December 2025
- Random seed: 42

All datasets are synthetically generated and do not represent actual commercial marketplace transactions.

## 3. Product Dataset Verification

The products dataset was checked for structure, missing values, duplicate product IDs, and treatment allocation.

**Results:**

- Total products: 100
- Unique product IDs: 100
- Total categories: 5
- Products per category: 20
- Missing values: 0
- Duplicate product IDs: 0
- Treated products: 20
- Control products: 80

Each category contains 4 treated products and 16 control products.

**Status: PASS**

## 4. Daily Marketplace Panel Verification

The daily marketplace panel was checked for expected dimensions, marketplace coverage, date coverage, missing values, and duplicate records.

**Results:**

- Total records: 146,000
- Unique products: 100
- Unique marketplaces: 4
- Unique dates: 365
- Date range: 2025-01-01 to 2025-12-31
- Records per marketplace: 36,500
- Missing values: 0
- Duplicate full rows: 0
- Duplicate product-marketplace-date combinations: 0

The four marketplaces are Amazon India, Flipkart, Meesho, and Myntra.

**Status: PASS**

## 5. Ground Truth Dataset Verification

The ground truth dataset was checked for completeness and consistency with the daily marketplace panel.

**Results:**

- Total records: 146,000
- Total columns: 8
- Missing values: 0
- Duplicate rows: 0
- Unique products: 100
- Unique marketplaces: 4
- Unique dates: 365
- Missing panel keys in ground truth: 0
- Extra ground truth keys: 0

**Ground Truth Interpretation:**

The ground truth dataset contains theoretical expected-outcome benchmarks for intervention and no-intervention scenarios. It provides expected demand and revenue values for evaluating causal estimation methods.

These values are not paired realized counterfactual outcomes. They should not be interpreted as actual observed commercial transactions or as outcomes from a separate paired realized counterfactual simulation.

**Status: PASS**

## 6. Treatment and Control Allocation

The project uses a category-stratified treatment design.

- Total treated products: 20
- Total control products: 80
- Treated products per category: 4
- Control products per category: 16
- Treatment marketplace: Flipkart
- Intervention date: 28 August 2025

The treatment allocation matches the project configuration.

**Status: PASS**

## 7. Treatment and Spillover Verification

The audit verified direct treatment and spillover treatment flags.

### Direct Treatment

- Marketplace: Flipkart
- Affected records: 2,520
- Treatment group: Treated products only
- Intervention period: 28 August 2025 to 31 December 2025
- Expected price reduction: 10%
- Observed average price reduction: Approximately 10%

### Spillover Treatment

- Marketplaces: Amazon India, Meesho, Myntra
- Affected records: 7,560
- Treatment group: Treated products only
- Configured expected-demand reduction: 5%
- Expected-demand multiplier under spillover: 0.95
No records were found outside the expected treatment conditions during these checks.

**Status: PASS**

## 8. Data Quality Checks

The following data quality checks were performed:

| Check | Result |
|---|---|
| Missing values | 0 |
| Duplicate product IDs | 0 |
| Duplicate panel rows | 0 |
| Duplicate panel keys | 0 |
| Negative selling prices | 0 |
| Negative units sold | 0 |
| Negative starting inventory | 0 |
| Negative ending inventory | 0 |
| Revenue calculation mismatches | 0 |
| Units sold exceeding starting inventory | 0 |
| Missing ground truth keys | 0 |
| Extra ground truth keys | 0 |

Revenue values were checked against the calculation:

Revenue = Selling Price × Units Sold

All tested records passed the listed checks.

**Status: PASS**

## 9. Documentation Review

The following documentation files were reviewed:

- `data/DATA_DICTIONARY.md`
- `data/DATA_SOURCES.md`
- `generation_config.json`

### DATA_DICTIONARY.md

The data dictionary explains the dataset columns, treatment design, spillover effects, demand generation, inventory, revenue, and ground truth limitations.

The pricing parameters have two separate meanings:

- **Baseline marketplace price factor: 0.98** – represents the baseline marketplace pricing adjustment.
- **Treatment price factor: 0.90** – represents the 10% price reduction applied to treated products on Flipkart after the intervention.

These are separate parameters and are not a documentation inconsistency.

### DATA_SOURCES.md

The data sources document correctly explains that the dataset is synthetic and generated using Python.

The previously identified future-tense wording has already been corrected. Therefore, no outstanding issue remains regarding this wording.

### Generation Configuration

The configuration was checked against the project design.

The following values match:

- Random seed: 42
- Number of products: 100
- Number of marketplaces: 4
- Number of days: 365
- Expected observations: 146,000
- Treated products: 20
- Control products: 80
- Intervention day: 240
- Treatment price reduction: 10%
- Spillover demand reduction: 5%

**Status: PASS**

## 10. Reproducibility Assessment

The generation configuration documents random seed 42.

However, fresh dataset regeneration using the same configuration and random seed was not independently performed as part of this audit.

Therefore, reproducibility is documented in the configuration but has not been independently verified through a fresh regeneration test.

**Status: NOT INDEPENDENTLY TESTED**

## 11. Issues and Clarifications

The audit identified the following points:

1. The baseline marketplace price factor of 0.98 and treatment price factor of 0.90 represent separate pricing parameters.
2. The future-tense wording previously noted in `DATA_SOURCES.md` has already been corrected.
3. Ground truth contains theoretical expected-outcome benchmarks, not paired realized counterfactual outcomes.
4. Fresh dataset regeneration and reproducibility were not independently tested.

No critical structural or data quality issues were identified in the checks performed.

## 12. Recommendations

1. Maintain clear documentation distinguishing baseline marketplace pricing adjustments from treatment price reductions.
2. Preserve the explanation that ground truth values are theoretical expected-outcome benchmarks.
3. Perform a fresh dataset regeneration using random seed 42 to independently verify reproducibility.
4. Maintain the existing synthetic data limitations in project documentation.
5. Avoid treating expected ground truth values as actual commercial transaction data.
6. Review treatment-affected variables carefully before causal model development.

## 13. Final Conclusion

The synthetic dataset was audited for structure, completeness, uniqueness, treatment allocation, intervention effects, ground truth consistency, and documentation.

The products dataset, daily marketplace panel, and ground truth dataset satisfy the expected structural requirements in the checks performed.

The direct treatment and spillover effects are consistent with the configured 10% price reduction and 5% expected demand reduction.

The documentation clarifications have been incorporated. Fresh dataset regeneration and reproducibility remain independently untested.

**Final Audit Result: PASS WITH DOCUMENTATION CLARIFICATIONS**

The dataset is structurally suitable for proceeding to the next stage of the project, subject to the stated limitations. This audit does not independently establish causal validity or prove reproducibility.
