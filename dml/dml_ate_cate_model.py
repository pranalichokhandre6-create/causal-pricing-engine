"""Cross-fitted doubly robust ATE and category-conditional CATE."""

from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    brier_score_loss,
    roc_auc_score
)

from dml_att_model import (
    load_data,
    create_outcome_model,
    create_propensity_model,
    NUMERIC_FEATURES,
    CATEGORICAL_FEATURES,
    OUTCOMES,
    N_SPLITS,
    RANDOM_SEED
)

from dml_plr_core import create_folds


ROOT = Path(__file__).resolve().parents[1]

OUTPUT = ROOT / "data" / "processed"

FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

LOWER = 0.01

UPPER = 0.99


def require(condition, message):

    if not condition:

        raise ValueError(message)


def aipw_score(y, treatment, mu0, mu1, propensity):

    y, treatment, mu0, mu1, propensity = [

        np.asarray(value, dtype=float)

        for value in [
            y, treatment, mu0, mu1, propensity
        ]

    ]

    require(y.ndim == 1 and len(y) > 0, "Invalid outcome.")

    require(
        all(
            arr.shape == y.shape
            and np.isfinite(arr).all()
            for arr in [y, treatment, mu0, mu1, propensity]
        ),
        "Invalid score inputs."
    )

    require(
        np.isin(treatment, [0, 1]).all(),
        "Treatment must be binary."
    )

    require(
        ((propensity >= 0) & (propensity <= 1)).all(),
        "Invalid propensity probabilities."
    )

    e = np.clip(propensity, LOWER, UPPER)

    score = (
        mu1 - mu0
        + treatment * (y - mu1) / e
        - (1 - treatment) * (y - mu0) / (1 - e)
    )

    require(
        np.isfinite(score).all(),
        "Non-finite AIPW scores."
    )

    return score


def cross_fit(data):

    data = data.reset_index(drop=True)

    require(
        data["product_id"].is_unique,
        "Duplicate product IDs."
    )

    X = data[FEATURES]

    t = data["treatment"].to_numpy(dtype=int)

    n = len(data)

    folds, strategy = create_folds(
        data, seed=RANDOM_SEED
    )

    propensity = np.full(n, np.nan)

    fold_ids = np.zeros(n, dtype=int)

    visits = np.zeros(n, dtype=int)

    predictions = {

        outcome: {
            0: np.full(n, np.nan),
            1: np.full(n, np.nan)
        }

        for outcome in OUTCOMES

    }

    outcome_template = create_outcome_model()

    propensity_template = create_propensity_model()

    for fold, (train, test) in enumerate(folds, start=1):

        require(
            not np.intersect1d(train, test).size,
            "Training-test leakage."
        )

        model_t = clone(propensity_template)

        model_t.fit(X.iloc[train], t[train])

        propensity[test] = model_t.predict_proba(
            X.iloc[test]
        )[:, 1]

        for group in [0, 1]:

            group_train = train[t[train] == group]

            require(
                len(group_train) >= 2,
                "Insufficient outcome training observations."
            )

            for outcome in OUTCOMES:

                y = data[outcome].to_numpy(dtype=float)

                model_y = clone(outcome_template)

                model_y.fit(
                    X.iloc[group_train],
                    y[group_train]
                )

                predictions[outcome][group][test] = (
                    model_y.predict(X.iloc[test])
                )

        fold_ids[test] = fold

        visits[test] += 1

        print(
            f"Fold {fold}/{N_SPLITS}: "
            f"train={len(train)}, "
            f"treated_train={t[train].sum()}, "
            f"test={len(test)}"
        )

    require(
        np.all(visits == 1),
        "Incomplete out-of-fold coverage."
    )

    require(
        np.isfinite(propensity).all(),
        "Missing propensity predictions."
    )

    for outcome in OUTCOMES:

        for group in [0, 1]:

            require(
                np.isfinite(
                    predictions[outcome][group]
                ).all(),
                "Missing outcome predictions."
            )

    return propensity, predictions, fold_ids, strategy


def summarize_scores(
    scores, treatment, propensity,
    outcome, estimand, category
):

    n = len(scores)

    require(n > 1, "Insufficient observations.")

    require(
        set(np.unique(treatment)) == {0, 1},
        "Both treatment groups required."
    )

    estimate = float(np.mean(scores))

    se = float(
        np.std(scores, ddof=1) / np.sqrt(n)
    )

    treated_scores = propensity[treatment == 1]

    control_scores = propensity[treatment == 0]

    lower = max(
        treated_scores.min(),
        control_scores.min()
    )

    upper = min(
        treated_scores.max(),
        control_scores.max()
    )

    support = (
        (propensity >= lower)
        & (propensity <= upper)
    )

    return {
        "estimand": estimand,
        "category": category,
        "outcome": outcome,
        "estimated_effect": estimate,
        "exploratory_standard_error": se,
        "exploratory_ci_lower": estimate - 1.96 * se,
        "exploratory_ci_upper": estimate + 1.96 * se,
        "total_products": n,
        "treated_products": int(treatment.sum()),
        "control_products": int(n - treatment.sum()),
        "support_lower": lower,
        "support_upper": upper,
        "treated_within_support": int(
            (support & (treatment == 1)).sum()
        ),
        "controls_within_support": int(
            (support & (treatment == 0)).sum()
        ),
        "clipped_propensity_count": int(
            ((propensity < LOWER)
             | (propensity > UPPER)).sum()
        ),
        "cross_fitting_folds": N_SPLITS,
        "random_seed": RANDOM_SEED,
        "inference_type": (
            "exploratory_normal_approximation"
        )
    }


def estimate_ate_cate(data):

    data = data.reset_index(drop=True)

    t = data["treatment"].to_numpy(dtype=int)

    e, predictions, folds, strategy = cross_fit(data)

    ate_results = []

    cate_results = []

    diagnostics = []

    nuisance_results = []

    for outcome in OUTCOMES:

        y = data[outcome].to_numpy(dtype=float)

        mu0 = predictions[outcome][0]

        mu1 = predictions[outcome][1]

        score = aipw_score(y, t, mu0, mu1, e)

        ate = summarize_scores(
            score, t, e,
            outcome, "ATE", "ALL"
        )

        ate_results.append(ate)

        outcome_cate = []

        for category in sorted(data["category"].unique()):

            mask = (
                data["category"].eq(category).to_numpy()
            )

            row = summarize_scores(
                score[mask],
                t[mask],
                e[mask],
                outcome,
                "CATE",
                category
            )

            cate_results.append(row)

            outcome_cate.append(row)

        reconstructed_ate = sum(
            row["estimated_effect"]
            * row["total_products"]
            for row in outcome_cate
        ) / len(data)

        require(
            np.isclose(
                reconstructed_ate,
                ate["estimated_effect"],
                rtol=1e-12,
                atol=1e-8
            ),
            "CATE aggregation does not recover ATE."
        )

        diagnostics.append(pd.DataFrame({
            "product_id": data["product_id"],
            "category": data["category"],
            "outcome": outcome,
            "treatment": t,
            "fold": folds,
            "observed_outcome_change": y,
            "predicted_untreated_change": mu0,
            "predicted_treated_change": mu1,
            "propensity_score": e,
            "propensity_clipped": np.clip(
                e, LOWER, UPPER
            ),
            "aipw_score": score
        }))

        for group, prediction in [(0, mu0), (1, mu1)]:

            mask = t == group

            nuisance_results.append({
                "outcome": outcome,
                "treatment_group": group,
                "observations": int(mask.sum()),
                "out_of_fold_mae": mean_absolute_error(
                    y[mask], prediction[mask]
                ),
                "out_of_fold_rmse": np.sqrt(
                    mean_squared_error(
                        y[mask], prediction[mask]
                    )
                ),
                "propensity_brier_score": brier_score_loss(
                    t, e
                ),
                "propensity_roc_auc": roc_auc_score(
                    t, e
                ),
                "cross_fitting_strategy": strategy
            })

    return {
        "dml_ate_results.csv": pd.DataFrame(ate_results),

        "dml_cate_results.csv": pd.DataFrame(cate_results),

        "dml_ate_cate_diagnostics.csv": pd.concat(
            diagnostics, ignore_index=True
        ),

        "dml_ate_cate_nuisance_metrics.csv": pd.DataFrame(
            nuisance_results
        )
    }


def main():

    print("=" * 70)

    print("CROSS-FITTED DOUBLY ROBUST ATE AND CATE")

    print("=" * 70)

    data = load_data()

    results = estimate_ate_cate(data)

    expected_rows = {
        "dml_ate_results.csv": 2,
        "dml_cate_results.csv": 10,
        "dml_ate_cate_diagnostics.csv": 200,
        "dml_ate_cate_nuisance_metrics.csv": 4
    }

    for filename, frame in results.items():

        require(
            len(frame) == expected_rows[filename],
            f"Invalid output size: {filename}"
        )

        require(
            not frame.isna().any().any(),
            f"Missing output values: {filename}"
        )

        require(
            np.isfinite(
                frame.select_dtypes(
                    include="number"
                ).to_numpy()
            ).all(),
            f"Non-finite outputs: {filename}"
        )

    for filename, frame in results.items():

        frame.to_csv(OUTPUT / filename, index=False)

        print(filename, ":", frame.shape)

    columns = [
        "category",
        "outcome",
        "estimated_effect",
        "exploratory_ci_lower",
        "exploratory_ci_upper",
        "total_products",
        "treated_products",
        "control_products"
    ]

    print("\n========== ATE RESULTS ==========")

    print(
        results["dml_ate_results.csv"][columns]
        .round(6).to_string(index=False)
    )

    print("\n========== CATE RESULTS ==========")

    print(
        results["dml_cate_results.csv"][columns]
        .round(6).to_string(index=False)
    )

    print("\nCATE aggregation consistency: PASS")

    print("Out-of-fold nuisance diagnostics: GENERATED")

    print("Existing PLR and ATT estimators: UNCHANGED")

    print(
        "Results are exploratory and conditional on "
        "exchangeability, positivity and exposure assumptions."
    )


if __name__ == "__main__":

    main()

