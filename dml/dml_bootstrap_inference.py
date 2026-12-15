
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold


# --------------------------------------------------
# 1. PATHS AND SETTINGS
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    ROOT_DIR / "data" / "processed"
    / "dml_product_level_data.csv"
)

OUTPUT_DIR = ROOT_DIR / "data" / "processed"

OUTPUT_FILE = OUTPUT_DIR / "dml_bootstrap_results.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

N_BOOTSTRAPS = 300
N_SPLITS = 5
RANDOM_SEED = 42


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading product-level dataset...")

df = pd.read_csv(INPUT_FILE)

print("Products:", len(df))


# --------------------------------------------------
# 3. DEFINE VARIABLES
# --------------------------------------------------

numeric_features = [
    "base_price",
    "base_demand",
    "pre_avg_price",
    "pre_avg_units_sold",
    "pre_avg_revenue"
]

categorical_features = ["category"]

feature_columns = numeric_features + categorical_features

outcomes = [
    "revenue_change",
    "units_sold_change"
]


# --------------------------------------------------
# 4. PREPROCESSING AND MODELS
# --------------------------------------------------

numeric_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_transformer = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer([
    ("numeric", numeric_transformer, numeric_features),
    ("categorical", categorical_transformer, categorical_features)
])

outcome_model = Pipeline([
    ("preprocessor", clone(preprocessor)),
    ("regressor", Ridge(alpha=10.0))
])

propensity_model = Pipeline([
    ("preprocessor", clone(preprocessor)),
    ("classifier", LogisticRegression(
        C=0.1,
        max_iter=5000
    ))
])


# --------------------------------------------------
# 5. CROSS-FITTED DML ESTIMATOR
# --------------------------------------------------

def estimate_dml(data, outcome_name, seed):

    data = data.reset_index(drop=True)

    X = data[feature_columns].copy()

    T = data["treatment"].to_numpy()

    Y = data[outcome_name].to_numpy()

    groups = data["product_id"].to_numpy()

    predicted_y = np.zeros(len(data))
    predicted_t = np.zeros(len(data))

    cv = StratifiedGroupKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=seed
    )

    for train_idx, test_idx in cv.split(X, T, groups):

        X_train = X.iloc[train_idx]
        X_test = X.iloc[test_idx]

        model_y = clone(outcome_model)
        model_t = clone(propensity_model)

        model_y.fit(
            X_train,
            Y[train_idx]
        )

        model_t.fit(
            X_train,
            T[train_idx]
        )

        predicted_y[test_idx] = model_y.predict(X_test)

        predicted_t[test_idx] = (
            model_t.predict_proba(X_test)[:, 1]
        )

    predicted_t = np.clip(
        predicted_t,
        0.01,
        0.99
    )

    y_residual = Y - predicted_y

    t_residual = T - predicted_t

    denominator = np.sum(t_residual ** 2)

    if denominator < 1e-10:
        raise ValueError("Insufficient treatment variation.")

    effect = np.sum(
        t_residual * y_residual
    ) / denominator

    return effect


# --------------------------------------------------
# 6. ORIGINAL SAMPLE ESTIMATES
# --------------------------------------------------

print("\n========== ORIGINAL DML ESTIMATES ==========")

original_results = {}

for outcome in outcomes:

    effect = estimate_dml(
        df,
        outcome,
        RANDOM_SEED
    )

    original_results[outcome] = effect

    print(outcome, ":", round(effect, 4))


# --------------------------------------------------
# 7. STRATIFIED PRODUCT-LEVEL BOOTSTRAP
# --------------------------------------------------

print("\n========== BOOTSTRAP ANALYSIS ==========")

rng = np.random.default_rng(RANDOM_SEED)

treated_products = df[df["treatment"] == 1].copy()

control_products = df[df["treatment"] == 0].copy()

bootstrap_results = {
    outcome: [] for outcome in outcomes
}

failed_runs = {
    outcome: 0 for outcome in outcomes
}

for iteration in range(N_BOOTSTRAPS):

    sampled_treated = treated_products.iloc[
        rng.integers(
            0,
            len(treated_products),
            size=len(treated_products)
        )
    ]

    sampled_control = control_products.iloc[
        rng.integers(
            0,
            len(control_products),
            size=len(control_products)
        )
    ]

    bootstrap_sample = pd.concat(
        [sampled_treated, sampled_control],
        ignore_index=True
    )

    for outcome in outcomes:

        try:

            effect = estimate_dml(
                bootstrap_sample,
                outcome,
                RANDOM_SEED + iteration + 1
            )

            bootstrap_results[outcome].append(effect)

        except Exception:

            failed_runs[outcome] += 1

    if (iteration + 1) % 25 == 0:

        print(
            f"Completed {iteration + 1}/{N_BOOTSTRAPS} bootstrap samples."
        )


# --------------------------------------------------
# 8. BOOTSTRAP CONFIDENCE INTERVALS
# --------------------------------------------------

final_results = []

print("\n========== BOOTSTRAP RESULTS ==========")

for outcome in outcomes:

    estimates = np.asarray(
        bootstrap_results[outcome]
    )

    if len(estimates) < 200:

        print(
            f"WARNING: Only {len(estimates)} valid runs for {outcome}."
        )

        continue

    lower = np.percentile(estimates, 2.5)

    upper = np.percentile(estimates, 97.5)

    bootstrap_se = np.std(
        estimates,
        ddof=1
    )

    original_effect = original_results[outcome]

    final_results.append({
        "outcome": outcome,
        "original_effect": original_effect,
        "bootstrap_mean": np.mean(estimates),
        "bootstrap_standard_error": bootstrap_se,
        "bootstrap_ci_lower": lower,
        "bootstrap_ci_upper": upper,
        "valid_bootstrap_runs": len(estimates),
        "failed_bootstrap_runs": failed_runs[outcome]
    })

    print("\nOutcome:", outcome)

    print("Original effect:", round(original_effect, 4))

    print("Bootstrap mean:", round(np.mean(estimates), 4))

    print("Bootstrap standard error:", round(bootstrap_se, 4))

    print(
        "95% bootstrap confidence interval:",
        round(lower, 4),
        "to",
        round(upper, 4)
    )

    print("Valid runs:", len(estimates))

    print("Failed runs:", failed_runs[outcome])


# --------------------------------------------------
# 9. SAVE RESULTS
# --------------------------------------------------

results_df = pd.DataFrame(final_results)

results_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\n========== FINAL SUMMARY ==========")

print(results_df.round(4).to_string(index=False))

print("\nResults saved:", OUTPUT_FILE)
