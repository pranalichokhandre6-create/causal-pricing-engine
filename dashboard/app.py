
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
        "ATE, CATE & Causal Identification",
        "Spillover & Robustness",
        "What-If Pricing Simulator",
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

    st.info(
        "Data scope: this dashboard uses synthetic marketplace data. "
        "An external regional transaction and competitor telemetry "
        "ingestion adapter is available, but actual observed data "
        "have not been ingested or validated."
    )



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
            width="stretch"
        )

        st.caption(
            "ATT targets treated products. PLR and ATT estimates "
            "need not represent identical causal estimands."
        )

        st.subheader("Synthetic Control Model Summary")

        st.dataframe(scm_df, width="stretch")



    st.divider()

    st.header("Public Dashboard Deployment")

    st.success(
        "Public Streamlit deployment verified on 28 December 2026."
    )

    st.markdown(
        "[Open Public Dashboard]"
        "(https://causal-pricing-engine-iznmiy955bb55zgskj37js.streamlit.app/)"
    )

    st.caption(
        "Recorded public deployment verification. "
        "This is separate from analytical execution in the "
        "current environment."
    )

    st.subheader("Recorded Offline Analytical Validation")

    v1, v2, v3 = st.columns(3)

    v1.metric("Validated Analytical Artifacts", "116/116")
    v2.metric("Passed Regression Tests", "285/285")
    v3.metric("Preserved Raw Datasets", "3/3")

    st.caption(
        "Recorded offline validation baseline from Batch 9. "
        "These tests are not automatically rerun on Streamlit Cloud."
    )

    st.divider()

    st.header("Local Analytical Execution Status")

    import sys as _status_sys

    if str(PROJECT_ROOT) not in _status_sys.path:

        _status_sys.path.insert(0, str(PROJECT_ROOT))

    from project_run_status import read_status

    execution = read_status(PROJECT_ROOT)

    run_report = execution["report"]

    st.caption(
        "Local complete-project execution and file-integrity status."
    )

    if (
        execution["status"] == "SUCCESS"
        and execution["integrity"] == "MATCH"
    ):

        st.success(execution["message"])

    elif execution["status"] == "NOT_RUN":

        st.info(
            "No complete analytical execution report is available "
            "in the current environment. This is expected on a "
            "fresh cloud deployment and does not indicate a "
            "deployment failure."
        )

    else:

        st.warning(execution["message"])

    if run_report is not None:

        if execution["status"] != "INVALID_REPORT":

            s1, s2, s3 = st.columns(3)

            s1.metric(
                "Latest Execution",
                execution["status"]
            )

            s2.metric(
                "Recorded Validated Artifacts",
                run_report.get("validated_artifacts", 0)
            )

            s3.metric(
                "Recorded Regression Tests",
                run_report.get("tests_passed", 0)
            )

            s4, s5, s6 = st.columns(3)

            s4.metric(
                "File Integrity",
                execution["integrity"]
            )

            s5.metric(
                "Artifacts Checked",
                f'{execution["checked_artifacts"]}/'
                f'{execution["expected_artifacts"] or "?"}'
            )

            s6.metric(
                "Raw Datasets Checked",
                f'{execution["checked_raw_datasets"]}/3'
            )

            st.write(
                "Execution finished (UTC):",
                run_report.get("finished_at_utc")
                or "Not completed"
            )

            if run_report.get("duration_seconds") is not None:

                st.write(
                    "Execution duration:",
                    f'{run_report["duration_seconds"]:.2f} seconds'
                )

            if run_report.get("stages"):

                with st.expander("Complete Execution Stage Details"):

                    st.dataframe(
                        pd.DataFrame(run_report["stages"]),
                        width="stretch"
                    )

            if execution["changed_files"]:

                with st.expander("Missing or Changed Files"):

                    st.dataframe(
                        pd.DataFrame({
                            "File": execution["changed_files"]
                        }),
                        width="stretch"
                    )

            if run_report.get("error"):

                st.caption(
                    "The latest run reports an error. "
                    "Inspect local execution logs for details."
                )

    if st.button(
        "Refresh Execution Status",
        key="refresh_complete_execution_status"
    ):

        st.rerun()

    st.caption(
        "File integrity checks compare recorded outputs "
        "and raw datasets against SHA-256 fingerprints. "
        "They do not establish causal validity or "
        "independently verify changes to model source code."
    )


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

        st.plotly_chart(fig1, width="stretch")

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

        st.plotly_chart(fig2, width="stretch")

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

        st.plotly_chart(fig3, width="stretch")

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

        st.plotly_chart(fig4, width="stretch")

        # ----------------------------------
        # 5. DATA TABLE
        # ----------------------------------

        st.subheader("Treatment-Control Product Data")

        st.dataframe(
            treatment_df,
            width="stretch"
        )

elif section == "Synthetic Control":

    with st.expander(
        "Marketplace-Level Synthetic Control Diagnostics"
    ):

        st.caption(
            "Supplementary synthetic analysis using unexposed "
            "control-product cohorts from three competing marketplaces. "
            "These are not whole-market causal estimates."
        )

        market_dir = PROJECT_ROOT / "reports/scm_market_diagnostics"

        market_files = [
            market_dir / "scm_market_model_summary.csv",
            market_dir / "scm_market_counterfactual_series.csv",
            market_dir / "scm_market_optimized_weights.csv"
        ]

        if all(path.is_file() for path in market_files):

            market_summary = pd.read_csv(market_files[0])
            market_daily = pd.read_csv(market_files[1])
            market_weights = pd.read_csv(market_files[2])

            st.markdown("#### Marketplace Donor Fit Comparison")

            st.dataframe(
                market_summary,
                hide_index=True
            )

            market_category = st.selectbox(
                "Marketplace SCM category",
                sorted(market_summary["category"].unique()),
                key="market_scm_category"
            )

            market_spec = st.selectbox(
                "Marketplace SCM specification",
                sorted(market_summary["specification"].unique()),
                key="market_scm_specification"
            )

            market_selected = market_summary.loc[
                market_summary["category"].eq(market_category)
                & market_summary["specification"].eq(market_spec)
            ].iloc[0]

            m1, m2, m3 = st.columns(3)

            m1.metric(
                "Holdout MSPE",
                f'{market_selected["holdout_mspe"]:,.2f}'
            )

            m2.metric(
                "Holdout NRMSE",
                f'{market_selected["holdout_nrmse"]:.2%}'
            )

            m3.metric(
                "Full Pretreatment NRMSE",
                f'{market_selected["full_pre_nrmse"]:.2%}'
            )

            market_series = market_daily.loc[
                market_daily["category"].eq(market_category)
                & market_daily["specification"].eq(market_spec)
            ].copy()

            market_series = market_series.sort_values("day_number")

            market_fig = px.line(
                market_series,
                x="date",
                y=["treated_revenue", "synthetic_revenue"],
                title="Observed vs Marketplace Synthetic Revenue",
                labels={
                    "value": "Revenue (INR/product/day)",
                    "date": "Date",
                    "variable": "Revenue trajectory"
                }
            )

            st.plotly_chart(
                market_fig,
                key="market_scm_trajectory"
            )

            st.markdown("#### Marketplace Donor Weights")

            st.dataframe(
                market_weights.loc[
                    market_weights["category"].eq(market_category)
                    & market_weights["specification"].eq(market_spec)
                ],
                hide_index=True
            )

            st.warning(
                "Raw convex marketplace donors may have poor fit. "
                "Pretreatment level calibration introduces an additional "
                "modeling assumption. Better fit does not establish causality."
            )

        else:

            st.info(
                "Run evaluation/scm_market_level_diagnostics.py "
                "to generate the supplementary results."
            )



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

        st.plotly_chart(fig1, width="stretch")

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

        st.plotly_chart(fig2, width="stretch")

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

        st.plotly_chart(fig3, width="stretch")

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
            width="stretch"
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
            width="stretch"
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
            width="stretch"
        )

        plot_col2.plotly_chart(
            units_fig,
            width="stretch"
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
            width="stretch"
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

        st.dataframe(dml_df, width="stretch")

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

        st.plotly_chart(fig1, width="stretch")

        st.dataframe(bootstrap_df, width="stretch")

        # 3. Common support analysis
        st.subheader("PLR Common Support Sensitivity")

        fig2 = px.bar(
            support_df,
            x="outcome",
            y=["full_sample_effect", "common_support_effect"],
            barmode="group",
            title="PLR Full Sample vs Common Support Estimates"
        )

        st.plotly_chart(fig2, width="stretch")

        st.dataframe(support_df, width="stretch")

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

        st.plotly_chart(fig3, width="stretch")

        # 5. Common support counts
        st.subheader("Legacy PLR Common Support Sample")

        support_counts = (
            propensity_df.groupby(
                ["Treatment Status", "within_common_support"]
            )
            .size()
            .reset_index(name="Products")
        )

        st.dataframe(support_counts, width="stretch")


elif section == "ATE, CATE & Causal Identification":

    with st.expander("Extended DML Covariate Sensitivity"):

        st.caption(
            "Exploratory comparison of five and eighteen numerical "
            "pretreatment features, plus product category, using "
            "the same cross-fitting folds."
        )

        extended_dir = PROJECT_ROOT / "reports/dml_extended_diagnostics"

        extended_files = [
            extended_dir / "dml_extended_feature_effects.csv",
            extended_dir / "dml_extended_feature_nuisance_metrics.csv"
        ]

        if all(path.is_file() for path in extended_files):

            extended_effects = pd.read_csv(extended_files[0])
            extended_nuisance = pd.read_csv(extended_files[1])

            extended_outcome = st.selectbox(
                "Feature sensitivity outcome",
                sorted(extended_effects["outcome"].unique()),
                key="extended_dml_outcome"
            )

            extended_selected = extended_effects.loc[
                extended_effects["outcome"].eq(extended_outcome)
            ]

            st.markdown("#### ATE Feature Sensitivity")

            st.dataframe(
                extended_selected.loc[
                    extended_selected["estimand"].eq("ATE")
                ],
                hide_index=True
            )

            st.markdown("#### Category-Level CATE Sensitivity")

            extended_cate = extended_selected.loc[
                extended_selected["estimand"].eq("CATE")
            ]

            extended_fig = px.bar(
                extended_cate,
                x="category",
                y="estimated_effect",
                color="specification",
                barmode="group",
                title="Primary vs Extended CATE Estimates"
            )

            st.plotly_chart(
                extended_fig,
                key="extended_dml_cate_chart"
            )

            st.dataframe(
                extended_cate,
                hide_index=True
            )

            st.markdown("#### Out-of-Fold Nuisance Performance")

            st.dataframe(
                extended_nuisance.loc[
                    extended_nuisance["outcome"].eq(extended_outcome)
                ],
                hide_index=True
            )

            st.warning(
                "Expanded feature coverage does not establish "
                "exchangeability or positivity. Only 100 products "
                "are available, and three numerical features are "
                "constant. Primary causal estimates remain unchanged."
            )

        else:

            st.info(
                "Run dml/dml_extended_feature_sensitivity.py "
                "to generate the supplementary results."
            )



    st.info(
        "Exploratory direct-effect estimates for the simulated "
        "10% Flipkart price reduction. Results depend on causal "
        "assumptions and are not real-market pricing guarantees."
    )

    ate = load_data("dml_ate_results.csv")

    cate = load_data("dml_cate_results.csv")

    att = load_data("dml_att_results.csv")

    nuisance = load_data("dml_ate_cate_nuisance_metrics.csv")

    direct_dir = PROJECT_ROOT / "reports/direct_dowhy_diagnostics"

    direct_path = direct_dir / "direct_dowhy_identification.csv"

    dag_path = direct_dir / "direct_assumed_dag.png"

    if any(
        frame is None
        for frame in [ate, cate, att, nuisance]
    ) or not direct_path.exists():

        st.warning(
            "ATE/CATE and direct DoWhy outputs are missing. "
            "Run these modules from the project root."
        )

        st.code(
            "python dml/dml_ate_cate_model.py\\n"
            "python causal_analysis/direct_dowhy_analysis.py"
        )

    else:

        direct = pd.read_csv(direct_path)

        selected = st.selectbox(
            "Select direct-effect outcome",
            ["Revenue change", "Units sold change"],
            key="ate_cate_outcome"
        )

        outcome = {
            "Revenue change": "revenue_change",
            "Units sold change": "units_sold_change"
        }[selected]

        ate_row = ate.loc[
            ate["outcome"] == outcome
        ].iloc[0]

        att_row = att.loc[
            att["outcome"] == outcome
        ].iloc[0]

        direct_row = direct.loc[
            direct["outcome"] == outcome
        ].iloc[0]

        prefix = "₹" if outcome == "revenue_change" else ""

        def effect_text(value):

            return f"{prefix}{float(value):,.2f}"

        st.subheader("Direct Treatment Effect Estimates")

        first, second, third = st.columns(3)

        first.metric(
            "Cross-fitted ATE",
            effect_text(ate_row["estimated_effect"])
        )

        second.metric(
            "Cross-fitted ATT",
            effect_text(att_row["estimated_effect"])
        )

        third.metric(
            "DoWhy Additive Effect",
            effect_text(direct_row["dowhy_estimated_effect"])
        )

        st.caption(
            "Effects represent average daily outcome changes "
            "per product. ATE and ATT target different populations. "
            "The DoWhy additive model uses a different specification."
        )

        st.dataframe(
            ate.loc[ate["outcome"] == outcome, [
                "estimated_effect",
                "exploratory_standard_error",
                "exploratory_ci_lower",
                "exploratory_ci_upper",
                "total_products",
                "treated_products",
                "control_products"
            ]].round(4),
            width="stretch",
            hide_index=True
        )

        st.subheader("Category-wise CATE Estimates")

        selected_cate = cate.loc[
            cate["outcome"] == outcome
        ].copy()

        selected_cate["upper_error"] = (
            selected_cate["exploratory_ci_upper"]
            - selected_cate["estimated_effect"]
        )

        selected_cate["lower_error"] = (
            selected_cate["estimated_effect"]
            - selected_cate["exploratory_ci_lower"]
        )

        fig = px.scatter(
            selected_cate,
            x="estimated_effect",
            y="category",
            error_x="upper_error",
            error_x_minus="lower_error",
            title="Category-conditional effects and exploratory intervals",
            labels={
                "estimated_effect": selected,
                "category": ""
            }
        )

        fig.add_vline(
            x=0,
            line_dash="dash",
            line_color="gray"
        )

        fig.update_traces(marker_size=12)

        fig.update_layout(height=420)

        st.plotly_chart(
            fig,
            width="stretch"
        )

        st.dataframe(
            selected_cate[[
                "category",
                "estimated_effect",
                "exploratory_ci_lower",
                "exploratory_ci_upper",
                "treated_products",
                "control_products"
            ]].round(4),
            width="stretch",
            hide_index=True
        )

        st.warning(
            "Each category contains only four treated products. "
            "These intervals are exploratory normal approximations. "
            "Differences between category estimates do not establish "
            "statistically significant treatment-effect heterogeneity."
        )

        st.subheader("ATE Common-Support Assessment")

        support1, support2, support3 = st.columns(3)

        support1.metric(
            "Treated Within Support",
            f"{int(ate_row['treated_within_support'])}/"
            f"{int(ate_row['treated_products'])}"
        )

        support2.metric(
            "Controls Within Support",
            f"{int(ate_row['controls_within_support'])}/"
            f"{int(ate_row['control_products'])}"
        )

        support3.metric(
            "Clipped Propensities",
            int(ate_row["clipped_propensity_count"])
        )

        st.caption(
            "The full-sample ATE includes products outside the "
            "empirical support interval. Inferences may depend "
            "on extrapolation; no observations were trimmed."
        )

        st.subheader("Out-of-Fold Nuisance Model Diagnostics")

        selected_nuisance = nuisance.loc[
            nuisance["outcome"] == outcome
        ].copy()

        m1, m2 = st.columns(2)

        m1.metric(
            "Propensity ROC-AUC",
            f"{selected_nuisance.iloc[0]['propensity_roc_auc']:.4f}"
        )

        m2.metric(
            "Propensity Brier Score",
            f"{selected_nuisance.iloc[0]['propensity_brier_score']:.4f}"
        )

        st.dataframe(
            selected_nuisance[[
                "treatment_group",
                "observations",
                "out_of_fold_mae",
                "out_of_fold_rmse",
                "cross_fitting_strategy"
            ]].round(4),
            width="stretch",
            hide_index=True
        )

        st.caption(
            "Predictive performance does not establish causal "
            "identification or adequate covariate balance."
        )

        st.subheader("Direct DoWhy Causal Identification")

        if dag_path.exists():

            st.image(
                str(dag_path),
                caption="Assumed reduced-form direct-effect DAG.",
                width="stretch"
            )

        else:

            st.warning("Direct causal DAG image is missing.")

        st.caption(
            "Beauty & Personal Care is the reference category. "
            "The four remaining category indicators are displayed."
        )

        st.markdown(
            "**Identified adjustment set:** "
            + str(direct_row["adjustment_set"])
        )

        st.dataframe(
            direct.loc[direct["outcome"] == outcome, [
                "dowhy_estimated_effect",
                "independent_ols_effect",
                "random_common_cause_effect",
                "random_common_cause_difference",
                "refutation_simulations",
                "latent_backdoor_identified"
            ]].round(6),
            width="stretch",
            hide_index=True
        )

        st.warning(
            "The alternative latent-confounding graph does not "
            "identify the backdoor effect. The random common-cause "
            "refutation checks stability under an irrelevant "
            "covariate; it does not prove absence of confounding."
        )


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

        st.plotly_chart(fig1, width="stretch")

        st.info(
            "All training windows exclude actual post-treatment "
            "observations. The delayed evaluation specification "
            "excludes the first ten treated days from evaluation. "
            "The resulting gaps do not represent identical evaluation "
            "windows or independently established causal effects."
        )

        st.dataframe(
            robustness_df,
            width="stretch"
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

        st.plotly_chart(fig2, width="stretch")

        st.dataframe(
            placebo_space_df,
            width="stretch"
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

        st.plotly_chart(fig3, width="stretch")

        st.dataframe(
            placebo_time_df,
            width="stretch"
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

        st.plotly_chart(fig4, width="stretch")

        st.dataframe(
            significance_df,
            width="stretch"
        )

        st.info(
            "The Monte Carlo reference distribution reproduces "
            "the simulated weighted assignment mechanism under "
            "an assumed sharp no-effect null. Interpretation "
            "depends on assignment and interference assumptions. "
            "Statistical rejection does not establish effect "
            "magnitude or real-world causal validity."
        )


    # Separate spillover estimation and identification diagnostics
    st.divider()

    st.header("Separate Spillover Effect Analysis")

    st.caption(
        "Synthetic cross-marketplace exposure analysis using "
        "product-level pre/post changes."
    )

    spillover_dir = (
        PROJECT_ROOT / "reports" / "spillover_diagnostics"
    )

    required_spillover_files = [
        "spillover_exposure_validation.csv",
        "spillover_effect_estimates.csv",
        "spillover_benchmark_comparison.csv",
        "spillover_dowhy_identification.csv",
        "spillover_assumed_dag.dot"
    ]

    missing_spillover_files = [
        name for name in required_spillover_files
        if not (spillover_dir / name).is_file()
    ]

    if missing_spillover_files:

        st.warning(
            "Spillover diagnostics are unavailable. "
            "Run the spillover analysis and DoWhy assessment scripts."
        )

    else:

        exposure_df = pd.read_csv(
            spillover_dir / "spillover_exposure_validation.csv"
        )

        spillover_df = pd.read_csv(
            spillover_dir / "spillover_effect_estimates.csv"
        )

        benchmark_df = pd.read_csv(
            spillover_dir / "spillover_benchmark_comparison.csv"
        )

        dowhy_df = pd.read_csv(
            spillover_dir / "spillover_dowhy_identification.csv"
        )

        # Exposure overview
        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Spillover Marketplaces",
            spillover_df["marketplace"].nunique()
        )

        c2.metric(
            "Spillover Product-Day Observations",
            f'{int(exposure_df["spillover_observations"].sum()):,}'
        )

        c3.metric(
            "Marketplace-Outcome Estimates",
            len(spillover_df)
        )

        with st.expander("Exposure Validation"):

            st.dataframe(
                exposure_df,
                width="stretch"
            )

        selected_outcome = st.selectbox(
            "Select Spillover Outcome",
            ["revenue", "demand", "units_sold"],
            key="spillover_outcome"
        )

        outcome_units = {
            "revenue": "Revenue change (INR per product-day)",
            "demand": "Demand change (units per product-day)",
            "units_sold": "Sales change (units per product-day)"
        }

        selected_effects = spillover_df.loc[
            spillover_df["outcome"] == selected_outcome
        ].copy()

        selected_benchmarks = benchmark_df.loc[
            benchmark_df["outcome"] == selected_outcome
        ].copy()

        selected_dowhy = dowhy_df.loc[
            dowhy_df["outcome"] == selected_outcome
        ].copy()

        # Adjusted and unadjusted comparison
        st.subheader("Adjusted vs Unadjusted Spillover Effects")

        change_chart = selected_effects.melt(
            id_vars=["marketplace"],
            value_vars=[
                "unadjusted_change_contrast",
                "adjusted_change_contrast"
            ],
            var_name="Estimation Method",
            value_name="Effect"
        )

        change_chart["Estimation Method"] = (
            change_chart["Estimation Method"].map({
                "unadjusted_change_contrast": "Unadjusted",
                "adjusted_change_contrast": "Baseline-adjusted"
            })
        )

        spill_fig1 = px.bar(
            change_chart,
            x="marketplace",
            y="Effect",
            color="Estimation Method",
            barmode="group",
            labels={"Effect": outcome_units[selected_outcome]},
            title="Marketplace Spillover Change Contrasts"
        )

        spill_fig1.add_hline(y=0, line_dash="dash")

        st.plotly_chart(
            spill_fig1,
            width="stretch",
            key="spillover_adjusted_comparison"
        )

        # Exploratory uncertainty intervals
        st.subheader("Exploratory Spillover Confidence Intervals")

        selected_effects["error_upper"] = (
            selected_effects["exploratory_ci_upper"]
            - selected_effects["adjusted_change_contrast"]
        )

        selected_effects["error_lower"] = (
            selected_effects["adjusted_change_contrast"]
            - selected_effects["exploratory_ci_lower"]
        )

        spill_fig2 = px.scatter(
            selected_effects,
            x="marketplace",
            y="adjusted_change_contrast",
            error_y="error_upper",
            error_y_minus="error_lower",
            color="marketplace",
            labels={
                "adjusted_change_contrast":
                    outcome_units[selected_outcome]
            },
            title="Adjusted Effects with Exploratory 95% HC3 Intervals"
        )

        spill_fig2.update_traces(marker={"size": 12})

        spill_fig2.add_hline(y=0, line_dash="dash")

        st.plotly_chart(
            spill_fig2,
            width="stretch",
            key="spillover_intervals"
        )

        st.dataframe(
            selected_effects.drop(
                columns=["error_upper", "error_lower"]
            ),
            width="stretch"
        )

        st.warning(
            "HC3 intervals are exploratory product-level uncertainty "
            "summaries. They do not fully account for dependent "
            "treatment assignment, cross-marketplace dependence "
            "or interference."
        )

        # Synthetic benchmark comparison
        st.subheader("Spillover Ground-Truth Benchmark Comparison")

        benchmark_chart = selected_benchmarks.melt(
            id_vars=["marketplace"],
            value_vars=[
                "adjusted_change_contrast",
                "expected_ground_truth_effect"
            ],
            var_name="Source",
            value_name="Effect"
        )

        benchmark_chart["Source"] = (
            benchmark_chart["Source"].map({
                "adjusted_change_contrast": "Adjusted estimate",
                "expected_ground_truth_effect":
                    "Synthetic expected benchmark"
            })
        )

        spill_fig3 = px.bar(
            benchmark_chart,
            x="marketplace",
            y="Effect",
            color="Source",
            barmode="group",
            labels={"Effect": outcome_units[selected_outcome]},
            title="Estimated Spillover vs Synthetic Benchmark"
        )

        spill_fig3.add_hline(y=0, line_dash="dash")

        st.plotly_chart(
            spill_fig3,
            width="stretch",
            key="spillover_benchmark"
        )

        st.dataframe(
            selected_benchmarks[[
                "marketplace",
                "adjusted_change_contrast",
                "expected_ground_truth_effect",
                "absolute_benchmark_difference",
                "benchmark_type"
            ]],
            width="stretch"
        )

        st.caption(
            "Synthetic expectations are diagnostic benchmarks, "
            "not observed commercial counterfactual outcomes. "
            "Inventory-conditioned expected sales and revenue "
            "are not independently simulated realized outcomes."
        )

        # Pre-intervention falsification
        st.subheader("Spillover Pre-intervention Placebo Check")

        spill_fig4 = px.bar(
            selected_effects,
            x="marketplace",
            y="pre_intervention_placebo_contrast",
            color="marketplace",
            labels={
                "pre_intervention_placebo_contrast":
                    outcome_units[selected_outcome]
            },
            title="Pre-intervention Placebo Contrasts"
        )

        spill_fig4.add_hline(y=0, line_dash="dash")

        st.plotly_chart(
            spill_fig4,
            width="stretch",
            key="spillover_placebo"
        )

        st.caption(
            "The pre-intervention split is a descriptive "
            "falsification check rather than proof of "
            "parallel trends or causal identification."
        )

        # Formal identification assessment
        st.divider()

        st.header("DoWhy Causal Identification Assessment")

        d1, d2, d3 = st.columns(3)

        d1.metric(
            "Formal Model Assessments",
            len(dowhy_df)
        )

        identified_count = int(
            dowhy_df["identified_under_specified_graph"].sum()
        )

        d2.metric(
            "Identified Under Assumed DAG",
            f"{identified_count}/{len(dowhy_df)}"
        )

        d3.metric(
            "Refutation Simulations",
            int(dowhy_df["refutation_simulations"].sum())
        )

        st.subheader("DoWhy and Independent Regression")

        st.dataframe(
            selected_dowhy[[
                "marketplace",
                "dowhy_estimated_effect",
                "independent_ols_effect",
                "ols_reconstruction_difference",
                "adjustment_set",
                "target_units_requested"
            ]],
            width="stretch"
        )

        st.info(
            "DoWhy uses the adjustment set identified by the "
            "specified causal graph. The additive regression "
            "coefficient may differ from the baseline-adjusted "
            "spillover estimate. The requested ATT target "
            "does not establish a heterogeneous or "
            "interference-aware ATT."
        )

        st.subheader("Random Common-Cause Refutation")

        refutation_chart = selected_dowhy.melt(
            id_vars=["marketplace"],
            value_vars=[
                "dowhy_estimated_effect",
                "random_common_cause_effect"
            ],
            var_name="Model",
            value_name="Effect"
        )

        refutation_chart["Model"] = (
            refutation_chart["Model"].map({
                "dowhy_estimated_effect": "Original DoWhy",
                "random_common_cause_effect":
                    "Added random covariate"
            })
        )

        spill_fig5 = px.bar(
            refutation_chart,
            x="marketplace",
            y="Effect",
            color="Model",
            barmode="group",
            labels={"Effect": outcome_units[selected_outcome]},
            title="Original vs Random Common-Cause Assessment"
        )

        st.plotly_chart(
            spill_fig5,
            width="stretch",
            key="spillover_dowhy_refutation"
        )

        st.dataframe(
            selected_dowhy[[
                "marketplace",
                "random_common_cause_difference",
                "refutation_simulations",
                "latent_backdoor_identified"
            ]],
            width="stretch"
        )

        st.subheader("Assumed Spillover Causal DAG")

        dag = (
            spillover_dir / "spillover_assumed_dag.dot"
        ).read_text(encoding="utf-8")

        st.graphviz_chart(dag)

        with st.expander("Causal Graph Source and Assumptions"):

            st.code(dag, language="text")

            st.write(
                "The graph assumes assignment depends on "
                "baseline price, demand and category. "
                "These variables may also influence the "
                "pre-intervention outcome and outcome change."
            )

        st.subheader("Unobserved Confounding Assessment")

        st.warning(
            "Adding an unobserved common cause prevents "
            "backdoor identification under the alternative graph. "
            "Random covariate stability cannot rule out actual "
            "unobserved confounding."
        )

        st.subheader("Spillover Methodological Limitations")

        st.markdown(
            """
            - All observations are generated from synthetic data.
            - Exposure is linked to the original Flipkart product assignment.
            - Marketplace exposures are not independently randomized.
            - The same products occur across multiple marketplaces.
            - Exploratory intervals do not fully account for interference.
            - Separate spillover estimates remain conditional on model assumptions.
            - Formal identification under an assumed graph does not establish real-world causal validity.
            """
        )



elif section == "What-If Pricing Simulator":

    import sys

    sys.path.insert(0, str(PROJECT_ROOT))

    from evaluation.pricing_scenario_simulator import (
        load_inputs,
        simulate,
        aggregate_scenarios
    )

    st.caption(
        "Explore alternative pricing interventions on the original "
        "assigned product cohort using the synthetic demand model."
    )

    st.warning(
        "This is a generator-informed scenario simulator, not an "
        "estimated continuous causal price-response model. "
        "The results depend on the selected assumptions and do not "
        "represent real commercial forecasts or profit."
    )

    try:

        scenario_data, scenario_config = load_inputs(PROJECT_ROOT)

    except (ValueError, OSError, KeyError) as error:

        st.error(f"Scenario input validation failed: {error}")

        st.stop()

    st.subheader("Scenario Configuration")

    c1, c2, c3 = st.columns(3)

    discount = c1.slider(
        "Price reduction (%)",
        min_value=0,
        max_value=30,
        value=int(
            scenario_config["treatment"]["price_reduction_pct"]
        ),
        step=1,
        key="scenario_discount"
    )

    elasticity = c2.slider(
        "Assumed price elasticity",
        min_value=0.0,
        max_value=3.0,
        value=float(
            scenario_config["product_generation"]["price_elasticity"]
        ),
        step=0.1,
        key="scenario_elasticity"
    )

    if discount == 0:

        spillover = 0

        c3.info(
            "Competitor spillover is zero when there is "
            "no pricing intervention."
        )

    elif scenario_config["spillover"]["enabled"]:

        spillover = c3.slider(
            "Competitor demand reduction (%)",
            min_value=0,
            max_value=30,
            value=int(
                scenario_config["spillover"]["demand_reduction_pct"]
            ),
            step=1,
            key="scenario_spillover"
        )

    else:

        spillover = 0

        c3.info("Spillover is disabled in the research configuration.")

    c4, c5 = st.columns(2)

    category = c4.selectbox(
        "Product category",
        ["All categories"] + sorted(
            scenario_data["category"].unique().tolist()
        ),
        key="scenario_category"
    )

    marketplace = c5.selectbox(
        "Marketplace",
        ["All marketplaces"] + scenario_config["marketplaces"],
        key="scenario_marketplace"
    )

    intervention_day = scenario_config["treatment"]["intervention_day"]

    intervention_date = (
        pd.Timestamp(scenario_config["dataset"]["start_date"])
        + pd.Timedelta(days=intervention_day - 1)
    )

    st.caption(
        f"Intervention begins on {intervention_date.date()}. "
        "Marketplace selection filters the displayed results; "
        "it does not change the original treated marketplace."
    )

    result = simulate(
        scenario_data,
        scenario_config,
        discount,
        elasticity,
        spillover
    )

    category_result = result.copy()

    if category != "All categories":

        category_result = category_result[
            category_result["category"].eq(category)
        ]

    selected = category_result.copy()

    if marketplace != "All marketplaces":

        selected = selected[
            selected["marketplace"].eq(marketplace)
        ]

    post = selected[
        selected["post_treatment"].eq(1)
    ].copy()

    baseline_revenue = post["baseline_expected_revenue"].sum()

    scenario_revenue = post["scenario_expected_revenue"].sum()

    net_change = scenario_revenue - baseline_revenue

    change_pct = (
        100 * net_change / baseline_revenue
        if baseline_revenue > 0
        else 0
    )

    units_change = post["expected_units_sold_change"].sum()

    st.subheader("Projected Pricing Impact")

    st.caption(
        "Post-intervention totals for the selected originally "
        "assigned products. All revenue values are gross INR."
    )

    m1, m2, m3, m4 = st.columns(4)

    m1.metric(
        "Baseline Expected Revenue",
        f"₹{baseline_revenue:,.2f}"
    )

    m2.metric(
        "Scenario Expected Revenue",
        f"₹{scenario_revenue:,.2f}"
    )

    m3.metric(
        "Expected Revenue Change",
        f"₹{net_change:,.2f}",
        f"{change_pct:+.2f}%"
    )

    m4.metric(
        "Expected Units Sold Change",
        f"{units_change:+,.2f}"
    )

    st.caption(
        f"Products: {post['product_id'].nunique()} | "
        f"Marketplaces: {post['marketplace'].nunique()} | "
        f"Post-intervention observations: {len(post):,}"
    )

    st.subheader("Baseline vs Scenario Revenue Trajectory")

    daily = aggregate_scenarios(
        selected,
        ["date", "day_number"]
    )

    daily["date"] = pd.to_datetime(daily["date"])

    show_observed = st.checkbox(
        "Show observed revenue from the original synthetic scenario",
        value=False,
        key="scenario_show_observed"
    )

    revenue_columns = [
        "baseline_expected_revenue",
        "scenario_expected_revenue"
    ]

    display_names = {
        "baseline_expected_revenue": "No-intervention expected revenue",
        "scenario_expected_revenue": "Selected scenario expected revenue",
        "observed_original_scenario_revenue": "Original simulated observed revenue"
    }

    if show_observed:

        revenue_columns.append(
            "observed_original_scenario_revenue"
        )

    chart_data = daily[["date"] + revenue_columns].rename(
        columns=display_names
    )

    fig = px.line(
        chart_data,
        x="date",
        y=[display_names[name] for name in revenue_columns],
        labels={
            "date": "Date",
            "value": "Daily gross revenue (INR)",
            "variable": "Revenue trajectory"
        },
        template="plotly_white"
    )

    fig.add_vline(
        x=intervention_date.isoformat(),
        line_dash="dash",
        line_color="gray"
    )

    st.plotly_chart(fig, width="stretch")

    st.caption(
        "Observed revenue, if enabled, belongs to the original "
        "configured synthetic experiment rather than the newly "
        "selected scenario. The expected baseline is generator-informed, "
        "not the independently estimated SCM counterfactual."
    )

    st.subheader("Expected Units Sold Trajectory")

    sales_chart = px.line(
        daily.rename(columns={
            "baseline_expected_units_sold": "Baseline expected units",
            "scenario_expected_units_sold": "Scenario expected units"
        }),
        x="date",
        y=[
            "Baseline expected units",
            "Scenario expected units"
        ],
        labels={
            "date": "Date",
            "value": "Expected daily units sold",
            "variable": "Scenario"
        },
        template="plotly_white"
    )

    sales_chart.add_vline(
        x=intervention_date.isoformat(),
        line_dash="dash",
        line_color="gray"
    )

    st.plotly_chart(
        sales_chart,
        width="stretch"
    )

    st.subheader("Cross-Marketplace Spillover Impact")

    portfolio = aggregate_scenarios(
        category_result[
            category_result["post_treatment"].eq(1)
        ],
        ["marketplace"]
    )

    fig = px.bar(
        portfolio,
        x="marketplace",
        y="expected_revenue_change_pct",
        color="expected_revenue_change_pct",
        color_continuous_scale="RdBu",
        color_continuous_midpoint=0,
        labels={
            "marketplace": "Marketplace",
            "expected_revenue_change_pct": "Expected revenue change (%)"
        },
        template="plotly_white"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    portfolio_change = portfolio["expected_revenue_change"].sum()

    st.metric(
        "Combined Marketplace Revenue Change",
        f"₹{portfolio_change:,.2f}"
    )

    st.caption(
        "Combined impact includes all four marketplaces in the "
        "selected category scope, regardless of the marketplace filter."
    )

    st.dataframe(
        portfolio[[
            "marketplace",
            "products",
            "baseline_expected_revenue",
            "scenario_expected_revenue",
            "expected_revenue_change",
            "expected_revenue_change_pct"
        ]].round(2),
        width="stretch",
        hide_index=True
    )

    st.subheader("Inventory Constraint Impact")

    unconstrained_revenue = post[
        "scenario_unconstrained_revenue"
    ].sum()

    capacity_difference = (
        unconstrained_revenue - scenario_revenue
    )

    i1, i2, i3 = st.columns(3)

    i1.metric(
        "Unconstrained Expected Revenue",
        f"₹{unconstrained_revenue:,.2f}"
    )

    i2.metric(
        "Inventory-Constrained Revenue",
        f"₹{scenario_revenue:,.2f}"
    )

    i3.metric(
        "Expected Revenue Limited by Inventory",
        f"₹{max(0, capacity_difference):,.2f}"
    )

    st.caption(
        "Expected units sold are calculated as the expected "
        "minimum of Poisson demand and available daily inventory."
    )

    st.subheader("Detailed Scenario Results")

    summary = aggregate_scenarios(
        post,
        ["category", "marketplace"]
    )

    st.dataframe(
        summary.round(4),
        width="stretch",
        hide_index=True
    )

    d1, d2 = st.columns(2)

    d1.download_button(
        "Download scenario summary CSV",
        data=summary.to_csv(index=False).encode("utf-8"),
        file_name="selected_pricing_scenario_summary.csv",
        mime="text/csv",
        key="scenario_summary_download"
    )

    d2.download_button(
        "Download daily scenario CSV",
        data=daily.to_csv(index=False).encode("utf-8"),
        file_name="selected_pricing_scenario_daily.csv",
        mime="text/csv",
        key="scenario_daily_download"
    )

    with st.expander("Methodology and limitations"):

        st.markdown("""
- **Population:** Only products assigned to the original pricing intervention.
- **Baseline:** Stored synthetic no-intervention expected demand.
- **Elasticity:** An assumed incremental price response around the fixed baseline.
- **Spillover:** An independently selected competitor demand-reduction assumption.
- **Inventory:** Fixed daily replenishment and expected inventory-capped Poisson sales.
- **Timing:** Scenario exposure starts at the original intervention date.
- **Revenue:** Gross sales value, excluding costs, commissions and profit.
- **Causal scope:** SCM, ATT, ATE and CATE estimates remain separate.
- **Uncertainty:** Scenario projections do not include statistically estimated confidence intervals.
- **Validation:** Reproduction of the configured synthetic scenario allows small rounding differences.
- **Data preservation:** Dashboard interactions do not regenerate datasets or rewrite stored analysis artifacts.
        """)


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

        st.plotly_chart(fig1, width="stretch")

        # 2. Donor quality
        st.subheader("Synthetic Control Donor Quality")

        fig2 = px.histogram(
            donor_df,
            x="normalized_rmse",
            nbins=20,
            title="Distribution of Donor Normalized RMSE"
        )

        st.plotly_chart(fig2, width="stretch")

        st.dataframe(
            donor_df.sort_values("fit_rank").head(20),
            width="stretch"
        )

        # 3. SCM model fit
        st.subheader("Synthetic Control Model Fit")

        fig3 = px.bar(
            scm_df,
            x="category",
            y="pre_normalized_rmse",
            title="Pre-treatment Normalized RMSE by Category"
        )

        st.plotly_chart(fig3, width="stretch")

        st.dataframe(
            scm_df,
            width="stretch"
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

        st.plotly_chart(fig4, width="stretch")

        fig5 = px.scatter(
            propensity_df,
            x="propensity_score",
            y="revenue_change",
            color="Treatment Status",
            title="Propensity Score vs Revenue Change",
            hover_data=["product_name", "category"]
        )

        st.plotly_chart(fig5, width="stretch")

        st.info(
            "Diagnostic plots describe model fit and covariate "
            "overlap. Pre-treatment trend similarity and donor "
            "fit alone do not prove causal identification."
        )
