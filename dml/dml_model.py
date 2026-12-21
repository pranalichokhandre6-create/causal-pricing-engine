from pathlib import Path

import pandas as pd

if __package__:
    from .dml_plr_core import (
        estimate_plr,
        OUTCOMES,
        RANDOM_SEED
    )
else:
    from dml_plr_core import (
        estimate_plr,
        OUTCOMES,
        RANDOM_SEED
    )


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
# 3. DEFINE TREATMENT AND OUTCOMES
# --------------------------------------------------

T = df["treatment"].to_numpy()

outcomes = {
    name: df[name].to_numpy()
    for name in OUTCOMES
}


# --------------------------------------------------
# 4-6. SHARED PLR ESTIMATION
# --------------------------------------------------

# Preprocessing, nuisance models, cross-fitting,
# propensity clipping and effect calculations are
# implemented in dml_plr_core.py.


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

    result, strategy = estimate_plr(
        df,
        outcome_name,
        seed=RANDOM_SEED
    )

    print("Cross-fitting strategy:", strategy)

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
