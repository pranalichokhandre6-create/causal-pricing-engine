"""
Covariate Balance and Common-Support Diagnostics for ATT Analysis.

Uses existing ATT outputs only.
Does not refit the primary model, change treatment assignments,
trim products, or modify primary ATT estimates.
"""

from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# ---------------------------------------------------------
# 1. PATHS AND CONFIGURATION
# ---------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

PRODUCT_FILE = (
    ROOT / "data" / "processed" / "dml_product_level_data.csv"
)

DIAGNOSTIC_FILE = (
    ROOT / "data" / "processed" / "dml_att_diagnostics.csv"
)

ATT_RESULTS_FILE = (
    ROOT / "data" / "processed" / "dml_att_results.csv"
)

TABLE_DIR = ROOT / "reports" / "balance_tables"
FIGURE_DIR = ROOT / "reports" / "balance_figures"

REPORT_FILE = (
    ROOT / "reports" / "COVARIATE_BALANCE_REPORT.md"
)

CONTINUOUS_COVARIATES = [
    "base_price",
    "base_demand",
    "pre_avg_price",
    "pre_avg_units_sold",
    "pre_avg_revenue",
]

EXPECTED_TREATMENT_COUNTS = {
    0: 80,
    1: 20,
}

EXPECTED_CATEGORIES = 5

EXPECTED_OUTCOMES = {
    "revenue_change",
    "units_sold_change",
}

PROPENSITY_LOWER = 0.01
PROPENSITY_UPPER = 0.99

SMD_THRESHOLD = 0.10
EPSILON = 1e-12


# ---------------------------------------------------------
# 2. BASIC VALIDATION HELPER
# ---------------------------------------------------------

def require(condition, message):

    if not condition:
        raise ValueError(message)


# ---------------------------------------------------------
# 3. LOAD INPUT FILES
# ---------------------------------------------------------

def load_inputs():

    for path in (
        PRODUCT_FILE,
        DIAGNOSTIC_FILE,
        ATT_RESULTS_FILE,
    ):

        require(
            path.exists(),
            f"Required input file not found: {path}"
        )

    products = pd.read_csv(PRODUCT_FILE)

    diagnostics = pd.read_csv(DIAGNOSTIC_FILE)

    att_results = pd.read_csv(ATT_RESULTS_FILE)

    return products, diagnostics, att_results


# ---------------------------------------------------------
# 4. VALIDATE INPUT DATA
# ---------------------------------------------------------

def validate_inputs(products, diagnostics, att_results):

    required_product_cols = {
        "product_id",
        "category",
        "treatment",
        *CONTINUOUS_COVARIATES,
    }

    required_diag_cols = {
        "product_id",
        "treatment",
        "outcome",
        "fold",
        "propensity_score",
        "propensity_clipped",
        "control_weight",
    }

    require(
        required_product_cols.issubset(products.columns),
        (
            "Product file missing columns: "
            f"{sorted(required_product_cols - set(products.columns))}"
        ),
    )

    require(
        required_diag_cols.issubset(diagnostics.columns),
        (
            "ATT diagnostics missing columns: "
            f"{sorted(required_diag_cols - set(diagnostics.columns))}"
        ),
    )

    require(
        "outcome" in att_results.columns,
        "ATT results file must contain outcome column."
    )

    # Product count
    require(
        len(products) == 100,
        f"Expected 100 products, found {len(products)}."
    )

    # Product IDs
    require(
        products["product_id"].notna().all(),
        "Product IDs contain missing values."
    )

    require(
        products["product_id"].is_unique,
        "Product IDs are not unique."
    )

    # Treatment validation
    require(
        products["treatment"].isin([0, 1]).all(),
        "Treatment must be binary 0/1."
    )

    counts = products["treatment"].value_counts().to_dict()

    require(
        counts == EXPECTED_TREATMENT_COUNTS,
        (
            "Unexpected treatment counts. "
            f"Expected {EXPECTED_TREATMENT_COUNTS}, found {counts}."
        ),
    )

    # Category validation
    require(
        products["category"].notna().all(),
        "Product categories contain missing values."
    )

    require(
        products["category"].nunique() == EXPECTED_CATEGORIES,
        (
            f"Expected {EXPECTED_CATEGORIES} categories, "
            f"found {products['category'].nunique()}."
        ),
    )

    category_counts = (
        products
        .groupby(["category", "treatment"])
        .size()
        .unstack(fill_value=0)
    )

    require(
        (category_counts.get(1, 0) == 4).all(),
        "Expected 4 treated products in each category."
    )

    require(
        (category_counts.get(0, 0) == 16).all(),
        "Expected 16 control products in each category."
    )

    # Continuous covariates
    for column in CONTINUOUS_COVARIATES:

        products[column] = pd.to_numeric(
            products[column],
            errors="coerce"
        )

        require(
            products[column].notna().all(),
            f"{column} contains missing/non-numeric values."
        )

        require(
            np.isfinite(products[column]).all(),
            f"{column} contains non-finite values."
        )

    # Outcomes
    require(
        set(diagnostics["outcome"].unique()) == EXPECTED_OUTCOMES,
        (
            "Unexpected outcomes found: "
            f"{set(diagnostics['outcome'].unique())}"
        ),
    )

    require(
        len(diagnostics) == 200,
        (
            "Expected 200 ATT diagnostic rows, "
            f"found {len(diagnostics)}."
        ),
    )

    # One record per product and outcome
    require(
        not diagnostics.duplicated(
            ["product_id", "outcome"]
        ).any(),
        "Duplicate product_id/outcome records found."
    )

    for outcome in EXPECTED_OUTCOMES:

        subset = diagnostics.loc[
            diagnostics["outcome"] == outcome
        ]

        require(
            len(subset) == 100
            and subset["product_id"].nunique() == 100,
            (
                f"{outcome} must contain exactly "
                "one row per product."
            ),
        )

    require(
        set(diagnostics["product_id"]) == set(products["product_id"]),
        "Product IDs differ between product and ATT diagnostics files."
    )

    # Numeric diagnostic columns
    numeric_diag = [
        "treatment",
        "fold",
        "propensity_score",
        "propensity_clipped",
        "control_weight",
    ]

    for column in numeric_diag:

        diagnostics[column] = pd.to_numeric(
            diagnostics[column],
            errors="coerce"
        )

        require(
            diagnostics[column].notna().all(),
            f"ATT diagnostics {column} has invalid values."
        )

        require(
            np.isfinite(diagnostics[column]).all(),
            f"ATT diagnostics {column} has non-finite values."
        )

    require(
        diagnostics["treatment"].isin([0, 1]).all(),
        "Diagnostic treatment must be binary."
    )

    require(
        diagnostics["propensity_score"]
        .between(0, 1, inclusive="both").all(),
        "Raw propensity scores must be within [0, 1]."
    )

    require(
        diagnostics["propensity_clipped"]
        .between(0, 1, inclusive="both").all(),
        "Clipped propensity scores must be within [0, 1]."
    )

    require(
        diagnostics["propensity_clipped"].gt(0).all()
        and diagnostics["propensity_clipped"].lt(1).all(),
        "Clipped propensity scores must be strictly between 0 and 1."
    )

    require(
        diagnostics["control_weight"].ge(0).all(),
        "Control weights must be non-negative."
    )

    # Use revenue_change as reference slice
    reference = diagnostics.loc[
        diagnostics["outcome"] == "revenue_change"
    ].copy()

    reference = reference.sort_values(
        "product_id"
    ).reset_index(drop=True)

    other = diagnostics.loc[
        diagnostics["outcome"] == "units_sold_change"
    ].copy()

    other = other.sort_values(
        "product_id"
    ).reset_index(drop=True)

    # Confirm propensity and weights are identical across outcomes
    compare_cols = [
        "product_id",
        "treatment",
        "fold",
        "propensity_score",
        "propensity_clipped",
        "control_weight",
    ]

    for column in compare_cols:

        if column == "product_id":

            require(
                reference[column].tolist()
                == other[column].tolist(),
                "Product IDs differ across outcome diagnostic slices."
            )

        else:

            require(
                np.allclose(
                    reference[column],
                    other[column],
                    rtol=1e-10,
                    atol=1e-12,
                ),
                f"{column} differs across outcome slices."
            )

    # One-to-one merge
    merged = products.merge(
        reference[
            [
                "product_id",
                "treatment",
                "fold",
                "propensity_score",
                "propensity_clipped",
                "control_weight",
            ]
        ],
        on="product_id",
        how="inner",
        suffixes=("_product", "_diag"),
        validate="one_to_one",
    )

    require(
        len(merged) == 100,
        "One-to-one merge did not produce 100 rows."
    )

    require(
        (
            merged["treatment_product"]
            == merged["treatment_diag"]
        ).all(),
        "Treatment labels differ between product and diagnostics files."
    )

    merged["treatment"] = (
        merged["treatment_product"].astype(int)
    )

    # Verify clipping
    expected_clipped = np.clip(
        merged["propensity_score"].to_numpy(),
        PROPENSITY_LOWER,
        PROPENSITY_UPPER,
    )

    require(
        np.allclose(
            merged["propensity_clipped"],
            expected_clipped,
            rtol=1e-10,
            atol=1e-12,
        ),
        "Stored clipped propensity scores do not match 0.01/0.99 clipping."
    )

    # Independently reconstruct ATT odds weights
    independently_calculated = (
        (1 - merged["treatment"].to_numpy())
        * merged["propensity_clipped"].to_numpy()
        / (1 - merged["propensity_clipped"].to_numpy())
    )

    require(
        np.allclose(
            merged["control_weight"],
            independently_calculated,
            rtol=1e-8,
            atol=1e-10,
        ),
        (
            "Stored control weights do not match "
            "independently reconstructed ATT odds weights."
        ),
    )

    require(
        (
            merged.loc[
                merged["treatment"] == 1,
                "control_weight"
            ].abs() <= 1e-12
        ).all(),
        "Treated product control weights should be zero."
    )

    return merged


# ---------------------------------------------------------
# 5. STANDARDIZED MEAN DIFFERENCE
# ---------------------------------------------------------

def standardized_mean_difference(
    treated_values,
    control_values,
    control_weights,
):

    treated_values = np.asarray(
        treated_values,
        dtype=float
    )

    control_values = np.asarray(
        control_values,
        dtype=float
    )

    control_weights = np.asarray(
        control_weights,
        dtype=float
    )

    treated_mean = float(
        np.mean(treated_values)
    )

    control_mean = float(
        np.mean(control_values)
    )

    weight_sum = float(
        np.sum(control_weights)
    )

    require(
        weight_sum > 0,
        "Control weights must have a positive sum."
    )

    weighted_control_mean = float(
        np.sum(control_values * control_weights)
        / weight_sum
    )

    treated_var = float(
        np.var(treated_values, ddof=1)
    )

    control_var = float(
        np.var(control_values, ddof=1)
    )

    pooled_sd = float(
        np.sqrt((treated_var + control_var) / 2)
    )

    if pooled_sd <= EPSILON:

        if abs(treated_mean - control_mean) <= EPSILON:
            smd_before = 0.0
        else:
            smd_before = np.nan

        if abs(treated_mean - weighted_control_mean) <= EPSILON:
            smd_after = 0.0
        else:
            smd_after = np.nan

    else:

        smd_before = (
            treated_mean - control_mean
        ) / pooled_sd

        smd_after = (
            treated_mean - weighted_control_mean
        ) / pooled_sd

    return (
        treated_mean,
        control_mean,
        weighted_control_mean,
        pooled_sd,
        smd_before,
        smd_after,
    )


# ---------------------------------------------------------
# 6. COVARIATE BALANCE ANALYSIS
# ---------------------------------------------------------

def calculate_balance(data):

    features = []

    # Five continuous covariates
    for name in CONTINUOUS_COVARIATES:

        features.append(
            (
                name,
                "continuous",
                data[name].to_numpy(dtype=float),
            )
        )

    # Five category indicators
    categories = sorted(
        data["category"].unique()
    )

    for category in categories:

        indicator = (
            data["category"] == category
        ).astype(float).to_numpy()

        features.append(
            (
                f"category_{category}",
                "category_indicator",
                indicator,
            )
        )

    rows = []

    for feature, feature_type, values in features:

        local = data[
            ["treatment", "control_weight"]
        ].copy()

        local["value"] = values

        treated = local.loc[
            local["treatment"] == 1,
            "value"
        ].to_numpy()

        controls = local.loc[
            local["treatment"] == 0,
            "value"
        ].to_numpy()

        weights = local.loc[
            local["treatment"] == 0,
            "control_weight"
        ].to_numpy()

        (
            treated_mean,
            control_mean,
            weighted_control_mean,
            pooled_sd,
            smd_before,
            smd_after,
        ) = standardized_mean_difference(
            treated,
            controls,
            weights,
        )

        abs_before = (
            abs(smd_before)
            if np.isfinite(smd_before)
            else np.nan
        )

        abs_after = (
            abs(smd_after)
            if np.isfinite(smd_after)
            else np.nan
        )

        improved = (
            bool(abs_after < abs_before - 1e-12)
            if np.isfinite(abs_before)
            and np.isfinite(abs_after)
            else False
        )

        within_threshold = (
            bool(abs_after <= SMD_THRESHOLD)
            if np.isfinite(abs_after)
            else False
        )

        if (
            not np.isfinite(smd_before)
            or not np.isfinite(smd_after)
        ):

            status = "undefined_zero_variance"

        elif within_threshold:

            status = "within_threshold"

        elif improved:

            status = "improved_but_above_threshold"

        else:

            status = "not_improved"

        rows.append(
            {
                "feature": feature,
                "feature_type": feature_type,
                "treated_mean": treated_mean,
                "control_mean": control_mean,
                "weighted_control_mean": weighted_control_mean,
                "pooled_sd": pooled_sd,
                "smd_before": smd_before,
                "smd_after": smd_after,
                "abs_smd_before": abs_before,
                "abs_smd_after": abs_after,
                "improved": improved,
                "within_threshold": within_threshold,
                "status": status,
            }
        )

    return pd.DataFrame(rows)


# ---------------------------------------------------------
# 7. COMMON SUPPORT ANALYSIS
# ---------------------------------------------------------

def calculate_support(data):

    treated = data.loc[
        data["treatment"] == 1
    ]

    controls = data.loc[
        data["treatment"] == 0
    ]

    lower = max(
        treated["propensity_score"].min(),
        controls["propensity_score"].min(),
    )

    upper = min(
        treated["propensity_score"].max(),
        controls["propensity_score"].max(),
    )

    has_overlap = lower <= upper

    rows = []

    for group_name, frame in (
        ("treated", treated),
        ("control", controls),
    ):

        if has_overlap:

            inside = frame[
                "propensity_score"
            ].between(
                lower,
                upper,
                inclusive="both",
            )

        else:

            inside = pd.Series(
                False,
                index=frame.index,
            )

        rows.append(
            {
                "group": group_name,
                "total_products": len(frame),
                "min_propensity": frame["propensity_score"].min(),
                "max_propensity": frame["propensity_score"].max(),
                "mean_propensity": frame["propensity_score"].mean(),
                "median_propensity": frame["propensity_score"].median(),
                "support_lower": lower if has_overlap else np.nan,
                "support_upper": upper if has_overlap else np.nan,
                "within_support": int(inside.sum()),
                "outside_support": int((~inside).sum()),
                "within_support_pct": float(
                    inside.mean() * 100
                ),
            }
        )

    if has_overlap:

        outside_mask = ~data[
            "propensity_score"
        ].between(
            lower,
            upper,
            inclusive="both",
        )

    else:

        outside_mask = pd.Series(
            True,
            index=data.index,
        )

    outside_ids = data.loc[
        outside_mask,
        [
            "product_id",
            "treatment",
            "propensity_score",
        ],
    ].copy()

    outside_ids["group"] = (
        outside_ids["treatment"].map(
            {
                1: "treated",
                0: "control",
            }
        )
    )

    return (
        pd.DataFrame(rows),
        outside_ids,
        lower,
        upper,
        has_overlap,
    )


# ---------------------------------------------------------
# 8. ATT WEIGHT DIAGNOSTICS
# ---------------------------------------------------------

def calculate_weight_summary(data):

    controls = data.loc[
        data["treatment"] == 0
    ].copy()

    weights = controls[
        "control_weight"
    ].to_numpy(dtype=float)

    require(
        len(weights) == 80,
        f"Expected 80 control weights, found {len(weights)}."
    )

    require(
        np.isfinite(weights).all()
        and (weights >= 0).all(),
        "Control weights must be finite and non-negative."
    )

    weight_sum = float(
        weights.sum()
    )

    require(
        weight_sum > 0,
        "Control weights must have positive sum."
    )

    ess = float(
        weight_sum ** 2
        / np.sum(weights ** 2)
    )

    require(
        0 < ess <= len(weights) + 1e-9,
        f"Invalid effective sample size: {ess}"
    )

    normalized = weights / weight_sum

    controls["normalized_weight"] = normalized

    high_weight = controls.sort_values(
        "normalized_weight",
        ascending=False,
    ).head(10)

    clipped_count = int(
        np.sum(
            ~np.isclose(
                data["propensity_score"],
                data["propensity_clipped"],
                rtol=0,
                atol=1e-12,
            )
        )
    )

    summary = pd.DataFrame(
        [
            {
                "control_products": len(weights),
                "weight_min": float(np.min(weights)),
                "weight_max": float(np.max(weights)),
                "weight_mean": float(np.mean(weights)),
                "weight_median": float(np.median(weights)),
                "weight_p95": float(
                    np.percentile(weights, 95)
                ),
                "weight_sum": weight_sum,
                "effective_control_sample_size": ess,
                "max_normalized_weight_share": float(
                    np.max(normalized)
                ),
                "clipped_propensity_count": clipped_count,
            }
        ]
    )

    return summary, controls, high_weight


# ---------------------------------------------------------
# 9. GENERATE FIGURES
# ---------------------------------------------------------

def make_figures(
    balance,
    data,
    lower,
    upper,
    has_overlap,
    controls,
):

    FIGURE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Love plot
    plot_data = balance.loc[
        balance["feature_type"] == "continuous"
    ].copy()

    y = np.arange(
        len(plot_data)
    )

    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    ax.scatter(
        plot_data["smd_before"],
        y,
        marker="o",
        label="Before weighting",
    )

    ax.scatter(
        plot_data["smd_after"],
        y,
        marker="s",
        label="After ATT weighting",
    )

    for idx, row in enumerate(
        plot_data.itertuples()
    ):

        ax.plot(
            [
                row.smd_before,
                row.smd_after,
            ],
            [
                idx,
                idx,
            ],
            linewidth=1,
        )

    ax.axvline(
        0,
        linewidth=1,
    )

    ax.axvline(
        SMD_THRESHOLD,
        linestyle="--",
        linewidth=1,
        label="±0.10 threshold",
    )

    ax.axvline(
        -SMD_THRESHOLD,
        linestyle="--",
        linewidth=1,
    )

    ax.set_yticks(y)

    ax.set_yticklabels(
        plot_data["feature"]
    )

    ax.set_xlabel(
        "Standardized mean difference"
    )

    ax.set_title(
        "Covariate balance before and after ATT weighting"
    )

    ax.invert_yaxis()

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        FIGURE_DIR / "covariate_balance_love_plot.png",
        dpi=180,
    )

    plt.close(fig)

    # Propensity overlap histogram
    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    ax.hist(
        data.loc[
            data["treatment"] == 0,
            "propensity_score",
        ],
        bins=15,
        alpha=0.65,
        label="Control",
    )

    ax.hist(
        data.loc[
            data["treatment"] == 1,
            "propensity_score",
        ],
        bins=15,
        alpha=0.65,
        label="Treated",
    )

    if has_overlap:

        ax.axvspan(
            lower,
            upper,
            alpha=0.12,
            label="Empirical common support",
        )

        ax.axvline(
            lower,
            linestyle="--",
            linewidth=1,
        )

        ax.axvline(
            upper,
            linestyle="--",
            linewidth=1,
        )

    ax.set_xlabel(
        "Out-of-fold propensity score"
    )

    ax.set_ylabel(
        "Number of products"
    )

    ax.set_title(
        "Empirical propensity-score overlap"
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        FIGURE_DIR / "propensity_score_overlap.png",
        dpi=180,
    )

    plt.close(fig)

    # ATT weight distribution
    fig, ax = plt.subplots(
        figsize=(9, 5.5)
    )

    ax.hist(
        controls["control_weight"],
        bins=15,
        edgecolor="black",
        alpha=0.75,
    )

    ax.set_xlabel(
        "ATT control odds weight"
    )

    ax.set_ylabel(
        "Number of control products"
    )

    ax.set_title(
        "Distribution of ATT control weights"
    )

    fig.tight_layout()

    fig.savefig(
        FIGURE_DIR / "att_weight_distribution.png",
        dpi=180,
    )

    plt.close(fig)


# ---------------------------------------------------------
# 10. REPORT FORMATTING
# ---------------------------------------------------------

def fmt(value, digits=4):

    if pd.isna(value):
        return "undefined"

    return f"{value:.{digits}f}"


# ---------------------------------------------------------
# 11. BUILD MARKDOWN REPORT
# ---------------------------------------------------------

def build_report(
    balance,
    support,
    outside_ids,
    weight_summary,
    high_weight,
    data,
    lower,
    upper,
    has_overlap,
    att_results,
):

    continuous = balance.loc[
        balance["feature_type"] == "continuous"
    ]

    improved_count = int(
        continuous["improved"].sum()
    )

    threshold_count = int(
        continuous["within_threshold"].sum()
    )

    treated_support = support.loc[
        support["group"] == "treated"
    ].iloc[0]

    control_support = support.loc[
        support["group"] == "control"
    ].iloc[0]

    ws = weight_summary.iloc[0]

    clipped_count = int(
        ws["clipped_propensity_count"]
    )

    lines = [

        "# Covariate Balance and Common-Support Diagnostics",

        "",

        "## 1. Objective and scope",

        "",

        (
            "This analysis independently evaluates pretreatment "
            "covariate comparability and empirical propensity-score "
            "overlap for the existing cross-fitted doubly robust "
            "ATT analysis. It uses stored out-of-fold propensity "
            "scores and ATT control weights. It does not refit "
            "the primary model, change treatment assignments, "
            "trim products, or recalculate primary ATT estimates."
        ),

        "",

        (
            "The dataset is synthetic/simulated. These diagnostics "
            "describe the supplied experiment and do not establish "
            "real-world marketplace effects or causal identification."
        ),

        "",

        "## 2. Data and validation",

        "",

        (
            f"- Product-level records: {len(data)} "
            f"(treated: {int(data['treatment'].sum())}; "
            f"controls: {int((data['treatment'] == 0).sum())})."
        ),

        (
            f"- Product categories: {data['category'].nunique()} "
            "(four treated and sixteen controls per category validated)."
        ),

        (
            "- ATT diagnostic records: 200 (100 per outcome); "
            "the revenue-change slice was used after confirming "
            "propensity, fold, treatment and weight values matched "
            "across outcomes."
        ),

        f"- Clipped propensity scores: {clipped_count}.",

        (
            "- Product IDs, treatment labels, numeric covariates, "
            "propensity ranges, one-to-one joins, and stored weight "
            "reconstruction were validated."
        ),

        "",

        "## 3. Methodology",

        "",

        (
            "Five continuous pretreatment covariates were evaluated: "
            "base price, base demand, pretreatment average price, "
            "pretreatment average units sold, and pretreatment "
            "average revenue. Five category-indicator covariates "
            "were also included."
        ),

        "",

        (
            "The signed standardized mean difference (SMD) before "
            "weighting is the treated mean minus the unweighted "
            "control mean, divided by the pooled sample standard "
            "deviation. The same fixed, unweighted pooled standard "
            "deviation is used after weighting. The weighted control "
            "mean uses stored ATT control odds weights, independently "
            "checked against e/(1-e) for controls."
        ),

        "",

        (
            "Weights are normalized only when calculating weighted "
            "means; stored weights are not modified."
        ),

        "",

        (
            "An absolute SMD of 0.10 is used as a practical screening "
            "threshold, not as proof of exchangeability. A zero pooled "
            "standard deviation with unequal means is reported as undefined."
        ),

        "",

        (
            "Empirical common support is the intersection of the "
            "observed treated and control raw propensity-score ranges. "
            "Interval boundaries are included. Products outside this "
            "interval are listed descriptively; none are removed from "
            "the primary ATT estimator."
        ),

        "",

        "## 4. Covariate balance results",

        "",

        (
            "| Feature | SMD before | SMD after | "
            "Absolute SMD after | Improved | Within 0.10 |"
        ),

        "|---|---:|---:|---:|---|---|",
    ]

    for row in balance.itertuples():

        lines.append(
            f"| {row.feature} "
            f"| {fmt(row.smd_before)} "
            f"| {fmt(row.smd_after)} "
            f"| {fmt(row.abs_smd_after)} "
            f"| {'Yes' if row.improved else 'No'} "
            f"| {'Yes' if row.within_threshold else 'No'} |"
        )

    lines += [

        "",

        (
            f"Among the five continuous covariates, "
            f"{improved_count}/5 improved in absolute SMD and "
            f"{threshold_count}/5 reached the 0.10 threshold."
        ),

        "",

        "## 5. Common-support results",

        "",

        (
            f"- Empirical common-support interval: "
            f"[{lower:.6f}, {upper:.6f}]."
            if has_overlap
            else "- No empirical common-support interval was found."
        ),

        (
            f"- Treated products within support: "
            f"{int(treated_support['within_support'])}/"
            f"{int(treated_support['total_products'])} "
            f"({treated_support['within_support_pct']:.2f}%)."
        ),

        (
            f"- Control products within support: "
            f"{int(control_support['within_support'])}/"
            f"{int(control_support['total_products'])} "
            f"({control_support['within_support_pct']:.2f}%)."
        ),

        "",

        "Products outside the empirical common-support interval:",

        "",
    ]

    if outside_ids.empty:

        lines.append("- None.")

    else:

        lines.append(
            "| Product ID | Group | Raw propensity |"
        )

        lines.append(
            "|---|---|---:|"
        )

        for row in outside_ids.itertuples():

            lines.append(
                f"| {row.product_id} "
                f"| {row.group} "
                f"| {row.propensity_score:.6f} |"
            )

    lines += [

        "",

        (
            "The interval is a descriptive range-overlap diagnostic, "
            "not a formal proof of positivity. No product was trimmed "
            "and the primary ATT estimate was not changed."
        ),

        "",

        "## 6. ATT control-weight diagnostics",

        "",

        f"- Number of controls: {int(ws['control_products'])}.",

        (
            f"- Weight minimum / maximum: "
            f"{ws['weight_min']:.6f} / {ws['weight_max']:.6f}."
        ),

        (
            f"- Weight mean / median / 95th percentile: "
            f"{ws['weight_mean']:.6f} / "
            f"{ws['weight_median']:.6f} / "
            f"{ws['weight_p95']:.6f}."
        ),

        f"- Sum of control weights: {ws['weight_sum']:.6f}.",

        (
            f"- Effective control sample size: "
            f"{ws['effective_control_sample_size']:.6f}."
        ),

        (
            f"- Maximum normalized control-weight share: "
            f"{ws['max_normalized_weight_share']:.6f}."
        ),

        f"- Clipped propensity count: {clipped_count}.",

        "",

        "Highest normalized control-weight shares:",

        "",

        (
            "| Product ID | Raw propensity | "
            "Control weight | Normalized share |"
        ),

        "|---|---:|---:|---:|",
    ]

    for row in high_weight.itertuples():

        lines.append(
            f"| {row.product_id} "
            f"| {row.propensity_score:.6f} "
            f"| {row.control_weight:.6f} "
            f"| {row.normalized_weight:.6f} |"
        )

    lines += [

        "",

        "## 7. Visualizations",

        "",

        "### Covariate balance love plot",

        "",

        (
            "![Covariate balance love plot]"
            "(balance_figures/covariate_balance_love_plot.png)"
        ),

        "",

        (
            "The plot compares signed SMDs before and after ATT "
            "weighting for continuous pretreatment covariates. "
            "Movement toward zero indicates improved measured balance."
        ),

        "",

        "### Propensity-score overlap",

        "",

        (
            "![Propensity score overlap]"
            "(balance_figures/propensity_score_overlap.png)"
        ),

        "",

        (
            "The shaded interval represents the intersection of "
            "the observed treated and control propensity ranges. "
            "Observations outside it remain in the primary ATT analysis."
        ),

        "",

        "### ATT weight distribution",

        "",

        (
            "![ATT weight distribution]"
            "(balance_figures/att_weight_distribution.png)"
        ),

        "",

        (
            "The histogram shows the dispersion of stored control "
            "odds weights. Concentration in a small number of "
            "controls can reduce effective sample size."
        ),

        "",

        "## 8. Findings and limitations",

        "",

        (
            f"- Continuous covariate balance improved for "
            f"{improved_count} of 5 covariates; "
            f"{threshold_count} of 5 reached the practical "
            "0.10 threshold."
        ),

        (
            f"- The empirical support interval contains "
            f"{int(treated_support['within_support'])} treated and "
            f"{int(control_support['within_support'])} control products."
        ),

        (
            f"- The effective control sample size is "
            f"{ws['effective_control_sample_size']:.4f}, "
            "compared with 80 available controls."
        ),

        (
            "- The diagnostics are based on measured pretreatment "
            "covariates and supplied estimated propensity scores. "
            "They cannot assess unmeasured confounding or establish "
            "conditional parallel trends."
        ),

        (
            "- Existing ATT and legacy PLR estimates are distinct "
            "estimands/methods. PLR results and their bootstrap "
            "intervals are not ATT-specific inference."
        ),

        (
            "- Existing PLR bootstrap results must not be represented "
            "as ATT-specific bootstrap intervals."
        ),

        "",

        "## 9. Recommendations for a potential next stage",

        "",

        (
            "Further work may investigate alternative prespecified "
            "propensity or balancing strategies and sensitivity to "
            "limited overlap. Any such analysis should be separately "
            "specified and validated."
        ),

        "",

        (
            "This diagnostics task does not implement alternative "
            "weights, trim observations, or change the primary ATT estimate."
        ),

        "",

        "## 10. Reproducibility",

        "",

        "Run from the repository root:",

        "",

        "```powershell",

        "python analysis/covariate_balance_diagnostics.py",

        "```",

        "",

        (
            "The script reads existing product-level, ATT diagnostic "
            "and ATT result CSV files and regenerates the three balance "
            "tables, three figures and this report. It does not modify "
            "source data or model outputs."
        ),

        "",
    ]

    REPORT_FILE.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


# ---------------------------------------------------------
# 12. MAIN EXECUTION
# ---------------------------------------------------------

def main():

    TABLE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    FIGURE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print("Loading input files...")

    products, diagnostics, att_results = load_inputs()

    print("Validating input data...")

    data = validate_inputs(
        products,
        diagnostics,
        att_results,
    )

    print("Calculating covariate balance...")

    balance = calculate_balance(data)

    print("Calculating common support...")

    (
        support,
        outside_ids,
        lower,
        upper,
        has_overlap,
    ) = calculate_support(data)

    print("Calculating ATT weight diagnostics...")

    (
        weight_summary,
        controls,
        high_weight,
    ) = calculate_weight_summary(data)

    # Save three CSV tables
    balance.to_csv(
        TABLE_DIR / "covariate_balance_summary.csv",
        index=False,
    )

    support.to_csv(
        TABLE_DIR / "common_support_summary.csv",
        index=False,
    )

    weight_summary.to_csv(
        TABLE_DIR / "att_weight_summary.csv",
        index=False,
    )

    print("Generating figures...")

    make_figures(
        balance,
        data,
        lower,
        upper,
        has_overlap,
        controls,
    )

    print("Generating Markdown report...")

    build_report(
        balance,
        support,
        outside_ids,
        weight_summary,
        high_weight,
        data,
        lower,
        upper,
        has_overlap,
        att_results,
    )

    continuous = balance.loc[
        balance["feature_type"] == "continuous"
    ]

    print("\n" + "=" * 55)

    print(
        "COVARIATE BALANCE AND COMMON-SUPPORT "
        "DIAGNOSTICS COMPLETED"
    )

    print("=" * 55)

    print(
        f"Products validated: {len(data)}"
    )

    print(
        "Continuous covariates improved: "
        f"{int(continuous['improved'].sum())}/5"
    )

    print(
        "Continuous covariates within |SMD| <= 0.10: "
        f"{int(continuous['within_threshold'].sum())}/5"
    )

    if has_overlap:

        print(
            f"Common support: [{lower:.6f}, {upper:.6f}]"
        )

    else:

        print("Common support: none")

    print(
        "Effective control sample size: "
        f"{weight_summary.iloc[0]['effective_control_sample_size']:.6f}"
    )

    print(
        "Clipped propensity scores: "
        f"{int(weight_summary.iloc[0]['clipped_propensity_count'])}"
    )

    print(
        f"Report: {REPORT_FILE.relative_to(ROOT)}"
    )

    print(
        f"Tables: {TABLE_DIR.relative_to(ROOT)}"
    )

    print(
        f"Figures: {FIGURE_DIR.relative_to(ROOT)}"
    )

    print("=" * 55)


if __name__ == "__main__":

    main()