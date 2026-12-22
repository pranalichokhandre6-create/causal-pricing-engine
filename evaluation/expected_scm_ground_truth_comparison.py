from pathlib import Path as _ConfigPath
import sys as _config_sys
_config_sys.path.insert(0, str(_ConfigPath(__file__).resolve().parents[1]))
import project_config as cfg



from pathlib import Path

import numpy as np
import pandas as pd


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

SCM_PATH = (
    ROOT / "data/processed/expected_scm_counterfactual_series.csv"
)

GROUND_TRUTH_PATH = (
    ROOT / "data/raw/ground_truth_effects.csv"
)

PANEL_PATH = (
    ROOT / "data/raw/daily_marketplace_panel.csv"
)

OUTPUT_DIR = ROOT / "data/processed"

DAILY_OUTPUT = (
    OUTPUT_DIR / "expected_scm_ground_truth_daily_comparison.csv"
)

SUMMARY_OUTPUT = (
    OUTPUT_DIR / "expected_scm_ground_truth_summary.csv"
)

MARKETPLACE = cfg.MARKETPLACE
INTERVENTION_DAY = cfg.INTERVENTION_DAY


# --------------------------------------------------
# LOAD AND VALIDATE DATA
# --------------------------------------------------

def load_data():

    scm = pd.read_csv(SCM_PATH)
    ground_truth = pd.read_csv(GROUND_TRUTH_PATH)
    panel = pd.read_csv(PANEL_PATH)

    required_scm = {
        "category",
        "date",
        "day_number",
        "treated_expected_revenue",
        "synthetic_expected_revenue",
        "expected_revenue_gap"
    }

    required_gt = {
        "date",
        "product_id",
        "marketplace",
        "effect_type",
        "expected_revenue_actual",
        "expected_revenue_no_intervention"
    }

    required_panel = {
        "product_id",
        "category",
        "marketplace",
        "treatment_group"
    }

    for name, df, required in [
        ("SCM", scm, required_scm),
        ("Ground truth", ground_truth, required_gt),
        ("Panel", panel, required_panel)
    ]:
        missing = required - set(df.columns)

        if missing:
            raise ValueError(
                f"{name} file is missing columns: {missing}"
            )

    scm["date"] = pd.to_datetime(scm["date"])
    ground_truth["date"] = pd.to_datetime(
        ground_truth["date"]
    )

    return scm, ground_truth, panel


# --------------------------------------------------
# PREPARE GROUND TRUTH
# --------------------------------------------------

def prepare_ground_truth(ground_truth, panel):

    treated_products = (
        panel[
            (panel["marketplace"] == MARKETPLACE)
            & (panel["treatment_group"] == "treated")
        ][["product_id", "category"]]
        .drop_duplicates()
    )

    gt = ground_truth[
        (ground_truth["marketplace"] == MARKETPLACE)
        & (ground_truth["effect_type"] == "direct_effect")
    ].copy()

    gt = gt.merge(
        treated_products,
        on="product_id",
        how="inner",
        validate="many_to_one"
    )

    gt_daily = (
        gt.groupby(["category", "date"], as_index=False)
        .agg(
            ground_truth_actual_expected_revenue=(
                "expected_revenue_actual", "mean"
            ),
            ground_truth_no_intervention_expected_revenue=(
                "expected_revenue_no_intervention", "mean"
            ),
            treated_product_count=("product_id", "nunique")
        )
    )

    gt_daily["ground_truth_gap"] = (
        gt_daily["ground_truth_actual_expected_revenue"]
        - gt_daily["ground_truth_no_intervention_expected_revenue"]
    )

    return gt_daily


# --------------------------------------------------
# COMPARE SCM WITH GROUND TRUTH
# --------------------------------------------------

def compare_results(scm, gt_daily):

    scm_post = scm[
        scm["day_number"] >= INTERVENTION_DAY
    ].copy()

    comparison = scm_post.merge(
        gt_daily,
        on=["category", "date"],
        how="inner",
        validate="one_to_one"
    )

    if comparison.empty:
        raise ValueError(
            "No matching post-treatment observations found."
        )

    if len(comparison) != 630:
        raise ValueError(
            f"Expected 630 observations, found {len(comparison)}."
        )

    comparison["estimation_error"] = (
        comparison["expected_revenue_gap"]
        - comparison["ground_truth_gap"]
    )

    comparison["absolute_error"] = (
        comparison["estimation_error"].abs()
    )

    comparison["squared_error"] = (
        comparison["estimation_error"] ** 2
    )

    return comparison


# --------------------------------------------------
# CALCULATE CATEGORY-LEVEL METRICS
# --------------------------------------------------

def calculate_metrics(comparison):

    results = []

    for category, group in comparison.groupby("category"):

        estimated = group[
            "expected_revenue_gap"
        ].to_numpy()

        actual = group[
            "ground_truth_gap"
        ].to_numpy()

        errors = estimated - actual

        mae = np.mean(np.abs(errors))
        rmse = np.sqrt(np.mean(errors ** 2))
        bias = np.mean(errors)

        mean_abs_gt = np.mean(np.abs(actual))

        normalized_mae_pct = (
            mae / mean_abs_gt * 100
            if mean_abs_gt > 0 else np.nan
        )

        correlation = (
            np.corrcoef(estimated, actual)[0, 1]
            if np.std(estimated) > 0
            and np.std(actual) > 0
            else np.nan
        )

        results.append({
            "category": category,
            "observations": len(group),
            "mean_scm_gap": np.mean(estimated),
            "mean_ground_truth_gap": np.mean(actual),
            "total_scm_gap": np.sum(estimated),
            "total_ground_truth_gap": np.sum(actual),
            "mae": mae,
            "rmse": rmse,
            "bias": bias,
            "normalized_mae_pct": normalized_mae_pct,
            "correlation": correlation
        })

    return pd.DataFrame(results)


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    scm, ground_truth, panel = load_data()

    print("Files loaded successfully.")

    gt_daily = prepare_ground_truth(
        ground_truth, panel
    )

    comparison = compare_results(
        scm, gt_daily
    )

    summary = calculate_metrics(comparison)

    comparison.to_csv(
        DAILY_OUTPUT, index=False
    )

    summary.to_csv(
        SUMMARY_OUTPUT, index=False
    )

    print("\n========== EXPECTED SCM GROUND-TRUTH COMPARISON ==========")

    print(
        summary.round(4).to_string(index=False)
    )

    print("\n========== OVERALL RESULTS ==========")

    overall_mae = comparison["absolute_error"].mean()

    overall_rmse = np.sqrt(
        comparison["squared_error"].mean()
    )

    overall_bias = comparison["estimation_error"].mean()

    overall_correlation = comparison[
        ["expected_revenue_gap", "ground_truth_gap"]
    ].corr().iloc[0, 1]

    print("Observations:", len(comparison))
    print(f"Overall MAE: {overall_mae:.2f}")
    print(f"Overall RMSE: {overall_rmse:.2f}")
    print(f"Overall Bias: {overall_bias:.2f}")
    print(f"Overall Correlation: {overall_correlation:.4f}")

    print("\nSaved files:")
    print(DAILY_OUTPUT)
    print(SUMMARY_OUTPUT)


if __name__ == "__main__":
    main()
