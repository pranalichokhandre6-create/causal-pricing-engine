from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

PANEL_PATH = ROOT / "data/raw/daily_marketplace_panel.csv"
PRODUCTS_PATH = ROOT / "data/raw/products.csv"

OUTPUT_DIR = ROOT / "data/processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

WEIGHTS_PATH = OUTPUT_DIR / "scm_optimized_weights.csv"
SERIES_PATH = OUTPUT_DIR / "scm_counterfactual_series.csv"
SUMMARY_PATH = OUTPUT_DIR / "scm_model_summary.csv"

MARKETPLACE = cfg.MARKETPLACE
INTERVENTION_DAY = cfg.INTERVENTION_DAY

PRE_TREATMENT_END = INTERVENTION_DAY - 1
MIN_DONORS = 3


# --------------------------------------------------
# LOAD AND VALIDATE DATA
# --------------------------------------------------



def load_data():
    panel = pd.read_csv(PANEL_PATH, parse_dates=["date"])

    required_columns = {
        "date",
        "day_number",
        "product_id",
        "marketplace",
        "category",
        "treatment_group",
        "revenue"
    }

    missing = required_columns - set(panel.columns)

    if missing:
        raise ValueError(
            f"Missing columns in daily panel: {missing}"
        )

    panel = panel[
        panel["marketplace"] == MARKETPLACE
    ].copy()

    panel["revenue"] = pd.to_numeric(
        panel["revenue"], errors="coerce"
    )

    if panel["revenue"].isna().any():
        raise ValueError("Missing or invalid revenue values found.")

    if panel["category"].isna().any():
        raise ValueError("Missing category values found.")

    if panel["treatment_group"].isna().any():
        raise ValueError("Missing treatment group values found.")

    print("Dataset loaded successfully.")
    print("Rows:", len(panel))
    print("Categories:", panel["category"].nunique())
    print("Treatment groups:")
    print(panel["treatment_group"].value_counts())

    return panel




# --------------------------------------------------
# SCM WEIGHT OPTIMIZATION
# --------------------------------------------------


def optimize_weights(treated_series, donor_matrix):
    """
    Optimize non-negative SCM weights with sum(weights) = 1.
    Scale revenue values to improve numerical stability.
    """

    treated_series = np.asarray(
        treated_series, dtype=float
    )

    donor_matrix = np.asarray(
        donor_matrix, dtype=float
    )

    if donor_matrix.ndim != 2:
        raise ValueError("Donor matrix must be two-dimensional.")

    if donor_matrix.shape[0] != len(treated_series):
        raise ValueError("Treated and donor observations do not match.")

    if not np.isfinite(treated_series).all():
        raise ValueError("Invalid values in treated series.")

    if not np.isfinite(donor_matrix).all():
        raise ValueError("Invalid values in donor matrix.")

    donor_count = donor_matrix.shape[1]

    if donor_count < MIN_DONORS:
        raise ValueError(
            f"At least {MIN_DONORS} donors are required."
        )

    # Scale both series using the treated series scale.
    scale = max(
        np.std(treated_series),
        abs(np.mean(treated_series)),
        1.0
    )

    y = treated_series / scale
    X = donor_matrix / scale

    initial_weights = np.full(
        donor_count, 1.0 / donor_count
    )

    def objective(weights):
        residual = y - X @ weights
        return np.mean(residual ** 2)

    def gradient(weights):
        residual = X @ weights - y
        return (2.0 / len(y)) * (X.T @ residual)

    result = minimize(
        objective,
        initial_weights,
        jac=gradient,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * donor_count,
        constraints=[{
            "type": "eq",
            "fun": lambda weights: np.sum(weights) - 1.0,
            "jac": lambda weights: np.ones(donor_count)
        }],
        options={
            "maxiter": 5000,
            "ftol": 1e-12,
            "disp": False
        }
    )

    if not result.success:
        raise RuntimeError(
            f"SCM optimization failed: {result.message}"
        )

    weights = np.clip(result.x, 0.0, 1.0)

    if weights.sum() <= 0:
        raise RuntimeError("Optimizer returned invalid weights.")

    weights = weights / weights.sum()

    return weights



# --------------------------------------------------
# RUN CATEGORY-LEVEL SCM
# --------------------------------------------------

def run_scm(data):
    weight_records = []
    series_records = []
    summary_records = []

    for category in sorted(data["category"].dropna().unique()):

        category_data = data[
            data["category"] == category
        ].copy()

        treated_ids = sorted(
            category_data.loc[
                category_data["treatment_group"] == "treated",
                "product_id"
            ].unique()
        )

        control_ids = sorted(
            category_data.loc[
                category_data["treatment_group"] == "control",
                "product_id"
            ].unique()
        )

        if not treated_ids or len(control_ids) < MIN_DONORS:
            print(f"Skipping {category}: insufficient products.")
            continue

        # Daily average revenue per treated product.
        treated_daily = (
            category_data[
                category_data["product_id"].isin(treated_ids)
            ]
            .groupby(["date", "day_number"])["revenue"]
            .mean()
            .rename("treated_revenue")
        )

        # Each control product becomes one donor unit.
        donor_daily = (
            category_data[
                category_data["product_id"].isin(control_ids)
            ]
            .pivot(
                index=["date", "day_number"],
                columns="product_id",
                values="revenue"
            )
        )

        combined = treated_daily.to_frame().join(
            donor_daily,
            how="inner"
        ).sort_index()

        # Require complete daily observations.
        if combined.isna().any().any():
            raise ValueError(
                f"Missing daily observations in {category}."
            )

        pre_mask = (
            combined.index.get_level_values("day_number")
            <= PRE_TREATMENT_END
        )

        post_mask = (
            combined.index.get_level_values("day_number")
            >= INTERVENTION_DAY
        )

        pre_data = combined.loc[pre_mask]
        post_data = combined.loc[post_mask]

        if len(pre_data) == 0 or len(post_data) == 0:
            raise ValueError(
                f"Insufficient pre/post observations: {category}"
            )

        treated_pre = pre_data["treated_revenue"].to_numpy()

        donor_pre = pre_data[
            control_ids
        ].to_numpy(dtype=float)

        weights = optimize_weights(
            treated_pre,
            donor_pre
        )

        # Construct synthetic counterfactual for all dates.
        donor_all = combined[
            control_ids
        ].to_numpy(dtype=float)

        synthetic_all = donor_all @ weights

        treated_all = combined[
            "treated_revenue"
        ].to_numpy()

        gap_all = treated_all - synthetic_all

        # Separate pre- and post-treatment fit.
        pre_treated = treated_all[pre_mask]
        pre_synthetic = synthetic_all[pre_mask]

        post_treated = treated_all[post_mask]
        post_synthetic = synthetic_all[post_mask]

        pre_rmse = np.sqrt(
            np.mean((pre_treated - pre_synthetic) ** 2)
        )

        pre_rmspe = np.mean(
            (pre_treated - pre_synthetic) ** 2
        )

        post_rmspe = np.mean(
            (post_treated - post_synthetic) ** 2
        )

        pre_mean = np.mean(pre_treated)

        pre_normalized_rmse = (
            pre_rmse / abs(pre_mean)
            if pre_mean != 0 else np.nan
        )

        # Save donor weights.
        for donor_id, weight in zip(control_ids, weights):
            weight_records.append({
                "category": category,
                "treated_products": len(treated_ids),
                "control_product_id": donor_id,
                "weight": weight
            })

        # Save daily observed and synthetic series.
        for index, observed, synthetic, gap in zip(
            combined.index,
            treated_all,
            synthetic_all,
            gap_all
        ):
            date, day_number = index

            series_records.append({
                "category": category,
                "date": date,
                "day_number": day_number,
                "treated_revenue": observed,
                "synthetic_revenue": synthetic,
                "revenue_gap": gap,
                "period": (
                    "pre_treatment"
                    if day_number < INTERVENTION_DAY
                    else "post_treatment"
                )
            })

        summary_records.append({
            "category": category,
            "treated_products": len(treated_ids),
            "control_donors": len(control_ids),
            "active_donors": int(np.sum(weights > 1e-6)),
            "weight_sum": weights.sum(),
            "pre_treatment_rmse": pre_rmse,
            "pre_treatment_mspe": pre_rmspe,
            "post_treatment_mspe": post_rmspe,
            "pre_normalized_rmse": pre_normalized_rmse,
            "mean_post_treatment_gap": np.mean(
                post_treated - post_synthetic
            ),
            "total_post_treatment_gap": np.sum(
                post_treated - post_synthetic
            )
        })

        print(f"\nCategory: {category}")
        print(f"Treated products: {len(treated_ids)}")
        print(f"Control donors: {len(control_ids)}")
        print(f"Active donors: {np.sum(weights > 1e-6)}")
        print(f"Pre-treatment RMSE: {pre_rmse:.2f}")
        print(f"Pre-treatment MSPE: {pre_rmspe:.2f}")
        print(
            f"Pre-treatment normalized RMSE: "
            f"{pre_normalized_rmse:.4f}"
        )
        print(
            f"Mean post-treatment revenue gap: "
            f"{np.mean(post_treated - post_synthetic):.2f}"
        )

    if not summary_records:
        raise RuntimeError("No category-level SCM models were fitted.")

    pd.DataFrame(weight_records).to_csv(
        WEIGHTS_PATH, index=False
    )

    pd.DataFrame(series_records).to_csv(
        SERIES_PATH, index=False
    )

    pd.DataFrame(summary_records).to_csv(
        SUMMARY_PATH, index=False
    )

    print("\n========== SCM RESULTS SAVED ==========")
    print(f"Weights: {WEIGHTS_PATH}")
    print(f"Counterfactual series: {SERIES_PATH}")
    print(f"Model summary: {SUMMARY_PATH}")

    print("\nModel summary:")
    print(pd.DataFrame(summary_records).to_string(index=False))


# --------------------------------------------------
# MAIN
# --------------------------------------------------

if __name__ == "__main__":
    dataset = load_data()
    run_scm(dataset)
