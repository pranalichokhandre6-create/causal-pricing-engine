
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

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


def calculate_significance(actual, placebo):

    results = []

    for _, row in actual.iterrows():

        category = row["category"]

        category_placebos = placebo[
            placebo["category"] == category
        ].copy()

        if category_placebos.empty:
            continue

        actual_pre_mspe = row["pre_treatment_mspe"]

        actual_post_mspe = row["post_treatment_mspe"]

        if actual_pre_mspe <= 0:
            raise ValueError(
                f"Invalid actual pre-MSPE for {category}"
            )

        actual_ratio = np.sqrt(
                 actual_post_mspe / actual_pre_mspe
            )

        # Convert placebo pre-treatment RMSE to MSPE.
        category_placebos["pre_mspe"] = (
            category_placebos[
                "pre_treatment_rmse"
            ] ** 2
        )

        category_placebos = category_placebos[
            category_placebos["pre_mspe"] > 0
        ].copy()

        category_placebos["rmspe_ratio"] = np.sqrt(
            category_placebos["placebo_post_mspe"]
                / category_placebos["pre_mspe"]
        )   

        valid_placebos = category_placebos[
            "rmspe_ratio"
        ].dropna()

        n_placebos = len(valid_placebos)

        if n_placebos == 0:
            continue

        # One-sided empirical placebo p-value.
        extreme_count = np.sum(
            valid_placebos >= actual_ratio
        )

        p_value = (
            extreme_count + 1
        ) / (
            n_placebos + 1
        )

        placebo_ratio_median = (
            valid_placebos.median()
        )

        ratio_vs_median = (
            actual_ratio / placebo_ratio_median
            if placebo_ratio_median > 0
            else np.nan
        )

        results.append({

            "category": category,

            "actual_post_pre_rmspe_ratio": (
    actual_ratio
),

            "placebo_runs": n_placebos,

            "placebo_median_rmspe_ratio": (
                placebo_ratio_median
            ),

            "actual_to_placebo_median_ratio": (
                ratio_vs_median
            ),

            "extreme_placebo_count": int(
                extreme_count
            ),

            "empirical_p_value": p_value,

            "significant_at_5_percent": (
                p_value < 0.05
            )

        })


    results_df = pd.DataFrame(results)

    if not results_df.empty:
        p_values = results_df["empirical_p_value"].to_numpy()

        order = np.argsort(p_values)
        sorted_p = p_values[order]

        m = len(sorted_p)

        adjusted_sorted = np.maximum.accumulate(
            (m - np.arange(m)) * sorted_p
        )

        adjusted_sorted = np.minimum(
            adjusted_sorted, 1.0
        )

        adjusted_p = np.empty(m)
        adjusted_p[order] = adjusted_sorted

        results_df["holm_adjusted_p_value"] = adjusted_p

        results_df["holm_significant_at_5_percent"] = (
            results_df["holm_adjusted_p_value"] < 0.05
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
