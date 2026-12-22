
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Causal Pricing Engine",
    page_icon="📊",
    layout="wide"
)

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "processed"

# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("Causal Inference & Synthetic Control Engine")
st.subheader("Algorithmic Pricing Impact Analysis")

st.caption(
    "Research dashboard using a simulated Indian "
    "multi-marketplace e-commerce dataset."
)

st.info(
    "All results are based on synthetic data and "
    "should not be interpreted as real marketplace outcomes."
)

# --------------------------------------------------
# DATA LOADER
# --------------------------------------------------

@st.cache_data
def load_data(filename):
    file_path = DATA_DIR / filename

    if not file_path.exists():
        return None

    return pd.read_csv(file_path)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Navigation")

section = st.sidebar.radio(
    "Select Dashboard Section",
    [
        "Project Overview",
        "Treatment vs Control",
        "Synthetic Control",
        "DML Analysis",
        "Spillover & Robustness",
        "Model Diagnostics"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Causal Pricing Engine | 2026–2027")

# --------------------------------------------------
# SECTION ROUTING
# --------------------------------------------------

st.header(section)

if section == "Project Overview":

    treatment_df = load_data("treatment_control_comparison.csv")
    scm_df = load_data("scm_model_summary.csv")
    dml_df = load_data("dml_results.csv")
    att_df = load_data("dml_att_results.csv")

    if any(df is None for df in [
        treatment_df, scm_df, dml_df, att_df
    ]):
        st.error("Required project datasets are missing.")
    else:
        total_products = len(treatment_df)

        treated_count = treatment_df[
            treatment_df["treated_in_flipkart"].astype(str).str.lower().isin(
                ["true", "1", "yes"]
            )
        ].shape[0]

        control_count = total_products - treated_count

        revenue_effect = att_df.loc[
            att_df["outcome"] == "revenue_change",
            "estimated_effect"
        ]

        units_effect = dml_df.loc[
            dml_df["outcome"] == "units_sold_change",
            "estimated_effect"
        ]

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Products", total_products)
        col2.metric("Treated Products", treated_count)
        col3.metric("Control Products", control_count)

        if not revenue_effect.empty:
            col4.metric(
                "Estimated Daily Revenue ATT",
                f"₹{revenue_effect.iloc[0]:,.2f}"
            )

        st.subheader("Research Configuration")

        st.write("""
        - Marketplaces: Amazon India, Flipkart, Meesho and Myntra
        - Dataset: Synthetic e-commerce panel data
        - Observation Period: 1 January 2025 – 31 December 2025
        - Treatment Marketplace: Flipkart
        - Price Intervention: 10% reduction
        - Spillover Assumption: 5% expected-demand reduction
        """)

        st.subheader("DML Estimator Comparison")

        overview_comparison = pd.concat([
            dml_df[
                ["outcome", "estimated_effect"]
            ].assign(Estimator="Original PLR"),
            att_df[
                ["outcome", "estimated_effect"]
            ].assign(Estimator="Doubly Robust ATT")
        ], ignore_index=True)

        st.dataframe(
            overview_comparison,
            use_container_width=True
        )

        st.caption(
            "ATT targets treated products. PLR and ATT estimates "
            "need not represent identical causal estimands."
        )

        st.subheader("Synthetic Control Model Summary")

        st.dataframe(scm_df, use_container_width=True)

elif section == "Treatment vs Control":

    treatment_df = load_data("treatment_control_comparison.csv")

    if treatment_df is None:
        st.error("Treatment-control dataset is missing.")

    else:
        # Identify treated and control products
        treatment_df["Status"] = treatment_df[
            "treated_in_flipkart"
        ].astype(str).str.lower().isin(["true", "1", "yes"])

        treatment_df["Status"] = treatment_df["Status"].map({
            True: "Treated",
            False: "Control"
        })

        # ----------------------------------
        # 1. PRODUCT DISTRIBUTION
        # ----------------------------------

        st.subheader("Treated vs Control Distribution")

        distribution = (
            treatment_df["Status"]
            .value_counts()
            .reset_index()
        )

        distribution.columns = ["Status", "Products"]

        col1, col2 = st.columns(2)

        col1.metric(
            "Treated Products",
            int((treatment_df["Status"] == "Treated").sum())
        )

        col2.metric(
            "Control Products",
            int((treatment_df["Status"] == "Control").sum())
        )

        fig1 = px.pie(
            distribution,
            names="Status",
            values="Products",
            title="Treatment Group Distribution",
            hole=0.4
        )

        st.plotly_chart(fig1, use_container_width=True)

        # ----------------------------------
        # 2. CATEGORY-WISE ALLOCATION
        # ----------------------------------

        st.subheader("Category-wise Treatment Allocation")

        category_data = (
            treatment_df.groupby(["category", "Status"])
            .size()
            .reset_index(name="Products")
        )

        fig2 = px.bar(
            category_data,
            x="category",
            y="Products",
            color="Status",
            barmode="group",
            title="Treated vs Control Products by Category"
        )

        st.plotly_chart(fig2, use_container_width=True)

        # ----------------------------------
        # 3. AVERAGE SELLING PRICE
        # ----------------------------------

        st.subheader("Average Selling Price Comparison")

        price_data = (
            treatment_df.groupby("Status")["avg_selling_price"]
            .mean()
            .reset_index()
        )

        fig3 = px.bar(
            price_data,
            x="Status",
            y="avg_selling_price",
            color="Status",
            title="Average Selling Price by Group",
            labels={
                "avg_selling_price": "Average Selling Price (₹)",
                "Status": "Product Group"
            }
        )

        st.plotly_chart(fig3, use_container_width=True)

        # ----------------------------------
        # 4. UNITS SOLD AND REVENUE
        # ----------------------------------

        st.subheader("Average Sales Performance")

        sales_data = (
            treatment_df.groupby("Status")[
                ["avg_units_sold", "avg_revenue"]
            ]
            .mean()
            .reset_index()
            .melt(
                id_vars="Status",
                var_name="Metric",
                value_name="Average Value"
            )
        )

        fig4 = px.bar(
            sales_data,
            x="Status",
            y="Average Value",
            color="Metric",
            barmode="group",
            title="Average Units Sold and Revenue by Group"
        )

        st.plotly_chart(fig4, use_container_width=True)

        # ----------------------------------
        # 5. DATA TABLE
        # ----------------------------------

        st.subheader("Treatment-Control Product Data")

        st.dataframe(
            treatment_df,
            use_container_width=True
        )

elif section == "Synthetic Control":

    st.subheader("SCM Methodology and Benchmark Diagnostics")

    from pathlib import Path as DiagnosticPath

    diagnostic_dir = (
        DiagnosticPath(__file__).resolve().parents[1]
        / "reports"
        / "scm_diagnostics"
    )

    classification_file = (
        diagnostic_dir / "scm_model_classification.csv"
    )

    benchmark_file = (
        diagnostic_dir
        / "scm_ground_truth_diagnostic_summary.csv"
    )

    if classification_file.exists() and benchmark_file.exists():

        classification = pd.read_csv(classification_file)

        benchmark = pd.read_csv(benchmark_file)

        st.info(
            "The realized-revenue SCM uses observed revenue. "
            "Expected-revenue SCM variants use generator-provided "
            "expected demand and are simulation-assisted diagnostics, "
            "not independent real-world causal estimates."
        )

        st.dataframe(
            classification,
            width="stretch",
            hide_index=True
        )

        st.subheader("Ground-Truth Benchmark Comparison")

        st.dataframe(
            benchmark.round(4),
            width="stretch",
            hide_index=True
        )

        st.caption(
            "Revenue gaps are category-level average revenue per "
            "treated product. The inventory-constrained benchmark "
            "uses stored Poisson demand rates and verified daily "
            "inventory replenishment."
        )

        st.warning(
            "Expected revenue is not an individual realized "
            "counterfactual outcome. Benchmark comparisons do not "
            "independently establish causal identification."
        )

    else:

        st.info(
            "Run evaluation/scm_methodology_diagnostics.py "
            "to generate the SCM methodology diagnostics."
        )



    scm_df = load_data("scm_counterfactual_series.csv")
    summary_df = load_data("scm_model_summary.csv")

    if scm_df is None or summary_df is None:
        st.error("Synthetic Control datasets are missing.")

    else:
        scm_df["date"] = pd.to_datetime(scm_df["date"])

        # 1. Category selection
        st.subheader("Category-wise Revenue Analysis")

        selected_category = st.selectbox(
            "Select Category",
            sorted(scm_df["category"].unique())
        )

        category_df = scm_df[
            scm_df["category"] == selected_category
        ].sort_values("date")

        # 2. Actual vs Synthetic Revenue
        st.subheader("Actual vs Synthetic Revenue")

        revenue_chart = category_df.melt(
            id_vars=["date"],
            value_vars=[
                "treated_revenue",
                "synthetic_revenue"
            ],
            var_name="Revenue Type",
            value_name="Revenue"
        )

        fig1 = px.line(
            revenue_chart,
            x="date",
            y="Revenue",
            color="Revenue Type",
            title=f"Actual vs Synthetic Revenue - {selected_category}"
        )

        st.plotly_chart(fig1, use_container_width=True)

        # 3. Revenue Gap
        st.subheader("Revenue Gap Over Time")

        fig2 = px.line(
            category_df,
            x="date",
            y="revenue_gap",
            title="Actual Revenue - Synthetic Revenue",
            labels={
                "revenue_gap": "Revenue Gap (₹)",
                "date": "Date"
            }
        )

        fig2.add_hline(y=0, line_dash="dash")

        st.plotly_chart(fig2, use_container_width=True)

        # 4. Pre-treatment and Post-treatment
        st.subheader("Treatment Period Comparison")

        period_summary = (
            category_df.groupby("period")["revenue_gap"]
            .mean()
            .reset_index()
        )

        fig3 = px.bar(
            period_summary,
            x="period",
            y="revenue_gap",
            title="Average Revenue Gap by Period",
            labels={
                "revenue_gap": "Average Revenue Gap (₹)",
                "period": "Period"
            }
        )

        st.plotly_chart(fig3, use_container_width=True)

        # 5. Model Fit Summary
        st.subheader("Synthetic Control Model Fit")

        category_summary = summary_df[
            summary_df["category"] == selected_category
        ]

        if not category_summary.empty:

            row = category_summary.iloc[0]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Pre-treatment RMSE",
                f"₹{row['pre_treatment_rmse']:,.2f}"
            )

            col2.metric(
                "Active Donors",
                int(row["active_donors"])
            )

            col3.metric(
                "Post-treatment Revenue Gap",
                f"₹{row['mean_post_treatment_gap']:,.2f}"
            )

        st.subheader("All Category Model Summary")

        st.dataframe(
            summary_df,
            use_container_width=True
        )

elif section == "DML Analysis":

    st.subheader("Covariate Balance and Overlap Sensitivity")

    from pathlib import Path as BalancePath

    balance_dir = (
        BalancePath(__file__).resolve().parents[1]
        / "reports"
        / "dml_balance_diagnostics"
    )

    balance_files = {
        "covariates": "dml_balance_by_covariate.csv",
        "summary": "dml_balance_method_summary.csv",
        "contrasts": "dml_weighted_change_sensitivity.csv",
        "membership": "dml_att_support_membership.csv"
    }

    if all(
        (balance_dir / name).exists()
        for name in balance_files.values()
    ):

        balance_data = {
            key: pd.read_csv(balance_dir / name)
            for key, name in balance_files.items()
        }

        sample = st.selectbox(
            "Balance diagnostic sample",
            ["full_sample", "att_common_support"],
            format_func=lambda value: {
                "full_sample": "Full sample",
                "att_common_support": "ATT common support"
            }[value],
            key="balance_diagnostic_sample"
        )

        balance = balance_data["covariates"]

        summary = balance_data["summary"]

        contrasts = balance_data["contrasts"]

        membership = balance_data["membership"]

        selected = balance[
            balance["sample"].eq(sample)
            & ~balance["covariate"].str.startswith("category:")
        ].copy()

        selected["method"] = selected["method"].replace({
            "unweighted": "Unweighted",
            "att_propensity_odds": "ATT propensity odds",
            "capped_att_odds_p95": "Capped ATT weights",
            "minimum_dispersion_balance": "Minimum dispersion"
        })

        balance_figure = px.bar(
            selected,
            x="covariate",
            y="absolute_smd",
            color="method",
            barmode="group",
            title="Measured Covariate Imbalance by Weighting Method",
            labels={
                "covariate": "Baseline covariate",
                "absolute_smd": "Absolute SMD",
                "method": "Weighting method"
            }
        )

        balance_figure.add_hline(
            y=0.1,
            line_dash="dash",
            annotation_text="Balance target: 0.1"
        )

        st.plotly_chart(
            balance_figure,
            width="stretch",
            key="dml_balance_comparison_chart"
        )

        st.subheader("Balance and Effective Sample Size")

        selected_summary = summary[
            summary["sample"].eq(sample)
        ]

        st.dataframe(
            selected_summary.round(4),
            width="stretch",
            hide_index=True
        )

        successful = selected_summary[
            selected_summary["status"].eq("success")
        ]

        if not successful.empty:

            tradeoff = px.scatter(
                successful,
                x="effective_control_sample_size",
                y="max_absolute_continuous_smd",
                color="method",
                hover_data=[
                    "control_n",
                    "continuous_covariates_balanced"
                ],
                labels={
                    "effective_control_sample_size":
                        "Effective control sample size",
                    "max_absolute_continuous_smd":
                        "Maximum absolute continuous SMD"
                },
                title="Balance and Weight Concentration Trade-off"
            )

            tradeoff.add_hline(
                y=0.1,
                line_dash="dash"
            )

            st.plotly_chart(
                tradeoff,
                width="stretch",
                key="dml_balance_ess_tradeoff"
            )

        st.subheader("ATT Common Support Coverage")

        support = membership[
            membership["within_att_common_support"]
        ]

        support_treated = int(
            support["treatment"].eq(1).sum()
        )

        support_controls = int(
            support["treatment"].eq(0).sum()
        )

        total_treated = int(
            membership["treatment"].eq(1).sum()
        )

        total_controls = int(
            membership["treatment"].eq(0).sum()
        )

        st.caption(
            f"Treated products retained: "
            f"{support_treated}/{total_treated}. "
            f"Control products retained: "
            f"{support_controls}/{total_controls}."
        )

        st.subheader("Exploratory Weighted Change Sensitivity")

        st.dataframe(
            contrasts[
                contrasts["sample"].eq(sample)
            ].round(4),
            width="stretch",
            hide_index=True
        )

        st.warning(
            "Weighted change contrasts are exploratory comparisons, "
            "not replacements for the cross-fitted doubly robust ATT. "
            "Common-support restriction changes the target population. "
            "Measured covariate balance does not establish the absence "
            "of unobserved confounding or resolve limited overlap."
        )

    else:

        st.info(
            "Run dml/dml_balance_overlap_diagnostics.py "
            "to generate the balance and overlap diagnostics."
        )



    dml_df = load_data("dml_results.csv")
    att_df = load_data("dml_att_results.csv")
    att_diag = load_data("dml_att_diagnostics.csv")
    bootstrap_df = load_data("dml_bootstrap_results.csv")
    support_df = load_data("dml_common_support_results.csv")
    propensity_df = load_data("dml_propensity_scores.csv")

    if any(df is None for df in [
        dml_df, att_df, att_diag,
        bootstrap_df, support_df, propensity_df
    ]):
        st.error("One or more DML datasets are missing.")

    else:

        # ATT-specific model

        st.subheader("ATT-specific DML Estimates")

        st.caption(
            "Cross-fitted doubly robust estimation of the "
            "average treatment effect on treated Flipkart "
            "products, using changes in average daily outcomes."
        )

        att_columns = st.columns(2)

        outcome_labels = {
            "revenue_change": "Revenue ATT",
            "units_sold_change": "Units Sold ATT"
        }

        for index, outcome in enumerate(
            ["revenue_change", "units_sold_change"]
        ):

            row = att_df.loc[
                att_df["outcome"] == outcome
            ].iloc[0]

            prefix = "₹" if outcome == "revenue_change" else ""

            with att_columns[index]:

                st.metric(
                    outcome_labels[outcome],
                    f"{prefix}{row['estimated_effect']:,.2f}"
                )

                st.caption(
                    "Per treated product per day"
                )

                st.caption(
                    f"Exploratory 95% interval: "
                    f"{prefix}{row['ci_lower']:,.2f} to "
                    f"{prefix}{row['ci_upper']:,.2f}"
                )

        st.dataframe(
            att_df[[
                "outcome",
                "estimand",
                "estimated_effect",
                "standard_error",
                "ci_lower",
                "ci_upper",
                "inference_type"
            ]],
            use_container_width=True
        )

        st.warning(
            "ATT intervals use an exploratory normal approximation. "
            "They are not ATT-specific bootstrap intervals and do not "
            "fully account for assignment dependence or small-sample "
            "model uncertainty."
        )

        # Separate plots preserve revenue and units-sold scales.

        st.subheader("PLR vs ATT Comparison")

        comparison = pd.concat([
            dml_df[
                ["outcome", "estimated_effect"]
            ].assign(Estimator="Original PLR"),

            att_df[
                ["outcome", "estimated_effect"]
            ].assign(Estimator="Doubly Robust ATT")

        ], ignore_index=True)

        revenue_comparison = comparison[
            comparison["outcome"] == "revenue_change"
        ]

        units_comparison = comparison[
            comparison["outcome"] == "units_sold_change"
        ]

        plot_col1, plot_col2 = st.columns(2)

        revenue_fig = px.bar(
            revenue_comparison,
            x="Estimator",
            y="estimated_effect",
            color="Estimator",
            title="Daily Revenue Effect",
            labels={
                "estimated_effect": "Revenue Effect (₹)"
            }
        )

        revenue_fig.update_layout(
            showlegend=False
        )

        units_fig = px.bar(
            units_comparison,
            x="Estimator",
            y="estimated_effect",
            color="Estimator",
            title="Daily Units Sold Effect",
            labels={
                "estimated_effect": "Units Sold Effect"
            }
        )

        units_fig.update_layout(
            showlegend=False
        )

        plot_col1.plotly_chart(
            revenue_fig,
            use_container_width=True
        )

        plot_col2.plotly_chart(
            units_fig,
            use_container_width=True
        )

        st.caption(
            "PLR and ATT may target different causal parameters. "
            "Their numerical difference is not a measure of "
            "estimation error."
        )

        # ATT-specific overlap diagnostics

        st.subheader("ATT Overlap and Weight Diagnostics")

        propensity = att_diag.loc[
            att_diag["outcome"] == "revenue_change",
            ["product_id", "treatment", "propensity_score"]
        ].copy()

        treated_scores = propensity.loc[
            propensity["treatment"] == 1,
            "propensity_score"
        ]

        control_scores = propensity.loc[
            propensity["treatment"] == 0,
            "propensity_score"
        ]

        lower = max(
            treated_scores.min(),
            control_scores.min()
        )

        upper = min(
            treated_scores.max(),
            control_scores.max()
        )

        propensity["Within Support"] = (
            propensity["propensity_score"].between(
                lower,
                upper
            )
        )

        treated_within = int(
            propensity.loc[
                propensity["treatment"] == 1,
                "Within Support"
            ].sum()
        )

        control_within = int(
            propensity.loc[
                propensity["treatment"] == 0,
                "Within Support"
            ].sum()
        )

        propensity["Treatment Status"] = (
            propensity["treatment"].map({
                0: "Control",
                1: "Treated"
            })
        )

        diagnostics_row = att_df.iloc[0]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Treated Within Support",
            f"{treated_within}/{len(treated_scores)}"
        )

        col2.metric(
            "Controls Within Support",
            f"{control_within}/{len(control_scores)}"
        )

        col3.metric(
            "Effective Control Sample Size",
            f"{diagnostics_row['effective_control_sample_size']:.2f}"
        )

        st.caption(
            f"Empirical common support: "
            f"{lower:.6f} to {upper:.6f}. "
            f"Clipped propensity scores: "
            f"{int(diagnostics_row['clipped_propensity_count'])}."
        )

        overlap_fig = px.histogram(
            propensity,
            x="propensity_score",
            color="Treatment Status",
            nbins=20,
            barmode="overlay",
            title="ATT Out-of-Fold Propensity Scores"
        )

        st.plotly_chart(
            overlap_fig,
            use_container_width=True
        )

        st.warning(
            "The full-sample ATT estimate includes products outside "
            "the empirical common-support interval. Weighted covariate "
            "balance and causal identification require further assessment."
        )

        st.divider()

        st.caption(
            "The following sections preserve the original PLR analyses. "
            "Their bootstrap and common-support results must not be "
            "interpreted as ATT-specific inference."
        )

        # 1. Estimated treatment effects
        st.subheader("Original PLR Baseline Estimates")

        for _, row in dml_df.iterrows():
            st.markdown(f"**Outcome: {row['outcome']}**")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Estimated Effect",
                f"{row['estimated_effect']:,.2f}"
            )

            col2.metric(
                "Standard Error",
                f"{row['standard_error']:,.2f}"
            )

            col3.metric(
                "Propensity Mean",
                f"{row['propensity_mean']:.3f}"
            )

            st.caption(
                f"Exploratory PLR 95% Interval: "
                f"{row['ci_lower']:,.2f} to {row['ci_upper']:,.2f}"
            )

        st.dataframe(dml_df, use_container_width=True)

        # 2. Bootstrap inference
        st.subheader("PLR Bootstrap Inference")

        fig1 = px.bar(
            bootstrap_df,
            x="outcome",
            y="bootstrap_mean",
            title="Original vs Bootstrap PLR Estimates",
            barmode="group"
        )

        fig1.add_bar(
            x=bootstrap_df["outcome"],
            y=bootstrap_df["original_effect"],
            name="Original Effect"
        )

        st.plotly_chart(fig1, use_container_width=True)

        st.dataframe(bootstrap_df, use_container_width=True)

        # 3. Common support analysis
        st.subheader("PLR Common Support Sensitivity")

        fig2 = px.bar(
            support_df,
            x="outcome",
            y=["full_sample_effect", "common_support_effect"],
            barmode="group",
            title="PLR Full Sample vs Common Support Estimates"
        )

        st.plotly_chart(fig2, use_container_width=True)

        st.dataframe(support_df, use_container_width=True)

        # 4. Propensity score distribution
        st.subheader("Legacy PLR Propensity Score Distribution")

        propensity_df["Treatment Status"] = (
            propensity_df["treatment"]
            .map({1: "Treated", 0: "Control"})
        )

        fig3 = px.histogram(
            propensity_df,
            x="propensity_score",
            color="Treatment Status",
            nbins=20,
            barmode="overlay",
            title="Propensity Score Overlap"
        )

        st.plotly_chart(fig3, use_container_width=True)

        # 5. Common support counts
        st.subheader("Legacy PLR Common Support Sample")

        support_counts = (
            propensity_df.groupby(
                ["Treatment Status", "within_common_support"]
            )
            .size()
            .reset_index(name="Products")
        )

        st.dataframe(support_counts, use_container_width=True)

elif section == "Spillover & Robustness":

    st.subheader("Multiple Pre-Intervention Placebo Windows")

    from pathlib import Path as DiagnosticPath

    multiple_placebo_file = (
        DiagnosticPath(__file__).resolve().parents[1]
        / "reports"
        / "scm_diagnostics"
        / "scm_multiple_placebo_windows.csv"
    )

    if multiple_placebo_file.exists():

        multiple_placebo = pd.read_csv(
            multiple_placebo_file
        )

        placebo_window_figure = px.line(
            multiple_placebo,
            x="fake_intervention_day",
            y="mean_placebo_gap",
            color="category",
            markers=True,
            labels={
                "fake_intervention_day": "Fake intervention day",
                "mean_placebo_gap": "Mean placebo revenue gap",
                "category": "Product category"
            },
            title="Pre-Intervention Placebo Gap Sensitivity"
        )

        placebo_window_figure.add_hline(
            y=0,
            line_dash="dash"
        )

        st.plotly_chart(
            placebo_window_figure,
            width="stretch",
            key="multiple_placebo_window_diagnostics"
        )

        st.dataframe(
            multiple_placebo.round(4),
            width="stretch",
            hide_index=True
        )

        st.warning(
            "Non-zero placebo gaps indicate pre-intervention "
            "prediction discrepancies. Overlapping evaluation "
            "windows are descriptive sensitivity checks and "
            "must not be treated as independent statistical tests."
        )

    else:

        st.info(
            "Multiple placebo-window diagnostics are not available. "
            "Run evaluation/scm_methodology_diagnostics.py."
        )



    robustness_df = load_data("scm_robustness_results.csv")
    placebo_space_df = load_data("scm_placebo_in_space_summary.csv")
    placebo_time_df = load_data("scm_placebo_in_time.csv")
    significance_df = load_data("scm_statistical_significance.csv")

    if any(df is None for df in [
        robustness_df, placebo_space_df,
        placebo_time_df, significance_df
    ]):
        st.error("One or more robustness datasets are missing.")

    else:
        # 1. Robustness analysis
        st.subheader("SCM Sensitivity Specifications")

        st.caption(
            "The actual intervention begins on Day 240. "
            "Alternative specifications vary the training cutoff "
            "or post-treatment evaluation window."
        )

        revenue_robustness = robustness_df[
            robustness_df["outcome"] == "revenue"
        ].copy()

        specification_labels = {
            "early_training_cutoff": "Early cutoff (230)",
            "original_intervention": "Baseline (240)",
            "delayed_post_evaluation": "Delayed evaluation (250)"
        }

        revenue_robustness["Specification"] = (
            revenue_robustness["specification"]
            .map(specification_labels)
        )

        fig1 = px.scatter(
            revenue_robustness,
            x="Specification",
            y="mean_post_treatment_gap",
            color="category",
            title="Revenue Gap Across SCM Sensitivity Specifications",
            category_orders={
                "Specification": [
                    "Early cutoff (230)",
                    "Baseline (240)",
                    "Delayed evaluation (250)"
                ]
            },
            hover_data=[
                "training_start_day",
                "training_end_day",
                "evaluation_start_day",
                "evaluation_end_day",
                "pre_observations",
                "post_observations"
            ],
            labels={
                "mean_post_treatment_gap": "Mean Revenue Gap (₹)"
            }
        )

        fig1.update_traces(marker=dict(size=10))

        st.plotly_chart(fig1, use_container_width=True)

        st.info(
            "All training windows exclude actual post-treatment "
            "observations. The delayed evaluation specification "
            "excludes the first ten treated days from evaluation. "
            "The resulting gaps do not represent identical evaluation "
            "windows or independently established causal effects."
        )

        st.dataframe(
            robustness_df,
            use_container_width=True
        )

        # 2. Placebo in Space
        st.subheader("Weighted Randomization Analysis")

        st.caption(
            "500 Monte Carlo draws per category use the original "
            "weighted treatment-assignment mechanism. Each draw "
            "reassigns four products from all 20 eligible products "
            "and uses the remaining 16 as donors."
        )

        st.caption(
            "Repeated assignments are retained across draws. "
            "This reference distribution assumes a sharp "
            "no-effect null."
        )

        fig2 = px.bar(
            placebo_space_df,
            x="category",
            y="mean_absolute_placebo_gap",
            title="Mean Absolute Placebo Revenue Gap by Category",
            labels={
                "mean_absolute_placebo_gap": "Mean Absolute Placebo Gap (₹)"
            }
        )

        st.plotly_chart(fig2, use_container_width=True)

        st.dataframe(
            placebo_space_df,
            use_container_width=True
        )

        # 3. Placebo in Time
        st.subheader("Placebo-in-Time Analysis")

        fig3 = px.bar(
            placebo_time_df,
            x="category",
            y="mean_placebo_gap",
            color="category",
            title="Placebo Revenue Gap by Category",
            labels={
                "mean_placebo_gap": "Mean Placebo Gap (₹)"
            }
        )

        st.plotly_chart(fig3, use_container_width=True)

        st.dataframe(
            placebo_time_df,
            use_container_width=True
        )

        # 4. Statistical Significance
        st.subheader("Monte Carlo Randomization Inference")

        significant_count = int(
            significance_df[
                "holm_significant_at_5_percent"
            ].sum()
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Categories Tested",
            len(significance_df)
        )

        col2.metric(
            "Monte Carlo Draws",
            int(significance_df["placebo_runs"].sum())
        )

        col3.metric(
            "Holm Significant",
            f"{significant_count}/{len(significance_df)}"
        )

        pvalue_chart = significance_df.melt(
            id_vars=["category"],
            value_vars=[
                "empirical_p_value",
                "holm_adjusted_p_value"
            ],
            var_name="P-Value Type",
            value_name="P-Value"
        )

        pvalue_chart["P-Value Type"] = (
            pvalue_chart["P-Value Type"].map({
                "empirical_p_value": "Monte Carlo",
                "holm_adjusted_p_value": "Holm-adjusted"
            })
        )

        fig4 = px.bar(
            pvalue_chart,
            x="category",
            y="P-Value",
            color="P-Value Type",
            barmode="group",
            title="Monte Carlo and Holm-Adjusted P-Values",
            labels={
                "category": "Product Category",
                "P-Value": "P-Value"
            }
        )

        fig4.add_hline(
            y=0.05,
            line_dash="dash",
            annotation_text="5% reference threshold"
        )

        st.plotly_chart(fig4, use_container_width=True)

        st.dataframe(
            significance_df,
            use_container_width=True
        )

        st.info(
            "The Monte Carlo reference distribution reproduces "
            "the simulated weighted assignment mechanism under "
            "an assumed sharp no-effect null. Interpretation "
            "depends on assignment and interference assumptions. "
            "Statistical rejection does not establish effect "
            "magnitude or real-world causal validity."
        )

elif section == "Model Diagnostics":

    donor_df = load_data("scm_donor_screening.csv")
    scm_df = load_data("scm_model_summary.csv")
    propensity_df = load_data("dml_propensity_scores.csv")
    trends_df = load_data("pre_treatment_trends.csv")

    if any(df is None for df in [
        donor_df, scm_df, propensity_df, trends_df
    ]):
        st.error("One or more diagnostic datasets are missing.")

    else:
        # 1. Pre-treatment trends
        st.subheader("Pre-treatment Trend Analysis")

        trends_df["date"] = pd.to_datetime(trends_df["date"])

        trend_chart = trends_df.melt(
            id_vars=["date"],
            value_vars=[
                "treated_revenue",
                "control_revenue"
            ],
            var_name="Group",
            value_name="Revenue"
        )

        fig1 = px.line(
            trend_chart,
            x="date",
            y="Revenue",
            color="Group",
            title="Treated vs Control Revenue Trends"
        )

        st.plotly_chart(fig1, use_container_width=True)

        # 2. Donor quality
        st.subheader("Synthetic Control Donor Quality")

        fig2 = px.histogram(
            donor_df,
            x="normalized_rmse",
            nbins=20,
            title="Distribution of Donor Normalized RMSE"
        )

        st.plotly_chart(fig2, use_container_width=True)

        st.dataframe(
            donor_df.sort_values("fit_rank").head(20),
            use_container_width=True
        )

        # 3. SCM model fit
        st.subheader("Synthetic Control Model Fit")

        fig3 = px.bar(
            scm_df,
            x="category",
            y="pre_normalized_rmse",
            title="Pre-treatment Normalized RMSE by Category"
        )

        st.plotly_chart(fig3, use_container_width=True)

        st.dataframe(
            scm_df,
            use_container_width=True
        )

        # 4. DML propensity diagnostics
        st.subheader("DML Propensity Score Diagnostics")

        propensity_df["Treatment Status"] = (
            propensity_df["treatment"]
            .map({1: "Treated", 0: "Control"})
        )

        fig4 = px.box(
            propensity_df,
            x="Treatment Status",
            y="propensity_score",
            color="Treatment Status",
            title="Propensity Score Distribution by Group"
        )

        st.plotly_chart(fig4, use_container_width=True)

        fig5 = px.scatter(
            propensity_df,
            x="propensity_score",
            y="revenue_change",
            color="Treatment Status",
            title="Propensity Score vs Revenue Change",
            hover_data=["product_name", "category"]
        )

        st.plotly_chart(fig5, use_container_width=True)

        st.info(
            "Diagnostic plots describe model fit and covariate "
            "overlap. Pre-treatment trend similarity and donor "
            "fit alone do not prove causal identification."
        )
