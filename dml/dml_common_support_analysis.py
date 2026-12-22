from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.model_selection import StratifiedKFold


# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT_DIR / "data" / "processed" / "dml_product_level_data.csv"

SCORE_FILE = ROOT_DIR / "data" / "processed" / "dml_propensity_scores.csv"

OUTPUT_DIR = ROOT_DIR / "data" / "processed"

OUTPUT_FILE = OUTPUT_DIR / "dml_common_support_results.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading datasets...")

df = pd.read_csv(INPUT_FILE)

scores = pd.read_csv(SCORE_FILE)

df = df.merge(
    scores[["product_id", "propensity_score", "within_common_support"]],
    on="product_id",
    how="inner",
    validate="one_to_one"
)

print("Total products:", len(df))


# --------------------------------------------------
# 3. DEFINE FEATURES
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

X = df[feature_columns]

T = df["treatment"].to_numpy()


# --------------------------------------------------
# 4. MODEL PIPELINES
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
    ("regressor", Ridge(alpha=cfg.DML["models"]["common_support"]["Ridge"]["alpha"]))
])

propensity_model = Pipeline([
    ("preprocessor", clone(preprocessor)),
    ("classifier", LogisticRegression(
        C=cfg.DML["models"]["common_support"]["LogisticRegression"]["C"],
        max_iter=cfg.DML["models"]["common_support"]["LogisticRegression"]["max_iter"]
    ))
])


# --------------------------------------------------
# 5. CROSS-FITTED DML FUNCTION
# --------------------------------------------------

def estimate_effect(data, outcome_name):

    X_data = data[feature_columns].copy()

    treatment = data["treatment"].to_numpy()

    y = data[outcome_name].to_numpy()

    cv = StratifiedKFold(
        n_splits=cfg.DML["cross_fitting_folds"],
        shuffle=True,
        random_state=cfg.DML["random_seed"]
    )

    predicted_y = np.zeros(len(data))
    predicted_t = np.zeros(len(data))

    for train_idx, test_idx in cv.split(X_data, treatment):

        model_y = clone(outcome_model)

        model_t = clone(propensity_model)

        model_y.fit(
            X_data.iloc[train_idx],
            y[train_idx]
        )

        model_t.fit(
            X_data.iloc[train_idx],
            treatment[train_idx]
        )

        predicted_y[test_idx] = model_y.predict(
            X_data.iloc[test_idx]
        )

        predicted_t[test_idx] = model_t.predict_proba(
            X_data.iloc[test_idx]
        )[:, 1]

    predicted_t = np.clip(predicted_t, 0.01, 0.99)

    y_residual = y - predicted_y

    t_residual = treatment - predicted_t

    denominator = np.sum(t_residual ** 2)

    if denominator < 1e-10:
        raise ValueError("Insufficient treatment variation.")

    effect = np.sum(
        t_residual * y_residual
    ) / denominator

    return effect


# --------------------------------------------------
# 6. CREATE TWO ANALYSIS SAMPLES
# --------------------------------------------------

full_sample = df.copy()

common_support_sample = df[
    df["within_common_support"] == True
].copy()

print("\n========== SAMPLE SIZES ==========")

print("Full sample:", len(full_sample))

print("Common support sample:", len(common_support_sample))

print("\nTreatment distribution in common support:")

print(
    common_support_sample["treatment"]
    .value_counts()
    .sort_index()
)

if common_support_sample["treatment"].nunique() != 2:
    raise ValueError("Both treatment groups are required.")


# --------------------------------------------------
# 7. ESTIMATE BOTH OUTCOMES
# --------------------------------------------------

results = []

for outcome in ["revenue_change", "units_sold_change"]:

    print(f"\nAnalyzing outcome: {outcome}")

    full_effect = estimate_effect(
        full_sample,
        outcome
    )

    support_effect = estimate_effect(
        common_support_sample,
        outcome
    )

    signed_difference = support_effect - full_effect

    absolute_difference = abs(signed_difference)

    if abs(full_effect) > 1e-10:
        percentage_difference = (
            signed_difference / abs(full_effect)
        ) * 100
    else:
        percentage_difference = np.nan

    results.append({
        "outcome": outcome,
        "full_sample_effect": full_effect,
        "common_support_effect": support_effect,
        "absolute_difference": absolute_difference,
        "percentage_difference": percentage_difference,
        "full_sample_n": len(full_sample),
        "common_support_n": len(common_support_sample)
    })

    print("Full sample effect:", round(full_effect, 4))

    print("Common support effect:", round(support_effect, 4))

    print("Signed difference:", round(signed_difference, 4))

    print("Absolute difference:", round(absolute_difference, 4))

    print(
        "Percentage difference:",
        round(percentage_difference, 2)
    )


# --------------------------------------------------
# 8. SAVE RESULTS
# --------------------------------------------------

results_df = pd.DataFrame(results)

results_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\n========== FINAL SENSITIVITY RESULTS ==========")

print(results_df.round(4).to_string(index=False))

print("\nResults saved successfully:", OUTPUT_FILE)
