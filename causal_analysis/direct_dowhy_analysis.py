"""Graph-based direct pricing effect assessment using DoWhy."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm
import networkx as nx

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

from dowhy import CausalModel


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from dml.dml_att_model import load_data, OUTCOMES

from causal_analysis.spillover_dowhy_analysis import (
    prepare_data,
    build_graph,
    SEED,
    REFUTATION_RUNS
)

OUTPUT = ROOT / "reports/direct_dowhy_diagnostics"


def require(condition, message):

    if not condition:

        raise ValueError(message)


def prepare_direct_data(products, outcome):

    baseline = {

        "revenue_change": "pre_avg_revenue",

        "units_sold_change": "pre_avg_units_sold"

    }

    require(
        outcome in baseline,
        "Unsupported outcome."
    )

    selected = products[[
        "category",
        "treatment",
        "base_price",
        "base_demand",
        baseline[outcome],
        outcome
    ]].copy()

    selected = selected.rename(columns={
        "treatment": "assigned",
        baseline[outcome]: "pre_mean",
        outcome: "change"
    })

    return prepare_data(selected)


def identify_and_estimate(products, outcome):

    data, covariates, mapping = prepare_direct_data(
        products, outcome
    )

    graph = build_graph(covariates)

    latent_graph = build_graph(
        covariates, latent=True
    )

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

    require(
        identified.estimands.get("backdoor") is not None,
        "No identified backdoor estimand."
    )

    adjustment_set = sorted(
        identified.get_adjustment_set()
    )

    require(
        set(covariates).issubset(adjustment_set),
        "Expected confounders missing."
    )

    require(
        set(adjustment_set).issubset(
            set(covariates) | {"pre_mean"}
        ),
        "Unexpected adjustment variables."
    )

    estimate = model.estimate_effect(
        identified,
        method_name="backdoor.linear_regression",
        control_value=0,
        treatment_value=1,
        target_units="ate",
        effect_modifiers=[]
    )

    value = float(
        np.asarray(estimate.value).item()
    )

    # Independently reconstruct the same additive model.

    X = sm.add_constant(
        data[["assigned"] + adjustment_set],
        has_constant="add"
    )

    require(
        np.linalg.matrix_rank(X) == X.shape[1],
        "Rank-deficient direct regression."
    )

    regression = sm.OLS(
        data["change"], X
    ).fit()

    independent = float(
        regression.params["assigned"]
    )

    np.testing.assert_allclose(
        value,
        independent,
        rtol=1e-8,
        atol=1e-6
    )

    # Adding an irrelevant random covariate assesses
    # numerical stability, not unconfoundedness.

    refutation = model.refute_estimate(
        identified,
        estimate,
        method_name="random_common_cause",
        num_simulations=REFUTATION_RUNS,
        random_state=SEED,
        n_jobs=1
    )

    refuted = float(
        np.asarray(refutation.new_effect).item()
    )

    # Assess identification under an alternative graph
    # containing an unobserved common cause.

    latent_model = CausalModel(
        data=data,
        treatment="assigned",
        outcome="change",
        graph=latent_graph,
        proceed_when_unidentifiable=False
    )

    latent_estimand = latent_model.identify_effect(
        proceed_when_unidentifiable=False
    )

    latent_identified = (
        latent_estimand.estimands.get("backdoor")
        is not None
    )

    require(
        not latent_identified,
        "Unexpected latent-graph backdoor identification."
    )

    require(
        np.isfinite([
            value,
            independent,
            refuted
        ]).all(),
        "Invalid direct DoWhy results."
    )

    result = {
        "marketplace": "Flipkart",
        "outcome": outcome,
        "products": len(data),
        "treated_products": int(data["assigned"].sum()),
        "identified_under_specified_graph": True,
        "adjustment_set": ", ".join(adjustment_set),
        "category_indicator_mapping": str(mapping),
        "target_units_requested": "ate",
        "dowhy_estimated_effect": value,
        "independent_ols_effect": independent,
        "ols_reconstruction_difference": abs(
            value - independent
        ),
        "random_common_cause_effect": refuted,
        "random_common_cause_difference": abs(
            refuted - value
        ),
        "refutation_simulations": REFUTATION_RUNS,
        "latent_backdoor_identified": latent_identified,
        "interpretation": (
            "conditional_model_based_additive_effect"
        )
    }

    return result, graph, latent_graph, mapping


def draw_graph(graph, mapping, destination):

    edges = []

    body = graph.split("{", 1)[1].rsplit("}", 1)[0]

    for edge in body.split(";"):

        if "->" in edge:

            source, target = edge.split("->")

            edges.append(
                (source.strip(), target.strip())
            )

    G = nx.DiGraph(edges)

    require(
        nx.is_directed_acyclic_graph(G),
        "Graph is not acyclic."
    )

    baseline = [
        node for node in G.nodes
        if node not in {
            "assigned", "pre_mean", "change"
        }
    ]

    positions = {

        node: (i * 2.8, 3)

        for i, node in enumerate(baseline)

    }

    center = (len(baseline) - 1) * 1.4

    positions["assigned"] = (center - 2.5, 1.5)

    positions["pre_mean"] = (center + 2.5, 1.5)

    positions["change"] = (center, 0)

    labels = {
        "base_price": "Base price",
        "base_demand": "Base demand",
        "assigned": "Pricing\nassignment",
        "pre_mean": "Pre-treatment\noutcome",
        "change": "Outcome\nchange"
    }

    for category, node in mapping.items():

        labels[node] = category.replace(" & ", "\n& ")

    fig, ax = plt.subplots(figsize=(18, 6))

    nx.draw_networkx_edges(
        G,
        positions,
        ax=ax,
        arrows=True,
        arrowsize=15,
        node_size=2800,
        alpha=0.65
    )

    nx.draw_networkx_nodes(
        G,
        positions,
        nodelist=baseline,
        node_color="#dbeafe",
        node_size=3000,
        ax=ax
    )

    nx.draw_networkx_nodes(
        G,
        positions,
        nodelist=["assigned", "pre_mean", "change"],
        node_color=["#fbbf24", "#cbd5e1", "#86efac"],
        node_size=3000,
        ax=ax
    )

    nx.draw_networkx_labels(
        G,
        positions,
        labels=labels,
        font_size=9,
        ax=ax
    )

    ax.set_title(
        "Assumed direct-effect causal DAG",
        fontsize=17
    )

    ax.text(
        0.5,
        -0.04,
        "Reduced-form graph for product-level outcome "
        "changes; identification remains assumption-dependent.",
        transform=ax.transAxes,
        ha="center",
        fontsize=10
    )

    ax.axis("off")

    fig.tight_layout()

    fig.savefig(
        destination,
        dpi=180,
        bbox_inches="tight"
    )

    plt.close(fig)


def main():

    products = load_data()

    records = []

    graph_text = None

    latent_text = None

    category_mapping = None

    for outcome in OUTCOMES:

        print("\nIdentifying direct effect:", outcome)

        result, graph, latent, mapping = (
            identify_and_estimate(products, outcome)
        )

        records.append(result)

        if graph_text is None:

            graph_text = graph

            latent_text = latent

            category_mapping = mapping

        else:

            require(
                graph == graph_text,
                "Inconsistent direct graph."
            )

    results = pd.DataFrame(records)

    require(
        len(results) == 2,
        "Unexpected number of direct results."
    )

    require(
        not results.isna().any().any(),
        "Missing direct DoWhy results."
    )

    OUTPUT.mkdir(parents=True, exist_ok=True)

    results.to_csv(
        OUTPUT / "direct_dowhy_identification.csv",
        index=False
    )

    (OUTPUT / "direct_assumed_dag.dot").write_text(
        graph_text,
        encoding="utf-8"
    )

    (OUTPUT / "direct_latent_dag.dot").write_text(
        latent_text,
        encoding="utf-8"
    )

    draw_graph(
        graph_text,
        category_mapping,
        OUTPUT / "direct_assumed_dag.png"
    )

    print("\n" + "=" * 70)

    print("DIRECT DOWHY IDENTIFICATION RESULTS")

    print("=" * 70)

    print(results[[
        "marketplace",
        "outcome",
        "dowhy_estimated_effect",
        "independent_ols_effect",
        "random_common_cause_effect",
        "latent_backdoor_identified"
    ]].round(6).to_string(index=False))

    print("\nDirect outcome assessments: 2/2")

    print("Independent OLS reconstruction: PASS")

    print("Latent common-cause scenario: ASSESSED")

    print("Causal DAG visualization: GENERATED")

    print("Existing spillover implementation: UNCHANGED")


if __name__ == "__main__":

    main()

