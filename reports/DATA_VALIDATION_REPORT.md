# Data Validation Report

## 1. Project Information

**Project:** Causal Inference and Synthetic Control Engine for Algorithmic Pricing

**Dataset:** Synthetic Indian E-Commerce Marketplace Dataset

**Dataset Type:** Synthetic / Simulated

**Random Seed:** 42

**Validation Status:** All 10 automated validation checks passed.

## 2. Dataset Configuration

| Parameter | Value |
|---|---|
| Products | 100 |
| Marketplaces | 4 |
| Observation Period | 1 January 2025 – 31 December 2025 |
| Duration | 365 days |
| Frequency | Daily |
| Categories | 5 |
| Treated Products | 20 |
| Control Products | 80 |
| Treatment Marketplace | Flipkart |
| Intervention Date | 28 August 2025 |
| Price Reduction | 10% |
| Spillover Demand Reduction | 5% |
| Price Elasticity | 1.5 |

The four simulated marketplace environments are Amazon India, Flipkart, Meesho, and Myntra.

## 3. Generated Dataset Files

Three CSV files were generated successfully.

| File | Rows | Columns |
|---|---:|---:|
| products.csv | 100 | 9 |
| daily_marketplace_panel.csv | 146,000 | 24 |
| ground_truth_effects.csv | 146,000 | 8 |

The daily panel contains product-marketplace-date observations.

Expected observations:

100 products × 4 marketplaces × 365 days = 146,000 records.

## 4. Product Distribution Validation

The dataset contains five product categories.

| Category | Products |
|---|---:|
| Electronics | 20 |
| Fashion | 20 |
| Home & Kitchen | 20 |
| Beauty & Personal Care | 20 |
| Grocery & Daily Essentials | 20 |
| **Total** | **100** |

Treatment allocation:

| Group | Products |
|---|---:|
| Treated | 20 |
| Control | 80 |
| **Total** | **100** |

Each category contains four treated products and sixteen control products.

## 5. Treatment and Spillover Validation

The intervention begins on Day 240, corresponding to 28 August 2025.

Direct treatment:
- Marketplace: Flipkart
- Treated products: 20
- Post-treatment days: 126
- Expected direct treatment records: 20 × 126 = 2,520

Spillover treatment:
- Marketplaces: Amazon India, Meesho, Myntra
- Treated products: 20
- Post-treatment days: 126
- Expected spillover records: 20 × 3 × 126 = 7,560

The generated panel contains exactly 2,520 direct treatment records and 7,560 spillover records.

## 6. Automated Validation Results

The following ten validation checks were executed using Python and pandas.

| No. | Validation Check | Result |
|---:|---|---|
| 1 | Category distribution is correct | PASS |
| 2 | Treatment allocation is correct | PASS |
| 3 | No duplicate panel records | PASS |
| 4 | Direct treatment count is correct | PASS |
| 5 | Spillover treatment count is correct | PASS |
| 6 | No negative inventory | PASS |
| 7 | Units sold do not exceed starting inventory | PASS |
| 8 | Revenue calculation is correct | PASS |
| 9 | No duplicate ground-truth records | PASS |
| 10 | Panel and ground-truth keys match | PASS |

**Overall Result: 10 out of 10 checks passed.**

## 7. Inventory and Revenue Validation

The following conditions were verified:

- Starting inventory is non-negative.
- Ending inventory is non-negative.
- Units sold do not exceed starting inventory.
- Revenue matches rounded selling price multiplied by units sold.

The generator uses daily full replenishment to the predefined target inventory when replenishment is enabled.

## 8. Ground-Truth Validation

The ground-truth file contains 146,000 records.

The following conditions were verified:

- No duplicate date-product-marketplace records.
- Panel and ground-truth keys match.
- Direct and spillover effects are stored separately.
- Theoretical expected-outcome benchmarks are stored separately from the main analysis panel.

The ground-truth file contains theoretical expected demand and expected revenue benchmarks. It does not contain paired realized counterfactual sales or revenue.

## 9. Known Limitations

1. The dataset is entirely synthetic and does not contain actual transactions from Amazon India, Flipkart, Meesho, or Myntra.
2. The simulation uses predefined demand-generation parameters and a common price elasticity of 1.5.
3. The current generator uses daily full inventory replenishment.
4. Competitor average price is calculated from the other three marketplace selling prices for the same product and date. It may be affected by treatment.
5. The ground-truth file contains theoretical expected-outcome benchmarks rather than paired realized counterfactual outcomes.
6. Passing data validation checks does not establish causal identification or guarantee SCM and DML estimation accuracy.

## 10. Conclusion

The synthetic dataset was generated successfully and passed all ten implemented automated validation checks.

The generated files have the expected dimensions, treatment allocation, direct and spillover treatment counts, inventory constraints, revenue calculations, and matching panel-ground-truth keys.

The dataset is ready for the next stage of research: causal analysis design, SCM donor selection, DML estimation, and statistical evaluation.

All results must be interpreted as findings from a simulated environment, not as evidence about actual e-commerce marketplaces.