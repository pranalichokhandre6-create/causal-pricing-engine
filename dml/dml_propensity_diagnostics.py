from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression


# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT_DIR / "data" / "processed" / "dml_product_level_data.csv"

OUTPUT_DIR = ROOT_DIR / "data" / "processed"

OUTPUT_CSV = OUTPUT_DIR / "dml_propensity_scores.csv"

OUTPUT_PLOT = OUTPUT_DIR / "dml_propensity_overlap.png"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading DML dataset...")

df = pd.read_csv(INPUT_FILE)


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

X = df[numeric_features + categorical_features]

T = df["treatment"]


# --------------------------------------------------
# 4. BUILD PROPENSITY MODEL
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

model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", LogisticRegression(
        C=cfg.DML["models"]["propensity_diagnostics"]["LogisticRegression"]["C"],
        max_iter=cfg.DML["models"]["propensity_diagnostics"]["LogisticRegression"]["max_iter"]
    ))
])


# --------------------------------------------------
# 5. ESTIMATE PROPENSITY SCORES
# --------------------------------------------------

print("Estimating propensity scores...")

model.fit(X, T)

df["propensity_score"] = model.predict_proba(X)[:, 1]


# --------------------------------------------------
# 6. GROUP SUMMARY
# --------------------------------------------------

print("\n========== PROPENSITY SCORE SUMMARY ==========")

summary = (
    df.groupby("treatment")["propensity_score"]
    .agg(["count", "mean", "std", "min", "max"])
)

print(summary.round(4))


# --------------------------------------------------
# 7. COMMON SUPPORT CHECK
# --------------------------------------------------

treated = df[df["treatment"] == 1]["propensity_score"]

control = df[df["treatment"] == 0]["propensity_score"]

overlap_lower = max(treated.min(), control.min())

overlap_upper = min(treated.max(), control.max())

print("\n========== COMMON SUPPORT ==========")

print("Overlap lower bound:", round(overlap_lower, 4))
print("Overlap upper bound:", round(overlap_upper, 4))

df["within_common_support"] = (
    (df["propensity_score"] >= overlap_lower)
    & (df["propensity_score"] <= overlap_upper)
)

print("\nProducts within common support:")

print(
    df.groupby("treatment")["within_common_support"]
    .agg(["count", "sum"])
)


# --------------------------------------------------
# 8. PROPENSITY SCORE HISTOGRAM
# --------------------------------------------------

plt.figure(figsize=(9, 5))

plt.hist(
    control,
    bins=15,
    alpha=0.6,
    label="Control",
    density=True
)

plt.hist(
    treated,
    bins=15,
    alpha=0.6,
    label="Treated",
    density=True
)

plt.xlabel("Estimated propensity score")

plt.ylabel("Density")

plt.title("Propensity Score Overlap")

plt.legend()

plt.grid(alpha=0.2)

plt.tight_layout()

plt.savefig(OUTPUT_PLOT, dpi=300)

plt.close()


# --------------------------------------------------
# 9. SAVE RESULTS
# --------------------------------------------------

df.to_csv(OUTPUT_CSV, index=False)

print("\nDiagnostics saved successfully.")

print("CSV:", OUTPUT_CSV)

print("Plot:", OUTPUT_PLOT)
