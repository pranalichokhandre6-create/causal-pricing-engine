from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



import pandas as pd
import numpy as np

# Load dataset
panel = pd.read_csv("data/raw/daily_marketplace_panel.csv")

# Select Flipkart pre-treatment observations
df = panel[
    (panel["marketplace"] == cfg.MARKETPLACE) &
    (panel["day_number"] <= cfg.PRE_END_DAY)
].copy()

# Daily average outcomes per product group
daily_trends = (
    df.groupby(["date", "day_number", "treatment_group"])
    .agg(
        avg_units_sold=("units_sold", "mean"),
        avg_revenue=("revenue", "mean")
    )
    .reset_index()
)

# Convert groups into separate columns
units = daily_trends.pivot(
    index=["date", "day_number"],
    columns="treatment_group",
    values="avg_units_sold"
).reset_index()

revenue = daily_trends.pivot(
    index=["date", "day_number"],
    columns="treatment_group",
    values="avg_revenue"
).reset_index()

# Calculate daily differences
result = units.merge(
    revenue,
    on=["date", "day_number"],
    suffixes=("_units", "_revenue")
)

result["units_difference"] = (
    result["treated_units"] - result["control_units"]
)

result["revenue_difference"] = (
    result["treated_revenue"] - result["control_revenue"]
)

# Calculate trend correlations and linear slopes
def calculate_slope(values):
    return np.polyfit(np.arange(len(values)), values, 1)[0]

print("\n========== PRE-TREATMENT TREND ANALYSIS ==========")
print("Period: 2025-01-01 to 2025-08-27")
print("Treated products: 20")
print("Control products: 80")

for outcome in ["units", "revenue"]:
    treated_values = result[f"treated_{outcome}"]
    control_values = result[f"control_{outcome}"]

    correlation = treated_values.corr(control_values)

    treated_slope = calculate_slope(treated_values)
    control_slope = calculate_slope(control_values)

    print(f"\n{outcome.upper()}")
    print(f"Treated daily average: {treated_values.mean():.2f}")
    print(f"Control daily average: {control_values.mean():.2f}")
    print(f"Trend correlation: {correlation:.4f}")
    print(f"Treated trend slope: {treated_slope:.4f}")
    print(f"Control trend slope: {control_slope:.4f}")

# Save results
result.to_csv(
    "data/processed/pre_treatment_trends.csv",
    index=False
)

print("\nPre-treatment trend data saved successfully.")
