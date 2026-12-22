from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parents[1]

PANEL_PATH = ROOT / "data/raw/daily_marketplace_panel.csv"
OUTPUT_DIR = ROOT / "data/processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "scm_placebo_in_time.csv"

MARKETPLACE = cfg.MARKETPLACE

FAKE_INTERVENTION_DAY = cfg.SCM["placebo_time_intervention_day"]
ACTUAL_INTERVENTION_DAY = cfg.INTERVENTION_DAY

FAKE_POST_DAYS = cfg.SCM["placebo_time_post_days"]

MIN_DONORS = 3


def load_data():
    panel = pd.read_csv(PANEL_PATH)

    required = {
        "date",
        "day_number",
        "product_id",
        "marketplace",
        "category",
        "treatment_group",
        "revenue"
    }

    missing = required - set(panel.columns)

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    panel = panel[
        panel["marketplace"] == MARKETPLACE
    ].copy()

    panel["revenue"] = pd.to_numeric(
        panel["revenue"], errors="coerce"
    )

    if panel["revenue"].isna().any():
        raise ValueError("Invalid revenue values found.")

    return panel


def optimize_weights(y, X):
    scale = max(
        np.std(y),
        abs(np.mean(y)),
        1.0
    )

    y_scaled = y / scale
    X_scaled = X / scale

    n_donors = X.shape[1]

    initial = np.full(n_donors, 1.0 / n_donors)

    def objective(w):
        residual = y_scaled - X_scaled @ w
        return np.mean(residual ** 2)

    def gradient(w):
        residual = X_scaled @ w - y_scaled
        return 2 * X_scaled.T @ residual / len(y_scaled)

    result = minimize(
        objective,
        initial,
        jac=gradient,
        method="SLSQP",
        bounds=[(0, 1)] * n_donors,
        constraints=[{
            "type": "eq",
            "fun": lambda w: np.sum(w) - 1,
            "jac": lambda w: np.ones(n_donors)
        }],
        options={"maxiter": 5000, "ftol": 1e-12}
    )

    if not result.success:
        raise RuntimeError(result.message)

    weights = np.clip(result.x, 0, 1)

    if weights.sum() <= 0:
        raise RuntimeError("Invalid optimized weights.")

    return weights / weights.sum()


def run_placebo(panel):
    results = []

    categories = sorted(panel["category"].unique())

    for category in categories:

        category_data = panel[
            panel["category"] == category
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

        treated_daily = (
            category_data[
                category_data["product_id"].isin(treated_ids)
            ]
            .groupby(["date", "day_number"])["revenue"]
            .mean()
            .rename("treated_revenue")
        )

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

        combined = (
            treated_daily.to_frame()
            .join(donor_daily, how="inner")
            .sort_index()
        )

        if combined.isna().any().any():
            raise ValueError(
                f"Missing observations in {category}"
            )

        days = combined.index.get_level_values("day_number")

        # Use the configured placebo evaluation window.
        # Never include observations from the actual intervention.
        fake_pre = days < FAKE_INTERVENTION_DAY

        fake_post = (
            (days >= FAKE_INTERVENTION_DAY)
            & (days < FAKE_INTERVENTION_DAY + FAKE_POST_DAYS)
            & (days < ACTUAL_INTERVENTION_DAY)
        )

        if fake_pre.sum() == 0 or fake_post.sum() == 0:
            raise ValueError("Insufficient placebo observations.")

        y_pre = combined.loc[
            fake_pre, "treated_revenue"
        ].to_numpy()

        X_pre = combined.loc[
            fake_pre, control_ids
        ].to_numpy(dtype=float)

        weights = optimize_weights(y_pre, X_pre)

        donor_all = combined[
            control_ids
        ].to_numpy(dtype=float)

        synthetic_all = donor_all @ weights

        treated_all = combined[
            "treated_revenue"
        ].to_numpy()

        pre_gap = (
            treated_all[fake_pre]
            - synthetic_all[fake_pre]
        )

        placebo_gap = (
            treated_all[fake_post]
            - synthetic_all[fake_post]
        )

        pre_rmse = np.sqrt(np.mean(pre_gap ** 2))

        placebo_mean_gap = np.mean(placebo_gap)

        placebo_total_gap = np.sum(placebo_gap)

        placebo_rmspe = np.mean(placebo_gap ** 2)

        results.append({
            "category": category,
            "fake_intervention_day": FAKE_INTERVENTION_DAY,
            "fake_pre_days": int(fake_pre.sum()),
            "fake_post_days": int(fake_post.sum()),
            "active_donors": int(np.sum(weights > 1e-6)),
            "pre_treatment_rmse": pre_rmse,
            "mean_placebo_gap": placebo_mean_gap,
            "total_placebo_gap": placebo_total_gap,
            "placebo_post_mspe": placebo_rmspe
        })

        print(f"\nCategory: {category}")
        print(f"Active donors: {np.sum(weights > 1e-6)}")
        print(f"Pre-period RMSE: {pre_rmse:.2f}")
        print(f"Mean placebo gap: {placebo_mean_gap:.2f}")
        print(f"Total placebo gap: {placebo_total_gap:.2f}")

    output = pd.DataFrame(results)

    output.to_csv(OUTPUT_PATH, index=False)

    print("\n========== PLACEBO VALIDATION ==========")
    print(output.to_string(index=False))
    print(f"\nSaved: {OUTPUT_PATH}")


if __name__ == "__main__":
    data = load_data()
    run_placebo(data)
