from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg


from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.base import clone


ROOT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    ROOT_DIR / "data/processed/dml_product_level_data.csv"
)

OUTPUT_DIR = ROOT_DIR / "data/processed"

RESULT_FILE = OUTPUT_DIR / "dml_att_results.csv"

DIAGNOSTIC_FILE = OUTPUT_DIR / "dml_att_diagnostics.csv"

N_SPLITS = cfg.DML["cross_fitting_folds"]
RANDOM_SEED = cfg.DML["random_seed"]

PROPENSITY_LOWER = 0.01
PROPENSITY_UPPER = 0.99

NUMERIC_FEATURES = [
    "base_price",
    "base_demand",
    "pre_avg_price",
    "pre_avg_units_sold",
    "pre_avg_revenue"
]

CATEGORICAL_FEATURES = ["category"]

OUTCOMES = [
    "revenue_change",
    "units_sold_change"
]


def require(condition, message):

    if not condition:
        raise ValueError(message)


def load_data():

    data = pd.read_csv(INPUT_FILE)

    required = set(
        NUMERIC_FEATURES
        + CATEGORICAL_FEATURES
        + OUTCOMES
        + [
            "product_id",
            "treatment",
            "treatment_group",
            "pre_observations",
            "post_observations"
        ]
    )

    missing = required - set(data.columns)

    require(
        not missing,
        f"Missing required columns: {missing}"
    )

    require(
        len(data) == cfg.DATASET["number_of_products"],
        "Expected 100 products."
    )

    require(
        data["product_id"].is_unique,
        "Duplicate product IDs found."
    )

    require(
        not data[list(required)].isna().any().any(),
        "Missing required values found."
    )

    require(
        set(data["treatment"].unique()) == {0, 1},
        "Treatment must contain both binary groups."
    )

    require(
        data["treatment"].sum() == cfg.TREATMENT["total_treated_products"],
        "Expected 20 treated products."
    )

    require(
        data["treatment_group"].isin(
            ["treated", "control"]
        ).all(),
        "Invalid treatment group labels."
    )

    require(
        data["treatment"].eq(
            data["treatment_group"].eq("treated").astype(int)
        ).all(),
        "Treatment indicator and group labels do not match."
    )

    require(
        data["pre_observations"].eq(cfg.PRE_END_DAY).all(),
        "Incorrect pre-treatment observation counts."
    )

    require(
        data["post_observations"].eq(cfg.POST_DAYS).all(),
        "Incorrect post-treatment observation counts."
    )

    counts = data.groupby(
        ["category", "treatment"]
    ).size().unstack(fill_value=0)

    require(
        len(counts) == 5
        and counts[0].eq(16).all()
        and counts[1].eq(4).all(),
        "Unexpected category treatment allocation."
    )

    numeric = data[
        NUMERIC_FEATURES + OUTCOMES
    ].to_numpy(dtype=float)

    require(
        np.isfinite(numeric).all(),
        "Non-finite numeric input values."
    )

    return data.reset_index(drop=True)


def create_preprocessor():

    return ColumnTransformer([
        (
            "numeric",
            StandardScaler(),
            NUMERIC_FEATURES
        ),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            CATEGORICAL_FEATURES
        )
    ])


def create_outcome_model():

    return Pipeline([
        ("preprocessor", create_preprocessor()),
        ("regressor", Ridge(alpha=cfg.DML["models"]["att"]["Ridge"]["alpha"]))
    ])


def create_propensity_model():

    return Pipeline([
        ("preprocessor", create_preprocessor()),
        (
            "classifier",
            LogisticRegression(
                C=cfg.DML["models"]["att"]["LogisticRegression"]["C"],
                max_iter=cfg.DML["models"]["att"]["LogisticRegression"]["max_iter"],
                class_weight=cfg.DML["models"]["att"]["LogisticRegression"]["class_weight"]
            )
        )
    ])


def calculate_att(y, treatment, g0, propensity):

    y = np.asarray(y, dtype=float)

    treatment = np.asarray(treatment, dtype=float)

    g0 = np.asarray(g0, dtype=float)

    propensity = np.asarray(propensity, dtype=float)

    require(
        y.ndim == 1
        and y.shape == treatment.shape
        and y.shape == g0.shape
        and y.shape == propensity.shape,
        "ATT inputs must be equally sized vectors."
    )

    require(
        np.isfinite(y).all()
        and np.isfinite(treatment).all()
        and np.isfinite(g0).all()
        and np.isfinite(propensity).all(),
        "Non-finite ATT inputs."
    )

    require(
        set(np.unique(treatment)) == {0, 1},
        "ATT calculation requires both treatment groups."
    )

    require(
        np.all((propensity >= 0) & (propensity <= 1)),
        "Invalid propensity probabilities."
    )

    n = len(y)

    n_treated = int(treatment.sum())

    treated_share = n_treated / n

    clipped = np.clip(
        propensity,
        PROPENSITY_LOWER,
        PROPENSITY_UPPER
    )

    control_weights = (
        (1 - treatment)
        * clipped
        / (1 - clipped)
    )

    residual = y - g0

    contributions = (
        treatment - control_weights
    ) * residual

    att = contributions.sum() / n_treated

    # Ratio-estimator influence scores.
    # The resulting uncertainty estimate is exploratory.
    influence = (
        contributions - treatment * att
    ) / treated_share

    standard_error = (
        np.std(influence, ddof=1)
        / np.sqrt(n)
    )

    weight_sum = control_weights.sum()

    weight_square_sum = np.sum(
        control_weights ** 2
    )

    require(
        weight_square_sum > 0,
        "Insufficient weighted controls."
    )

    effective_control_n = (
        weight_sum ** 2 / weight_square_sum
    )

    require(
        np.isfinite(att)
        and np.isfinite(standard_error),
        "Non-finite ATT estimate or standard error."
    )

    require(
        np.isclose(
            influence.mean(),
            0,
            atol=1e-8,
            rtol=0
        ),
        "ATT score does not satisfy the estimating equation."
    )

    result = {
        "estimand": "ATT",
        "estimator": "cross_fitted_doubly_robust_att",
        "estimated_effect": att,
        "standard_error": standard_error,
        "ci_lower": att - 1.96 * standard_error,
        "ci_upper": att + 1.96 * standard_error,
        "inference_type": "exploratory_normal_approximation",
        "total_products": n,
        "treated_products": n_treated,
        "control_products": n - n_treated,
        "treated_share": treated_share,
        "propensity_min": propensity.min(),
        "propensity_max": propensity.max(),
        "propensity_mean": propensity.mean(),
        "clipped_propensity_count": int(
            np.sum(propensity != clipped)
        ),
        "control_weight_sum": weight_sum,
        "max_control_weight": control_weights.max(),
        "effective_control_sample_size": effective_control_n,
        "cross_fitting_folds": N_SPLITS,
        "random_seed": RANDOM_SEED
    }

    diagnostics = {
        "propensity_clipped": clipped,
        "control_weight": control_weights,
        "outcome_residual": residual,
        "att_contribution": contributions / n_treated,
        "influence_score": influence
    }

    return result, diagnostics


def cross_fit(data):

    features = data[
        NUMERIC_FEATURES + CATEGORICAL_FEATURES
    ]

    treatment = data["treatment"].to_numpy(dtype=int)

    n = len(data)

    propensity = np.full(n, np.nan)

    fold_ids = np.zeros(n, dtype=int)

    visits = np.zeros(n, dtype=int)

    predictions = {
        outcome: np.full(n, np.nan)
        for outcome in OUTCOMES
    }

    cv = StratifiedKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_SEED
    )

    propensity_template = create_propensity_model()

    outcome_template = create_outcome_model()

    for fold, (train_idx, test_idx) in enumerate(
        cv.split(features, treatment),
        start=1
    ):

        require(
            np.intersect1d(
                train_idx, test_idx
            ).size == 0,
            "Training and test folds overlap."
        )

        controls_train = train_idx[
            treatment[train_idx] == 0
        ]

        require(
            len(controls_train) > 0,
            "No training controls available."
        )

        require(
            set(features.iloc[controls_train]["category"])
            == set(features["category"]),
            "Control training fold lacks a category."
        )

        propensity_model = clone(propensity_template)

        propensity_model.fit(
            features.iloc[train_idx],
            treatment[train_idx]
        )

        propensity[test_idx] = (
            propensity_model.predict_proba(
                features.iloc[test_idx]
            )[:, 1]
        )

        for outcome in OUTCOMES:

            y = data[outcome].to_numpy(dtype=float)

            model_g0 = clone(outcome_template)

            # Fit untreated outcome evolution using controls only.
            model_g0.fit(
                features.iloc[controls_train],
                y[controls_train]
            )

            predictions[outcome][test_idx] = (
                model_g0.predict(
                    features.iloc[test_idx]
                )
            )

        fold_ids[test_idx] = fold

        visits[test_idx] += 1

        print(
            f"Fold {fold}/{N_SPLITS}: "
            f"train={len(train_idx)}, "
            f"control outcome train={len(controls_train)}, "
            f"test={len(test_idx)}, "
            f"test treated={treatment[test_idx].sum()}"
        )

    require(
        np.all(visits == 1),
        "Each product must receive exactly one out-of-fold prediction."
    )

    require(
        np.isfinite(propensity).all(),
        "Missing out-of-fold propensity predictions."
    )

    for outcome in OUTCOMES:

        require(
            np.isfinite(predictions[outcome]).all(),
            f"Missing untreated outcome predictions: {outcome}"
        )

    return propensity, predictions, fold_ids


def main():

    print("=" * 70)

    print("CROSS-FITTED DOUBLY ROBUST ATT ESTIMATION")

    print("=" * 70)

    data = load_data()

    treatment = data["treatment"].to_numpy(dtype=int)

    print("\nProducts:", len(data))

    print("Treated:", treatment.sum())

    print("Controls:", len(data) - treatment.sum())

    print("\nRunning cross-fitting...")

    propensity, predictions, folds = cross_fit(data)

    results = []

    diagnostic_frames = []

    for outcome in OUTCOMES:

        y = data[outcome].to_numpy(dtype=float)

        result, scores = calculate_att(
            y,
            treatment,
            predictions[outcome],
            propensity
        )

        result["outcome"] = outcome

        results.append(result)

        diagnostics = pd.DataFrame({
            "product_id": data["product_id"],
            "category": data["category"],
            "treatment": treatment,
            "outcome": outcome,
            "fold": folds,
            "observed_outcome_change": y,
            "predicted_untreated_change": predictions[outcome],
            "propensity_score": propensity,
            **scores
        })

        diagnostic_frames.append(diagnostics)

    results_df = pd.DataFrame(results)

    diagnostics_df = pd.concat(
        diagnostic_frames,
        ignore_index=True
    )

    require(
        len(results_df) == len(OUTCOMES),
        "Unexpected number of ATT results."
    )

    require(
        len(diagnostics_df) == len(data) * len(OUTCOMES),
        "Unexpected ATT diagnostics dimensions."
    )

    require(
        not diagnostics_df.duplicated(
            ["product_id", "outcome"]
        ).any(),
        "Duplicate ATT diagnostic records."
    )

    for frame in [results_df, diagnostics_df]:

        require(
            not frame.isna().any().any(),
            "Missing output values."
        )

        require(
            np.isfinite(
                frame.select_dtypes(
                    include="number"
                ).to_numpy()
            ).all(),
            "Non-finite output values."
        )

    for _, row in results_df.iterrows():

        contributions = diagnostics_df.loc[
            diagnostics_df["outcome"] == row["outcome"],
            "att_contribution"
        ]

        require(
            np.isclose(
                contributions.sum(),
                row["estimated_effect"],
                rtol=1e-9,
                atol=1e-6
            ),
            "ATT contributions do not recover estimate."
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results_df.to_csv(
        RESULT_FILE,
        index=False
    )

    diagnostics_df.to_csv(
        DIAGNOSTIC_FILE,
        index=False
    )

    print("\n========== ATT RESULTS ==========")

    print(
        results_df.round(6).to_string(index=False)
    )

    print("\nResults saved:", RESULT_FILE)

    print("Diagnostics saved:", DIAGNOSTIC_FILE)

    print("\nATT estimation completed successfully.")

    print(
        "Interpretation remains conditional on causal "
        "identification assumptions."
    )


if __name__ == "__main__":

    main()
