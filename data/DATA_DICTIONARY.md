
# Data Dictionary

## 1. Dataset Overview

Dataset name:
Synthetic Indian E-Commerce Marketplace Dataset

Dataset type:
Synthetic / Simulated

Observation unit:
One product on one marketplace on one date.

Configuration:
- Products: 100
- Marketplaces: 4
- Duration: 365 days
- Frequency: Daily
- Expected panel records: 146,000
- Start date: 2025-01-01
- End date: 2025-12-31

All marketplace names represent simulated environments.
No actual marketplace transaction data is used.

## 2. Dataset Files

Generated files:

1. products.csv
2. daily_marketplace_panel.csv
3. ground_truth_effects.csv

Configuration file:

data_generation/generation_config.json

## 3. products.csv

One record per simulated product.

Expected records: 100

| Column | Data Type | Description |
|---|---|---|
| product_id | String | Unique product identifier |
| product_name | String | Simulated product name |
| category | String | Product category |
| base_price | Float | Base product price in INR |
| base_demand | Integer | Baseline daily demand parameter |
| price_elasticity | Float | Simulated demand sensitivity to price |
| selection_weight | Float | Weight used during treatment selection |
| treatment_group | String | treated or control |
| treated_in_flipkart | Boolean | True for treated products selected for Flipkart intervention |

Categories:
- Electronics: 20 products
- Fashion: 20 products
- Home & Kitchen: 20 products
- Beauty & Personal Care: 20 products
- Grocery & Daily Essentials: 20 products

Treatment allocation:
- Treated products: 20
- Control products: 80
- Four treated products per category.

Important:
selection_weight is a treatment-selection weight.
It must not automatically be interpreted as a propensity score
or actual treatment probability.

## 4. daily_marketplace_panel.csv

One record per product, marketplace, and date.

Expected records: 146,000

| Column | Data Type | Description |
|---|---|---|
| date | Date | Observation date |
| day_number | Integer | Sequential day number from 1 to 365 |
| product_id | String | Unique product identifier |
| product_name | String | Simulated product name |
| category | String | Product category |
| marketplace | String | Simulated marketplace |
| base_price | Float | Product base price in INR |
| selling_price | Float | Actual simulated selling price in INR |
| untreated_price | Float | Simulated price before direct treatment |
| competitor_avg_price | Float | Average selling price on the other three marketplaces |
| base_demand | Float | Product baseline demand parameter |
| promotion | Integer | 1 if promotion is active, otherwise 0 |
| festival | Integer | 1 if a simulated festival event is active |
| seasonal_factor | Float | Simulated seasonal demand multiplier |
| starting_inventory | Integer | Inventory available at the start of the day |
| demand | Integer | Simulated Poisson demand |
| units_sold | Integer | Units sold after inventory constraint |
| ending_inventory | Integer | Inventory remaining after sales |
| revenue | Float | Daily gross sales value in INR |
| treatment_group | String | treated or control |
| direct_treatment | Integer | 1 when direct Flipkart treatment is active |
| spillover_treatment | Integer | 1 when competing marketplace spillover is active |
| post_treatment | Integer | 1 from intervention day onwards |
| expected_demand | Float | Generator-calculated expected demand before Poisson sampling |

### Marketplace Configuration

- Amazon India
- Flipkart
- Meesho
- Myntra

### Treatment Design

Treatment marketplace:
Flipkart

Intervention date:
2025-08-28

Intervention day:
240

Price reduction:
10%

Treated products:
20

Control products:
80

Direct treatment:

direct_treatment = 1 when:
- Product belongs to the treated group.
- Marketplace is Flipkart.
- Observation is on or after intervention day.

Otherwise, direct_treatment = 0.

### Spillover Design

Affected marketplaces:
- Amazon India
- Meesho
- Myntra

Spillover applies to treated products on these marketplaces
from the intervention date onwards.

Expected demand reduction:
5%

spillover_treatment = 1 when:
- Product belongs to the treated group.
- Marketplace is an affected competing marketplace.
- Observation is on or after intervention day.

Otherwise, spillover_treatment = 0.

### Price Calculation

untreated_price represents the simulated price before
the direct treatment price reduction.

For treated Flipkart observations:

selling_price = untreated_price * 0.90

For other observations:

selling_price = untreated_price

The treatment price reduction is 10% relative to
untreated_price, not necessarily relative to base_price.

### Competitor Price Calculation

competitor_avg_price is calculated as the average
selling price of the other three marketplaces
for the same product and date.

This variable may be affected by treatment and spillovers.
It must not automatically be treated as a pre-treatment
confounder in causal models.

### Demand Calculation

The daily expected demand is calculated using the following components:

```python
common_demand = (
    base_demand
    * marketplace_demand_factor
    * seasonal_factor
    * weekday_factor
    * exp(promotion_effect * promotion + festival_effect * festival)
)
```

Expected demand without intervention:

```python
expected_demand_no_intervention = (
    common_demand
    * (untreated_price / base_price) ** (-elasticity)
)
```

Expected demand under the generated scenario:

```python
expected_demand_actual = (
    common_demand
    * (selling_price / base_price) ** (-elasticity)
)
```

For treated products on competing marketplaces, the spillover effect is applied:

```python
expected_demand_actual *= 0.95
```

Daily demand is sampled from a Poisson distribution:

```python
demand ~ Poisson(expected_demand_actual)
```

Observed units sold:

```python
units_sold = min(demand, starting_inventory)
```

The common elasticity value of 1.5 from the generation configuration is used by the daily panel generator. The product-level `price_elasticity` field is stored in products.csv but is not currently used separately in daily demand calculations.

### Inventory Calculation

ending_inventory =
starting_inventory - units_sold

Inventory replenishment is enabled.

The current generator replenishes inventory to its target
level for the next day.

### Revenue Calculation

revenue = round(selling_price, 2) * units_sold

Revenue represents simulated gross sales value,
not profit.

### Important Feature Restrictions

expected_demand is a generator diagnostic.
It must not be used as an input feature for causal estimation.

starting_inventory and ending_inventory may be affected
by prior demand and sales. Their causal role must be
considered before adjustment.

## 5. ground_truth_effects.csv

One record per product, marketplace, and date.

Expected records: 146,000

| Column | Data Type | Description |
|---|---|---|
| date | Date | Observation date |
| product_id | String | Unique product identifier |
| marketplace | String | Simulated marketplace |
| effect_type | String | no_intervention, direct_effect or spillover_effect |
| expected_demand_actual | Float | Expected demand under the generated scenario |
| expected_demand_no_intervention | Float | Expected demand under the no-intervention reference |
| expected_revenue_actual | Float | Expected revenue under the generated scenario |
| expected_revenue_no_intervention | Float | Expected revenue under the no-intervention reference |

This file contains generator-calculated expected-outcome
benchmarks.

It is intended for evaluation and comparison, not as
a source of model input features.

Important:
Expected revenue is calculated using expected demand
and is not capped by inventory. It is therefore a
theoretical expected-revenue benchmark, not realized
inventory-constrained revenue.

The current generator does not implement a separate
paired realized-outcome counterfactual simulation.

## 6. generation_config.json

This configuration file stores the parameters used
for dataset generation.

Important configuration values:

- Random seed: 42
- Start date: 2025-01-01
- Number of days: 365
- Number of products: 100
- Number of marketplaces: 4
- Price elasticity: 1.5
- Treatment marketplace: Flipkart
- Treated products per category: 4
- Control products per category: 16
- Intervention day: 240
- Price reduction: 10%
- Spillover demand reduction: 5%
- Demand distribution: Poisson
- Inventory constraint: Enabled
- Inventory replenishment: Enabled

## 7. Data Quality Rules

1. Every product must have a unique product_id.
2. Every date-product-marketplace combination must be unique.
3. Selling prices must be positive.
4. Untreated prices must be positive.
5. Demand must be a non-negative integer.
6. Units sold must be non-negative integers.
7. Units sold must not exceed starting inventory.
8. Ending inventory must be non-negative.
9. Revenue must equal rounded selling price multiplied by units sold.
10. Dates must cover 365 consecutive days.
11. Every product must appear on all four marketplaces.
12. Every category must contain exactly 20 products.
13. Treatment allocation must contain 20 treated and 80 control products.
14. Direct treatment and spillover indicators must follow the defined design.
15. Ground-truth values must remain separate from model features.

## 8. Simulation Parameters

| Parameter | Value |
|---|---|
| Random seed | 42 |
| Price elasticity | 1.5 |
|Baseline marketplace price factor| 0.98|
| Price reduction | 10% |
| Spillover demand reduction | 5% |
| Treated products | 20 |
| Control products | 80 |
| Intervention day | 240 |
| Intervention date | 2025-08-28 |
| Dataset duration | 365 days |
| Demand distribution | Poisson |

Marketplace price and demand factors are simulated
parameters, not actual marketplace statistics.

## 9. Data Leakage Prevention

1. Ground-truth fields must never be used as model features.
2. expected_demand must not be used as a causal model feature.
3. Post-treatment variables must be reviewed before inclusion
   in causal adjustment sets.
4. Competitor prices may be treatment-affected.
5. Inventory may be affected by prior treatment-driven sales.
6. selection_weight must not be treated as an actual
   propensity score without a valid probability model.
7. Treatment assignment must remain reproducible using
   the configured random seed.

## 10. Important Research Limitations

1. All observations are synthetic.
2. Marketplace names represent simulated environments.
3. The generated outcomes are not real-world marketplace evidence.
4. The ground-truth expected revenue benchmarks do not
   account for inventory-capped realized sales.
5. The current generator does not implement paired
   random-number counterfactual simulations.
6. The current ground-truth file should be interpreted
   as an expected-outcome benchmark under the implemented
   simulation assumptions.
7. Causal estimates must be evaluated against the known
   simulation mechanism and its limitations.

