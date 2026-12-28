"""Supplementary diagnostics for the configured synthetic assignment design."""

from pathlib import Path
from collections import defaultdict
import json
import sys

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

import project_config as cfg

OUTPUT = ROOT / "reports" / "assignment_diagnostics"

FEATURES = [
    "base_price",
    "base_demand",
    "pre_avg_price",
    "pre_avg_units_sold",
    "pre_avg_revenue"
]

OUTCOMES = [
    "revenue",
    "units_sold",
    "demand"
]


def require(condition, message):

    if not condition:
        raise ValueError(message)


def inclusion_probabilities(weights, count):
    """Calculate exact first-order inclusion probabilities.

    The calculation holds the product catalog fixed and enumerates
    the sequential weighted sampling without replacement design.
    """

    weights = np.asarray(weights, dtype=float)

    require(weights.ndim == 1, "Weights must be one-dimensional.")

    n = len(weights)

    require(
        isinstance(count, (int, np.integer))
        and 0 < count < n,
        "Invalid treatment count."
    )

    require(
        np.isfinite(weights).all() and (weights > 0).all(),
        "Selection weights must be finite and positive."
    )

    weights = weights / weights.sum()

    states = {0: 1.0}

    for _ in range(count):

        next_states = defaultdict(float)

        for mask, probability in states.items():

            remaining = [
                j for j in range(n)
                if not mask & (1 << j)
            ]

            remaining_total = weights[remaining].sum()

            for j in remaining:

                new_mask = mask | (1 << j)

                next_states[new_mask] += (
                    probability
                    * weights[j]
                    / remaining_total
                )

        states = next_states

    require(
        np.isclose(sum(states.values()), 1.0,
                   atol=1e-10, rtol=0),
        "Assignment probability mass does not sum to one."
    )

    probabilities = np.zeros(n)

    for mask, probability in states.items():

        for j in range(n):

            if mask & (1 << j):

                probabilities[j] += probability

    require(
        ((probabilities > 0) & (probabilities < 1)).all(),
        "Invalid inclusion probabilities."
    )

    require(
        np.isclose(probabilities.sum(), count,
                   atol=1e-10, rtol=0),
        "Inclusion probability total is incorrect."
    )

    return probabilities


def effective_sample_size(weights):

    weights = np.asarray(weights, dtype=float)

    require(
        len(weights) > 0
        and np.isfinite(weights).all()
        and (weights > 0).all(),
        "Invalid analysis weights."
    )

    return float(weights.sum() ** 2 / np.sum(weights ** 2))


def weighted_mean(values, weights):

    values = np.asarray(values, dtype=float)
    weights = np.asarray(weights, dtype=float)

    require(
        np.isfinite(values).all(),
        "Non-finite outcome or covariate."
    )

    return float(np.average(values, weights=weights))


def build_assignment_data(products, count):

    products = products.copy()

    require(
        products["product_id"].is_unique,
        "Duplicate product IDs."
    )

    require(
        products["treatment_group"].isin(
            ["treated", "control"]
        ).all(),
        "Invalid treatment labels."
    )

    require(
        products["category"].notna().all(),
        "Missing category."
    )

    reconstructed = (
        products["base_demand"]
        / products["base_price"]
    ).round(8)

    require(
        np.allclose(
            reconstructed,
            products["selection_weight"],
            atol=1e-10,
            rtol=0
        ),
        "Selection weights do not match generator logic."
    )

    products["treatment"] = (
        products["treatment_group"] == "treated"
    ).astype(int)

    records = []

    for category, group in products.groupby("category"):

        group = group.copy().sort_values("product_id")

        require(
            group["treatment"].sum() == count,
            f"Invalid treatment count: {category}"
        )

        group["inclusion_probability"] = (
            inclusion_probabilities(
                group["selection_weight"].to_numpy(),
                count
            )
        )

        p = group["inclusion_probability"]
        t = group["treatment"]

        group["inverse_probability_weight"] = np.where(
            t == 1,
            1.0 / p,
            1.0 / (1.0 - p)
        )

        records.append(group)

    return pd.concat(records, ignore_index=True)


def weight_diagnostics(data):

    records = []

    groups = [("OVERALL", data)]

    groups.extend(list(data.groupby("category")))

    for category, group in groups:

        for treatment, sample in group.groupby("treatment"):

            p = sample["inclusion_probability"]

            w = sample["inverse_probability_weight"]

            records.append({
                "category": category,
                "treatment": int(treatment),
                "products": len(sample),
                "minimum_probability": p.min(),
                "maximum_probability": p.max(),
                "mean_probability": p.mean(),
                "minimum_weight": w.min(),
                "maximum_weight": w.max(),
                "effective_sample_size":
                    effective_sample_size(w)
            })

    return pd.DataFrame(records)


def balance_diagnostics(data):

    treated = data.loc[data["treatment"] == 1]

    controls = data.loc[data["treatment"] == 0]

    records = []

    for feature in FEATURES:

        t = treated[feature].to_numpy(dtype=float)

        c = controls[feature].to_numpy(dtype=float)

        scale = np.sqrt(
            (np.var(t, ddof=1) + np.var(c, ddof=1)) / 2
        )

        require(
            np.isfinite(scale) and scale > 0,
            f"Invalid covariate scale: {feature}"
        )

        before = (t.mean() - c.mean()) / scale

        after = (
            weighted_mean(
                t,
                treated["inverse_probability_weight"]
            )
            - weighted_mean(
                c,
                controls["inverse_probability_weight"]
            )
        ) / scale

        records.append({
            "feature": feature,
            "unweighted_smd": before,
            "assignment_weighted_smd": after,
            "absolute_smd_before": abs(before),
            "absolute_smd_after": abs(after),
            "improved": abs(after) < abs(before),
            "below_0_10": abs(after) < 0.10
        })

    return pd.DataFrame(records)


def estimate_effects(data, outcome):

    y = data[outcome].to_numpy(dtype=float)

    t = data["treatment"].to_numpy(dtype=int)

    p = data["inclusion_probability"].to_numpy(dtype=float)

    require(
        np.isfinite(y).all(),
        "Invalid outcome."
    )

    require(
        np.isin(t, [0, 1]).all()
        and len(np.unique(t)) == 2,
        "Both treatment groups are required."
    )

    require(
        np.isfinite(p).all()
        and ((p > 0) & (p < 1)).all(),
        "Invalid inclusion probabilities."
    )

    wt = t / p

    wc = (1 - t) / (1 - p)

    ht = np.mean(wt * y - wc * y)

    hajek = (
        np.sum(wt * y) / np.sum(wt)
        - np.sum(wc * y) / np.sum(wc)
    )

    unadjusted = (
        y[t == 1].mean() - y[t == 0].mean()
    )

    return {
        "unadjusted_difference": float(unadjusted),
        "horvitz_thompson_contrast": float(ht),
        "hajek_contrast": float(hajek)
    }


def validate_exposure_design(panel, assignment):

    require(
        set(panel["product_id"]) ==
        set(assignment["product_id"]),
        "Product inventory mismatch."
    )

    expected_group = assignment.set_index("product_id")[
        "treatment_group"
    ]

    require(
        panel["treatment_group"].eq(
            panel["product_id"].map(expected_group)
        ).all(),
        "Inconsistent treatment assignments."
    )

    expected_category = assignment.set_index("product_id")[
        "category"
    ]

    require(
        panel["category"].eq(
            panel["product_id"].map(expected_category)
        ).all(),
        "Inconsistent product categories."
    )

    days = pd.to_numeric(
        panel["day_number"], errors="raise"
    )

    require(
        np.isfinite(days).all()
        and days.ge(1).all()
        and (days % 1 == 0).all(),
        "Invalid day numbers."
    )

    post = days >= cfg.INTERVENTION_DAY

    assigned = panel["treatment_group"].eq("treated")

    direct_marketplace = panel["marketplace"].eq(
        cfg.MARKETPLACE
    )

    require(
        panel["post_treatment"].eq(post.astype(int)).all(),
        "Incorrect post-treatment flags."
    )

    require(
        panel["direct_treatment"].eq(
            (assigned & post & direct_marketplace).astype(int)
        ).all(),
        "Incorrect direct exposure."
    )

    require(
        panel["spillover_treatment"].eq(
            (assigned & post & ~direct_marketplace).astype(int)
        ).all(),
        "Incorrect spillover exposure."
    )

    expected_days = set(range(1, int(days.max()) + 1))

    for _, group in panel.groupby(
        ["product_id", "marketplace"]
    ):

        require(
            set(group["day_number"]) == expected_days,
            "Incomplete daily observations."
        )

    require(
        np.isfinite(
            panel[OUTCOMES].to_numpy(dtype=float)
        ).all(),
        "Non-finite panel outcome."
    )


def marketplace_effects(panel, assignment):

    validate_exposure_design(panel, assignment)

    require(
        not panel.duplicated([
            "product_id",
            "marketplace",
            "day_number"
        ]).any(),
        "Duplicate marketplace-panel records."
    )

    require(
        panel["post_treatment"].isin([0, 1]).all(),
        "Invalid intervention-period flags."
    )

    require(
        set(panel["product_id"]) ==
        set(assignment["product_id"]),
        "Panel and assignment product inventories differ."
    )

    records = []

    for marketplace, group in panel.groupby("marketplace"):

        counts = group.groupby([
            "product_id", "post_treatment"
        ]).size().unstack()

        require(
            len(counts) == len(assignment)
            and counts.notna().all().all()
            and counts[0].nunique() == 1
            and counts[1].nunique() == 1,
            f"Incomplete product trajectories: {marketplace}"
        )

        means = group.groupby(
            ["product_id", "post_treatment"]
        )[OUTCOMES].mean().unstack()

        changes = pd.DataFrame({
            outcome: means[(outcome, 1)] -
                     means[(outcome, 0)]
            for outcome in OUTCOMES
        }).reset_index()

        data = assignment.merge(
            changes,
            on="product_id",
            validate="one_to_one"
        )

        for outcome in OUTCOMES:

            record = {
                "marketplace": marketplace,
                "outcome": outcome + "_change",
                "products": len(data),
                "treated_products":
                    int(data["treatment"].sum()),
                "exposure_type":
                    "direct_assignment"
                    if marketplace == cfg.MARKETPLACE
                    else "spillover_assignment"
            }

            record.update(
                estimate_effects(data, outcome)
            )

            records.append(record)

    return pd.DataFrame(records)


def main():

    config = json.loads(
        (ROOT / "data_generation/generation_config.json")
        .read_text(encoding="utf-8")
    )

    count = config["treatment"][
        "treated_products_per_category"
    ]

    products = pd.read_csv(
        ROOT / "data/raw/products.csv"
    )

    panel = pd.read_csv(
        ROOT / "data/raw/daily_marketplace_panel.csv"
    )

    pre = pd.read_csv(
        ROOT / "data/processed/dml_product_level_data.csv"
    )

    assignment = build_assignment_data(products, count)

    data = assignment.merge(
        pre[[
            "product_id",
            "pre_avg_price",
            "pre_avg_units_sold",
            "pre_avg_revenue"
        ]],
        on="product_id",
        validate="one_to_one"
    )

    require(
        len(data) == len(products),
        "Missing pre-treatment covariates."
    )

    diagnostics = weight_diagnostics(assignment)

    balance = balance_diagnostics(data)

    effects = marketplace_effects(panel, assignment)

    OUTPUT.mkdir(parents=True, exist_ok=True)

    assignment.to_csv(
        OUTPUT / "assignment_inclusion_probabilities.csv",
        index=False
    )

    diagnostics.to_csv(
        OUTPUT / "assignment_weight_diagnostics.csv",
        index=False
    )

    balance.to_csv(
        OUTPUT / "assignment_covariate_balance.csv",
        index=False
    )

    effects.to_csv(
        OUTPUT / "assignment_effect_estimates.csv",
        index=False
    )

    print("=" * 65)
    print("ASSIGNMENT DESIGN DIAGNOSTICS")
    print("=" * 65)

    print("Products:", len(assignment))

    print("\nCATEGORY PROBABILITY TOTALS")

    print(
        assignment.groupby("category")[
            "inclusion_probability"
        ].sum()
    )

    print("\nWEIGHT DIAGNOSTICS")

    print(
        diagnostics[
            diagnostics["category"] == "OVERALL"
        ].to_string(index=False)
    )

    print("\nCOVARIATE BALANCE")

    print(balance.to_string(index=False))

    print("\nASSIGNMENT-AWARE EFFECT ESTIMATES")

    print(effects.to_string(index=False))

    print("\nGenerated artifacts: 4")
    print("Interpretation: supplementary design sensitivity")
    print("ASSIGNMENT DESIGN DIAGNOSTICS COMPLETED.")


if __name__ == "__main__":
    main()
