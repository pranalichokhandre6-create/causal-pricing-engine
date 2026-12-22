from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg


"""Shared partially linear DML estimator for main and bootstrap analyses."""

import numpy as np

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.model_selection import (
    StratifiedKFold,
    StratifiedGroupKFold
)


N_SPLITS = cfg.DML["cross_fitting_folds"]
RANDOM_SEED = cfg.DML["random_seed"]

NUMERIC_FEATURES = [
    "base_price",
    "base_demand",
    "pre_avg_price",
    "pre_avg_units_sold",
    "pre_avg_revenue"
]

CATEGORICAL_FEATURES = ["category"]

FEATURE_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES

OUTCOMES = [
    "revenue_change",
    "units_sold_change"
]


def create_models():

    numeric_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    preprocessor = ColumnTransformer([
        ("numeric", numeric_transformer, NUMERIC_FEATURES),
        ("categorical", categorical_transformer, CATEGORICAL_FEATURES)
    ])

    outcome_model = Pipeline([
        ("preprocessor", clone(preprocessor)),
        ("regressor", Ridge(alpha=cfg.DML["models"]["plr"]["Ridge"]["alpha"]))
    ])

    propensity_model = Pipeline([
        ("preprocessor", clone(preprocessor)),
        ("classifier", LogisticRegression(
            C=cfg.DML["models"]["plr"]["LogisticRegression"]["C"],
            max_iter=cfg.DML["models"]["plr"]["LogisticRegression"]["max_iter"],
            class_weight=cfg.DML["models"]["plr"]["LogisticRegression"]["class_weight"]
        ))
    ])

    return outcome_model, propensity_model


def create_folds(data, seed=RANDOM_SEED):

    treatment = data["treatment"].to_numpy()
    groups = data["product_id"].to_numpy()

    if data["product_id"].isna().any():
        raise ValueError("Missing product IDs.")

    if not np.isin(treatment, [0, 1]).all():
        raise ValueError("Treatment must be binary.")

    if len(np.unique(treatment)) != 2:
        raise ValueError("Both treatment groups are required.")

    group_treatment_counts = (
        data.groupby("product_id")["treatment"]
        .nunique()
    )

    if (group_treatment_counts > 1).any():
        raise ValueError(
            "Inconsistent treatment assignment for repeated products."
        )

    unique_products = data.drop_duplicates("product_id")

    class_counts = (
        unique_products["treatment"].value_counts()
    )

    if class_counts.min() < N_SPLITS:
        raise ValueError(
            "Insufficient unique products per treatment group."
        )

    features = data[FEATURE_COLUMNS]

    if data["product_id"].is_unique:

        splitter = StratifiedKFold(
            n_splits=N_SPLITS,
            shuffle=True,
            random_state=seed
        )

        folds = list(
            splitter.split(features, treatment)
        )

        strategy = "StratifiedKFold"

    else:

        splitter = StratifiedGroupKFold(
            n_splits=N_SPLITS,
            shuffle=True,
            random_state=seed
        )

        folds = list(
            splitter.split(
                features,
                treatment,
                groups
            )
        )

        strategy = "StratifiedGroupKFold"

    coverage = np.zeros(len(data), dtype=int)

    for train_idx, test_idx in folds:

        if not len(train_idx) or not len(test_idx):
            raise ValueError("Empty cross-fitting fold.")

        train_groups = set(groups[train_idx])
        test_groups = set(groups[test_idx])

        if train_groups.intersection(test_groups):
            raise ValueError(
                "Product leakage detected between folds."
            )

        if len(np.unique(treatment[train_idx])) != 2:
            raise ValueError(
                "Training fold lacks both treatment groups."
            )

        coverage[test_idx] += 1

    if not np.all(coverage == 1):
        raise ValueError(
            "Invalid out-of-fold prediction coverage."
        )

    return folds, strategy


def estimate_plr(data, outcome_name, seed=RANDOM_SEED):

    data = data.reset_index(drop=True)

    if outcome_name not in OUTCOMES:
        raise ValueError(
            f"Unsupported outcome: {outcome_name}"
        )

    required = [
        "product_id",
        "treatment",
        outcome_name
    ] + FEATURE_COLUMNS

    missing = set(required) - set(data.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    X = data[FEATURE_COLUMNS].copy()

    T = data["treatment"].to_numpy()

    Y = data[outcome_name].to_numpy(dtype=float)

    if not np.isfinite(Y).all():
        raise ValueError("Non-finite outcome values.")

    folds, strategy = create_folds(data, seed)

    outcome_model, propensity_model = create_models()

    predicted_y = np.full(len(data), np.nan)
    predicted_t = np.full(len(data), np.nan)

    for train_idx, test_idx in folds:

        model_y = clone(outcome_model)
        model_t = clone(propensity_model)

        model_y.fit(
            X.iloc[train_idx],
            Y[train_idx]
        )

        model_t.fit(
            X.iloc[train_idx],
            T[train_idx]
        )

        predicted_y[test_idx] = model_y.predict(
            X.iloc[test_idx]
        )

        predicted_t[test_idx] = (
            model_t.predict_proba(
                X.iloc[test_idx]
            )[:, 1]
        )

    if not np.isfinite(predicted_y).all():
        raise ValueError(
            "Invalid out-of-fold outcome predictions."
        )

    if not np.isfinite(predicted_t).all():
        raise ValueError(
            "Invalid out-of-fold propensity predictions."
        )

    propensity_clipped = np.clip(
        predicted_t,
        0.01,
        0.99
    )

    y_residual = Y - predicted_y
    t_residual = T - propensity_clipped

    denominator = np.sum(t_residual ** 2)

    if denominator < 1e-10:
        raise ValueError(
            "Insufficient treatment variation after adjustment."
        )

    theta = (
        np.sum(t_residual * y_residual)
        / denominator
    )

    residual = y_residual - theta * t_residual

    variance = (
        np.sum(t_residual ** 2 * residual ** 2)
        / denominator ** 2
    )

    standard_error = np.sqrt(variance)

    result = {
        "estimated_effect": theta,
        "standard_error": standard_error,
        "ci_lower": theta - 1.96 * standard_error,
        "ci_upper": theta + 1.96 * standard_error,
        "propensity_min": predicted_t.min(),
        "propensity_max": predicted_t.max(),
        "propensity_mean": predicted_t.mean()
    }

    if not np.isfinite(
        list(result.values())
    ).all():
        raise ValueError("Non-finite PLR results.")

    return result, strategy
