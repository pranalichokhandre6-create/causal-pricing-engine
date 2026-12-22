from pathlib import Path
import sys
import json

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

import project_config as cfg

from evaluation.scm_methodology_diagnostics import (
    expected_capped_sales,
    validate_daily_replenishment
)

RAW = ROOT / "data/raw"

OUTPUT = ROOT / "reports/spillover_diagnostics"

INTERVENTION = cfg.INTERVENTION_DAY

OUTCOMES = [
    "demand",
    "units_sold",
    "revenue"
]

BASELINE_FEATURES = [
    "base_price",
    "base_demand"
]


def load_configuration():

    config = json.loads(
        (
            ROOT / "data_generation/generation_config.json"
        ).read_text(encoding="utf-8")
    )

    if not config["spillover"]["enabled"]:
        raise ValueError("Spillover simulation is disabled.")

    return config


def validate_exposure(panel, config):

    keys = [
        "product_id",
        "marketplace",
        "date"
    ]

    if panel.duplicated(keys).any():
        raise ValueError("Duplicate panel observations.")

    if not set(panel["treatment_group"]) == {
        "treated", "control"
    }:
        raise ValueError("Invalid treatment groups.")

    treated = panel["treatment_group"].eq("treated")

    post = panel["day_number"].ge(INTERVENTION)

    affected = panel["marketplace"].isin(
        config["spillover"]["affected_marketplaces"]
    )

    direct = (
        treated
        & post
        & panel["marketplace"].eq(
            config["treatment"]["treatment_marketplace"]
        )
    )

    spillover = treated & post & affected

    if not np.array_equal(
        direct.astype(int),
        panel["direct_treatment"]
    ):

        raise ValueError("Direct exposure mismatch.")

    if not np.array_equal(
        spillover.astype(int),
        panel["spillover_treatment"]
    ):

        raise ValueError("Spillover exposure mismatch.")

    if (direct & spillover).any():
        raise ValueError("Overlapping direct and spillover flags.")

    return panel.groupby(
        "marketplace", as_index=False
    ).agg(
        observations=("product_id", "size"),
        direct_observations=("direct_treatment", "sum"),
        spillover_observations=("spillover_treatment", "sum")
    )


def product_changes(panel, marketplace, outcome, placebo=False):

    columns = [
        "product_id",
        "category",
        "treatment_group",
        "base_price",
        "base_demand",
        "day_number",
        outcome
    ]

    data = panel.loc[
        panel["marketplace"].eq(marketplace),
        columns
    ].copy()

    if placebo:

        data = data[
            data["day_number"].lt(INTERVENTION)
        ].copy()

        split_day = (INTERVENTION - 1) // 2 + 1

    else:

        split_day = INTERVENTION

    data["period"] = np.where(
        data["day_number"].lt(split_day),
        "pre",
        "post"
    )

    keys = [
        "product_id",
        "category",
        "treatment_group",
        "base_price",
        "base_demand"
    ]

    grouped = (
        data.groupby(keys + ["period"])[outcome]
        .mean()
        .unstack("period")
        .reset_index()
    )

    if grouped[["pre", "post"]].isna().any().any():
        raise ValueError("Incomplete pre/post product data.")

    grouped["assigned"] = (
        grouped["treatment_group"].eq("treated")
    ).astype(int)

    grouped["pre_mean"] = grouped["pre"]

    grouped["change"] = (
        grouped["post"] - grouped["pre"]
    )

    grouped["marketplace"] = marketplace

    grouped["outcome"] = outcome

    return grouped


def estimate_change(data):

    treated = data[data["assigned"].eq(1)]

    controls = data[data["assigned"].eq(0)]

    if treated.empty or controls.empty:
        raise ValueError("Both assignment groups required.")

    unadjusted = (
        treated["change"].mean()
        - controls["change"].mean()
    )

    prepared = data.copy()

    for feature in BASELINE_FEATURES + ["pre_mean"]:

        scale = prepared[feature].std(ddof=0)

        if not np.isfinite(scale) or scale <= 0:
            raise ValueError("Invalid baseline covariate variance.")

        prepared[feature] = (
            prepared[feature] - prepared[feature].mean()
        ) / scale

    model = smf.ols(
        "change ~ assigned + base_price + base_demand "
        "+ pre_mean + C(category)",
        data=prepared
    )

    X = model.exog

    if np.linalg.matrix_rank(X) != X.shape[1]:
        raise ValueError("Rank-deficient regression design.")

    fitted = model.fit(cov_type="HC3")

    effect = float(fitted.params["assigned"])

    standard_error = float(fitted.bse["assigned"])

    interval = fitted.conf_int().loc["assigned"]

    values = [
        unadjusted,
        effect,
        standard_error,
        interval.iloc[0],
        interval.iloc[1]
    ]

    if not np.isfinite(values).all():
        raise ValueError("Invalid regression results.")

    return {
        "products": len(data),
        "treated_products": len(treated),
        "control_products": len(controls),
        "unadjusted_change_contrast": unadjusted,
        "adjusted_change_contrast": effect,
        "hc3_standard_error": standard_error,
        "exploratory_ci_lower": float(interval.iloc[0]),
        "exploratory_ci_upper": float(interval.iloc[1])
    }


def estimate_spillovers(panel, marketplaces):

    records = []

    product_records = []

    for marketplace in marketplaces:

        for outcome in OUTCOMES:

            current = product_changes(
                panel, marketplace, outcome
            )

            placebo = product_changes(
                panel, marketplace, outcome,
                placebo=True
            )

            estimate = estimate_change(current)

            placebo_estimate = estimate_change(placebo)

            records.append({
                "marketplace": marketplace,
                "outcome": outcome,
                **estimate,
                "pre_intervention_placebo_contrast":
                    placebo_estimate["adjusted_change_contrast"],
                "inference":
                    "exploratory_product_level_HC3"
            })

            product_records.append(current)

    return (
        pd.concat(product_records, ignore_index=True),
        pd.DataFrame(records)
    )


def benchmark_effects(panel, truth, config):

    validate_daily_replenishment(
        panel,
        config["demand_generation"]["replenishment_enabled"]
    )

    actual = panel[
        panel["spillover_treatment"].eq(1)
    ].copy()

    expected = truth[
        truth["effect_type"].eq("spillover_effect")
    ].copy()

    merged = actual.merge(
        expected,
        on=["product_id", "marketplace", "date"],
        how="outer",
        validate="one_to_one",
        indicator=True
    )

    if not merged["_merge"].eq("both").all():
        raise ValueError("Incomplete spillover benchmark linkage.")

    stock = merged["starting_inventory"]

    actual_sales = expected_capped_sales(
        merged["expected_demand_actual"],
        stock
    )

    no_intervention_sales = expected_capped_sales(
        merged["expected_demand_no_intervention"],
        stock
    )

    merged["benchmark_demand"] = (
        merged["expected_demand_actual"]
        - merged["expected_demand_no_intervention"]
    )

    merged["benchmark_units_sold"] = (
        actual_sales - no_intervention_sales
    )

    merged["benchmark_revenue"] = (
        merged["selling_price"] * actual_sales
        - merged["untreated_price"] * no_intervention_sales
    )

    records = []

    for marketplace, group in merged.groupby("marketplace"):

        for outcome in OUTCOMES:

            product_means = group.groupby("product_id")[
                "benchmark_" + outcome
            ].mean()

            records.append({
                "marketplace": marketplace,
                "outcome": outcome,
                "treated_products": len(product_means),
                "benchmark_observations": len(group),
                "expected_ground_truth_effect":
                    product_means.mean(),
                "benchmark_type": (
                    "generator_expected_demand"
                    if outcome == "demand"
                    else "conditional_inventory_expected"
                )
            })

    return pd.DataFrame(records)


def main():

    config = load_configuration()

    panel = pd.read_csv(
        RAW / "daily_marketplace_panel.csv"
    )

    exposure = validate_exposure(
        panel, config
    )

    marketplaces = config[
        "spillover"
    ]["affected_marketplaces"]

    # Estimation uses simulated observed panel data only.

    product_data, estimates = estimate_spillovers(
        panel,
        marketplaces
    )

    # Generator ground truth is loaded after estimation.

    truth = pd.read_csv(
        RAW / "ground_truth_effects.csv"
    )

    benchmarks = benchmark_effects(
        panel, truth, config
    )

    comparison = estimates.merge(
        benchmarks.drop(columns="treated_products"),
        on=["marketplace", "outcome"],
        validate="one_to_one"
    )

    if len(comparison) != len(estimates):
        raise ValueError("Incomplete benchmark comparison.")

    comparison["signed_benchmark_difference"] = (
        comparison["adjusted_change_contrast"]
        - comparison["expected_ground_truth_effect"]
    )

    comparison["absolute_benchmark_difference"] = (
        comparison["signed_benchmark_difference"].abs()
    )

    files = {
        "spillover_exposure_validation.csv": exposure,
        "spillover_product_level_changes.csv": product_data,
        "spillover_effect_estimates.csv": estimates,
        "spillover_expected_benchmarks.csv": benchmarks,
        "spillover_benchmark_comparison.csv": comparison
    }

    for name, data in files.items():

        if data.empty or data.isna().any().any():
            raise ValueError(f"Invalid output: {name}")

        numeric = data.select_dtypes(include="number")

        if not np.isfinite(numeric.to_numpy()).all():
            raise ValueError(f"Non-finite output: {name}")

    OUTPUT.mkdir(parents=True, exist_ok=True)

    for name, data in files.items():

        data.to_csv(
            OUTPUT / name,
            index=False
        )

        print(name, ":", data.shape)

    print("\n========== SPILLOVER EFFECT ESTIMATES ==========")

    print(estimates.round(6).to_string(index=False))

    print("\n========== BENCHMARK COMPARISON ==========")

    print(
        comparison[[
            "marketplace",
            "outcome",
            "adjusted_change_contrast",
            "expected_ground_truth_effect",
            "absolute_benchmark_difference",
            "pre_intervention_placebo_contrast"
        ]].round(6).to_string(index=False)
    )

    print("\nSPILLOVER EFFECT ANALYSIS COMPLETED.")


if __name__ == "__main__":
    main()
