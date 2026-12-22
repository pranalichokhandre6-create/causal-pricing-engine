from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



import pandas as pd
import numpy as np

# Load datasets
products = pd.read_csv("data/raw/products.csv")
panel = pd.read_csv("data/raw/daily_marketplace_panel.csv")

# Select Flipkart pre-treatment observations
pre_treatment = panel[
    (panel["marketplace"] == cfg.MARKETPLACE) &
    (panel["day_number"] <= cfg.PRE_END_DAY)
].copy()

# Calculate product-level pre-treatment averages
pre_metrics = (
    pre_treatment.groupby("product_id")
    .agg(
        avg_selling_price=("selling_price", "mean"),
        avg_units_sold=("units_sold", "mean"),
        avg_revenue=("revenue", "mean")
    )
    .reset_index()
)

# Combine product information and pre-treatment metrics
data = products.merge(pre_metrics, on="product_id", how="inner")

# Standardized Mean Difference
def calculate_smd(treated, control):
    treated = treated.dropna()
    control = control.dropna()

    pooled_std = np.sqrt(
        (treated.var(ddof=1) + control.var(ddof=1)) / 2
    )

    if pooled_std == 0 or np.isnan(pooled_std):
        return 0.0

    return (treated.mean() - control.mean()) / pooled_std


variables = [
    "base_price",
    "base_demand",
    "avg_selling_price",
    "avg_units_sold",
    "avg_revenue"
]

treated = data[data["treatment_group"] == "treated"]
control = data[data["treatment_group"] == "control"]

print("\n========== GROUP COUNTS ==========")
print("Treated products:", len(treated))
print("Control products:", len(control))

print("\n========== CATEGORY BALANCE ==========")
print(pd.crosstab(data["category"], data["treatment_group"]))

print("\n========== GROUP MEANS ==========")

for variable in variables:
    treated_mean = treated[variable].mean()
    control_mean = control[variable].mean()
    smd = calculate_smd(treated[variable], control[variable])

    print(f"\n{variable}")
    print(f"Treated mean: {treated_mean:.3f}")
    print(f"Control mean: {control_mean:.3f}")
    print(f"SMD: {smd:.3f}")

    if abs(smd) < 0.10:
        print("Balance: Good")
    elif abs(smd) < 0.20:
        print("Balance: Minor imbalance")
    else:
        print("Balance: Potential imbalance")

# Save detailed product-level comparison data
data.to_csv(
    "data/processed/treatment_control_comparison.csv",
    index=False
)

print("\nComparison file saved successfully.")
