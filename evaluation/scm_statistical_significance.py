
from pathlib import Path
import sys

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from evaluation.scm_placebo_in_space import (
    N_PLACEBO_RUNS,
    RANDOM_SEED
)


ACTUAL_PATH = (
    ROOT / "data/processed/scm_model_summary.csv"
)

PLACEBO_PATH = (
    ROOT / "data/processed/scm_placebo_in_space.csv"
)

OUTPUT_DIR = ROOT / "data/processed"

OUTPUT_PATH = (
    OUTPUT_DIR / "scm_statistical_significance.csv"
)


def load_data():

    actual = pd.read_csv(ACTUAL_PATH)
    placebo = pd.read_csv(PLACEBO_PATH)

    actual_required = {
        "category",
        "pre_treatment_mspe",
        "post_treatment_mspe",
        "mean_post_treatment_gap"
    }

    placebo_required = {
        "category",
        "placebo_run",
        "pre_treatment_rmse",
        "placebo_post_mspe",
        "mean_placebo_gap"
    }

    if not actual_required.issubset(actual.columns):
        raise ValueError(
            "Required columns missing from SCM summary."
        )

    if not placebo_required.issubset(placebo.columns):
        raise ValueError(
            "Required columns missing from placebo file."
        )

    return actual, placebo


def require(condition, message):
    if not condition:
        raise ValueError(message)


def calculate_significance(actual, placebo):

    required = {
        "category",
        "placebo_run",
        "donor_count",
        "pre_treatment_rmse",
        "placebo_pre_mspe",
        "placebo_post_mspe",
        "rmspe_ratio",
        "observed_rmspe_ratio",
        "is_observed_assignment",
        "assignment_mechanism",
        "random_seed"
    }

    require(
        required.issubset(placebo.columns),
        "Required randomization columns missing."
    )

    require(
        not actual.empty and not placebo.empty,
        "Empty SCM input."
    )

    require(
        not actual["category"].duplicated().any(),
        "Duplicate observed SCM categories."
    )

    require(
        not placebo.duplicated(
            ["category", "placebo_run"]
        ).any(),
        "Duplicate Monte Carlo draw identifiers."
    )

    require(
        set(actual["category"]) == set(placebo["category"]),
        "Observed and simulated category coverage differs."
    )

    require(
        not placebo[list(required)].isna().any().any(),
        "Missing randomization values."
    )

    require(
        placebo["assignment_mechanism"].eq(
            "weighted_without_replacement"
        ).all(),
        "Incorrect randomization mechanism."
    )

    require(
        placebo["random_seed"].eq(RANDOM_SEED).all(),
        "Unexpected randomization seed."
    )

    require(
        placebo["is_observed_assignment"]
        .isin([True, False]).all(),
        "Invalid observed-assignment flag."
    )

    results = []

    for _, row in actual.iterrows():

        category = row["category"]

        samples = placebo[
            placebo["category"] == category
        ].copy()

        require(
            len(samples) == N_PLACEBO_RUNS,
            f"Incorrect simulation count: {category}"
        )

        require(
            sorted(samples["placebo_run"].tolist())
            == list(range(1, N_PLACEBO_RUNS + 1)),
            f"Invalid simulation identifiers: {category}"
        )

        require(
            samples["donor_count"].eq(
                row["control_donors"]
            ).all(),
            f"Incorrect donor count: {category}"
        )

        actual_pre = float(row["pre_treatment_mspe"])
        actual_post = float(row["post_treatment_mspe"])

        require(
            np.isfinite([actual_pre, actual_post]).all()
            and actual_pre > 0
            and actual_post >= 0,
            f"Invalid observed SCM statistic: {category}"
        )

        reference_ratio = np.sqrt(
            actual_post / actual_pre
        )

        pre_mspe = samples[
            "placebo_pre_mspe"
        ].to_numpy(dtype=float)

        post_mspe = samples[
            "placebo_post_mspe"
        ].to_numpy(dtype=float)

        require(
            np.isfinite(pre_mspe).all()
            and np.isfinite(post_mspe).all()
            and (pre_mspe > 0).all()
            and (post_mspe >= 0).all(),
            f"Invalid simulated MSPE: {category}"
        )

        ratios = samples[
            "rmspe_ratio"
        ].to_numpy(dtype=float)

        require(
            np.isfinite(ratios).all()
            and np.allclose(
                ratios,
                np.sqrt(post_mspe / pre_mspe),
                rtol=1e-9,
                atol=1e-12
            ),
            f"Incorrect simulated RMSPE ratios: {category}"
        )

        require(
            np.allclose(
                samples["pre_treatment_rmse"] ** 2,
                pre_mspe,
                rtol=1e-9,
                atol=1e-6
            ),
            f"Inconsistent pre-treatment RMSE: {category}"
        )

        observed = samples[
            "observed_rmspe_ratio"
        ].to_numpy(dtype=float)

        actual_ratio = float(observed[0])

        require(
            np.isfinite(observed).all()
            and np.all(observed == actual_ratio)
            and np.isclose(
                actual_ratio,
                reference_ratio,
                rtol=1e-9,
                atol=1e-12
            ),
            f"Observed RMSPE ratio mismatch: {category}"
        )

        observed_mask = samples[
            "is_observed_assignment"
        ].to_numpy(dtype=bool)

        require(
            np.all(ratios[observed_mask] == actual_ratio),
            f"Observed reassignment statistic mismatch: {category}"
        )

        # Upper-tail test using all Monte Carlo draws.
        extreme_count = int(
            np.sum(ratios >= actual_ratio)
        )

        p_value = (
            extreme_count + 1
        ) / (
            N_PLACEBO_RUNS + 1
        )

        median_ratio = float(np.median(ratios))

        require(
            median_ratio > 0,
            f"Invalid median RMSPE ratio: {category}"
        )

        results.append({
            "category": category,
            "actual_post_pre_rmspe_ratio": actual_ratio,
            "placebo_runs": N_PLACEBO_RUNS,
            "placebo_median_rmspe_ratio": median_ratio,
            "actual_to_placebo_median_ratio":
                actual_ratio / median_ratio,
            "extreme_placebo_count": extreme_count,
            "empirical_p_value": p_value,
            "significant_at_5_percent": p_value < 0.05,
            "observed_assignment_draws":
                int(observed_mask.sum()),
            "assignment_mechanism":
                "weighted_without_replacement",
            "random_seed": RANDOM_SEED,
            "inference_reference":
                "assumed_sharp_no_effect_null"
        })

    results_df = pd.DataFrame(results)

    # Holm multiple-testing adjustment.
    p_values = results_df[
        "empirical_p_value"
    ].to_numpy()

    order = np.argsort(p_values)

    m = len(p_values)

    adjusted_sorted = np.minimum(
        np.maximum.accumulate(
            (m - np.arange(m)) * p_values[order]
        ),
        1.0
    )

    adjusted_p = np.empty(m)
    adjusted_p[order] = adjusted_sorted

    results_df["holm_adjusted_p_value"] = adjusted_p

    results_df["holm_significant_at_5_percent"] = (
        adjusted_p < 0.05
    )

    return results_df


def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    actual, placebo = load_data()

    print("SCM and placebo files loaded successfully.")

    results = calculate_significance(
        actual,
        placebo
    )

    results.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print(
        "\n========== STATISTICAL SIGNIFICANCE RESULTS =========="
    )

    print(
        results.round(4).to_string(index=False)
    )

    print("\nInterpretation:")
    print("Assignment-design-compatible Monte Carlo test.")
    print("Reference hypothesis: assumed sharp no-effect null.")
    print("Results depend on assignment and interference assumptions.")
    print("Statistical rejection does not establish effect magnitude.")

    for _, row in results.iterrows():

        if row["empirical_p_value"] < 0.05:

            conclusion = (
                "Statistically unusual relative to "
                "the generated placebo distribution."
            )

        else:

            conclusion = (
                "Not statistically significant at "
                "the 5% level using this placebo test."
            )

        print(
            f"{row['category']}: "
            f"{conclusion}"
        )

    print(f"\nSaved: {OUTPUT_PATH}")


if __name__ == "__main__":

    main()
