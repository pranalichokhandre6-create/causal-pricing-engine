from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg
from generator_validation import (
    validate_product_file,
    publish_panel_and_truth
)


import json
from pathlib import Path

import numpy as np
import pandas as pd


# --------------------------------------------------
# 1. LOAD CONFIGURATION AND PRODUCT MASTER DATA
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

CONFIG_PATH = ROOT / "data_generation" / "generation_config.json"
PRODUCTS_PATH = ROOT / "data" / "raw" / "products.csv"
OUTPUT_DIR = ROOT / "data" / "raw"

config = cfg.load_config(ROOT)

products = validate_product_file(ROOT, config)

rng = np.random.default_rng(config["random_seed"])

marketplaces = config["marketplaces"]
start_date = pd.Timestamp(config["dataset"]["start_date"])
number_of_days = config["dataset"]["number_of_days"]
dates = pd.date_range(start=start_date, periods=number_of_days, freq="D")

treatment_config = config["treatment"]
spillover_config = config["spillover"]
demand_config = config["demand_generation"]
product_config = config["product_generation"]

intervention_day = treatment_config["intervention_day"]
intervention_date = dates[intervention_day - 1]

price_reduction = treatment_config["price_reduction_pct"] / 100
spillover_reduction = spillover_config["demand_reduction_pct"] / 100
elasticity = product_config["price_elasticity"]

# Simulated marketplace price differences
marketplace_price_factor = cfg.SIMULATION["marketplace_price_factors"]

# Simulated marketplace baseline demand differences
marketplace_demand_factor = cfg.SIMULATION["marketplace_demand_factors"]

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. VALIDATE INPUT DATA
# --------------------------------------------------

if len(products) != config["dataset"]["number_of_products"]:
    raise ValueError("Product count does not match configuration.")

if products["product_id"].nunique() != len(products):
    raise ValueError("Duplicate product IDs found.")

category_counts = products["category"].value_counts().to_dict()

if category_counts != config["categories"]:
    raise ValueError("Category counts do not match configuration.")

treated_count = (products["treatment_group"] == "treated").sum()

if treated_count != treatment_config["total_treated_products"]:
    raise ValueError("Treated product count is incorrect.")

if not (
    products["treated_in_flipkart"].astype(bool)
    == (products["treatment_group"] == "treated")
).all():
    raise ValueError("Treatment indicators are inconsistent.")


# --------------------------------------------------
# 3. GENERATE DAILY PRODUCT-MARKETPLACE RECORDS
# --------------------------------------------------

panel_records = []
ground_truth_records = []

# Simulated festival calendar for the experiment
festival_dates = set(cfg.SIMULATION["festival_dates"])

promotion_effect = demand_config["promotion_effect"]
festival_effect = demand_config["festival_effect"]

target_inventories = {}

for _, product in products.iterrows():

    product_id = product["product_id"]
    product_name = product["product_name"]
    category = product["category"]

    base_price = float(product["base_price"])
    base_demand = float(product["base_demand"])

    is_treated = product["treatment_group"] == "treated"

    for marketplace in marketplaces:

        price_factor = marketplace_price_factor[marketplace]
        demand_factor = marketplace_demand_factor[marketplace]

        target_inventory = max(cfg.SIMULATION["minimum_target_inventory"], int(base_demand * cfg.SIMULATION["target_inventory_multiplier"]))
        current_inventory = target_inventory

        inventory_key = (product_id, marketplace)
        target_inventories[inventory_key] = target_inventory

        for day_number, date in enumerate(dates, start=1):

            post_treatment = day_number >= intervention_day

            # Controlled treatment and spillover indicators
            direct_treatment = (
                marketplace == treatment_config["treatment_marketplace"]
                and is_treated
                and post_treatment
            )

            spillover_treatment = (
                spillover_config["enabled"]
                and marketplace in spillover_config["affected_marketplaces"]
                and is_treated
                and post_treatment
            )

            # Daily price variation
            daily_price_noise = rng.normal(cfg.SIMULATION["price_noise_mean"], cfg.SIMULATION["price_noise_standard_deviation"])

            untreated_price = (
                base_price * price_factor * daily_price_noise
            )

            selling_price = untreated_price

            if direct_treatment:
                selling_price *= (1 - price_reduction)

            # Simulated promotions and seasonal factors
            promotion = int(rng.random() < cfg.SIMULATION["promotion_probability"])
            festival = int(date.strftime("%Y-%m-%d") in festival_dates)

            seasonal_factor = (
                1.0 + cfg.SIMULATION["seasonal_amplitude"] * np.sin(
                    2 * np.pi * (date.dayofyear / cfg.SIMULATION["seasonal_cycle_days"])
                )
            )

            weekday_factor = (
                cfg.SIMULATION["weekend_demand_multiplier"] if date.dayofweek >= 5 else 1.0
            )

            # Expected demand without intervention
            common_demand = (
                base_demand
                * demand_factor
                * seasonal_factor
                * weekday_factor
                * np.exp(
                    promotion_effect * promotion
                    + festival_effect * festival
                )
            )

            expected_demand_no_intervention = (
                common_demand
                * (untreated_price / base_price) ** (-elasticity)
            )

            # Expected demand under actual simulated intervention
            expected_demand_actual = (
                common_demand
                * (selling_price / base_price) ** (-elasticity)
            )

            if spillover_treatment:
                expected_demand_actual *= (1 - spillover_reduction)

            expected_demand_actual = max(
                cfg.SIMULATION["minimum_expected_demand"], expected_demand_actual
            )

            expected_demand_no_intervention = max(
                cfg.SIMULATION["minimum_expected_demand"], expected_demand_no_intervention
            )

            # Generate actual daily demand
            demand = int(rng.poisson(expected_demand_actual))

            starting_inventory = current_inventory

            units_sold = min(demand, starting_inventory)

            ending_inventory = starting_inventory - units_sold

            # Replenish inventory for the next day
            if demand_config["replenishment_enabled"]:
                current_inventory = target_inventory
            else:
                current_inventory = ending_inventory

            revenue = round(round(selling_price, 2) * units_sold, 2)

            panel_records.append({
                "date": date.strftime("%Y-%m-%d"),
                "day_number": day_number,
                "product_id": product_id,
                "product_name": product_name,
                "category": category,
                "marketplace": marketplace,
                "base_price": round(base_price, 2),
                "selling_price": round(selling_price, 2),
                "untreated_price": round(untreated_price, 2),
                "competitor_avg_price": np.nan,
                "base_demand": base_demand,
                "promotion": promotion,
                "festival": festival,
                "seasonal_factor": round(seasonal_factor, 4),
                "starting_inventory": starting_inventory,
                "demand": demand,
                "units_sold": units_sold,
                "ending_inventory": ending_inventory,
                "revenue": round(revenue, 2),
                "treatment_group": product["treatment_group"],
                "direct_treatment": int(direct_treatment),
                "spillover_treatment": int(spillover_treatment),
                "post_treatment": int(post_treatment),
                "expected_demand": round(expected_demand_actual, 4)
                
            })

            # Store expected-outcome ground truth separately
            if direct_treatment:
                effect_type = "direct_effect"
            elif spillover_treatment:
                effect_type = "spillover_effect"
            else:
                effect_type = "no_intervention"

            ground_truth_records.append({
                "date": date.strftime("%Y-%m-%d"),
                "product_id": product_id,
                "marketplace": marketplace,
                "effect_type": effect_type,
                "expected_demand_actual": round(
                    expected_demand_actual, 4
                ),
                "expected_demand_no_intervention": round(
                    expected_demand_no_intervention, 4
                ),
                "expected_revenue_actual": round(
                    selling_price * expected_demand_actual, 2
                ),
                "expected_revenue_no_intervention": round(
                    untreated_price * expected_demand_no_intervention, 2
                )
            })


# --------------------------------------------------
# 4. CREATE DATAFRAMES
# --------------------------------------------------

panel = pd.DataFrame(panel_records)
ground_truth = pd.DataFrame(ground_truth_records)

# Calculate descriptive competitor average price.
# This is a post-treatment variable and should not
# automatically be used as a causal model control.

price_totals = panel.groupby(
    ["product_id", "date"]
)["selling_price"].transform("sum")

panel["competitor_avg_price"] = (
    (price_totals - panel["selling_price"])
    / (len(marketplaces) - 1)
).round(2)


# --------------------------------------------------
# 5. SAVE OUTPUT FILES
# --------------------------------------------------

panel_file = OUTPUT_DIR / config["output"]["panel_file"]
ground_truth_file = OUTPUT_DIR / config["output"]["ground_truth_file"]

# Final publication occurs only after validation.


# --------------------------------------------------
# 6. FINAL VALIDATION
# --------------------------------------------------

expected_rows = (
    config["dataset"]["number_of_products"]
    * len(marketplaces)
    * number_of_days
)

if len(panel) != expected_rows:
    raise ValueError(
        f"Expected {expected_rows} rows, generated {len(panel)}."
    )

if panel.duplicated(
    subset=["date", "product_id", "marketplace"]
).any():
    raise ValueError("Duplicate product-marketplace-date records found.")

panel_file, ground_truth_file = publish_panel_and_truth(
    ROOT,
    config,
    panel,
    ground_truth
)

print("\nDaily panel generation completed successfully!")
print("Total observations:", len(panel))
print("Unique products:", panel["product_id"].nunique())
print("Marketplaces:", panel["marketplace"].nunique())
print("Days:", panel["date"].nunique())
print("Intervention date:", intervention_date.date())
print("Direct treatment records:", panel["direct_treatment"].sum())
print("Spillover records:", panel["spillover_treatment"].sum())
print("Panel output:", panel_file)
print("Ground truth output:", ground_truth_file)
