from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT_DIR / "data" / "raw" / "daily_marketplace_panel.csv"
OUTPUT_DIR = ROOT_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "dml_product_level_data.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading daily marketplace panel...")

df = pd.read_csv(INPUT_FILE)

df["date"] = pd.to_datetime(df["date"])

print("Dataset loaded successfully.")
print("Total rows:", len(df))


# --------------------------------------------------
# 3. FILTER FLIPKART
# --------------------------------------------------

df = df[df["marketplace"] == cfg.MARKETPLACE].copy()

print("Flipkart observations:", len(df))


# --------------------------------------------------
# 4. DIVIDE PRE-TREATMENT AND POST-TREATMENT
# --------------------------------------------------

PRE_END_DAY = cfg.PRE_END_DAY
POST_START_DAY = cfg.INTERVENTION_DAY

pre_data = df[df["day_number"] <= PRE_END_DAY].copy()

post_data = df[df["day_number"] >= POST_START_DAY].copy()

print("Pre-treatment rows:", len(pre_data))
print("Post-treatment rows:", len(post_data))


# --------------------------------------------------
# 5. CALCULATE PRODUCT-LEVEL PRE-PERIOD FEATURES
# --------------------------------------------------

pre_features = (
    pre_data.groupby("product_id")
    .agg(
        product_name=("product_name", "first"),
        category=("category", "first"),
        treatment_group=("treatment_group", "first"),
        base_price=("base_price", "first"),
        base_demand=("base_demand", "first"),

        pre_avg_price=("selling_price", "mean"),
        pre_avg_units_sold=("units_sold", "mean"),
        pre_avg_revenue=("revenue", "mean"),

        pre_promotion_rate=("promotion", "mean"),
        pre_festival_rate=("festival", "mean"),
        pre_avg_seasonal_factor=("seasonal_factor", "mean"),

        pre_observations=("day_number", "count")
    )
    .reset_index()
)


# --------------------------------------------------
# 6. CALCULATE PRODUCT-LEVEL POST-PERIOD OUTCOMES
# --------------------------------------------------

post_outcomes = (
    post_data.groupby("product_id")
    .agg(
        post_avg_units_sold=("units_sold", "mean"),
        post_avg_revenue=("revenue", "mean"),
        post_observations=("day_number", "count")
    )
    .reset_index()
)


# --------------------------------------------------
# 7. COMBINE PRE AND POST DATA
# --------------------------------------------------

dml_data = pre_features.merge(
    post_outcomes,
    on="product_id",
    how="inner",
    validate="one_to_one"
)


# --------------------------------------------------
# 8. CREATE TREATMENT INDICATOR
# --------------------------------------------------

dml_data["treatment"] = (
    dml_data["treatment_group"] == "treated"
).astype(int)


# --------------------------------------------------
# 9. CREATE CHANGE IN OUTCOMES
# --------------------------------------------------

dml_data["revenue_change"] = (
    dml_data["post_avg_revenue"]
    - dml_data["pre_avg_revenue"]
)

dml_data["units_sold_change"] = (
    dml_data["post_avg_units_sold"]
    - dml_data["pre_avg_units_sold"]
)


# --------------------------------------------------
# 10. VALIDATION
# --------------------------------------------------

print("\n========== DML DATA VALIDATION ==========")

print("Total products:", len(dml_data))

print("\nTreatment distribution:")
print(dml_data["treatment"].value_counts().sort_index())

print("\nCategory distribution:")
print(
    dml_data.groupby(["category", "treatment"])
    .size()
    .unstack(fill_value=0)
)

print("\nMissing values:")
print(dml_data.isnull().sum())

print("\nDuplicate product IDs:", dml_data["product_id"].duplicated().sum())

assert len(dml_data) == cfg.DATASET["number_of_products"], "Expected exactly 100 products."

assert dml_data["treatment"].sum() == cfg.TREATMENT["total_treated_products"], (
    "Expected exactly 20 treated products."
)

assert dml_data["product_id"].is_unique, (
    "Duplicate product IDs found."
)

assert dml_data.isnull().sum().sum() == 0, (
    "Missing values found. Check the dataset."
)


# --------------------------------------------------
# 11. SAVE FINAL DML DATASET
# --------------------------------------------------

dml_data.to_csv(OUTPUT_FILE, index=False)

print("\nDML product-level dataset saved successfully.")

print("Output file:", OUTPUT_FILE)

print("\nFinal dataset shape:", dml_data.shape)

print("\nDML data preparation completed.")
