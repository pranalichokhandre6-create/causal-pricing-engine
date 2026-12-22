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

OUTPUT_DIR = ROOT / "data/processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

WEIGHTS_PATH = OUTPUT_DIR / "expected_scm_optimized_weights.csv"
SERIES_PATH = OUTPUT_DIR / "expected_scm_counterfactual_series.csv"
SUMMARY_PATH = OUTPUT_DIR / "expected_scm_model_summary.csv"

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
        "selling_price",
        "expected_demand",
    }

    missing = required_columns - set(panel.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    panel = panel[
        panel["marketplace"] == MARKETPLACE
    ].copy()

    panel["selling_price"] = pd.to_numeric(
        panel["selling_price"], errors="coerce"
    )

    panel["expected_demand"] = pd.to_numeric(
        panel["expected_demand"], errors="coerce"
    )

    if (
        panel["selling_price"].isna().any()
        or panel["expected_demand"].isna().any()
    ):
        raise ValueError("Invalid expected-revenue input values.")

    if (
        panel["selling_price"].lt(0).any()
        or panel["expected_demand"].lt(0).any()
    ):
        raise ValueError("Negative expected-revenue inputs found.")

    panel["expected_revenue"] = (
        panel["selling_price"] * panel["expected_demand"]
    )

    if not np.isfinite(panel["expected_revenue"]).all():
        raise ValueError("Non-finite expected revenue found.")

    print("Expected-revenue dataset loaded.")
    print("Rows:", len(panel))
    print("Categories:", panel["category"].nunique())

    return panel


# --------------------------------------------------
# WEIGHT OPTIMIZATION
# --------------------------------------------------

def optimize_weights(treated_series, donor_matrix):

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
        raise ValueError("Invalid treated values.")

    if not np.isfinite(donor_matrix).all():
        raise ValueError("Invalid donor values.")

    donor_count = donor_matrix.shape[1]

    if donor_count < MIN_DONORS:
        raise ValueError("Insufficient donors.")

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
        raise RuntimeError("Invalid optimized weights.")

    return weights / weights.sum()


# --------------------------------------------------
# RUN EXPECTED-REVENUE SCM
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

        treated_daily = (
            category_data[
                category_data["product_id"].isin(treated_ids)
            ]
            .groupby(["date", "day_number"])["expected_revenue"]
            .mean()
            .rename("treated_expected_revenue")
        )

        donor_daily = (
            category_data[
                category_data["product_id"].isin(control_ids)
            ]
            .pivot(
                index=["date", "day_number"],
                columns="product_id",
                values="expected_revenue"
            )
        )

        combined = treated_daily.to_frame().join(
            donor_daily,
            how="inner"
        ).sort_index()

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

        treated_pre = pre_data[
            "treated_expected_revenue"
        ].to_numpy()

        donor_pre = pre_data[
            control_ids
        ].to_numpy(dtype=float)

        weights = optimize_weights(
            treated_pre,
            donor_pre
        )

        donor_all = combined[
            control_ids
        ].to_numpy(dtype=float)

        synthetic_all = donor_all @ weights

        treated_all = combined[
            "treated_expected_revenue"
        ].to_numpy()

        gap_all = treated_all - synthetic_all

        pre_treated = treated_all[pre_mask]
        pre_synthetic = synthetic_all[pre_mask]

        post_treated = treated_all[post_mask]
        post_synthetic = synthetic_all[post_mask]

        pre_rmse = np.sqrt(
            np.mean((pre_treated - pre_synthetic) ** 2)
        )

        pre_mspe = np.mean(
            (pre_treated - pre_synthetic) ** 2
        )

        post_mspe = np.mean(
            (post_treated - post_synthetic) ** 2
        )

        pre_mean = np.mean(pre_treated)

        pre_nrmse = (
            pre_rmse / abs(pre_mean)
            if pre_mean != 0 else np.nan
        )

        for donor_id, weight in zip(control_ids, weights):
            weight_records.append({
                "category": category,
                "treated_products": len(treated_ids),
                "control_product_id": donor_id,
                "weight": weight
            })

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
                "treated_expected_revenue": observed,
                "synthetic_expected_revenue": synthetic,
                "expected_revenue_gap": gap,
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
            "pre_treatment_mspe": pre_mspe,
            "post_treatment_mspe": post_mspe,
            "pre_normalized_rmse": pre_nrmse,
            "mean_post_treatment_gap": np.mean(
                post_treated - post_synthetic
            ),
            "total_post_treatment_gap": np.sum(
                post_treated - post_synthetic
            )
        })

        print(f"\nCategory: {category}")
        print(f"Active donors: {np.sum(weights > 1e-6)}")
        print(f"Weight sum: {weights.sum():.6f}")
        print(f"Pre-treatment NRMSE: {pre_nrmse:.4%}")
        print(
            "Mean post-treatment expected revenue gap:",
            round(np.mean(post_treated - post_synthetic), 2)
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

    print("\n========== EXPECTED SCM RESULTS SAVED ==========")
    print(f"Weights: {WEIGHTS_PATH}")
    print(f"Series: {SERIES_PATH}")
    print(f"Summary: {SUMMARY_PATH}")

    print("\nModel summary:")
    print(pd.DataFrame(summary_records).to_string(index=False))


# --------------------------------------------------
# MAIN
# --------------------------------------------------

if __name__ == "__main__":
    dataset = load_data()
    run_scm(dataset)
