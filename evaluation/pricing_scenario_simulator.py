
"""Assumption-based counterfactual pricing scenario simulation."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import poisson

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from project_config import load_config


KEYS = ["date", "product_id", "marketplace"]

METRICS = [
    "baseline_expected_demand",
    "scenario_expected_demand",
    "baseline_expected_units_sold",
    "scenario_expected_units_sold",
    "baseline_expected_revenue",
    "scenario_expected_revenue",
    "baseline_unconstrained_revenue",
    "scenario_unconstrained_revenue",
    "observed_original_scenario_revenue"
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_inputs(root=ROOT):

    root = Path(root)

    config = load_config(root)

    demand_config = config["demand_generation"]

    require(
        demand_config["distribution"] == "poisson"
        and demand_config["inventory_constraint"]
        and demand_config["replenishment_enabled"],
        "Scenario engine requires Poisson demand and daily replenishment."
    )

    panel = pd.read_csv(
        root / "data/raw/daily_marketplace_panel.csv"
    )

    truth = pd.read_csv(
        root / "data/raw/ground_truth_effects.csv"
    )

    required_panel = {
        *KEYS, "day_number", "category", "treatment_group",
        "untreated_price", "selling_price", "starting_inventory",
        "base_demand", "post_treatment", "direct_treatment",
        "spillover_treatment", "expected_demand", "revenue"
    }

    required_truth = {
        *KEYS,
        "expected_demand_no_intervention",
        "expected_demand_actual"
    }

    require(
        required_panel.issubset(panel.columns),
        "Missing required panel columns."
    )

    require(
        required_truth.issubset(truth.columns),
        "Missing required benchmark columns."
    )

    expected_rows = config["dataset"]["expected_observations"]

    require(
        len(panel) == len(truth) == expected_rows,
        "Invalid input row counts."
    )

    for frame in (panel, truth):

        require(
            not frame[KEYS].isna().any().any()
            and not frame.duplicated(KEYS).any(),
            "Invalid product-marketplace-date keys."
        )

    require(
        set(panel["marketplace"]) == set(config["marketplaces"]),
        "Invalid marketplace inventory."
    )

    require(
        set(panel["category"]) == set(config["categories"]),
        "Invalid product categories."
    )

    require(
        panel["product_id"].nunique()
        == config["dataset"]["number_of_products"],
        "Invalid product count."
    )

    require(
        panel.groupby("product_id")["treatment_group"]
        .nunique().eq(1).all(),
        "Inconsistent product treatment assignment."
    )

    require(
        set(panel["treatment_group"]) == {"treated", "control"},
        "Invalid treatment labels."
    )

    data = panel.merge(
        truth[KEYS + [
            "expected_demand_no_intervention",
            "expected_demand_actual"
        ]],
        on=KEYS,
        how="left",
        validate="one_to_one"
    )

    numeric = [
        "untreated_price", "selling_price",
        "starting_inventory", "base_demand",
        "expected_demand_no_intervention",
        "expected_demand_actual", "expected_demand",
        "revenue", "day_number",
        "post_treatment", "direct_treatment",
        "spillover_treatment"
    ]

    require(
        np.isfinite(data[numeric].to_numpy(dtype=float)).all(),
        "Non-finite numerical inputs or missing benchmark matches."
    )

    require(
        (data[["untreated_price", "selling_price", "base_demand"]] > 0)
        .all().all(),
        "Non-positive price or base demand."
    )

    require(
        (data[[
            "expected_demand_no_intervention",
            "expected_demand_actual",
            "starting_inventory", "revenue"
        ]] >= 0).all().all(),
        "Negative demand, inventory or revenue."
    )

    require(
        np.equal(
            data["starting_inventory"],
            np.floor(data["starting_inventory"])
        ).all(),
        "Inventory must contain integer quantities."
    )

    cfg = config["simulation_parameters"]

    target_inventory = np.maximum(
        cfg["minimum_target_inventory"],
        np.floor(
            data["base_demand"] * cfg["target_inventory_multiplier"]
        )
    )

    require(
        np.array_equal(
            data["starting_inventory"].to_numpy(),
            target_inventory.to_numpy()
        ),
        "Daily replenishment inventory mismatch."
    )

    dates = pd.to_datetime(data["date"], errors="raise")

    expected_day = (
        dates - pd.Timestamp(config["dataset"]["start_date"])
    ).dt.days + 1

    require(
        data["day_number"].eq(expected_day).all()
        and expected_day.between(
            1, config["dataset"]["number_of_days"]
        ).all(),
        "Invalid date and day-number mapping."
    )

    treatment = config["treatment"]

    treated = data["treatment_group"].eq("treated")

    post = data["day_number"].ge(treatment["intervention_day"])

    direct = (
        treated & post
        & data["marketplace"].eq(treatment["treatment_marketplace"])
    )

    spillover = (
        treated & post
        & config["spillover"]["enabled"]
        & data["marketplace"].isin(
            config["spillover"]["affected_marketplaces"]
        )
    )

    for column, expected in [
        ("post_treatment", post),
        ("direct_treatment", direct),
        ("spillover_treatment", spillover)
    ]:

        require(
            data[column].eq(expected.astype(int)).all(),
            f"Invalid exposure indicator: {column}"
        )

    require(
        np.allclose(
            data["expected_demand"],
            data["expected_demand_actual"],
            rtol=0,
            atol=1e-8
        ),
        "Panel and ground-truth demand mismatch."
    )

    # Scope: the originally assigned product cohort.
    data = data.loc[treated].copy()

    expected_treated = treatment["total_treated_products"]

    require(
        data["product_id"].nunique() == expected_treated,
        "Invalid treated product inventory."
    )

    require(
        len(data) == (
            expected_treated
            * config["dataset"]["number_of_days"]
            * len(config["marketplaces"])
        ),
        "Incomplete scenario cohort."
    )

    require(
        data.groupby("category")["product_id"].nunique().eq(
            treatment["treated_products_per_category"]
        ).all(),
        "Invalid category treatment allocation."
    )

    return data.reset_index(drop=True), config


def expected_capped_sales(demand, inventory):
    """Expected value of min(Poisson(demand), inventory)."""

    demand = np.asarray(demand, dtype=float)
    inventory = np.asarray(inventory, dtype=float)

    require(
        demand.shape == inventory.shape,
        "Demand and inventory shapes differ."
    )

    require(
        np.isfinite(demand).all()
        and np.isfinite(inventory).all()
        and (demand >= 0).all()
        and (inventory >= 0).all()
        and (inventory == np.floor(inventory)).all(),
        "Invalid demand or inventory."
    )

    result = (
        demand * poisson.cdf(inventory - 2, demand)
        + inventory * poisson.sf(inventory - 1, demand)
    )

    result = np.where(inventory == 0, 0.0, result)

    return np.minimum(
        np.maximum(result, 0.0),
        np.minimum(demand, inventory)
    )


def simulate(
    data,
    config,
    discount_pct,
    elasticity,
    spillover_pct
):
    """Simulate alternative pricing on the same assigned cohort."""

    parameters = np.asarray(
        [discount_pct, elasticity, spillover_pct],
        dtype=float
    )

    require(
        np.isfinite(parameters).all(),
        "Scenario parameters must be finite."
    )

    discount_pct, elasticity, spillover_pct = parameters

    require(
        0 <= discount_pct <= 30,
        "Price reduction must be between 0 and 30 percent."
    )

    require(
        0 <= elasticity <= 3,
        "Elasticity must be between 0 and 3."
    )

    require(
        0 <= spillover_pct <= 30,
        "Spillover reduction must be between 0 and 30 percent."
    )

    require(
        discount_pct > 0 or spillover_pct == 0,
        "A zero-discount scenario cannot have pricing-induced spillover."
    )

    require(
        config["spillover"]["enabled"] or spillover_pct == 0,
        "Spillover is disabled in the research configuration."
    )

    result = data[[
        "date", "day_number", "product_id", "category",
        "marketplace", "post_treatment"
    ]].copy()

    direct = data["direct_treatment"].eq(1).to_numpy()
    spillover = data["spillover_treatment"].eq(1).to_numpy()

    baseline_price = data["untreated_price"].to_numpy(dtype=float)

    baseline_demand = data[
        "expected_demand_no_intervention"
    ].to_numpy(dtype=float)

    inventory = data["starting_inventory"].to_numpy(dtype=float)

    price_ratio = 1 - discount_pct / 100

    scenario_price = baseline_price.copy()

    scenario_price[direct] = np.round(
        baseline_price[direct] * price_ratio, 2
    )

    scenario_demand = baseline_demand.copy()

    scenario_demand[direct] *= price_ratio ** (-elasticity)

    scenario_demand[spillover] *= 1 - spillover_pct / 100

    scenario_demand = np.maximum(
        scenario_demand,
        config["simulation_parameters"]["minimum_expected_demand"]
    )

    baseline_units = expected_capped_sales(
        baseline_demand, inventory
    )

    scenario_units = expected_capped_sales(
        scenario_demand, inventory
    )

    result["baseline_price"] = baseline_price
    result["scenario_price"] = scenario_price
    result["starting_inventory"] = inventory

    result["baseline_expected_demand"] = baseline_demand
    result["scenario_expected_demand"] = scenario_demand

    result["baseline_expected_units_sold"] = baseline_units
    result["scenario_expected_units_sold"] = scenario_units

    result["baseline_expected_revenue"] = (
        baseline_price * baseline_units
    )

    result["scenario_expected_revenue"] = (
        scenario_price * scenario_units
    )

    result["baseline_unconstrained_revenue"] = (
        baseline_price * baseline_demand
    )

    result["scenario_unconstrained_revenue"] = (
        scenario_price * scenario_demand
    )

    result["observed_original_scenario_revenue"] = (
        data["revenue"].to_numpy(dtype=float)
    )

    result["discount_pct"] = discount_pct
    result["elasticity"] = elasticity
    result["spillover_pct"] = spillover_pct

    result["expected_revenue_change"] = (
        result["scenario_expected_revenue"]
        - result["baseline_expected_revenue"]
    )

    result["expected_units_sold_change"] = (
        result["scenario_expected_units_sold"]
        - result["baseline_expected_units_sold"]
    )

    return result


def aggregate_scenarios(result, group_columns):

    grouped = result.groupby(
        group_columns, observed=True, sort=True
    )

    summary = grouped[METRICS].sum().reset_index()

    summary["observations"] = grouped.size().to_numpy()

    summary["products"] = (
        grouped["product_id"].nunique().to_numpy()
    )

    summary["expected_revenue_change"] = (
        summary["scenario_expected_revenue"]
        - summary["baseline_expected_revenue"]
    )

    summary["expected_units_sold_change"] = (
        summary["scenario_expected_units_sold"]
        - summary["baseline_expected_units_sold"]
    )

    baseline = summary["baseline_expected_revenue"]

    summary["expected_revenue_change_pct"] = (
        100 * summary["expected_revenue_change"]
        / baseline.where(baseline > 0)
    )

    for parameter in [
        "discount_pct", "elasticity", "spillover_pct"
    ]:

        require(
            result[parameter].nunique() == 1,
            "Mixed simulation parameters cannot be aggregated."
        )

        summary[parameter] = result[parameter].iloc[0]

    return summary


def main():

    data, config = load_inputs()

    discount = config["treatment"]["price_reduction_pct"]

    elasticity = config["product_generation"]["price_elasticity"]

    spillover = (
        config["spillover"]["demand_reduction_pct"]
        if config["spillover"]["enabled"]
        else 0
    )

    result = simulate(
        data, config, discount, elasticity, spillover
    )

    # Validate reproduction of the configured demand scenario.
    np.testing.assert_allclose(
        result["scenario_expected_demand"],
        data["expected_demand_actual"],
        rtol=0,
        atol=0.0002
    )

    # Stored untreated prices are rounded before reconstruction.
    np.testing.assert_allclose(
        result["scenario_price"],
        data["selling_price"],
        rtol=0,
        atol=0.011
    )

    zero = simulate(data, config, 0, elasticity, 0)

    np.testing.assert_allclose(
        zero["baseline_expected_revenue"],
        zero["scenario_expected_revenue"],
        rtol=0,
        atol=1e-9
    )

    daily = aggregate_scenarios(
        result,
        ["date", "day_number", "category", "marketplace"]
    )

    post = result[result["post_treatment"].eq(1)]

    summary = aggregate_scenarios(
        post,
        ["category", "marketplace"]
    )

    output = ROOT / "reports/pricing_scenario_diagnostics"

    output.mkdir(parents=True, exist_ok=True)

    daily.to_csv(
        output / "pricing_scenario_daily.csv",
        index=False
    )

    summary.to_csv(
        output / "pricing_scenario_summary.csv",
        index=False
    )

    print("=" * 65)
    print("COUNTERFACTUAL PRICING SCENARIO SIMULATION")
    print("=" * 65)

    print("Assigned cohort observations:", len(result))
    print("Post-intervention observations:", len(post))
    print("Default price reduction:", discount)
    print("Assumed elasticity:", elasticity)
    print("Assumed spillover reduction:", spillover)

    print("Configured expected-demand reproduction: PASS")
    print("Configured price reconstruction: PASS")
    print("Zero-intervention identity: PASS")
    print("Daily scenario artifact:", daily.shape)
    print("Scenario summary artifact:", summary.shape)

    print("\nMARKETPLACE REVENUE IMPACT")

    marketplace = aggregate_scenarios(
        post, ["marketplace"]
    )

    print(marketplace[[
        "marketplace",
        "baseline_expected_revenue",
        "scenario_expected_revenue",
        "expected_revenue_change",
        "expected_revenue_change_pct"
    ]].round(4).to_string(index=False))

    print("\nRaw datasets modified: NO")
    print("Existing causal models modified: NO")
    print("Scenario interpretation: generator-informed simulation")
    print("PRICING SCENARIO SIMULATION COMPLETED.")


if __name__ == "__main__":
    main()
