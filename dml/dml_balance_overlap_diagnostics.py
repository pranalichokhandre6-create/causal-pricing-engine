from pathlib import Path

import numpy as np
import pandas as pd

from scipy.optimize import linprog, minimize

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data/processed"
OUTPUT = ROOT / "reports/dml_balance_diagnostics"

FEATURES = [
    "base_price",
    "base_demand",
    "pre_avg_price",
    "pre_avg_units_sold",
    "pre_avg_revenue"
]

OUTCOMES = [
    "revenue_change",
    "units_sold_change"
]

BALANCE_TARGET = 0.1


def normalize(weights):

    weights = np.asarray(weights, dtype=float)

    if (
        not np.isfinite(weights).all()
        or (weights < 0).any()
        or weights.sum() <= 0
    ):
        raise ValueError("Invalid weights.")

    return weights / weights.sum()


def effective_sample_size(weights):

    w = normalize(weights)

    return 1 / np.sum(w ** 2)


def load_data():

    data = pd.read_csv(
        PROCESSED / "dml_product_level_data.csv"
    )

    diagnostics = pd.read_csv(
        PROCESSED / "dml_att_diagnostics.csv"
    )

    columns = [
        "product_id",
        "treatment",
        "propensity_score",
        "propensity_clipped",
        "control_weight"
    ]

    revenue = diagnostics[
        diagnostics["outcome"].eq("revenue_change")
    ][columns].sort_values("product_id").reset_index(drop=True)

    units = diagnostics[
        diagnostics["outcome"].eq("units_sold_change")
    ][columns].sort_values("product_id").reset_index(drop=True)

    pd.testing.assert_frame_equal(revenue, units)

    merged = data.merge(
        revenue,
        on=["product_id", "treatment"],
        how="outer",
        validate="one_to_one",
        indicator=True
    )

    if not merged["_merge"].eq("both").all():
        raise ValueError("Incomplete ATT diagnostic linkage.")

    merged = merged.drop(columns="_merge")

    if not set(merged["treatment"]) == {0, 1}:
        raise ValueError("Both treatment groups are required.")

    required = FEATURES + OUTCOMES + [
        "propensity_score",
        "propensity_clipped",
        "control_weight"
    ]

    if not np.isfinite(
        merged[required].to_numpy(dtype=float)
    ).all():
        raise ValueError("Non-finite input values.")

    for column in [
        "propensity_score",
        "propensity_clipped"
    ]:

        if not merged[column].between(
            0, 1, inclusive="neither"
        ).all():

            raise ValueError("Invalid propensity scores.")

    return merged


def common_support(data):

    treated = data[data["treatment"].eq(1)]
    controls = data[data["treatment"].eq(0)]

    lower = max(
        treated["propensity_score"].min(),
        controls["propensity_score"].min()
    )

    upper = min(
        treated["propensity_score"].max(),
        controls["propensity_score"].max()
    )

    if lower > upper:
        raise ValueError("No empirical common support.")

    return lower, upper


def design_matrix(data, categories):

    numeric = data[FEATURES].to_numpy(dtype=float)

    indicators = np.column_stack([
        data["category"].eq(category).to_numpy(dtype=float)
        for category in categories
    ])

    return np.column_stack([numeric, indicators])


def balance_weights(treated, controls, scale, categories):

    X = design_matrix(controls, categories)
    T = design_matrix(treated, categories)

    target = T.mean(axis=0)

    standardized = ((X - target) / scale).T

    n_numeric = len(FEATURES)

    continuous = standardized[:n_numeric]

    category = standardized[n_numeric:]

    n = len(controls)

    # Category balance is exact.
    # The final category equation is redundant with sum(w)=1.

    A_eq = np.vstack([
        np.ones(n),
        category[:-1]
    ])

    b_eq = np.concatenate([
        [1.0],
        np.zeros(len(categories) - 1)
    ])

    A_ub = np.vstack([
        continuous,
        -continuous
    ])

    b_ub = np.full(
        2 * n_numeric,
        BALANCE_TARGET
    )

    feasible = linprog(
        np.zeros(n),
        A_ub=A_ub,
        b_ub=b_ub,
        A_eq=A_eq,
        b_eq=b_eq,
        bounds=(0, 1),
        method="highs"
    )

    if not feasible.success:

        status = (
            "infeasible"
            if feasible.status == 2
            else "feasibility_solver_failed"
        )

        return None, status

    uniform = np.full(n, 1 / n)

    result = minimize(
        lambda w: np.sum((w - uniform) ** 2),
        feasible.x,
        jac=lambda w: 2 * (w - uniform),
        method="SLSQP",
        bounds=[(0, 1)] * n,
        constraints=[
            {
                "type": "eq",
                "fun": lambda w: A_eq @ w - b_eq,
                "jac": lambda w: A_eq
            },
            {
                "type": "ineq",
                "fun": lambda w: b_ub - A_ub @ w,
                "jac": lambda w: -A_ub
            }
        ],
        options={
            "maxiter": 2000,
            "ftol": 1e-12
        }
    )

    if not result.success:
        return None, "optimization_failed"

    weights = normalize(np.maximum(result.x, 0))

    smd = standardized @ weights

    if (
        np.max(np.abs(smd[:n_numeric])) > BALANCE_TARGET + 1e-6
        or np.max(np.abs(smd[n_numeric:])) > 1e-6
    ):
        return None, "balance_validation_failed"

    return weights, "success"


def analyse(data):

    lower, upper = common_support(data)

    data = data.copy()

    data["within_att_common_support"] = (
        data["propensity_score"].between(lower, upper)
    )

    categories = sorted(data["category"].unique())

    names = FEATURES + [
        "category:" + str(category)
        for category in categories
    ]

    full_t = design_matrix(
        data[data["treatment"].eq(1)], categories
    )

    full_c = design_matrix(
        data[data["treatment"].eq(0)], categories
    )

    # The same unweighted full-sample SD denominator
    # is used across all designs.

    scale = np.sqrt(
        (
            np.var(full_t, axis=0, ddof=1)
            + np.var(full_c, axis=0, ddof=1)
        ) / 2
    )

    if (scale <= 0).any():
        raise ValueError("Zero-variance balance feature.")

    samples = {
        "full_sample": data,
        "att_common_support": data[
            data["within_att_common_support"]
        ]
    }

    balance_records = []
    summary_records = []
    weight_records = []
    contrast_records = []

    for sample_name, sample in samples.items():

        treated = sample[sample["treatment"].eq(1)]
        controls = sample[sample["treatment"].eq(0)]

        X = design_matrix(controls, categories)
        T = design_matrix(treated, categories)

        odds = (
            controls["propensity_clipped"]
            / (1 - controls["propensity_clipped"])
        ).to_numpy()

        np.testing.assert_allclose(
            odds,
            controls["control_weight"],
            rtol=1e-9,
            atol=1e-9
        )

        cap = np.quantile(odds, 0.95)

        balanced, status = balance_weights(
            treated, controls, scale, categories
        )

        methods = {
            "unweighted": (
                normalize(np.ones(len(controls))),
                "success"
            ),
            "att_propensity_odds": (
                normalize(odds),
                "success"
            ),
            "capped_att_odds_p95": (
                normalize(np.minimum(odds, cap)),
                "success"
            ),
            "minimum_dispersion_balance": (
                balanced,
                status
            )
        }

        for method, (weights, fit_status) in methods.items():

            common = {
                "sample": sample_name,
                "method": method,
                "status": fit_status,
                "treated_n": len(treated),
                "control_n": len(controls)
            }

            if weights is None:

                summary_records.append(common)

                continue

            mean_t = T.mean(axis=0)

            mean_c = weights @ X

            smd = (mean_t - mean_c) / scale

            continuous_smd = np.abs(
                smd[:len(FEATURES)]
            )

            summary_records.append({
                **common,
                "effective_control_sample_size":
                    effective_sample_size(weights),
                "max_normalized_control_weight":
                    weights.max(),
                "nonzero_control_weights":
                    int((weights > 1e-8).sum()),
                "max_absolute_continuous_smd":
                    continuous_smd.max(),
                "mean_absolute_continuous_smd":
                    continuous_smd.mean(),
                "continuous_covariates_balanced":
                    int((continuous_smd <= BALANCE_TARGET + 1e-6).sum()),
                "max_absolute_category_smd":
                    np.abs(smd[len(FEATURES):]).max()
            })

            for name, mt, mc, value in zip(
                names, mean_t, mean_c, smd
            ):

                balance_records.append({
                    "sample": sample_name,
                    "method": method,
                    "covariate": name,
                    "treated_mean": mt,
                    "weighted_control_mean": mc,
                    "smd": value,
                    "absolute_smd": abs(value),
                    "balanced": abs(value) <= BALANCE_TARGET + 1e-6
                })

            for pid, weight in zip(
                controls["product_id"], weights
            ):

                weight_records.append({
                    "sample": sample_name,
                    "method": method,
                    "product_id": pid,
                    "normalized_control_weight": weight
                })

            # Outcomes are used only after weights are fitted.
            # These are exploratory weighted change contrasts,
            # not replacements for the cross-fitted DR ATT.

            for outcome in OUTCOMES:

                treated_mean = treated[outcome].mean()

                control_mean = weights @ (
                    controls[outcome].to_numpy(dtype=float)
                )

                contrast_records.append({
                    "sample": sample_name,
                    "method": method,
                    "outcome": outcome,
                    "treated_mean_change": treated_mean,
                    "weighted_control_mean_change": control_mean,
                    "weighted_change_contrast":
                        treated_mean - control_mean,
                    "interpretation":
                        "exploratory_weighted_change_contrast"
                })

    membership = data[[
        "product_id",
        "category",
        "treatment",
        "propensity_score",
        "within_att_common_support"
    ]].copy()

    return {
        "dml_balance_by_covariate.csv":
            pd.DataFrame(balance_records),
        "dml_balance_method_summary.csv":
            pd.DataFrame(summary_records),
        "dml_balance_control_weights.csv":
            pd.DataFrame(weight_records),
        "dml_weighted_change_sensitivity.csv":
            pd.DataFrame(contrast_records),
        "dml_att_support_membership.csv":
            membership
    }


def main():

    results = analyse(load_data())

    OUTPUT.mkdir(parents=True, exist_ok=True)

    for name, frame in results.items():

        if frame.empty:
            raise ValueError(f"Empty output: {name}")

        frame.to_csv(OUTPUT / name, index=False)

        print(name, ":", frame.shape)

    print("\n========== BALANCE METHOD SUMMARY ==========")

    print(
        results["dml_balance_method_summary.csv"]
        .round(6).to_string(index=False)
    )

    print("\n========== WEIGHTED CHANGE SENSITIVITY ==========")

    print(
        results["dml_weighted_change_sensitivity.csv"]
        .round(6).to_string(index=False)
    )

    print("\nBALANCE AND OVERLAP DIAGNOSTICS COMPLETED.")


if __name__ == "__main__":
    main()
