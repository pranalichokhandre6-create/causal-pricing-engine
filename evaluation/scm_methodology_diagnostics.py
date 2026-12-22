from pathlib import Path
import sys
import json

import numpy as np
import pandas as pd

from scipy.stats import poisson

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

import project_config as cfg

from evaluation.scm_placebo_in_time import optimize_weights

RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed"

OUTPUT = ROOT / "reports/scm_diagnostics"

MARKETPLACE = cfg.MARKETPLACE
INTERVENTION = cfg.INTERVENTION_DAY


# --------------------------------------------------
# 1. SCM MODEL CLASSIFICATION
# --------------------------------------------------

def classify_models():

    return pd.DataFrame([
        {
            "model": "original_realized_scm",
            "outcome": "observed_realized_revenue",
            "uses_generator_expected_demand": False,
            "classification": "observed_outcome_model",
            "benchmark": "unconstrained_expected_revenue",
            "benchmark_alignment": "imperfect"
        },
        {
            "model": "expected_revenue_diagnostic",
            "outcome": "generator_expected_revenue",
            "uses_generator_expected_demand": True,
            "classification": "generator_assisted_diagnostic",
            "benchmark": "unconstrained_expected_revenue",
            "benchmark_alignment": "conceptually_aligned"
        },
        {
            "model": "independent_expected_scm",
            "outcome": "generator_expected_revenue",
            "uses_generator_expected_demand": True,
            "classification": "generator_assisted_diagnostic",
            "benchmark": "unconstrained_expected_revenue",
            "benchmark_alignment": "conceptually_aligned"
        }
    ])


# --------------------------------------------------
# 2. MULTIPLE PLACEBO WINDOWS
# --------------------------------------------------

def placebo_diagnostics(panel):

    window = int(cfg.SCM["placebo_time_post_days"])
    baseline = int(cfg.SCM["placebo_time_intervention_day"])

    step = max(1, window // 2)

    placebo_days = [
        baseline - 2 * step,
        baseline - step,
        baseline
    ]

    records = []

    data = panel.loc[
        panel["marketplace"].eq(MARKETPLACE),
        [
            "category",
            "product_id",
            "day_number",
            "treatment_group",
            "revenue"
        ]
    ].copy()

    for category, group in data.groupby("category"):

        treated = group[
            group["treatment_group"].eq("treated")
        ]

        controls = group[
            group["treatment_group"].eq("control")
        ]

        ids = sorted(controls["product_id"].unique())

        if len(ids) < 3:
            raise ValueError("Insufficient control donors.")

        treated_daily = (
            treated.groupby("day_number")["revenue"]
            .mean()
            .rename("treated")
        )

        donor_daily = controls.pivot(
            index="day_number",
            columns="product_id",
            values="revenue"
        )

        combined = treated_daily.to_frame().join(
            donor_daily,
            how="outer"
        ).sort_index()

        if combined.isna().any().any():
            raise ValueError("Incomplete placebo panel.")

        days = combined.index.to_numpy()

        y = combined["treated"].to_numpy(dtype=float)
        X = combined[ids].to_numpy(dtype=float)

        for day in placebo_days:

            if day <= 1 or day + window > INTERVENTION:
                raise ValueError("Invalid placebo window.")

            pre = days < day

            post = (
                (days >= day)
                & (days < day + window)
                & (days < INTERVENTION)
            )

            if post.sum() != window:
                raise ValueError("Incomplete evaluation window.")

            weights = optimize_weights(
                y[pre],
                X[pre]
            )

            gap = y - X @ weights

            pre_rmse = np.sqrt(
                np.mean(gap[pre] ** 2)
            )

            post_rmse = np.sqrt(
                np.mean(gap[post] ** 2)
            )

            post_mean = np.mean(gap[post])
            pre_mean = abs(np.mean(y[pre]))

            records.append({
                "category": category,
                "fake_intervention_day": day,
                "training_days": int(pre.sum()),
                "evaluation_days": int(post.sum()),
                "evaluation_end_day": int(days[post].max()),
                "active_donors": int(np.sum(weights > 1e-6)),
                "pre_rmse": pre_rmse,
                "placebo_rmse": post_rmse,
                "mean_placebo_gap": post_mean,
                "total_placebo_gap": np.sum(gap[post]),
                "placebo_to_pre_rmse_ratio": (
                    post_rmse / pre_rmse
                    if pre_rmse > 1e-10 else np.nan
                ),
                "normalized_mean_placebo_gap_pct": (
                    100 * post_mean / pre_mean
                    if pre_mean > 1e-10 else np.nan
                )
            })

    result = pd.DataFrame(records)

    assert not result.duplicated([
        "category",
        "fake_intervention_day"
    ]).any()

    assert (
        result["evaluation_end_day"] < INTERVENTION
    ).all()

    return result


# --------------------------------------------------
# 3. INVENTORY-CONSTRAINED EXPECTED SALES
# --------------------------------------------------

def expected_capped_sales(rate, inventory):

    rate = np.asarray(rate, dtype=float)
    inventory = np.asarray(inventory, dtype=float)

    if not np.isfinite(rate).all():
        raise ValueError("Invalid Poisson demand rate.")

    if not np.isfinite(inventory).all():
        raise ValueError("Invalid starting inventory.")

    if (rate < 0).any() or (inventory < 0).any():
        raise ValueError("Negative demand or inventory.")

    if not np.equal(inventory, np.floor(inventory)).all():
        raise ValueError("Inventory must be integer-valued.")

    result = (
        rate * poisson.cdf(inventory - 2, rate)
        + inventory * poisson.sf(inventory - 1, rate)
    )

    if not np.isfinite(result).all():
        raise ValueError("Invalid conditional expected sales.")

    if np.any(result < -1e-8):
        raise ValueError("Negative conditional expected sales.")

    if np.any(result > inventory + 1e-8):
        raise ValueError("Expected sales exceed inventory.")

    if np.any(result > rate + 1e-8):
        raise ValueError("Expected sales exceed expected demand.")

    return result


# --------------------------------------------------
# 4. GROUND-TRUTH COMPARABILITY
# --------------------------------------------------


def validate_daily_replenishment(panel, enabled):

    if enabled is not True:
        raise ValueError(
            "Conditional inventory benchmark requires daily "
            "replenishment. Independently evolving counterfactual "
            "inventory paths are required otherwise."
        )

    demand = panel["base_demand"].to_numpy(dtype=float)
    stock = panel["starting_inventory"].to_numpy(dtype=float)

    if not np.isfinite(demand).all():
        raise ValueError("Invalid baseline demand.")

    if not np.isfinite(stock).all():
        raise ValueError("Invalid observed starting inventory.")

    if (demand < 0).any() or (stock < 0).any():
        raise ValueError("Negative baseline demand or inventory.")

    target = np.maximum(
        cfg.SIMULATION["minimum_target_inventory"],
        (
            demand
            * cfg.SIMULATION["target_inventory_multiplier"]
        ).astype(int)
    )

    if not np.array_equal(stock, target):
        raise ValueError(
            "Observed starting inventory is inconsistent "
            "with daily replenishment targets."
        )

    return len(panel)


def ground_truth_diagnostics(panel, truth, scm):

    config = json.loads(
        (
            ROOT / "data_generation/generation_config.json"
        ).read_text(encoding="utf-8")
    )

    checked = validate_daily_replenishment(
        panel,
        config["demand_generation"]["replenishment_enabled"]
    )

    print(
        "Daily replenishment consistency:",
        checked,
        "records validated"
    )

    keys = ["date", "product_id", "marketplace"]

    actual = panel.loc[
        panel["marketplace"].eq(MARKETPLACE)
        & panel["treatment_group"].eq("treated")
        & panel["day_number"].ge(INTERVENTION)
    ].copy()

    expected = truth.loc[
        truth["marketplace"].eq(MARKETPLACE)
        & truth["effect_type"].eq("direct_effect")
    ].copy()

    merged = actual.merge(
        expected,
        on=keys,
        how="outer",
        validate="one_to_one",
        indicator=True
    )

    if not merged["_merge"].eq("both").all():
        raise ValueError("Incomplete ground-truth linkage.")

    if not merged["direct_treatment"].eq(1).all():
        raise ValueError("Invalid direct treatment records.")

    stock = merged["starting_inventory"]

    actual_sales = expected_capped_sales(
        merged["expected_demand_actual"],
        stock
    )

    no_intervention_sales = expected_capped_sales(
        merged["expected_demand_no_intervention"],
        stock
    )

    merged["conditional_expected_actual"] = (
        merged["selling_price"] * actual_sales
    )

    merged["conditional_expected_no_intervention"] = (
        merged["untreated_price"] * no_intervention_sales
    )

    merged["unconstrained_expected_gap"] = (
        merged["expected_revenue_actual"]
        - merged["expected_revenue_no_intervention"]
    )

    merged["conditional_inventory_gap"] = (
        merged["conditional_expected_actual"]
        - merged["conditional_expected_no_intervention"]
    )

    merged["actual_inventory_limited"] = (
        merged["demand"] > merged["starting_inventory"]
    )

    daily = merged.groupby(
        ["category", "date", "day_number"],
        as_index=False
    ).agg(
        treated_products=("product_id", "nunique"),
        observed_revenue=("revenue", "mean"),
        unconstrained_expected_gap=(
            "unconstrained_expected_gap", "mean"
        ),
        conditional_inventory_gap=(
            "conditional_inventory_gap", "mean"
        ),
        actual_stock_limitation_rate=(
            "actual_inventory_limited", "mean"
        )
    )

    post_scm = scm[
        scm["day_number"].ge(INTERVENTION)
    ][[
        "category",
        "date",
        "day_number",
        "revenue_gap"
    ]]

    daily = daily.merge(
        post_scm,
        on=["category", "date", "day_number"],
        how="outer",
        validate="one_to_one",
        indicator=True
    )

    if not daily["_merge"].eq("both").all():
        raise ValueError("SCM benchmark linkage incomplete.")

    daily = daily.drop(columns="_merge")

    daily["benchmark_difference"] = (
        daily["conditional_inventory_gap"]
        - daily["unconstrained_expected_gap"]
    )

    records = []

    groups = list(daily.groupby("category"))

    groups.append(("OVERALL", daily))

    for category, group in groups:

        observed_gap = group["revenue_gap"]

        unconstrained = group["unconstrained_expected_gap"]

        conditional = group["conditional_inventory_gap"]

        records.append({
            "category": category,
            "observations": len(group),
            "mean_realized_scm_gap": observed_gap.mean(),
            "mean_unconstrained_expected_gap": unconstrained.mean(),
            "mean_conditional_inventory_gap": conditional.mean(),
            "mean_benchmark_difference":
                group["benchmark_difference"].mean(),
            "mae_vs_unconstrained":
                (observed_gap - unconstrained).abs().mean(),
            "mae_vs_conditional_inventory":
                (observed_gap - conditional).abs().mean(),
            "mean_stock_limitation_rate":
                group["actual_stock_limitation_rate"].mean()
        })

    return daily, pd.DataFrame(records)


# --------------------------------------------------
# 5. EXECUTION
# --------------------------------------------------

def main():

    panel = pd.read_csv(
        RAW / "daily_marketplace_panel.csv"
    )

    truth = pd.read_csv(
        RAW / "ground_truth_effects.csv"
    )

    scm = pd.read_csv(
        PROCESSED / "scm_counterfactual_series.csv"
    )

    classification = classify_models()

    placebo = placebo_diagnostics(panel)

    daily, summary = ground_truth_diagnostics(
        panel,
        truth,
        scm
    )

    outputs = {
        "scm_model_classification.csv": classification,
        "scm_multiple_placebo_windows.csv": placebo,
        "scm_ground_truth_diagnostic_daily.csv": daily,
        "scm_ground_truth_diagnostic_summary.csv": summary
    }

    for name, data in outputs.items():

        if data.empty:
            raise ValueError(f"Empty output: {name}")

        if data.isna().any().any():
            raise ValueError(f"Missing output values: {name}")

        numeric = data.select_dtypes(include="number")

        if not np.isfinite(numeric.to_numpy()).all():
            raise ValueError(f"Non-finite values: {name}")

    OUTPUT.mkdir(parents=True, exist_ok=True)

    for name, data in outputs.items():

        data.to_csv(OUTPUT / name, index=False)

        print(name, ":", data.shape)

    print("\n========== PLACEBO DIAGNOSTICS ==========")
    print(placebo.round(4).to_string(index=False))

    print("\n========== GROUND-TRUTH DIAGNOSTICS ==========")
    print(summary.round(4).to_string(index=False))

    print("\nSCM METHODOLOGY DIAGNOSTICS COMPLETED.")


if __name__ == "__main__":
    main()
