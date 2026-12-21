# Exploratory Data Analysis Report

**Prepared by:** Siddhi

## 1. Dataset Overview

- Dataset type: **synthetic Indian e-commerce marketplace panel** (simulated data, not observed platform transactions).
- Observations: 146,000
- Columns: 24
- Products: 100
- Marketplaces: 4
- Categories: 5
- Date range: 2025-01-01 to 2025-12-31

The panel contains product-marketplace-day observations. The treatment allocation is part of the simulation design and is not described as completely randomized.

## 2. Data Quality

- Total duplicate rows: 0
- Duplicate product-marketplace-date records: 0
- Revenue mismatches: 0
- Inventory violations: 0
- Total missing values: 0

## 3. Dataset Validation

| Check                               | Result   | Details                          |
|:------------------------------------|:---------|:---------------------------------|
| Required columns                    | PASS     | All required columns present     |
| Total rows                          | PASS     | Actual: 146000, Expected: 146000 |
| Unique products                     | PASS     | Actual: 100, Expected: 100       |
| Marketplaces                        | PASS     | Actual: 4, Expected: 4           |
| Categories                          | PASS     | Actual: 5, Expected: 5           |
| Unique dates                        | PASS     | Actual: 365, Expected: 365       |
| Unique product-marketplace-date key | PASS     | Duplicate keys: 0                |
| Date range                          | PASS     | 2025-01-01 to 2025-12-31         |

## 4. Marketplace Performance

| marketplace   |   total_revenue |   total_units_sold |   average_selling_price |   average_demand |   total_products |   observations |
|:--------------|----------------:|-------------------:|------------------------:|-----------------:|-----------------:|---------------:|
| Amazon India  |     2.11234e+10 |            4123326 |                 5106.97 |         112.968  |              100 |          36500 |
| Flipkart      |     2.28644e+10 |            4748401 |                 4835.93 |         130.093  |              100 |          36500 |
| Meesho        |     2.14603e+10 |            4795664 |                 4462.2  |         131.388  |              100 |          36500 |
| Myntra        |     1.85556e+10 |            3456082 |                 5353.77 |          94.6872 |              100 |          36500 |

Marketplace totals aggregate the full 365-day period and are descriptive summaries, not causal estimates.

## 5. Treatment Allocation and Exposure

### Product counts and observations

| treatment_group   |   product_count |   observations |
|:------------------|----------------:|---------------:|
| control           |              80 |         116800 |
| treated           |              20 |          29200 |

### Treatment and exposure counts

| Metric                   |   Count |
|:-------------------------|--------:|
| Direct treatment rows    |    2520 |
| Spillover treatment rows |    7560 |
| Post-treatment rows      |   50400 |

The direct treatment is assigned to 20 products on Flipkart; 80 products form the control group. Spillover exposure is simulated on the other marketplaces. These design choices do not imply randomized assignment.

## 6. Pre/Post Period Normalization

| period         |   total_revenue |   total_units_sold |   average_price |   observations |   days |   average_daily_revenue |   average_daily_units_sold |   average_revenue_per_observation |
|:---------------|----------------:|-------------------:|----------------:|---------------:|-------:|------------------------:|---------------------------:|----------------------------------:|
| Post-treatment |     2.58491e+10 |            5295899 |         4929.25 |          50400 |    126 |             2.05152e+08 |                    42030.9 |                            512879 |
| Pre-treatment  |     5.81546e+10 |           11827574 |         4945.24 |          95600 |    239 |             2.43325e+08 |                    49487.8 |                            608312 |

The pre-treatment period contains 239 days and 95,600 observations; the post-treatment period contains 126 days and 50,400 observations. Total revenue and units are retained for reference, but comparing those totals directly is misleading because the periods have unequal lengths. Average daily revenue and average daily units normalize by period days; average revenue per observation provides an additional per-row measure.

## 7. Visualizations and Interpretation

### Category Revenue

![category_revenue](eda_figures/category_revenue.png)

Category revenue reflects both simulated prices and units sold.

### Category Units Sold

![category_units_sold](eda_figures/category_units_sold.png)

Category totals summarize simulated unit volume.

### Correlation Heatmap

![correlation_heatmap](eda_figures/correlation_heatmap.png)

Correlations describe linear association and do not establish causal relationships.

### Flipkart Price Trend

![flipkart_price_trend](eda_figures/flipkart_price_trend.png)

The plot displays average Flipkart prices for directly treated and other products around the intervention date.

### Marketplace Category Heatmap

![marketplace_category_heatmap](eda_figures/marketplace_category_heatmap.png)

The heatmap compares category revenue across marketplaces; cell values are aggregates.

### Marketplace Daily Revenue Trends

![marketplace_daily_revenue_trends](eda_figures/marketplace_daily_revenue_trends.png)

Daily totals show time patterns; the vertical line marks the simulated intervention date.

### Marketplace Revenue

![marketplace_revenue](eda_figures/marketplace_revenue.png)

Aggregated revenue differs across marketplaces; totals reflect the complete observation window and are descriptive.

### Marketplace Revenue Contribution

![marketplace_revenue_contribution](eda_figures/marketplace_revenue_contribution.png)

Shares describe each marketplace's contribution to total simulated revenue.

### Marketplace Units Sold

![marketplace_units_sold](eda_figures/marketplace_units_sold.png)

This compares cumulative units sold over the same calendar window.

### Monthly Demand

![monthly_demand](eda_figures/monthly_demand.png)

Monthly averages can reflect simulated seasonality and composition.

### Pre Post Average Price

![pre_post_average_price](eda_figures/pre_post_average_price.png)

Average price is a mean across observations in each period.

### Pre Post Daily Revenue

![pre_post_daily_revenue](eda_figures/pre_post_daily_revenue.png)

Daily revenue is used to account for the unequal number of days in the pre/post periods.

### Pre Post Daily Units

![pre_post_daily_units](eda_figures/pre_post_daily_units.png)

Daily units sold similarly normalize the unequal period lengths.

### Pre Post Marketplace Average Price

![pre_post_marketplace_average_price](eda_figures/pre_post_marketplace_average_price.png)

Marketplace-level pre/post averages are descriptive and may reflect multiple factors.

### Pre Post Marketplace Revenue

![pre_post_marketplace_revenue](eda_figures/pre_post_marketplace_revenue.png)

Average daily revenue accounts for unequal pre-treatment and post-treatment period lengths. Marketplace comparisons remain descriptive and do not establish causal effects.

### Pre Post Marketplace Units Sold

![pre_post_marketplace_units_sold](eda_figures/pre_post_marketplace_units_sold.png)

Average daily units sold normalize unequal pre-treatment and post-treatment period lengths, enabling descriptive marketplace comparisons.

### Promotion Festival Demand

![promotion_festival_demand](eda_figures/promotion_festival_demand.png)

Groups summarize demand under simulated promotion and festival flags; group differences are not causal effects.

### Treated Control Average Price Trends

![treated_control_average_price_trends](eda_figures/treated_control_average_price_trends.png)

Price trends show the designed price intervention but are not themselves causal estimates.

### Treated Control Distributions

![treated_control_distributions](eda_figures/treated_control_distributions.png)

The boxplot compares observed revenue distributions across treatment groups.

### Treated Control Revenue Trends

![treated_control_revenue_trends](eda_figures/treated_control_revenue_trends.png)

Treated/control trends are descriptive; treatment allocation is not stated to be completely randomized.

### Treated Control Units Sold Trends

![treated_control_units_sold_trends](eda_figures/treated_control_units_sold_trends.png)

The trend compares average units sold for the two product groups.

### Weekday Demand

![weekday_demand](eda_figures/weekday_demand.png)

Weekday averages are descriptive summaries of the synthetic data.

## 8. Output Inventory

- CSV tables generated: 26
- PNG figures generated: 22
- `eda_tables/`: reproducible CSV analysis tables.
- `eda_figures/`: reproducible PNG visualizations.
- `EDA_ANALYSIS_REPORT.md`: this report.

## 9. Limitations and Conclusion

This is a synthetic dataset. Treatment allocation is defined by the simulation and is not completely randomized. Descriptive differences, trends, and correlations do not establish causal effects. Unequal pre/post observation periods require normalized measures when comparing aggregate outcomes. The EDA is intended to document data structure, quality, patterns, and treatment design before subsequent causal inference analysis.
