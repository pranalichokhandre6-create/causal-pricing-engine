from pathlib import Path
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm

from dowhy import CausalModel

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from evaluation.spillover_effect_analysis import (
    load_configuration,
    validate_exposure,
    product_changes,
    OUTCOMES
)

OUTPUT = ROOT / "reports/spillover_diagnostics"

RAW = ROOT / "data/raw"

SEED = 42

REFUTATION_RUNS = 30


def prepare_data(products):

    categories = pd.get_dummies(
        products["category"],
        prefix="category",
        drop_first=True,
        dtype=float
    )

    categories.columns = [
        "category_indicator_" + str(i)
        for i in range(categories.shape[1])
    ]

    category_mapping = {
        name: column
        for name, column in zip(
            sorted(products["category"].unique())[1:],
            categories.columns
        )
    }

    data = products[[
        "assigned",
        "change",
        "base_price",
        "base_demand",
        "pre_mean"
    ]].copy()

    baseline = [
        "base_price",
        "base_demand",
        "pre_mean"
    ]

    for column in baseline:

        scale = data[column].std(ddof=0)

        if not np.isfinite(scale) or scale <= 0:
            raise ValueError("Invalid covariate scale.")

        data[column] = (
            data[column] - data[column].mean()
        ) / scale

    data = pd.concat(
        [
            data.reset_index(drop=True),
            categories.reset_index(drop=True)
        ],
        axis=1
    )

    adjustment_candidates = (
        ["base_price", "base_demand"]
        + categories.columns.tolist()
    )

    return data, adjustment_candidates, category_mapping


def build_graph(covariates, latent=False):

    edges = ["assigned -> change"]

    for variable in covariates:

        edges.extend([
            f"{variable} -> assigned",
            f"{variable} -> pre_mean",
            f"{variable} -> change"
        ])

    edges.append("pre_mean -> change")

    if latent:

        edges.extend([
            "latent_common_cause -> assigned",
            "latent_common_cause -> change"
        ])

    return (
        "digraph { "
        + "; ".join(edges)
        + "; }"
    )


def identify_and_estimate(products):

    data, covariates, mapping = prepare_data(products)

    graph = build_graph(covariates)

    model = CausalModel(
        data=data,
        treatment="assigned",
        outcome="change",
        graph=graph,
        proceed_when_unidentifiable=False
    )

    identified = model.identify_effect(
        proceed_when_unidentifiable=False
    )

    if identified.estimands.get("backdoor") is None:
        raise ValueError(
            "Backdoor estimand unavailable under the specified graph."
        )

    estimate = model.estimate_effect(
        identified,
        method_name="backdoor.linear_regression",
        control_value=0,
        treatment_value=1,
        target_units="att",
        effect_modifiers=[]
    )

    value = float(
        np.asarray(estimate.value).item()
    )

    adjustment_set = sorted(
        identified.get_adjustment_set()
    )

    if not set(covariates).issubset(adjustment_set):

        raise ValueError(
            "Required baseline adjustment variables missing."
        )

    # Independent reconstruction of the same additive
    # regression design used for DoWhy estimation.

    X = sm.add_constant(
        data[["assigned"] + adjustment_set],
        has_constant="add"
    )

    if np.linalg.matrix_rank(X) != X.shape[1]:
        raise ValueError("Rank-deficient identified design.")

    independent = sm.OLS(
        data["change"],
        X
    ).fit()

    reconstructed = float(
        independent.params["assigned"]
    )

    np.testing.assert_allclose(
        value,
        reconstructed,
        rtol=1e-8,
        atol=1e-6
    )

    # A random irrelevant covariate is a stability check.
    # It is not a test establishing unconfoundedness.

    refutation = model.refute_estimate(
        identified,
        estimate,
        method_name="random_common_cause",
        num_simulations=REFUTATION_RUNS,
        random_state=SEED,
        n_jobs=1
    )

    refuted_effect = float(
        np.asarray(refutation.new_effect).item()
    )

    if not np.isfinite([value, refuted_effect]).all():
        raise ValueError("Invalid DoWhy output.")

    # Alternative graph with an unobserved common cause.

    latent_model = CausalModel(
        data=data,
        treatment="assigned",
        outcome="change",
        graph=build_graph(covariates, latent=True),
        proceed_when_unidentifiable=False
    )

    latent_estimand = latent_model.identify_effect(
        proceed_when_unidentifiable=False
    )

    latent_backdoor_available = (
        latent_estimand.estimands.get("backdoor")
        is not None
    )

    if latent_backdoor_available:

        raise ValueError(
            "Unexpected backdoor identification under "
            "unobserved common-cause scenario."
        )

    return {
        "products": len(data),
        "treated_products": int(data["assigned"].sum()),
        "identified_under_specified_graph": True,
        "adjustment_set": ", ".join(adjustment_set),
        "category_indicator_mapping": str(mapping),
        "target_units_requested": "att",
        "dowhy_estimated_effect": value,
        "independent_ols_effect": reconstructed,
        "ols_reconstruction_difference":
            abs(value - reconstructed),
        "random_common_cause_effect": refuted_effect,
        "random_common_cause_difference":
            abs(refuted_effect - value),
        "refutation_simulations": REFUTATION_RUNS,
        "latent_backdoor_identified":
            latent_backdoor_available,
        "interpretation":
            "conditional_model_based_additive_effect"
    }, graph


def main():

    config = load_configuration()

    panel = pd.read_csv(
        RAW / "daily_marketplace_panel.csv"
    )

    validate_exposure(panel, config)

    marketplaces = config[
        "spillover"
    ]["affected_marketplaces"]

    records = []

    graph_text = None

    for marketplace in marketplaces:

        for outcome in OUTCOMES:

            print(
                "\nIdentifying:",
                marketplace,
                outcome,
                flush=True
            )

            products = product_changes(
                panel,
                marketplace,
                outcome
            )

            result, graph = identify_and_estimate(
                products
            )

            records.append({
                "marketplace": marketplace,
                "outcome": outcome,
                **result
            })

            if graph_text is None:
                graph_text = graph

    results = pd.DataFrame(records)

    if len(results) != len(marketplaces) * len(OUTCOMES):
        raise ValueError("Incomplete DoWhy output.")

    if results.isna().any().any():
        raise ValueError("Missing DoWhy results.")

    OUTPUT.mkdir(parents=True, exist_ok=True)

    results.to_csv(
        OUTPUT / "spillover_dowhy_identification.csv",
        index=False
    )

    (OUTPUT / "spillover_assumed_dag.dot").write_text(
        graph_text,
        encoding="utf-8"
    )

    print("\n========== DOWHY IDENTIFICATION SUMMARY ==========")

    print(
        results[[
            "marketplace",
            "outcome",
            "dowhy_estimated_effect",
            "independent_ols_effect",
            "random_common_cause_effect",
            "random_common_cause_difference",
            "latent_backdoor_identified"
        ]].round(6).to_string(index=False)
    )

    print("\nFormal model assessments:", len(results))

    print("Independent regression reconstruction: PASS")

    print("Unobserved common-cause scenario: assessed")

    print("DOWHY SPILLOVER ASSESSMENT COMPLETED.")


if __name__ == "__main__":
    main()
