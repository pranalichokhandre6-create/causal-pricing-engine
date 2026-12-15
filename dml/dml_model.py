
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.base import clone


# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT_DIR / "data" / "processed" / "dml_product_level_data.csv"

OUTPUT_DIR = ROOT_DIR / "data" / "processed"

OUTPUT_FILE = OUTPUT_DIR / "dml_results.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading DML dataset...")

df = pd.read_csv(INPUT_FILE)

print("Dataset loaded:", df.shape)


# --------------------------------------------------
# 3. DEFINE TREATMENT, OUTCOMES AND CONFOUNDERS
# --------------------------------------------------

T = df["treatment"].to_numpy()

outcomes = {
    "revenue_change": df["revenue_change"].to_numpy(),
    "units_sold_change": df["units_sold_change"].to_numpy()
}

numeric_features = [
    "base_price",
    "base_demand",
    "pre_avg_price",
    "pre_avg_units_sold",
    "pre_avg_revenue"
]

categorical_features = ["category"]

X = df[numeric_features + categorical_features].copy()


# --------------------------------------------------
# 4. PREPROCESSING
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


# --------------------------------------------------
# 5. NUISANCE MODELS
# --------------------------------------------------

# Outcome regression model
outcome_model = Pipeline([
    ("preprocessor", clone(preprocessor)),
    ("regressor", Ridge(alpha=10.0))
])

# Propensity score model
propensity_model = Pipeline([
    ("preprocessor", clone(preprocessor)),
    ("classifier", LogisticRegression(
        C=0.1,
        max_iter=5000,
        class_weight=None
    ))
])


# --------------------------------------------------
# 6. CROSS-FITTING
# --------------------------------------------------

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)


def estimate_dml_effect(y, treatment, features):

    n = len(y)

    predicted_y = np.zeros(n)
    predicted_t = np.zeros(n)

    print("\nRunning cross-fitting...")

    for fold, (train_idx, test_idx) in enumerate(
        cv.split(features, treatment), start=1
    ):

        X_train = features.iloc[train_idx]
        X_test = features.iloc[test_idx]

        y_train = y[train_idx]
        t_train = treatment[train_idx]

        # Outcome model
        model_y = clone(outcome_model)
        model_y.fit(X_train, y_train)

        predicted_y[test_idx] = model_y.predict(X_test)

        # Propensity model
        model_t = clone(propensity_model)
        model_t.fit(X_train, t_train)

        predicted_t[test_idx] = model_t.predict_proba(X_test)[:, 1]

        print(f"Fold {fold}/5 completed.")

    # Propensity score diagnostics
    propensity_min = predicted_t.min()
    propensity_max = predicted_t.max()

    propensity_clipped = np.clip(
        predicted_t, 0.01, 0.99
    )

    # Residuals
    y_residual = y - predicted_y
    t_residual = treatment - propensity_clipped

    # Orthogonalized treatment effect
    denominator = np.sum(t_residual ** 2)

    if denominator < 1e-10:
        raise ValueError(
            "Insufficient treatment variation after adjustment."
        )

    theta = np.sum(t_residual * y_residual) / denominator

    # Residual-based standard error (exploratory)
    residual = y_residual - theta * t_residual

    variance = (
        np.sum(t_residual ** 2 * residual ** 2)
        / denominator ** 2
    )

    standard_error = np.sqrt(variance)

    ci_lower = theta - 1.96 * standard_error
    ci_upper = theta + 1.96 * standard_error

    return {
        "estimated_effect": theta,
        "standard_error": standard_error,
        "ci_lower": ci_lower,
        "ci_upper": ci_upper,
        "propensity_min": propensity_min,
        "propensity_max": propensity_max,
        "propensity_mean": predicted_t.mean()
    }


# --------------------------------------------------
# 7. ESTIMATE EFFECTS
# --------------------------------------------------

results = []

print("\n========== DOUBLE MACHINE LEARNING ==========")

print("Products:", len(df))
print("Treated:", int(T.sum()))
print("Controls:", int(len(T) - T.sum()))

for outcome_name, y in outcomes.items():

    print(f"\nOutcome: {outcome_name}")

    result = estimate_dml_effect(y, T, X)

    result["outcome"] = outcome_name

    results.append(result)

    print("\nEstimated treatment effect:",
          round(result["estimated_effect"], 4))

    print("Standard error:",
          round(result["standard_error"], 4))

    print("95% confidence interval:",
          round(result["ci_lower"], 4),
          "to",
          round(result["ci_upper"], 4))

    print("Propensity score range:",
          round(result["propensity_min"], 4),
          "to",
          round(result["propensity_max"], 4))


# --------------------------------------------------
# 8. SAVE RESULTS
# --------------------------------------------------

results_df = pd.DataFrame(results)

results_df.to_csv(OUTPUT_FILE, index=False)

print("\n========== FINAL RESULTS ==========")

print(results_df.round(4).to_string(index=False))

print("\nResults saved to:", OUTPUT_FILE)
