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

OUTPUT_PATH = OUTPUT_DIR / "scm_robustness_results.csv"

MARKETPLACE = cfg.MARKETPLACE

# Original intervention starts on Day 240.
ORIGINAL_INTERVENTION_DAY = cfg.INTERVENTION_DAY

# Alternative training cutoffs and evaluation windows for sensitivity analysis.
INTERVENTION_DAYS = cfg.SCM["robustness_intervention_days"]

# Test both revenue and units sold.
OUTCOMES = ["revenue", "units_sold"]


def load_data():

    panel = pd.read_csv(PANEL_PATH)

    required = {
        "date",
        "day_number",
        "product_id",
        "marketplace",
        "category",
        "treatment_group",
        "revenue",
        "units_sold"
    }

    missing = required - set(panel.columns)

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    panel = panel[
        panel["marketplace"] == MARKETPLACE
    ].copy()

    panel["date"] = pd.to_datetime(panel["date"])

    for column in OUTCOMES:
        panel[column] = pd.to_numeric(
            panel[column],
            errors="coerce"
        )

        if panel[column].isna().any():
            raise ValueError(
                f"Invalid values found in {column}"
            )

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

    initial = np.full(
        n_donors,
        1.0 / n_donors
    )

    def objective(weights):

        residual = y_scaled - X_scaled @ weights

        return np.mean(residual ** 2)

    def gradient(weights):

        residual = X_scaled @ weights - y_scaled

        return (
            2 * X_scaled.T @ residual
            / len(y_scaled)
        )

    result = minimize(
        objective,
        initial,
        jac=gradient,
        method="SLSQP",
        bounds=[(0, 1)] * n_donors,
        constraints=[{
            "type": "eq",
            "fun": lambda weights: np.sum(weights) - 1,
            "jac": lambda weights: np.ones(n_donors)
        }],
        options={
            "maxiter": 5000,
            "ftol": 1e-12
        }
    )

    if not result.success:
        raise RuntimeError(result.message)

    weights = np.clip(result.x, 0, 1)

    if weights.sum() <= 0:
        raise RuntimeError(
            "Invalid optimized weights."
        )

    return weights / weights.sum()


def run_robustness_checks(panel):

    results = []

    categories = sorted(
        panel["category"].unique()
    )

    for outcome in OUTCOMES:

        print(f"\n========== OUTCOME: {outcome.upper()} ==========")

        for intervention_day in INTERVENTION_DAYS:

            print(
                f"\nTesting intervention day: {intervention_day}"
            )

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

                if not treated_ids or not control_ids:
                    raise ValueError(
                        f"Missing treated/control products in {category}"
                    )

                matrix = (
                    category_data
                    .pivot(
                        index=["date", "day_number"],
                        columns="product_id",
                        values=outcome
                    )
                    .sort_index()
                )

                required_ids = treated_ids + control_ids

                if matrix[required_ids].isna().any().any():
                    raise ValueError(
                        f"Missing observations in {category}"
                    )

                days = matrix.index.get_level_values(
                    "day_number"
                )

                # Training must never include actual treated days.
                training_cutoff = min(
                    intervention_day,
                    ORIGINAL_INTERVENTION_DAY
                )

                # Evaluation must contain only actual post-treatment days.
                evaluation_start = max(
                    intervention_day,
                    ORIGINAL_INTERVENTION_DAY
                )

                pre_mask = days < training_cutoff
                post_mask = days >= evaluation_start

                if (days[pre_mask] >= ORIGINAL_INTERVENTION_DAY).any():
                    raise ValueError(
                        "Post-treatment contamination in training."
                    )

                if (days[post_mask] < ORIGINAL_INTERVENTION_DAY).any():
                    raise ValueError(
                        "Pre-treatment observations in post-treatment evaluation."
                    )

                if (pre_mask & post_mask).any():
                    raise ValueError(
                        "Training and evaluation periods overlap."
                    )

                if intervention_day < ORIGINAL_INTERVENTION_DAY:
                    specification = "early_training_cutoff"
                elif intervention_day > ORIGINAL_INTERVENTION_DAY:
                    specification = "delayed_post_evaluation"
                else:
                    specification = "original_intervention"

                if pre_mask.sum() == 0 or post_mask.sum() == 0:
                    raise ValueError(
                        f"Insufficient observations for {category}"
                    )

                # Treated group average outcome.
                y_all = matrix[
                    treated_ids
                ].mean(axis=1).to_numpy()

                # Control products as donor pool.
                X_all = matrix[
                    control_ids
                ].to_numpy(dtype=float)

                y_pre = y_all[pre_mask]
                X_pre = X_all[pre_mask]

                weights = optimize_weights(
                    y_pre,
                    X_pre
                )

                synthetic_all = X_all @ weights

                pre_gap = (
                    y_all[pre_mask]
                    - synthetic_all[pre_mask]
                )

                post_gap = (
                    y_all[post_mask]
                    - synthetic_all[post_mask]
                )

                pre_rmse = np.sqrt(
                    np.mean(pre_gap ** 2)
                )

                pre_mspe = np.mean(
                    pre_gap ** 2
                )

                post_mspe = np.mean(
                    post_gap ** 2
                )

                rmspe_ratio = (
                    np.sqrt(post_mspe / pre_mspe)
                    if pre_mspe > 0
                    else np.nan
                )

                mean_post_gap = np.mean(post_gap)

                total_post_gap = np.sum(post_gap)

                results.append({

                    "category": category,

                    "outcome": outcome,

                    "tested_intervention_day": intervention_day,

                    "original_intervention_day": ORIGINAL_INTERVENTION_DAY,

                    "pre_observations": int(pre_mask.sum()),

                    "post_observations": int(post_mask.sum()),

                    "treated_products": len(treated_ids),

                    "control_donors": len(control_ids),

                    "active_donors": int(
                        np.sum(weights > 1e-6)
                    ),

                    "pre_treatment_rmse": pre_rmse,

                    "post_treatment_mspe": post_mspe,

                    "post_pre_rmspe_ratio": rmspe_ratio,

                    "mean_post_treatment_gap": mean_post_gap,

                    "total_post_treatment_gap": total_post_gap,

                    "specification": specification,

                    "training_start_day": int(days[pre_mask].min()),

                    "training_end_day": int(days[pre_mask].max()),

                    "evaluation_start_day": int(days[post_mask].min()),

                    "evaluation_end_day": int(days[post_mask].max())

                })

                print(
                    f"{category}: "
                    f"Mean gap = {mean_post_gap:.2f}, "
                    f"RMSPE ratio = {rmspe_ratio:.4f}"
                )

    output = pd.DataFrame(results)

    output.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\n========== ROBUSTNESS SUMMARY ==========")

    print(
        output.round(4).to_string(index=False)
    )

    print("\nSaved:")
    print(OUTPUT_PATH)


if __name__ == "__main__":

    data = load_data()

    print("Dataset loaded successfully.")

    run_robustness_checks(data)
