from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



from pathlib import Path
import json
import random
import sys

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from data_generation.product_generator import (
    weighted_sample_without_replacement
)
from synthetic_control.scm_weight_optimization import (
    optimize_weights
)

PRODUCTS_PATH = ROOT / "data/raw/products.csv"
CONFIG_PATH = ROOT / "data_generation/generation_config.json"
ACTUAL_PATH = ROOT / "data/processed/scm_model_summary.csv"


PANEL_PATH = ROOT / "data/raw/daily_marketplace_panel.csv"
OUTPUT_DIR = ROOT / "data/processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "scm_placebo_in_space.csv"
SUMMARY_PATH = OUTPUT_DIR / "scm_placebo_in_space_summary.csv"

MARKETPLACE = cfg.MARKETPLACE

INTERVENTION_DAY = cfg.INTERVENTION_DAY
PLACEBO_GROUP_SIZE = 4
N_PLACEBO_RUNS = cfg.SCM["placebo_space_iterations"]
RANDOM_SEED = cfg.SCM["placebo_space_random_seed"]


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


def require(condition, message):
    if not condition:
        raise ValueError(message)


def calculate_assignment_statistics(
    category_data,
    revenue_matrix,
    assigned_ids,
    all_ids
):
    assigned_ids = sorted(assigned_ids)

    donor_ids = [
        product_id for product_id in all_ids
        if product_id not in assigned_ids
    ]

    require(
        len(assigned_ids) == PLACEBO_GROUP_SIZE
        and len(set(assigned_ids)) == PLACEBO_GROUP_SIZE
        and set(assigned_ids).issubset(all_ids),
        "Invalid treatment assignment."
    )

    # Use the same treated-group aggregation as actual SCM.
    treated_daily = (
        category_data[
            category_data["product_id"].isin(assigned_ids)
        ]
        .groupby(["date", "day_number"])["revenue"]
        .mean()
        .reindex(revenue_matrix.index)
    )

    y_all = treated_daily.to_numpy(dtype=float)

    X_all = revenue_matrix[
        donor_ids
    ].to_numpy(dtype=float)

    days = revenue_matrix.index.get_level_values(
        "day_number"
    )

    pre_mask = days < INTERVENTION_DAY
    post_mask = days >= INTERVENTION_DAY

    require(
        np.isfinite(y_all).all()
        and np.isfinite(X_all).all(),
        "Non-finite outcome observations."
    )

    weights = optimize_weights(
        y_all[pre_mask],
        X_all[pre_mask]
    )

    gaps = y_all - X_all @ weights

    pre_gap = gaps[pre_mask]
    post_gap = gaps[post_mask]

    pre_mspe = float(np.mean(pre_gap ** 2))
    post_mspe = float(np.mean(post_gap ** 2))

    require(
        np.isfinite(pre_mspe)
        and np.isfinite(post_mspe)
        and pre_mspe > 0
        and post_mspe >= 0,
        "Invalid assignment MSPE."
    )

    ratio = float(np.sqrt(post_mspe / pre_mspe))

    require(np.isfinite(ratio), "Invalid RMSPE ratio.")

    return {
        "donor_count": len(donor_ids),
        "active_donors": int(np.sum(weights > 1e-6)),
        "pre_treatment_rmse": float(np.sqrt(pre_mspe)),
        "mean_placebo_gap": float(np.mean(post_gap)),
        "total_placebo_gap": float(np.sum(post_gap)),
        "placebo_post_mspe": post_mspe,
        "placebo_pre_mspe": pre_mspe,
        "rmspe_ratio": ratio
    }


def run_placebo_in_space(panel):

    config = json.loads(
        CONFIG_PATH.read_text(encoding="utf-8")
    )

    products = pd.read_csv(PRODUCTS_PATH)
    actual = pd.read_csv(ACTUAL_PATH)

    treatment = config["treatment"]
    expected_days = config["dataset"]["number_of_days"]

    require(
        treatment["intervention_day"] == INTERVENTION_DAY,
        "Intervention day differs from configuration."
    )

    require(
        treatment["treatment_marketplace"] == MARKETPLACE,
        "Marketplace differs from configuration."
    )

    require(
        treatment["treated_products_per_category"]
        == PLACEBO_GROUP_SIZE,
        "Treatment group size differs from configuration."
    )

    required = {
        "product_id", "category", "selection_weight",
        "base_price", "base_demand", "treatment_group"
    }

    require(
        required.issubset(products.columns),
        "Missing product assignment information."
    )

    require(
        not products["product_id"].duplicated().any(),
        "Duplicate product IDs."
    )

    require(
        not products[list(required)].isna().any().any(),
        "Missing product assignment information."
    )

    products["selection_weight"] = pd.to_numeric(
        products["selection_weight"],
        errors="raise"
    )

    weights = products["selection_weight"].to_numpy(
        dtype=float
    )

    require(
        np.isfinite(weights).all() and (weights > 0).all(),
        "Invalid selection weights."
    )

    expected_weights = np.round(
        products["base_demand"] / products["base_price"],
        8
    )

    require(
        np.allclose(
            weights, expected_weights,
            rtol=0, atol=1e-8
        ),
        "Selection weights differ from generator formula."
    )

    categories = sorted(config["categories"])

    require(
        set(panel["category"].unique()) == set(categories)
        and set(products["category"].unique()) == set(categories),
        "Category coverage mismatch."
    )

    require(
        not actual["category"].duplicated().any()
        and set(actual["category"]) == set(categories),
        "Actual SCM summary coverage mismatch."
    )

    actual = actual.set_index("category")

    # Separate Monte Carlo seed from dataset generation.
    rng = random.Random(RANDOM_SEED)

    results = []

    for category in categories:

        print(f"Processing category: {category}")

        group = (
            products[products["category"] == category]
            .sort_values("product_id")
            .reset_index(drop=True)
        )

        all_ids = group["product_id"].tolist()

        selection_weights = group[
            "selection_weight"
        ].tolist()

        observed_ids = tuple(sorted(
            group.loc[
                group["treatment_group"] == "treated",
                "product_id"
            ]
        ))

        require(
            len(all_ids) == config["categories"][category],
            f"Invalid product count: {category}"
        )

        require(
            len(observed_ids) == PLACEBO_GROUP_SIZE
            and group["treatment_group"].eq("control").sum()
            == treatment["control_products_per_category"],
            f"Invalid treatment allocation: {category}"
        )

        category_data = panel[
            panel["category"] == category
        ].copy()

        panel_labels = category_data[
            ["product_id", "treatment_group"]
        ].drop_duplicates()

        require(
            not panel_labels["product_id"].duplicated().any()
            and set(map(tuple, panel_labels.to_numpy()))
            == set(map(tuple, group[
                ["product_id", "treatment_group"]
            ].to_numpy())),
            f"Product and panel label mismatch: {category}"
        )

        revenue_matrix = (
            category_data.pivot(
                index=["date", "day_number"],
                columns="product_id",
                values="revenue"
            )
            .sort_index()
            .reindex(columns=all_ids)
        )

        days = revenue_matrix.index.get_level_values(
            "day_number"
        )

        require(
            sorted(days.tolist())
            == list(range(1, expected_days + 1)),
            f"Incomplete daily coverage: {category}"
        )

        require(
            np.isfinite(
                revenue_matrix.to_numpy(dtype=float)
            ).all(),
            f"Invalid revenue matrix: {category}"
        )

        observed = calculate_assignment_statistics(
            category_data,
            revenue_matrix,
            observed_ids,
            all_ids
        )

        reference = actual.loc[category]

        require(
            np.allclose(
                [
                    observed["placebo_pre_mspe"],
                    observed["placebo_post_mspe"],
                    observed["mean_placebo_gap"]
                ],
                [
                    reference["pre_treatment_mspe"],
                    reference["post_treatment_mspe"],
                    reference["mean_post_treatment_gap"]
                ],
                rtol=1e-9,
                atol=1e-6
            ),
            f"Observed SCM statistic mismatch: {category}"
        )

        print("Observed SCM statistics verified.")

        # Cache repeated assignments without dropping any draws.
        cache = {observed_ids: observed}

        for run_number in range(1, N_PLACEBO_RUNS + 1):

            assignment = tuple(sorted(
                weighted_sample_without_replacement(
                    all_ids,
                    selection_weights,
                    PLACEBO_GROUP_SIZE,
                    rng
                )
            ))

            if assignment not in cache:

                cache[assignment] = (
                    calculate_assignment_statistics(
                        category_data,
                        revenue_matrix,
                        assignment,
                        all_ids
                    )
                )

            stats = cache[assignment]

            results.append({
                "category": category,
                "placebo_run": run_number,
                "pseudo_treated_products": ",".join(assignment),
                **stats,
                "observed_rmspe_ratio": observed["rmspe_ratio"],
                "is_observed_assignment": assignment == observed_ids,
                "assignment_mechanism": "weighted_without_replacement",
                "random_seed": RANDOM_SEED
            })

        print(f"Completed {N_PLACEBO_RUNS} draws.")
        print(f"Cached distinct assignments: {len(cache)}")

    output = pd.DataFrame(results)

    require(
        len(output) == len(categories) * N_PLACEBO_RUNS,
        "Incorrect Monte Carlo draw count."
    )

    require(
        not output.duplicated(
            ["category", "placebo_run"]
        ).any(),
        "Duplicate simulation identifiers."
    )

    require(
        output["donor_count"].eq(
            treatment["control_products_per_category"]
        ).all(),
        "Incorrect donor pool size."
    )

    require(
        output.groupby("category").size()
        .eq(N_PLACEBO_RUNS).all(),
        "Incomplete category simulations."
    )

    require(
        not output.isna().any().any()
        and np.isfinite(
            output.select_dtypes(include="number").to_numpy()
        ).all(),
        "Invalid simulation outputs."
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
            mean_placebo_post_mspe=("placebo_post_mspe", "mean"),
            unique_assignments=("pseudo_treated_products", "nunique"),
            observed_assignment_draws=("is_observed_assignment", "sum")
        )
        .reset_index()
    )

    output.to_csv(OUTPUT_PATH, index=False)
    summary.to_csv(SUMMARY_PATH, index=False)

    print("\n========== RANDOMIZATION SUMMARY ==========")
    print(summary.round(4).to_string(index=False))

    print("\nTotal Monte Carlo draws:", len(output))
    print("Donors per assignment: 16")
    print("All observed SCM statistics verified.")
    print("Inference reference: assumed sharp no-effect null.")
    print("Saved:", OUTPUT_PATH)
    print("Saved:", SUMMARY_PATH)


if __name__ == "__main__":

    data = load_data()

    run_placebo_in_space(data)
