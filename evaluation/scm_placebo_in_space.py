
from pathlib import Path
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.optimize import minimize


ROOT = Path(__file__).resolve().parents[1]

PANEL_PATH = ROOT / "data/raw/daily_marketplace_panel.csv"
OUTPUT_DIR = ROOT / "data/processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "scm_placebo_in_space.csv"
SUMMARY_PATH = OUTPUT_DIR / "scm_placebo_in_space_summary.csv"

MARKETPLACE = "Flipkart"

INTERVENTION_DAY = 240
PLACEBO_GROUP_SIZE = 4
N_PLACEBO_RUNS = 500
RANDOM_SEED = 42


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

    panel["date"] = pd.to_datetime(panel["date"])

    panel["revenue"] = pd.to_numeric(
        panel["revenue"],
        errors="coerce"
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
        raise RuntimeError("Invalid optimized weights.")

    return weights / weights.sum()


def run_placebo_in_space(panel):

    rng = np.random.default_rng(RANDOM_SEED)

    results = []

    categories = sorted(
        panel["category"].unique()
    )

    for category in categories:

        print(f"\nProcessing category: {category}")

        category_data = panel[
            panel["category"] == category
        ].copy()

        # Identify control products for this category.
        control_ids = sorted(
            category_data.loc[
                category_data["treatment_group"] == "control",
                "product_id"
            ].unique()
        )

        if len(control_ids) <= PLACEBO_GROUP_SIZE:
            raise ValueError(
                f"Insufficient control products in {category}"
            )

        print(f"Control products: {len(control_ids)}")

        # Generate all possible unique groups of 4 products.
        all_combinations = list(
            combinations(
                control_ids,
                PLACEBO_GROUP_SIZE
            )
        )

        total_combinations = len(all_combinations)

        print(
            f"Possible unique combinations: {total_combinations}"
        )

        if N_PLACEBO_RUNS > total_combinations:
            raise ValueError(
                f"Requested {N_PLACEBO_RUNS} runs, "
                f"but only {total_combinations} combinations "
                f"are possible in {category}."
            )

        # Randomly select 500 unique combinations.
        selected_indices = rng.choice(
            total_combinations,
            size=N_PLACEBO_RUNS,
            replace=False
        )

        selected_combinations = [
            all_combinations[index]
            for index in selected_indices
        ]

        revenue_matrix = (
            category_data
            .pivot(
                index=["date", "day_number"],
                columns="product_id",
                values="revenue"
            )
            .sort_index()
        )

        if revenue_matrix[control_ids].isna().any().any():
            raise ValueError(
                f"Missing control observations in {category}"
            )

        days = revenue_matrix.index.get_level_values(
            "day_number"
        )

        pre_mask = days < INTERVENTION_DAY
        post_mask = days >= INTERVENTION_DAY

        if pre_mask.sum() == 0 or post_mask.sum() == 0:
            raise ValueError(
                "Insufficient pre/post observations."
            )

        # Run each unique placebo combination.
        for run_number, combination in enumerate(
            selected_combinations,
            start=1
        ):

            pseudo_treated_ids = list(combination)

            # Remaining 12 products become donor pool.
            donor_ids = [
                product_id
                for product_id in control_ids
                if product_id not in pseudo_treated_ids
            ]

            # Average revenue of pseudo-treated products.
            y_all = revenue_matrix[
                pseudo_treated_ids
            ].mean(axis=1).to_numpy()

            # Donor revenue series.
            X_all = revenue_matrix[
                donor_ids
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

            placebo_mean_gap = np.mean(post_gap)

            placebo_total_gap = np.sum(post_gap)

            placebo_post_mspe = np.mean(
                post_gap ** 2
            )

            results.append({

                "category": category,

                "placebo_run": run_number,

                "pseudo_treated_products": ",".join(
                    pseudo_treated_ids
                ),

                "donor_count": len(donor_ids),

                "active_donors": int(
                    np.sum(weights > 1e-6)
                ),

                "pre_treatment_rmse": pre_rmse,

                "mean_placebo_gap": placebo_mean_gap,

                "total_placebo_gap": placebo_total_gap,

                "placebo_post_mspe": placebo_post_mspe

            })

        print(
            f"Completed {N_PLACEBO_RUNS} unique placebo runs."
        )

    output = pd.DataFrame(results)

    # Verify uniqueness of selected placebo groups.
    duplicate_count = output.duplicated(
        subset=[
            "category",
            "pseudo_treated_products"
        ]
    ).sum()

    if duplicate_count > 0:
        raise ValueError(
            "Duplicate placebo combinations detected."
        )

    output.to_csv(
        OUTPUT_PATH,
        index=False
    )

    summary = (
        output.groupby("category")
        .agg(
            placebo_runs=("placebo_run", "count"),

            mean_pre_rmse=("pre_treatment_rmse", "mean"),

            mean_placebo_gap=("mean_placebo_gap", "mean"),

            mean_absolute_placebo_gap=(
                "mean_placebo_gap",
                lambda values: np.mean(np.abs(values))
            ),

            std_placebo_gap=("mean_placebo_gap", "std"),

            mean_placebo_post_mspe=(
                "placebo_post_mspe",
                "mean"
            )
        )
        .reset_index()
    )

    summary.to_csv(
        SUMMARY_PATH,
        index=False
    )

    print("\n========== PLACEBO-IN-SPACE SUMMARY ==========")

    print(
        summary.round(2).to_string(index=False)
    )

    print("\n========== VALIDATION ==========")

    print(f"Total simulations: {len(output)}")
    print(f"Duplicate combinations: {duplicate_count}")

    print("\nSimulations per category:")

    print(
        output.groupby("category").size().to_string()
    )

    print("\nSaved files:")
    print(OUTPUT_PATH)
    print(SUMMARY_PATH)


if __name__ == "__main__":

    data = load_data()

    run_placebo_in_space(data)
