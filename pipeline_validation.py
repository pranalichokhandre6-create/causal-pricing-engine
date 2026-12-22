import project_config as cfg

from pathlib import Path

import json

import numpy as np
import pandas as pd

from pandas.api.types import (
    is_bool_dtype,
    is_integer_dtype,
    is_numeric_dtype
)


class ValidationError(ValueError):
    """Raised when a pipeline validation contract is violated."""


def require(condition, message):

    if not condition:
        raise ValidationError(message)


def load_contracts(root):

    path = Path(root) / "validation_contracts.json"

    require(path.is_file(), f"Missing contract file: {path}")

    with path.open(encoding="utf-8") as file:
        contracts = json.load(file)

    require(
        contracts["contract_version"] == 1,
        "Unsupported validation contract version."
    )

    return contracts


def validate_csv(path, contract, expected_rows=None):

    path = Path(path)

    require(path.is_file(), f"Missing CSV file: {path}")

    require(
        path.stat().st_size > 0,
        f"Empty CSV file: {path.name}"
    )

    try:

        frame = pd.read_csv(path)

    except Exception as error:

        raise ValidationError(
            f"Unable to read {path.name}: {error}"
        ) from error

    require(
        not frame.empty,
        f"No observations in {path.name}"
    )

    require(
        frame.columns.tolist() == contract["columns"],
        f"Unexpected CSV schema in {path.name}"
    )

    require(
        not frame.isna().any().any(),
        f"Missing values in {path.name}"
    )

    if expected_rows is None:
        expected_rows = contract.get("expected_rows")

    if expected_rows is not None:

        require(
            len(frame) == expected_rows,
            f"Unexpected observation count in {path.name}: "
            f"{len(frame)} instead of {expected_rows}"
        )

    for column, expected_type in contract["types"].items():

        series = frame[column]

        if expected_type == "boolean":

            valid = is_bool_dtype(series.dtype)

        elif expected_type == "integer":

            valid = (
                is_integer_dtype(series.dtype)
                and not is_bool_dtype(series.dtype)
            )

        elif expected_type == "number":

            valid = (
                is_numeric_dtype(series.dtype)
                and not is_bool_dtype(series.dtype)
            )

        elif expected_type == "string":

            valid = series.map(
                lambda value: (
                    isinstance(value, str)
                    and bool(value.strip())
                )
            ).all()

        else:

            raise ValidationError(
                f"Unknown contract type: {expected_type}"
            )

        require(
            valid,
            f"Invalid data type in {path.name}: {column}"
        )

        if expected_type in {"number", "integer"}:

            require(
                np.isfinite(
                    series.to_numpy(dtype=float)
                ).all(),
                f"Non-finite values in {path.name}: {column}"
            )

    require(
        not frame.duplicated().any(),
        f"Duplicate rows in {path.name}"
    )

    require(
        not frame.duplicated(
            contract["unique_key"]
        ).any(),
        f"Duplicate record keys in {path.name}"
    )

    if "category_counts" in contract:

        counts = {
            str(key): int(value)
            for key, value in
            frame.groupby("category").size().items()
        }

        require(
            counts == contract["category_counts"],
            f"Unexpected category counts in {path.name}"
        )

    return frame


def validate_raw_datasets(root, contracts):

    root = Path(root)

    config_path = (
        root / "data_generation" /
        "generation_config.json"
    )

    require(
        config_path.is_file(),
        "Missing generation configuration."
    )

    with config_path.open(encoding="utf-8") as file:
        config = json.load(file)

    dataset = config["dataset"]

    categories = config["categories"]

    marketplaces = config["marketplaces"]

    treatment = config["treatment"]

    spillover = config["spillover"]

    n_products = dataset["number_of_products"]

    n_days = dataset["number_of_days"]

    n_markets = dataset["number_of_marketplaces"]

    n_observations = dataset["expected_observations"]

    intervention = treatment["intervention_day"]

    treated_market = treatment["treatment_marketplace"]

    require(
        n_products > 0
        and n_days > 0
        and n_markets > 0,
        "Invalid configured dataset dimensions."
    )

    require(
        sum(categories.values()) == n_products,
        "Configured category counts are inconsistent."
    )

    require(
        len(marketplaces) == len(set(marketplaces))
        == n_markets,
        "Configured marketplace counts are inconsistent."
    )

    require(
        n_products * n_days * n_markets
        == n_observations,
        "Configured observation count is inconsistent."
    )

    require(
        1 < intervention <= n_days,
        "Invalid configured intervention day."
    )

    require(
        treated_market in marketplaces,
        "Unknown configured treatment marketplace."
    )

    affected_marketplaces = spillover[
        "affected_marketplaces"
    ]

    require(
        set(affected_marketplaces).issubset(
            set(marketplaces) - {treated_market}
        ),
        "Invalid spillover marketplace configuration."
    )

    raw = root / "data/raw"

    raw_contracts = contracts["raw_csv"]

    products = validate_csv(
        raw / "products.csv",
        raw_contracts["products.csv"],
        n_products
    )

    panel = validate_csv(
        raw / "daily_marketplace_panel.csv",
        raw_contracts["daily_marketplace_panel.csv"],
        n_observations
    )

    truth = validate_csv(
        raw / "ground_truth_effects.csv",
        raw_contracts["ground_truth_effects.csv"],
        n_observations
    )

    require(
        products.groupby("category").size().to_dict()
        == categories,
        "Unexpected product category counts."
    )

    require(
        set(products["treatment_group"])
        == {"treated", "control"},
        "Invalid product treatment labels."
    )

    treated = products["treatment_group"].eq("treated")

    require(
        treated.equals(
            products["treated_in_flipkart"]
        ),
        "Product treatment flags are inconsistent."
    )

    require(
        int(treated.sum())
        == treatment["total_treated_products"],
        "Unexpected treated product count."
    )

    require(
        int((~treated).sum())
        == treatment["total_control_products"],
        "Unexpected control product count."
    )

    for category in categories:

        group = products.loc[
            products["category"].eq(category)
        ]

        require(
            group["treatment_group"].eq("treated").sum()
            == treatment["treated_products_per_category"],
            f"Invalid treated count for {category}"
        )

        require(
            group["treatment_group"].eq("control").sum()
            == treatment["control_products_per_category"],
            f"Invalid control count for {category}"
        )

    for column in [
        "base_price",
        "base_demand",
        "price_elasticity",
        "selection_weight"
    ]:

        require(
            products[column].gt(0).all(),
            f"Non-positive product values: {column}"
        )

    require(
        set(panel["product_id"])
        == set(products["product_id"]),
        "Panel product coverage is inconsistent."
    )

    require(
        set(panel["marketplace"]) == set(marketplaces),
        "Invalid panel marketplace coverage."
    )

    market_counts = panel.groupby("marketplace").size()

    require(
        market_counts.eq(n_products * n_days).all(),
        "Unexpected marketplace observation counts."
    )

    require(
        set(panel["day_number"])
        == set(range(1, n_days + 1)),
        "Invalid panel day-number coverage."
    )

    expected_dates = pd.date_range(
        start=dataset["start_date"],
        periods=n_days,
        freq="D"
    ).strftime("%Y-%m-%d")

    date_map = dict(
        enumerate(expected_dates, start=1)
    )

    require(
        panel["date"].eq(
            panel["day_number"].map(date_map)
        ).all(),
        "Panel date and day-number mismatch."
    )

    product_day_counts = panel.groupby(
        ["product_id", "marketplace"]
    ).size()

    require(
        len(product_day_counts) == n_products * n_markets
        and product_day_counts.eq(n_days).all(),
        "Incomplete product-marketplace panel."
    )

    product_index = products.set_index("product_id")

    for column in [
        "product_name",
        "category",
        "treatment_group"
    ]:

        expected = panel["product_id"].map(
            product_index[column]
        )

        require(
            panel[column].eq(expected).all(),
            f"Product-panel label mismatch: {column}"
        )

    for column in ["base_price", "base_demand"]:

        expected = panel["product_id"].map(
            product_index[column]
        )

        require(
            np.allclose(
                panel[column],
                expected,
                rtol=1e-9,
                atol=1e-6
            ),
            f"Product-panel numerical mismatch: {column}"
        )

    for column in [
        "promotion",
        "festival",
        "direct_treatment",
        "spillover_treatment",
        "post_treatment"
    ]:

        require(
            panel[column].isin([0, 1]).all(),
            f"Invalid binary indicator: {column}"
        )

    expected_post = panel["day_number"].ge(
        intervention
    )

    require(
        panel["post_treatment"].eq(
            expected_post.astype(int)
        ).all(),
        "Invalid post-treatment indicator."
    )

    treated_panel = panel["treatment_group"].eq(
        "treated"
    )

    direct = (
        treated_panel
        & expected_post
        & panel["marketplace"].eq(treated_market)
    )

    require(
        panel["direct_treatment"].eq(
            direct.astype(int)
        ).all(),
        "Invalid direct treatment assignment."
    )

    spill = (
        treated_panel
        & expected_post
        & panel["marketplace"].isin(
            affected_marketplaces
        )
        & bool(spillover["enabled"])
    )

    require(
        panel["spillover_treatment"].eq(
            spill.astype(int)
        ).all(),
        "Invalid spillover treatment assignment."
    )

    for column in [
        "base_price",
        "selling_price",
        "untreated_price",
        "competitor_avg_price",
        "base_demand",
        "seasonal_factor"
    ]:

        require(
            panel[column].gt(0).all(),
            f"Non-positive panel values: {column}"
        )

    for column in [
        "starting_inventory",
        "demand",
        "units_sold",
        "ending_inventory",
        "revenue",
        "expected_demand"
    ]:

        require(
            panel[column].ge(0).all(),
            f"Negative panel values: {column}"
        )

    require(
        panel["units_sold"].le(
            panel["starting_inventory"]
        ).all(),
        "Units sold exceed starting inventory."
    )

    require(
        panel["units_sold"].le(
            panel["demand"]
        ).all(),
        "Units sold exceed demand."
    )

    require(
        panel["ending_inventory"].eq(
            panel["starting_inventory"]
            - panel["units_sold"]
        ).all(),
        "Ending inventory identity failed."
    )

    require(
        np.allclose(
            panel["revenue"],
            panel["selling_price"] * panel["units_sold"],
            rtol=1e-9,
            atol=1e-6
        ),
        "Revenue calculation identity failed."
    )

    key = ["date", "product_id", "marketplace"]

    panel_keys = pd.MultiIndex.from_frame(
        panel[key]
    )

    truth_keys = pd.MultiIndex.from_frame(
        truth[key]
    )

    require(
        len(panel_keys.difference(truth_keys)) == 0
        and len(truth_keys.difference(panel_keys)) == 0,
        "Panel and ground-truth keys do not match."
    )

    expected_effect = np.select(
        [direct, spill],
        ["direct_effect", "spillover_effect"],
        default="no_intervention"
    )

    expected_effect_series = pd.Series(
        expected_effect,
        index=panel_keys
    )

    aligned_effect = expected_effect_series.reindex(
        truth_keys
    )

    require(
        (truth["effect_type"].to_numpy()
         == aligned_effect.to_numpy()).all(),
        "Invalid ground-truth effect classification."
    )

    for column in [
        "expected_demand_actual",
        "expected_demand_no_intervention",
        "expected_revenue_actual",
        "expected_revenue_no_intervention"
    ]:

        require(
            truth[column].ge(0).all(),
            f"Negative ground-truth values: {column}"
        )

    return {
        "products": len(products),
        "panel_observations": len(panel),
        "ground_truth_observations": len(truth),
        "categories": len(categories),
        "marketplaces": len(marketplaces),
        "treated_products": int(treated.sum()),
        "control_products": int((~treated).sum()),
        "direct_observations": int(direct.sum()),
        "spillover_observations": int(spill.sum())
    }


def validate_processed_csvs(root, contracts):

    folder = Path(root) / "data/processed"

    validated = {}

    for name, contract in contracts["processed_csv"].items():

        frame = validate_csv(
            folder / name,
            contract
        )

        validated[name] = frame

    return validated


EXPECTED_DML_OUTCOMES = {
    "revenue_change",
    "units_sold_change"
}


def validate_probability(series, label):

    require(
        series.between(0, 1, inclusive="both").all(),
        f"Invalid probability range: {label}"
    )


def validate_close(actual, expected, message):

    require(
        np.allclose(
            np.asarray(actual, dtype=float),
            np.asarray(expected, dtype=float),
            rtol=1e-9,
            atol=1e-6
        ),
        message
    )


def validate_output_values(name, frame):

    if "outcome" in frame.columns and name.startswith("dml_"):

        require(
            set(frame["outcome"]) == EXPECTED_DML_OUTCOMES,
            f"Unexpected DML outcomes: {name}"
        )

    for column in [
        "propensity_score",
        "propensity_min",
        "propensity_max",
        "propensity_mean",
        "empirical_p_value",
        "holm_adjusted_p_value",
        "treated_share"
    ]:

        if column in frame.columns:

            validate_probability(
                frame[column],
                f"{name}: {column}"
            )

    for column in [
        "standard_error",
        "bootstrap_standard_error",
        "pre_treatment_rmse",
        "pre_treatment_mspe",
        "post_treatment_mspe",
        "mae",
        "rmse",
        "MAE",
        "RMSE",
        "absolute_error",
        "squared_error",
        "absolute_difference",
        "control_weight"
    ]:

        if column in frame.columns:

            require(
                frame[column].ge(0).all(),
                f"Negative magnitude in {name}: {column}"
            )

    for column in [
        "correlation",
        "revenue_correlation"
    ]:

        if column in frame.columns:

            require(
                frame[column].between(
                    -1 - 1e-9,
                    1 + 1e-9
                ).all(),
                f"Invalid correlation in {name}: {column}"
            )

    for lower, upper in [
        ("ci_lower", "ci_upper"),
        ("bootstrap_ci_lower", "bootstrap_ci_upper")
    ]:

        if lower in frame and upper in frame:

            require(
                frame[lower].le(frame[upper]).all(),
                f"Invalid confidence interval in {name}"
            )

    if {
        "propensity_min",
        "propensity_mean",
        "propensity_max"
    }.issubset(frame.columns):

        require(
            (
                frame["propensity_min"].le(
                    frame["propensity_mean"]
                )
                & frame["propensity_mean"].le(
                    frame["propensity_max"]
                )
            ).all(),
            f"Inconsistent propensity summary in {name}"
        )

    if name in {
        "scm_optimized_weights.csv",
        "expected_scm_optimized_weights.csv"
    }:

        require(
            frame["weight"].ge(-1e-9).all(),
            f"Negative SCM weights: {name}"
        )

        sums = frame.groupby("category")["weight"].sum()

        validate_close(
            sums,
            np.ones(len(sums)),
            f"SCM weights do not sum to one: {name}"
        )

    if name in {
        "scm_model_summary.csv",
        "expected_scm_model_summary.csv"
    }:

        validate_close(
            frame["weight_sum"],
            np.ones(len(frame)),
            f"Invalid SCM model weight sum: {name}"
        )

        require(
            frame["active_donors"].gt(0).all()
            and frame["active_donors"].le(
                frame["control_donors"]
            ).all(),
            f"Invalid active donor count: {name}"
        )

    if {
        "treated_revenue",
        "synthetic_revenue",
        "revenue_gap"
    }.issubset(frame.columns):

        validate_close(
            frame["revenue_gap"],
            frame["treated_revenue"] -
            frame["synthetic_revenue"],
            f"Incorrect SCM revenue gap: {name}"
        )

    if {
        "treated_expected_revenue",
        "synthetic_expected_revenue",
        "expected_revenue_gap"
    }.issubset(frame.columns):

        validate_close(
            frame["expected_revenue_gap"],
            frame["treated_expected_revenue"] -
            frame["synthetic_expected_revenue"],
            f"Incorrect expected SCM revenue gap: {name}"
        )

    if "treatment" in frame.columns:

        require(
            frame["treatment"].isin([0, 1]).all(),
            f"Invalid treatment labels: {name}"
        )

    if name in {
        "dml_product_level_data.csv",
        "dml_propensity_scores.csv"
    }:

        require(
            frame["treatment"].sum() == cfg.TREATMENT["total_treated_products"],
            f"Unexpected DML treated count: {name}"
        )

        require(
            frame["treatment"].eq(
                frame["treatment_group"]
                .eq("treated").astype(int)
            ).all(),
            f"Inconsistent DML treatment labels: {name}"
        )

        for outcome, post, pre in [
            (
                "revenue_change",
                "post_avg_revenue",
                "pre_avg_revenue"
            ),
            (
                "units_sold_change",
                "post_avg_units_sold",
                "pre_avg_units_sold"
            )
        ]:

            validate_close(
                frame[outcome],
                frame[post] - frame[pre],
                f"Incorrect DML outcome change: {outcome}"
            )

    if name == "dml_common_support_results.csv":

        signed = (
            frame["common_support_effect"]
            - frame["full_sample_effect"]
        )

        validate_close(
            frame["absolute_difference"],
            signed.abs(),
            "Incorrect common-support absolute difference."
        )

        require(
            frame["full_sample_effect"].abs().gt(1e-10).all(),
            "Undefined percentage in current output contract."
        )

        validate_close(
            frame["percentage_difference"],
            signed / frame["full_sample_effect"].abs() * 100,
            "Incorrect common-support percentage difference."
        )

        require(
            frame["common_support_n"].gt(0).all()
            and frame["common_support_n"].le(
                frame["full_sample_n"]
            ).all(),
            "Invalid common-support sample size."
        )

    if name == "dml_bootstrap_individual_estimates.csv":

        require(
            frame["status"].eq("SUCCESS").all(),
            "Unsuccessful individual bootstrap estimates."
        )

        for outcome in EXPECTED_DML_OUTCOMES:

            group = frame.loc[
                frame["outcome"].eq(outcome)
            ]

            require(
                set(group["iteration"]) == set(range(1, cfg.DML["bootstrap_iterations"] + 1)),
                f"Incomplete bootstrap iterations: {outcome}"
            )

            require(
                group["random_seed"].eq(
                    group["iteration"] + cfg.DML["random_seed"]
                ).all(),
                f"Invalid bootstrap iteration seeds: {outcome}"
            )

    if name == "dml_bootstrap_results.csv":

        require(
            frame["valid_bootstrap_runs"].eq(cfg.DML["bootstrap_iterations"]).all(),
            "Incomplete bootstrap summary."
        )

        require(
            frame["failed_bootstrap_runs"].eq(0).all(),
            "Failed bootstrap estimations in published summary."
        )


def validate_png(path):

    from PIL import Image

    path = Path(path)

    require(
        path.is_file(),
        f"Missing visualization: {path.name}"
    )

    try:

        with Image.open(path) as image:

            require(
                image.format == "PNG",
                f"Invalid visualization format: {path.name}"
            )

            require(
                image.width > 0 and image.height > 0,
                "Invalid visualization dimensions."
            )

            image.verify()

        with Image.open(path) as image:
            image.load()

    except Exception as error:

        raise ValidationError(
            f"Unreadable PNG visualization: {path.name}"
        ) from error


def validate_bootstrap_report(path):

    from datetime import datetime

    path = Path(path)

    require(
        path.is_file(),
        "Missing bootstrap execution report."
    )

    with path.open(encoding="utf-8") as file:
        report = json.load(file)

    require(
        report["status"] == "SUCCESS",
        "Bootstrap execution did not succeed."
    )

    require(
        report["estimator"] == "shared_cross_fitted_plr",
        "Unexpected bootstrap estimator."
    )

    require(
        report["random_seed"] == cfg.DML["random_seed"],
        "Unexpected bootstrap seed."
    )

    require(
        report["requested_iterations_per_outcome"] == cfg.DML["bootstrap_iterations"]
        and report["minimum_successful_iterations_per_outcome"] == cfg.DML["bootstrap_iterations"],
        "Unexpected bootstrap completion requirements."
    )

    require(
        report["strict_completion_required"] is True,
        "Strict bootstrap completion is disabled."
    )

    require(
        report["result_published"] is True
        and report["individual_results_published"] is True,
        "Bootstrap results were not published."
    )

    require(
        report["individual_estimates_count"] == cfg.DML["bootstrap_iterations"] * len(EXPECTED_DML_OUTCOMES),
        "Incorrect individual estimate count."
    )

    require(
        report["publication_rollback_failed"] is False,
        "Bootstrap publication rollback failed."
    )

    require(
        report["failures"] == []
        and report["fatal_error"] is None,
        "Bootstrap report contains execution failures."
    )

    require(
        set(report["outcomes"]) == EXPECTED_DML_OUTCOMES,
        "Invalid bootstrap report outcomes."
    )

    for outcome, counts in report["outcomes"].items():

        require(
            counts == {
                "attempted": cfg.DML["bootstrap_iterations"],
                "successful": cfg.DML["bootstrap_iterations"],
                "failed": 0
            },
            f"Invalid bootstrap counts: {outcome}"
        )

    started = datetime.fromisoformat(
        report["started_at_utc"]
    )

    finished = datetime.fromisoformat(
        report["finished_at_utc"]
    )

    require(
        started.tzinfo is not None
        and finished.tzinfo is not None
        and finished >= started,
        "Invalid bootstrap execution timestamps."
    )

    return report


def validate_bootstrap_consistency(
    summary,
    individual,
    main
):

    summary = summary.set_index("outcome")

    main = main.set_index("outcome")

    for outcome in EXPECTED_DML_OUTCOMES:

        estimates = individual.loc[
            individual["outcome"].eq(outcome),
            "estimated_effect"
        ].to_numpy(dtype=float)

        row = summary.loc[outcome]

        validate_close(
            row["original_effect"],
            main.loc[outcome, "estimated_effect"],
            f"Bootstrap baseline mismatch: {outcome}"
        )

        validate_close(
            [
                row["bootstrap_mean"],
                row["bootstrap_standard_error"],
                row["bootstrap_ci_lower"],
                row["bootstrap_ci_upper"]
            ],
            [
                np.mean(estimates),
                np.std(estimates, ddof=1),
                np.percentile(estimates, 2.5),
                np.percentile(estimates, 97.5)
            ],
            f"Bootstrap summary reconstruction failed: {outcome}"
        )


def validate_stage_outputs(root, script, contracts):

    folder = Path(root) / "data/processed"

    require(
        script in contracts["stage_outputs"],
        f"Missing output contract for stage: {script}"
    )

    validated = {}

    for name in contracts["stage_outputs"][script]:

        path = folder / name

        if name.endswith(".csv"):

            frame = validate_csv(
                path,
                contracts["processed_csv"][name]
            )

            validate_output_values(name, frame)

            validated[name] = frame

        elif name.endswith(".png"):

            validate_png(path)

            validated[name] = True

        elif name == "dml_bootstrap_run_report.json":

            validated[name] = validate_bootstrap_report(path)

        else:

            raise ValidationError(
                f"Unsupported output contract: {name}"
            )

    if script == "dml/dml_common_support_analysis.py":

        result = validated[
            "dml_common_support_results.csv"
        ]

        main = validate_csv(
            folder / "dml_results.csv",
            contracts["processed_csv"]["dml_results.csv"]
        )

        merged = result.merge(
            main[["outcome", "estimated_effect"]],
            on="outcome",
            validate="one_to_one"
        )

        require(
            len(merged) == 2,
            "Incomplete common-support baseline comparison."
        )

        validate_close(
            merged["full_sample_effect"],
            merged["estimated_effect"],
            "Common-support and main PLR estimates differ."
        )

        scores = validate_csv(
            folder / "dml_propensity_scores.csv",
            contracts["processed_csv"][
                "dml_propensity_scores.csv"
            ]
        )

        require(
            result["full_sample_n"].eq(len(scores)).all()
            and result["common_support_n"].eq(
                scores["within_common_support"].sum()
            ).all(),
            "Common-support sample counts are inconsistent."
        )

    if script == "dml/dml_bootstrap_inference.py":

        main = validate_csv(
            folder / "dml_results.csv",
            contracts["processed_csv"]["dml_results.csv"]
        )

        validate_bootstrap_consistency(
            validated["dml_bootstrap_results.csv"],
            validated["dml_bootstrap_individual_estimates.csv"],
            main
        )

    return validated



def validate_configuration_contracts(root, contracts):

    config = cfg.load_config(root)

    dataset = config["dataset"]
    treatment = config["treatment"]

    dml = config["analysis"]["dml"]
    scm = config["analysis"]["scm"]

    products = dataset["number_of_products"]
    categories = len(config["categories"])

    days = dataset["number_of_days"]

    pre = treatment["intervention_day"] - 1
    post = days - pre

    controls = treatment["total_control_products"]

    donor_pairs = (
        categories
        * treatment["treated_products_per_category"]
        * treatment["control_products_per_category"]
    )

    expected = {
        "treatment_control_comparison.csv": products,
        "pre_treatment_trends.csv": pre,
        "scm_donor_screening.csv": donor_pairs,
        "scm_counterfactual_series.csv": categories * days,
        "scm_model_summary.csv": categories,
        "scm_optimized_weights.csv": controls,
        "scm_placebo_in_time.csv": categories,
        "scm_ground_truth_daily_comparison.csv": categories * post,
        "scm_ground_truth_summary.csv": categories,
        "scm_placebo_in_space.csv": (
            categories * scm["placebo_space_iterations"]
        ),
        "scm_placebo_in_space_summary.csv": categories,
        "scm_statistical_significance.csv": categories,
        "scm_robustness_results.csv": (
            categories * 2
            * len(scm["robustness_intervention_days"])
        ),
        "expected_scm_counterfactual_series.csv": categories * days,
        "expected_scm_model_summary.csv": categories,
        "expected_scm_optimized_weights.csv": controls,
        "expected_scm_ground_truth_daily_comparison.csv": categories * post,
        "expected_scm_ground_truth_summary.csv": categories,
        "three_model_scm_comparison.csv": (categories + 1) * 3,
        "three_model_scm_daily_comparison.csv": categories * post,
        "dml_product_level_data.csv": products,
        "dml_results.csv": 2,
        "dml_att_results.csv": 2,
        "dml_att_diagnostics.csv": products * 2,
        "dml_propensity_scores.csv": products,
        "dml_common_support_results.csv": 2,
        "dml_bootstrap_results.csv": 2,
        "dml_bootstrap_individual_estimates.csv": (
            dml["bootstrap_iterations"] * 2
        )
    }

    require(
        set(expected) == set(contracts["processed_csv"]),
        "Configuration and CSV contract coverage differ."
    )

    for name, count in expected.items():

        contract = contracts["processed_csv"][name]

        require(
            contract["expected_rows"] == count,
            f"Configuration requires output contract review: {name}"
        )

        if "category_counts" in contract:

            expected_categories = set(config["categories"])

            if name == "three_model_scm_comparison.csv":

                expected_categories.add("OVERALL")

            require(
                set(contract["category_counts"])
                == expected_categories,
                f"Configuration category contract mismatch: {name}"
            )

    return True


def validate_pipeline_preflight(root, scripts, contracts):

    root = Path(root)

    require(
        list(scripts) == list(contracts["stage_outputs"]),
        "Pipeline stage order differs from validation contracts."
    )

    names = []

    for script in scripts:

        require(
            (root / script).is_file(),
            f"Missing analysis script: {script}"
        )

        names.extend(
            contracts["stage_outputs"][script]
        )

    require(
        len(names) == len(set(names)),
        "Duplicate stage output assignments."
    )

    expected = (
        set(contracts["processed_csv"])
        | set(contracts["additional_artifacts"])
    )

    require(
        set(names) == expected,
        "Pipeline output contract coverage is incomplete."
    )

    validate_configuration_contracts(root, contracts)

    return validate_raw_datasets(root, contracts)


def file_signature(path):

    import hashlib

    path = Path(path)

    if not path.is_file():
        return None

    stat = path.stat()

    digest = hashlib.sha256()

    with path.open("rb") as file:

        for block in iter(
            lambda: file.read(1024 * 1024),
            b""
        ):

            digest.update(block)

    return (
        stat.st_size,
        stat.st_mtime_ns,
        stat.st_ctime_ns,
        stat.st_ino,
        digest.hexdigest()
    )


def execute_validated_stage(
    root,
    script,
    contracts,
    python,
    runner=None
):

    import os
    import shutil
    import subprocess
    import tempfile

    root = Path(root)

    if runner is None:
        runner = subprocess.run

    folder = root / "data/processed"

    folder.mkdir(parents=True, exist_ok=True)

    require(
        script in contracts["stage_outputs"],
        f"Missing stage contract: {script}"
    )

    names = contracts["stage_outputs"][script]

    backup = Path(
        tempfile.mkdtemp(
            prefix=".pipeline_backup_",
            dir=folder
        )
    )

    signatures = {}

    try:

        for name in names:

            path = folder / name

            signatures[name] = file_signature(path)

            if signatures[name] is not None:

                shutil.copy2(
                    path,
                    backup / name
                )

    except BaseException:

        shutil.rmtree(backup, ignore_errors=True)

        raise

    try:

        result = runner(
            [str(python), str(root / script)],
            cwd=root,
            check=True,
            text=True
        )

        require(
            result.returncode == 0,
            f"Unsuccessful analysis stage: {script}"
        )

        for name in names:

            path = folder / name

            require(
                path.is_file(),
                f"Missing generated stage output: {name}"
            )

            require(
                file_signature(path) != signatures[name],
                f"Stage output was not regenerated: {name}"
            )

        validated = validate_stage_outputs(
            root,
            script,
            contracts
        )

    except BaseException as original_error:

        rollback_errors = []

        preserved_failure_report = False

        # Preserve a newly written bootstrap failure report
        # so AUD-08 failure diagnostics are not discarded.

        report_name = "dml_bootstrap_run_report.json"

        if script == "dml/dml_bootstrap_inference.py":

            report_path = folder / report_name

            try:

                if (
                    report_path.is_file()
                    and file_signature(report_path)
                    != signatures.get(report_name)
                ):

                    report = json.loads(
                        report_path.read_text(
                            encoding="utf-8"
                        )
                    )

                    preserved_failure_report = (
                        report.get("status") == "FAILED"
                        and report.get("result_published") is False
                    )

            except Exception:

                preserved_failure_report = False

        for name in names:

            path = folder / name

            if (
                name == report_name
                and preserved_failure_report
            ):

                continue

            try:

                if signatures[name] is None:

                    if path.exists():
                        path.unlink()

                else:

                    require(
                        (backup / name).is_file(),
                        f"Missing rollback backup: {name}"
                    )

                    os.replace(
                        backup / name,
                        path
                    )

            except Exception as restore_error:

                rollback_errors.append(
                    f"{name}: {restore_error}"
                )

        if rollback_errors:

            raise ValidationError(
                "Stage execution failed and rollback "
                "was incomplete. "
                f"Original error: {original_error}. "
                f"Recovery backups: {backup}. "
                f"Rollback errors: {rollback_errors}"
            ) from original_error

        shutil.rmtree(backup)

        print("Failed-stage outputs restored.")

        if preserved_failure_report:

            print("Latest bootstrap failure report preserved.")

        elif script == "dml/dml_bootstrap_inference.py":

            print(
                "Warning: any restored bootstrap report "
                "describes a previous execution."
            )

        raise

    shutil.rmtree(backup)

    return validated
