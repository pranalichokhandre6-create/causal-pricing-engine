
"""Spillover-aware marketplace aggregate SCM sensitivity diagnostics."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from project_config import load_config

from synthetic_control.scm_weight_optimization import optimize_weights


SPECIFICATIONS = [
    "raw_marketplace_convex",
    "pre_period_level_calibrated"
]


def require(condition, message):

    if not condition:
        raise ValueError(message)


def load_panel(root=ROOT):

    root = Path(root)

    config = load_config(root)

    panel = pd.read_csv(
        root / "data/raw/daily_marketplace_panel.csv"
    )

    required = {
        "date", "day_number", "product_id", "marketplace",
        "category", "treatment_group", "revenue",
        "direct_treatment", "spillover_treatment"
    }

    require(
        required.issubset(panel.columns),
        "Missing required marketplace panel columns."
    )

    require(
        not panel[list(required)].isna().any().any(),
        "Missing marketplace panel values."
    )

    require(
        len(panel) == config["dataset"]["expected_observations"],
        "Invalid marketplace panel size."
    )

    require(
        not panel.duplicated(
            ["date", "product_id", "marketplace"]
        ).any(),
        "Duplicate marketplace observations."
    )

    revenue = panel["revenue"].to_numpy(dtype=float)

    require(
        np.isfinite(revenue).all()
        and (revenue >= 0).all(),
        "Invalid revenue values."
    )

    require(
        set(panel["marketplace"]) == set(config["marketplaces"]),
        "Unexpected marketplace inventory."
    )

    require(
        set(panel["category"]) == set(config["categories"]),
        "Unexpected product categories."
    )

    require(
        panel.groupby("product_id")["treatment_group"]
        .nunique().eq(1).all(),
        "Inconsistent treatment assignment."
    )

    require(
        panel.groupby("product_id")["category"]
        .nunique().eq(1).all(),
        "Inconsistent product categories."
    )

    require(
        set(panel["treatment_group"]) == {"treated", "control"},
        "Unexpected treatment labels."
    )

    treated = panel["treatment_group"].eq("treated")

    post = panel["day_number"].ge(
        config["treatment"]["intervention_day"]
    )

    direct = (
        treated & post
        & panel["marketplace"].eq(
            config["treatment"]["treatment_marketplace"]
        )
    )

    spill = (
        treated & post
        & config["spillover"]["enabled"]
        & panel["marketplace"].isin(
            config["spillover"]["affected_marketplaces"]
        )
    )

    require(
        panel["direct_treatment"].eq(direct.astype(int)).all()
        and panel["spillover_treatment"].eq(spill.astype(int)).all(),
        "Exposure indicators differ from the configured research design."
    )

    calendar = pd.to_datetime(panel["date"])

    expected_day = (
        calendar - pd.Timestamp(config["dataset"]["start_date"])
    ).dt.days + 1

    require(
        panel["day_number"].eq(expected_day).all()
        and expected_day.between(
            1, config["dataset"]["number_of_days"]
        ).all(),
        "Invalid calendar alignment."
    )

    return panel, config


def build_market_trajectories(panel, config, category):

    target_market = config["treatment"]["treatment_marketplace"]

    donor_markets = sorted(
        market for market in config["marketplaces"]
        if market != target_market
    )

    category_panel = panel[
        panel["category"].eq(category)
    ].copy()

    target = category_panel[
        category_panel["marketplace"].eq(target_market)
        & category_panel["treatment_group"].eq("treated")
    ]

    donors = category_panel[
        category_panel["marketplace"].isin(donor_markets)
        & category_panel["treatment_group"].eq("control")
    ]

    require(
        donors["direct_treatment"].eq(0).all()
        and donors["spillover_treatment"].eq(0).all(),
        "Exposed products cannot form the marketplace donor aggregates."
    )

    days = config["dataset"]["number_of_days"]

    treated_per_category = config["treatment"][
        "treated_products_per_category"
    ]

    controls_per_category = config["treatment"][
        "control_products_per_category"
    ]

    require(
        target["product_id"].nunique() == treated_per_category
        and len(target) == days * treated_per_category,
        "Incomplete treated product trajectories."
    )

    donor_ids = set(donors["product_id"])

    require(
        len(donor_ids) == controls_per_category,
        "Invalid donor product inventory."
    )

    for market in donor_markets:

        market_data = donors[
            donors["marketplace"].eq(market)
        ]

        require(
            set(market_data["product_id"]) == donor_ids
            and len(market_data) == days * controls_per_category,
            "Incomplete comparable marketplace donor cohort."
        )

    daily_target = target.groupby(
        ["date", "day_number"]
    )["revenue"].mean().rename("treated_revenue")

    donor_daily = donors.groupby(
        ["date", "day_number", "marketplace"]
    )["revenue"].mean().unstack("marketplace")

    combined = daily_target.to_frame().join(
        donor_daily, how="outer"
    ).sort_index()

    require(
        len(combined) == days
        and not combined.isna().any().any(),
        "Incomplete marketplace-level daily series."
    )

    return combined.reset_index(), donor_markets


def fit_market_scm(target, donors, train_mask, specification):

    target = np.asarray(target, dtype=float)

    donors = np.asarray(donors, dtype=float)

    train_mask = np.asarray(train_mask, dtype=bool)

    require(
        specification in SPECIFICATIONS,
        "Unknown marketplace SCM specification."
    )

    require(
        len(target) == len(donors) == len(train_mask)
        and train_mask.sum() >= 2,
        "Invalid SCM training window."
    )

    factors = np.ones(donors.shape[1])

    if specification == "pre_period_level_calibrated":

        donor_means = donors[train_mask].mean(axis=0)

        target_mean = target[train_mask].mean()

        require(
            (donor_means > 0).all() and target_mean > 0,
            "Level calibration requires positive training means."
        )

        factors = target_mean / donor_means

    adjusted = donors * factors

    weights = optimize_weights(
        target[train_mask],
        adjusted[train_mask]
    )

    require(
        np.isclose(weights.sum(), 1.0)
        and (weights >= 0).all()
        and (weights <= 1).all(),
        "Invalid marketplace weights."
    )

    prediction = adjusted @ weights

    return weights, factors, prediction


def error_metrics(target, predicted):

    residual = target - predicted

    mspe = np.mean(residual ** 2)

    rmse = np.sqrt(mspe)

    denominator = abs(np.mean(target))

    require(
        denominator > 0,
        "Cannot normalize a zero-mean trajectory."
    )

    return mspe, rmse, rmse / denominator


def analyze(panel, config):

    intervention = config["treatment"]["intervention_day"]

    pre_days = intervention - 1

    holdout_days = 60

    require(
        pre_days > holdout_days,
        "Insufficient pretreatment observations for holdout validation."
    )

    summary = []
    daily = []
    weights_output = []

    for category in sorted(config["categories"]):

        series, markets = build_market_trajectories(
            panel, config, category
        )

        y = series["treated_revenue"].to_numpy(dtype=float)

        X = series[markets].to_numpy(dtype=float)

        days = series["day_number"].to_numpy()

        pre = days < intervention

        post = days >= intervention

        training = days <= pre_days - holdout_days

        holdout = pre & ~training

        require(
            holdout.sum() == holdout_days,
            "Invalid pretreatment holdout."
        )

        for specification in SPECIFICATIONS:

            w_train, f_train, predicted_holdout = fit_market_scm(
                y, X, training, specification
            )

            w_full, f_full, predicted_full = fit_market_scm(
                y, X, pre, specification
            )

            holdout_mspe, holdout_rmse, holdout_nrmse = error_metrics(
                y[holdout], predicted_holdout[holdout]
            )

            pre_mspe, pre_rmse, pre_nrmse = error_metrics(
                y[pre], predicted_full[pre]
            )

            gap = y - predicted_full

            summary.append({
                "category": category,
                "specification": specification,
                "donor_marketplaces": len(markets),
                "control_products_per_market": config["treatment"][
                    "control_products_per_category"
                ],
                "training_days": int(training.sum()),
                "holdout_days": int(holdout.sum()),
                "full_pre_days": int(pre.sum()),
                "post_days": int(post.sum()),
                "holdout_mspe": holdout_mspe,
                "holdout_rmse": holdout_rmse,
                "holdout_nrmse": holdout_nrmse,
                "full_pre_mspe": pre_mspe,
                "full_pre_rmse": pre_rmse,
                "full_pre_nrmse": pre_nrmse,
                "mean_post_gap": np.mean(gap[post]),
                "total_post_gap": np.sum(gap[post])
            })

            for phase, weights, factors in [
                ("pre_holdout_training", w_train, f_train),
                ("full_pre_refit", w_full, f_full)
            ]:

                for market, weight, factor in zip(
                    markets, weights, factors
                ):

                    weights_output.append({
                        "category": category,
                        "specification": specification,
                        "fit_phase": phase,
                        "donor_marketplace": market,
                        "weight": float(weight),
                        "level_calibration_factor": float(factor)
                    })

            for idx, row in enumerate(series.itertuples()):

                daily.append({
                    "category": category,
                    "specification": specification,
                    "date": row.date,
                    "day_number": int(row.day_number),
                    "treated_revenue": y[idx],
                    "synthetic_revenue": predicted_full[idx],
                    "revenue_gap": gap[idx],
                    "period": (
                        "pre_treatment" if pre[idx]
                        else "post_treatment"
                    )
                })

    return (
        pd.DataFrame(summary),
        pd.DataFrame(daily),
        pd.DataFrame(weights_output)
    )


def main():

    panel, config = load_panel()

    summary, daily, weights = analyze(panel, config)

    existing = pd.read_csv(
        ROOT / "data/processed/scm_model_summary.csv"
    )

    summary = summary.merge(
        existing[[
            "category", "pre_normalized_rmse",
            "mean_post_treatment_gap"
        ]].rename(columns={
            "pre_normalized_rmse": "product_scm_pre_nrmse",
            "mean_post_treatment_gap": "product_scm_mean_post_gap"
        }),
        on="category",
        validate="many_to_one"
    )

    output = ROOT / "reports/scm_market_diagnostics"

    output.mkdir(parents=True, exist_ok=True)

    summary.to_csv(
        output / "scm_market_model_summary.csv",
        index=False
    )

    daily.to_csv(
        output / "scm_market_counterfactual_series.csv",
        index=False
    )

    weights.to_csv(
        output / "scm_market_optimized_weights.csv",
        index=False
    )

    print("=" * 65)
    print("SPILLOVER-AWARE MARKETPLACE SCM DIAGNOSTICS")
    print("=" * 65)

    print("SCM specifications:", len(SPECIFICATIONS))
    print("Model summary:", summary.shape)
    print("Daily counterfactual series:", daily.shape)
    print("Marketplace weights:", weights.shape)

    print(summary[[
        "category",
        "specification",
        "holdout_nrmse",
        "full_pre_nrmse",
        "product_scm_pre_nrmse",
        "mean_post_gap",
        "product_scm_mean_post_gap"
    ]].round(4).to_string(index=False))

    print("\nDonor eligibility: UNEXPOSED CONTROL AGGREGATES")
    print("Holdout observations used for training: NO")
    print("Post-treatment observations used for training: NO")
    print("Existing product-level SCM modified: NO")
    print("Interpretation: exploratory marketplace sensitivity")
    print("MARKETPLACE SCM DIAGNOSTICS COMPLETED.")


if __name__ == "__main__":

    main()
