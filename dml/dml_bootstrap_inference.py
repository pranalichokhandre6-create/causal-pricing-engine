from pathlib import Path

import numpy as np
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


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("Loading product-level dataset...")

df = pd.read_csv(INPUT_FILE)

print("Products:", len(df))


# --------------------------------------------------
# 3. DEFINE OUTCOMES
# --------------------------------------------------

outcomes = OUTCOMES


# --------------------------------------------------
# 4-5. SHARED CROSS-FITTED PLR ESTIMATOR
# --------------------------------------------------

def estimate_dml(data, outcome_name, seed):

    result, strategy = estimate_plr(
        data,
        outcome_name,
        seed=seed
    )

    return result["estimated_effect"]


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
