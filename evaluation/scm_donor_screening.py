from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



import pandas as pd
import numpy as np

products = pd.read_csv("data/raw/products.csv")
panel = pd.read_csv("data/raw/daily_marketplace_panel.csv")

# Flipkart pre-treatment observations
pre = panel[
    (panel["marketplace"] == cfg.MARKETPLACE) &
    (panel["day_number"] <= cfg.PRE_END_DAY)
].copy()

# Product-level baseline metrics
metrics = (
    pre.groupby("product_id")
    .agg(
        avg_units_sold=("units_sold", "mean"),
        avg_revenue=("revenue", "mean"),
        avg_selling_price=("selling_price", "mean")
    )
    .reset_index()
)

data = products.merge(metrics, on="product_id", how="inner")

treated = data[data["treatment_group"] == "treated"]
control = data[data["treatment_group"] == "control"]

# Daily revenue time series
revenue_trends = pre.pivot(
    index="day_number",
    columns="product_id",
    values="revenue"
)

results = []

for _, t in treated.iterrows():

    candidates = control[
        control["category"] == t["category"]
    ]

    t_series = revenue_trends[t["product_id"]].astype(float)

    for _, c in candidates.iterrows():

        c_series = revenue_trends[c["product_id"]].astype(float)

        correlation = t_series.corr(c_series)

        rmse = np.sqrt(np.mean((t_series - c_series) ** 2))

        # Normalize RMSE using treated product's standard deviation
        treated_std = t_series.std()

        nrmse = (
            rmse / treated_std
            if treated_std > 0 else np.nan
        )

        # Compare standardized trend shapes
        t_z = (t_series - t_series.mean()) / t_series.std()
        c_z = (c_series - c_series.mean()) / c_series.std()

        standardized_rmse = np.sqrt(
            np.mean((t_z - c_z) ** 2)
        )

        price_difference_pct = (
            abs(t["base_price"] - c["base_price"])
            / abs(t["base_price"]) * 100
            if t["base_price"] != 0 else np.nan
        )

        demand_difference_pct = (
            abs(t["base_demand"] - c["base_demand"])
            / abs(t["base_demand"]) * 100
            if t["base_demand"] != 0 else np.nan
        )

        results.append({
            "treated_product_id": t["product_id"],
            "control_product_id": c["product_id"],
            "category": t["category"],
            "revenue_correlation": correlation,
            "revenue_rmse": rmse,
            "normalized_rmse": nrmse,
            "standardized_rmse": standardized_rmse,
            "price_difference_pct": price_difference_pct,
            "demand_difference_pct": demand_difference_pct
        })

screening = pd.DataFrame(results)

# Rank by standardized trend fit within each treated product
screening["fit_rank"] = (
    screening.groupby("treated_product_id")["standardized_rmse"]
    .rank(method="first")
)

screening = screening.sort_values(
    ["treated_product_id", "fit_rank"]
)

screening.to_csv(
    "data/processed/scm_donor_screening.csv",
    index=False
)

print("\n========== REFINED SCM DONOR SCREENING ==========")
print("Treated products:", treated["product_id"].nunique())
print("Control products:", control["product_id"].nunique())
print("Candidate comparisons:", len(screening))

print("\nOverall metric summary:")
print(
    screening[
        [
            "revenue_correlation",
            "normalized_rmse",
            "standardized_rmse",
            "price_difference_pct",
            "demand_difference_pct"
        ]
    ].describe().round(3)
)

print("\nTop 3 candidates for first 5 treated products:")

for product_id in treated["product_id"].head(5):
    print(f"\nTreated product: {product_id}")

    print(
        screening[
            screening["treated_product_id"] == product_id
        ][
            [
                "control_product_id",
                "revenue_correlation",
                "standardized_rmse",
                "price_difference_pct",
                "demand_difference_pct"
            ]
        ].head(3).round(3).to_string(index=False)
    )

print("\nRefined donor screening saved successfully.")
