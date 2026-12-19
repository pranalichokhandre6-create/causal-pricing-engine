# Exploratory Data Analysis Report

**Prepared by:** Siddhi

## 1. Dataset Overview

- Total rows: 146000
- Total columns: 24
- Products: 100
- Marketplaces: 4
- Categories: 5
- Date range: 2025-01-01 to 2025-12-31

## 2. Data Quality

- Total duplicate rows: 0
- Duplicate product-marketplace-date records: 0
- Revenue mismatches: 0
- Inventory violations: 0
- Total missing values: 0

## 3. Dataset Validation

| Check            | Result   | Details                          |
|:-----------------|:---------|:---------------------------------|
| Required columns | PASS     | All required columns present     |
| Total rows       | PASS     | Actual: 146000, Expected: 146000 |
| Unique products  | PASS     | Actual: 100, Expected: 100       |
| Marketplaces     | PASS     | Actual: 4, Expected: 4           |
| Categories       | PASS     | Actual: 5, Expected: 5           |
| Unique dates     | PASS     | Actual: 365, Expected: 365       |

## 4. Marketplace Performance

| marketplace   |   total_revenue |   total_units_sold |   average_selling_price |   average_demand |   total_products |
|:--------------|----------------:|-------------------:|------------------------:|-----------------:|-----------------:|
| Amazon India  |     2.11234e+10 |            4123326 |                 5106.97 |         112.968  |              100 |
| Flipkart      |     2.28644e+10 |            4748401 |                 4835.93 |         130.093  |              100 |
| Meesho        |     2.14603e+10 |            4795664 |                 4462.2  |         131.388  |              100 |
| Myntra        |     1.85556e+10 |            3456082 |                 5353.77 |          94.6872 |              100 |

## 5. Treatment Analysis

| Metric                   |   Count |
|:-------------------------|--------:|
| Direct treatment rows    |    2520 |
| Spillover treatment rows |    7560 |
| Post treatment rows      |   50400 |

## 6. Visualizations


### Category Revenue

![category_revenue](eda_figures/category_revenue.png)


### Category Units Sold

![category_units_sold](eda_figures/category_units_sold.png)


### Correlation Heatmap

![correlation_heatmap](eda_figures/correlation_heatmap.png)


### Flipkart Price Trend

![flipkart_price_trend](eda_figures/flipkart_price_trend.png)


### Marketplace Category Heatmap

![marketplace_category_heatmap](eda_figures/marketplace_category_heatmap.png)


### Marketplace Daily Revenue Trends

![marketplace_daily_revenue_trends](eda_figures/marketplace_daily_revenue_trends.png)


### Marketplace Revenue

![marketplace_revenue](eda_figures/marketplace_revenue.png)


### Marketplace Revenue Contribution

![marketplace_revenue_contribution](eda_figures/marketplace_revenue_contribution.png)


### Marketplace Units Sold

![marketplace_units_sold](eda_figures/marketplace_units_sold.png)


### Monthly Demand

![monthly_demand](eda_figures/monthly_demand.png)


### Pre Post Average Price

![pre_post_average_price](eda_figures/pre_post_average_price.png)


### Pre Post Daily Revenue

![pre_post_daily_revenue](eda_figures/pre_post_daily_revenue.png)


### Pre Post Daily Units

![pre_post_daily_units](eda_figures/pre_post_daily_units.png)


### Pre Post Marketplace Average Price

![pre_post_marketplace_average_price](eda_figures/pre_post_marketplace_average_price.png)


### Pre Post Marketplace Revenue

![pre_post_marketplace_revenue](eda_figures/pre_post_marketplace_revenue.png)


### Pre Post Marketplace Units Sold

![pre_post_marketplace_units_sold](eda_figures/pre_post_marketplace_units_sold.png)


### Promotion Festival Demand

![promotion_festival_demand](eda_figures/promotion_festival_demand.png)


### Treated Control Average Price Trends

![treated_control_average_price_trends](eda_figures/treated_control_average_price_trends.png)


### Treated Control Distributions

![treated_control_distributions](eda_figures/treated_control_distributions.png)


### Treated Control Revenue Trends

![treated_control_revenue_trends](eda_figures/treated_control_revenue_trends.png)


### Treated Control Units Sold Trends

![treated_control_units_sold_trends](eda_figures/treated_control_units_sold_trends.png)


### Weekday Demand

![weekday_demand](eda_figures/weekday_demand.png)


## 7. Output Files

- `eda_tables/`: CSV analysis tables
- `eda_figures/`: EDA visualizations
- `EDA_ANALYSIS_REPORT.md`: Complete EDA report

## 8. Conclusion

The exploratory data analysis examines dataset structure, data quality, marketplace performance, category-level patterns, daily trends, and pre/post treatment differences. These findings provide descriptive insights for subsequent causal inference analysis. Descriptive comparisons alone do not establish causal effects.
