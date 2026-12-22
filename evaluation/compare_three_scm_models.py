from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"

# Input files
PANEL_FILE = RAW / "daily_marketplace_panel.csv"
GT_FILE = RAW / "ground_truth_effects.csv"

ORIGINAL_SERIES = PROCESSED / "scm_counterfactual_series.csv"
ORIGINAL_WEIGHTS = PROCESSED / "scm_optimized_weights.csv"

EXPECTED_SERIES = PROCESSED / "expected_scm_counterfactual_series.csv"
EXPECTED_WEIGHTS = PROCESSED / "expected_scm_optimized_weights.csv"

# New output files
OUTPUT_DAILY = PROCESSED / "three_model_scm_daily_comparison.csv"
OUTPUT_SUMMARY = PROCESSED / "three_model_scm_comparison.csv"


def load_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    return pd.read_csv(path)


def calculate_metrics(data, model_name):
    rows = []

    for category, group in list(data.groupby("category")) + [
        ("OVERALL", data)
    ]:
        actual = group["ground_truth_gap"].to_numpy(dtype=float)
        predicted = group[model_name].to_numpy(dtype=float)

        error = predicted - actual

        mae = np.mean(np.abs(error))
        rmse = np.sqrt(np.mean(error ** 2))
        bias = np.mean(error)

        mean_actual = np.mean(np.abs(actual))
        normalized_mae = (
            mae / mean_actual * 100
            if mean_actual != 0 else np.nan
        )

        correlation = (
            np.corrcoef(predicted, actual)[0, 1]
            if np.std(predicted) > 0 and np.std(actual) > 0
            else np.nan
        )

        rows.append({
            "category": category,
            "model": model_name,
            "observations": len(group),
            "mean_estimated_gap": np.mean(predicted),
            "mean_ground_truth_gap": np.mean(actual),
            "MAE": mae,
            "RMSE": rmse,
            "bias": bias,
            "normalized_MAE_pct": normalized_mae,
            "correlation": correlation,
        })

    return rows


print("Loading datasets...")

panel = load_csv(PANEL_FILE)
ground_truth = load_csv(GT_FILE)

original_series = load_csv(ORIGINAL_SERIES)
original_weights = load_csv(ORIGINAL_WEIGHTS)

expected_series = load_csv(EXPECTED_SERIES)
expected_weights = load_csv(EXPECTED_WEIGHTS)

panel["date"] = pd.to_datetime(panel["date"])
ground_truth["date"] = pd.to_datetime(ground_truth["date"])

# --------------------------------------------------
# 1. Prepare common ground-truth dataset
# --------------------------------------------------

treated_panel = panel[
    (panel["marketplace"] == cfg.MARKETPLACE)
    & (panel["treatment_group"] == "treated")
    & (panel["post_treatment"] == 1)
].copy()

gt = ground_truth[
    (ground_truth["marketplace"] == cfg.MARKETPLACE)
    & (ground_truth["effect_type"] == "direct_effect")
].copy()

gt["ground_truth_gap"] = (
    gt["expected_revenue_actual"]
    - gt["expected_revenue_no_intervention"]
)

gt = gt.merge(
    treated_panel[
        ["product_id", "date", "category"]
    ].drop_duplicates(),
    on=["product_id", "date"],
    how="inner",
    validate="one_to_one",
)

gt_daily = (
    gt.groupby(["category", "date"], as_index=False)
    ["ground_truth_gap"].mean()
)

# --------------------------------------------------
# 2. Original realized-revenue SCM
# --------------------------------------------------

original_series["date"] = pd.to_datetime(original_series["date"])

original_post = original_series[
    original_series["period"] == "post_treatment"
].copy()

original_daily = original_post[
    ["category", "date", "revenue_gap"]
].rename(
    columns={"revenue_gap": "original_realized_scm"}
)

# --------------------------------------------------
# 3. Expected-revenue diagnostic using original weights
# --------------------------------------------------

panel_all = panel[
    (panel["marketplace"] == cfg.MARKETPLACE)
    & (panel["post_treatment"] == 1)
].copy()

panel_all["expected_revenue"] = (
    panel_all["selling_price"] * panel_all["expected_demand"]
)

diagnostic_rows = []

for category in sorted(panel_all["category"].unique()):

    category_panel = panel_all[
        panel_all["category"] == category
    ].copy()

    treated = (
        category_panel[
            category_panel["treatment_group"] == "treated"
        ]
        .groupby("date")["expected_revenue"]
        .mean()
        .rename("treated_expected_revenue")
    )

    controls = (
        category_panel[
            category_panel["treatment_group"] == "control"
        ]
        .pivot_table(
            index="date",
            columns="product_id",
            values="expected_revenue",
            aggfunc="mean",
        )
    )

    weights = original_weights[
        original_weights["category"] == category
    ].copy()

    weights["control_product_id"] = (
        weights["control_product_id"].astype(str)
    )

    controls.columns = controls.columns.astype(str)

    weights = weights[
        weights["control_product_id"].isin(controls.columns)
    ]

    if weights.empty:
        raise ValueError(f"No matching original donors for {category}")

    donor_ids = weights["control_product_id"].tolist()
    donor_weights = weights["weight"].to_numpy(dtype=float)

    if not np.isclose(donor_weights.sum(), 1.0, atol=1e-5):
        raise ValueError(
            f"Original donor weights do not sum to 1 for {category}"
        )

    synthetic = (
        controls[donor_ids].to_numpy() @ donor_weights
    )

    diagnostic = pd.DataFrame({
        "date": controls.index,
        "synthetic_expected_revenue": synthetic,
    })

    diagnostic = diagnostic.merge(
        treated.reset_index(),
        on="date",
        how="inner",
        validate="one_to_one",
    )

    diagnostic["expected_revenue_diagnostic"] = (
        diagnostic["treated_expected_revenue"]
        - diagnostic["synthetic_expected_revenue"]
    )

    diagnostic["category"] = category

    diagnostic_rows.append(
        diagnostic[
            ["category", "date", "expected_revenue_diagnostic"]
        ]
    )

diagnostic_daily = pd.concat(
    diagnostic_rows,
    ignore_index=True,
)

# --------------------------------------------------
# 4. Independently optimized expected-revenue SCM
# --------------------------------------------------

expected_series["date"] = pd.to_datetime(
    expected_series["date"]
)

expected_post = expected_series[
    expected_series["period"] == "post_treatment"
].copy()

expected_daily = expected_post[
    ["category", "date", "expected_revenue_gap"]
].rename(
    columns={
        "expected_revenue_gap": "independent_expected_scm"
    }
)

# --------------------------------------------------
# 5. Merge all models on identical observations
# --------------------------------------------------

comparison = gt_daily.merge(
    original_daily,
    on=["category", "date"],
    how="inner",
    validate="one_to_one",
)

comparison = comparison.merge(
    diagnostic_daily,
    on=["category", "date"],
    how="inner",
    validate="one_to_one",
)

comparison = comparison.merge(
    expected_daily,
    on=["category", "date"],
    how="inner",
    validate="one_to_one",
)

comparison = comparison.sort_values(
    ["category", "date"]
).reset_index(drop=True)

expected_rows = 630

if len(comparison) != expected_rows:
    raise ValueError(
        f"Expected {expected_rows} common observations, "
        f"but found {len(comparison)}."
    )

if comparison.isna().any().any():
    raise ValueError("Missing values found in comparison data.")

# --------------------------------------------------
# 6. Calculate metrics for all three models
# --------------------------------------------------

model_columns = [
    "original_realized_scm",
    "expected_revenue_diagnostic",
    "independent_expected_scm",
]

summary_rows = []

for model in model_columns:
    summary_rows.extend(
        calculate_metrics(comparison, model)
    )

summary = pd.DataFrame(summary_rows)

# --------------------------------------------------
# 7. Save new outputs
# --------------------------------------------------

comparison.to_csv(OUTPUT_DAILY, index=False)
summary.to_csv(OUTPUT_SUMMARY, index=False)

print("\n========== THREE-MODEL SCM COMPARISON ==========")
print(summary.to_string(index=False))

print("\nFiles saved:")
print(OUTPUT_DAILY)
print(OUTPUT_SUMMARY)

print("\nValidation:")
print("Common observations:", len(comparison))
print("Categories:", comparison["category"].nunique())
print("\nObservations per category:")
print(comparison.groupby("category").size().to_string())

print("\nMissing values:", comparison.isna().sum().sum())
print("\nComparison completed successfully.")
