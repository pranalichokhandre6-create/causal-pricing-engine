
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

    if treatment_df is None or scm_df is None or dml_df is None:
        st.error("Required project datasets are missing.")
    else:
        total_products = len(treatment_df)

        treated_count = treatment_df[
            treatment_df["treated_in_flipkart"].astype(str).str.lower().isin(
                ["true", "1", "yes"]
            )
        ].shape[0]

        control_count = total_products - treated_count

        revenue_effect = dml_df.loc[
            dml_df["outcome"] == "revenue_change",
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
                "Estimated Revenue Effect",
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

        st.subheader("DML Estimated Effects")

        st.dataframe(dml_df, use_container_width=True)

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

    dml_df = load_data("dml_results.csv")
    bootstrap_df = load_data("dml_bootstrap_results.csv")
    support_df = load_data("dml_common_support_results.csv")
    propensity_df = load_data("dml_propensity_scores.csv")

    if any(df is None for df in [
        dml_df, bootstrap_df, support_df, propensity_df
    ]):
        st.error("One or more DML datasets are missing.")

    else:
        # 1. Estimated treatment effects
        st.subheader("DML Estimated Treatment Effects")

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
                f"95% Confidence Interval: "
                f"{row['ci_lower']:,.2f} to {row['ci_upper']:,.2f}"
            )

        st.dataframe(dml_df, use_container_width=True)

        # 2. Bootstrap inference
        st.subheader("Bootstrap Inference")

        fig1 = px.bar(
            bootstrap_df,
            x="outcome",
            y="bootstrap_mean",
            title="Original vs Bootstrap Estimated Effects",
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
        st.subheader("Common Support Analysis")

        fig2 = px.bar(
            support_df,
            x="outcome",
            y=["full_sample_effect", "common_support_effect"],
            barmode="group",
            title="Full Sample vs Common Support Effects"
        )

        st.plotly_chart(fig2, use_container_width=True)

        st.dataframe(support_df, use_container_width=True)

        # 4. Propensity score distribution
        st.subheader("Propensity Score Distribution")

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
        st.subheader("Common Support Sample")

        support_counts = (
            propensity_df.groupby(
                ["Treatment Status", "within_common_support"]
            )
            .size()
            .reset_index(name="Products")
        )

        st.dataframe(support_counts, use_container_width=True)

elif section == "Spillover & Robustness":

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
