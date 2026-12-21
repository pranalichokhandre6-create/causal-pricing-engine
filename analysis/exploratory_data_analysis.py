from pathlib import Path
import sys
import traceback
import calendar

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "raw" / "daily_marketplace_panel.csv"
FIG = ROOT / "reports" / "eda_figures"
TAB = ROOT / "reports" / "eda_tables"
REPORT = ROOT / "reports" / "EDA_ANALYSIS_REPORT.md"

INTERVENTION_DATE = pd.Timestamp("2025-08-28")
EXPECTED_ROWS = 146_000
EXPECTED_PRODUCTS = 100
EXPECTED_MARKETPLACES = 4
EXPECTED_CATEGORIES = 5
EXPECTED_DAYS = 365
EXPECTED_DIRECT_ROWS = 2_520
EXPECTED_SPILLOVER_ROWS_PER_MARKETPLACE = 2_520
EXPECTED_TOTAL_SPILLOVER_ROWS = 7_560
MARKETPLACES = ["Amazon India", "Flipkart", "Meesho", "Myntra"]
REQUIRED_COLUMNS = [
    "date", "day_number", "product_id", "product_name", "category",
    "marketplace", "base_price", "selling_price", "untreated_price",
    "competitor_avg_price", "base_demand", "promotion", "festival",
    "seasonal_factor", "starting_inventory", "demand", "units_sold",
    "ending_inventory", "revenue", "treatment_group", "direct_treatment",
    "spillover_treatment", "post_treatment", "expected_demand"
]

sns.set_theme(style="whitegrid")
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)
REPORT.parent.mkdir(parents=True, exist_ok=True)


def save_csv(frame, filename):
    frame.to_csv(TAB / filename, index=False)


def save_plot(filename):
    plt.tight_layout()
    plt.savefig(FIG / filename, dpi=200, bbox_inches="tight")
    plt.close()


def load_data():
    if not DATA.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA}")
    df = pd.read_csv(DATA, parse_dates=["date"])
    if df["date"].isna().any():
        raise ValueError("Invalid or missing dates found in date column.")
    return df


def validate_data(df):
    checks = []
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    checks.append(("Required columns", not missing, "Missing: " + str(missing) if missing else "All required columns present"))
    expected = [
        ("Total rows", len(df), EXPECTED_ROWS),
        ("Unique products", df.product_id.nunique(), EXPECTED_PRODUCTS),
        ("Marketplaces", df.marketplace.nunique(), EXPECTED_MARKETPLACES),
        ("Categories", df.category.nunique(), EXPECTED_CATEGORIES),
        ("Unique dates", df.date.nunique(), EXPECTED_DAYS),
    ]
    for label, actual, target in expected:
        checks.append((label, actual == target, f"Actual: {actual}, Expected: {target}"))
    duplicate_key = int(df.duplicated(["date", "product_id", "marketplace"]).sum())
    checks.append(("Unique product-marketplace-date key", duplicate_key == 0, f"Duplicate keys: {duplicate_key}"))
    date_range_ok = df.date.min() == pd.Timestamp("2025-01-01") and df.date.max() == pd.Timestamp("2025-12-31")
    checks.append(("Date range", date_range_ok, f"{df.date.min().date()} to {df.date.max().date()}"))
    result = pd.DataFrame(checks, columns=["Check", "Passed", "Details"])
    result["Result"] = np.where(result["Passed"], "PASS", "FAIL")
    save_csv(result, "dataset_validation.csv")
    save_csv(result, "validation_checks.csv")
    if not result["Passed"].all():
        raise ValueError("Dataset validation failed: " + "; ".join(result.loc[~result.Passed, "Check"].tolist()))
    return result


def data_quality_analysis(df):
    quality = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isna().sum().values,
        "Missing Percentage": (df.isna().mean().values * 100).round(2),
        "Unique Values": df.nunique().values
    })
    save_csv(quality, "data_quality_summary.csv")
    checks = {
        "Total duplicate rows": int(df.duplicated().sum()),
        "Duplicate product-marketplace-date records": int(df.duplicated(["date", "product_id", "marketplace"]).sum()),
        "Revenue mismatches": int((~np.isclose(df.revenue, df.selling_price * df.units_sold, rtol=1e-5, atol=0.01)).sum()),
        "Inventory violations": int((df.units_sold > df.starting_inventory).sum()),
        "Total missing values": int(df.isna().sum().sum())
    }
    q = pd.DataFrame(list(checks.items()), columns=["Metric", "Value"])
    save_csv(q, "data_quality_checks.csv")
    inventory = df.groupby("marketplace").agg(
        total_starting_inventory=("starting_inventory", "sum"),
        total_units_sold=("units_sold", "sum"),
        total_ending_inventory=("ending_inventory", "sum"),
        average_starting_inventory=("starting_inventory", "mean"),
        average_ending_inventory=("ending_inventory", "mean")
    ).reset_index()
    save_csv(inventory, "inventory_summary.csv")
    marketplace_inventory = df.groupby(["marketplace", "category"]).agg(
        starting_inventory=("starting_inventory", "sum"),
        units_sold=("units_sold", "sum"),
        ending_inventory=("ending_inventory", "sum")
    ).reset_index()
    save_csv(marketplace_inventory, "marketplace_inventory.csv")
    return checks, quality, inventory, marketplace_inventory


def descriptive_analysis(df):
    desc = df.select_dtypes(include=np.number).describe().T.reset_index(names="variable")
    save_csv(desc, "descriptive_statistics.csv")
    return desc


def marketplace_analysis(df):
    market = df.groupby("marketplace").agg(
        total_revenue=("revenue", "sum"),
        total_units_sold=("units_sold", "sum"),
        average_selling_price=("selling_price", "mean"),
        average_demand=("demand", "mean"),
        total_products=("product_id", "nunique"),
        observations=("product_id", "size")
    ).reset_index()
    save_csv(market, "marketplace_summary.csv")
    save_csv(market, "marketplace_performance.csv")
    category = df.groupby(["marketplace", "category"]).agg(
        revenue=("revenue", "sum"), units_sold=("units_sold", "sum"),
        average_price=("selling_price", "mean"), average_demand=("demand", "mean")
    ).reset_index()
    save_csv(category, "marketplace_category_summary.csv")
    cat = df.groupby("category").agg(
        total_revenue=("revenue", "sum"), total_units_sold=("units_sold", "sum"),
        average_selling_price=("selling_price", "mean"), average_demand=("demand", "mean"),
        product_count=("product_id", "nunique"), observations=("product_id", "size")
    ).reset_index()
    save_csv(cat, "category_performance.csv")
    return market, category, cat


def daily_trend_analysis(df):
    daily = df.groupby(["date", "marketplace"]).agg(
        revenue=("revenue", "sum"), units_sold=("units_sold", "sum"),
        average_price=("selling_price", "mean"), demand=("demand", "mean")
    ).reset_index()
    save_csv(daily, "daily_marketplace_trends.csv")
    return daily


def treatment_analysis(df):
    treatment = df.groupby(["marketplace", "treatment_group"]).agg(
        total_revenue=("revenue", "sum"), total_units_sold=("units_sold", "sum"),
        average_price=("selling_price", "mean"), average_demand=("demand", "mean"),
        observations=("product_id", "size"), products=("product_id", "nunique")
    ).reset_index()
    save_csv(treatment, "treatment_group_summary.csv")
    save_csv(treatment, "treated_control_summary.csv")
    product_counts = df[["product_id", "treatment_group"]].drop_duplicates().groupby("treatment_group").agg(
        product_count=("product_id", "nunique")
    ).reset_index()
    product_counts["observations"] = product_counts.treatment_group.map(df.treatment_group.value_counts()).astype(int)
    save_csv(product_counts, "treated_control_product_counts.csv")
    direct = int(df.direct_treatment.sum())
    spill = int(df.spillover_treatment.sum())
    post = int(df.post_treatment.sum())
    counts = pd.DataFrame({"Metric": ["Direct treatment rows", "Spillover treatment rows", "Post-treatment rows"], "Count": [direct, spill, post]})
    save_csv(counts, "treatment_counts.csv")
    flip = df[df.marketplace.eq("Flipkart")].groupby(["direct_treatment", "post_treatment"]).agg(
        observations=("product_id", "size"), products=("product_id", "nunique"),
        mean_selling_price=("selling_price", "mean"), mean_untreated_price=("untreated_price", "mean"),
        mean_units_sold=("units_sold", "mean"), mean_demand=("demand", "mean")
    ).reset_index()
    save_csv(flip, "flipkart_intervention_summary.csv")
    treated_flip = df[(df.marketplace == "Flipkart") & (df.direct_treatment == 1)]
    verification = pd.DataFrame([{
        "direct_treatment_rows": len(treated_flip),
        "mean_selling_price": treated_flip.selling_price.mean(),
        "mean_untreated_price": treated_flip.untreated_price.mean(),
        "observed_price_reduction_pct": (1 - treated_flip.selling_price.mean() / treated_flip.untreated_price.mean()) * 100 if len(treated_flip) else np.nan,
        "expected_reduction_pct": 10.0
    }])
    save_csv(verification, "flipkart_treatment_verification.csv")
    spill_rows = df[df.spillover_treatment.eq(1)].groupby("marketplace").agg(
        spillover_observations=("product_id", "size"),
        affected_products=("product_id", "nunique"),
        mean_demand=("demand", "mean"),
        mean_expected_demand=("expected_demand", "mean")
    ).reset_index()
    save_csv(spill_rows, "spillover_exposure_counts.csv")
    comp = df[df.marketplace.isin(["Amazon India", "Meesho", "Myntra"])].groupby(
        ["marketplace", "spillover_treatment"]
    ).agg(mean_demand=("demand", "mean"), mean_expected_demand=("expected_demand", "mean"),
          observations=("product_id", "size")).reset_index()
    save_csv(comp, "spillover_descriptive_comparison.csv")
    return treatment, counts, product_counts, flip, verification, spill_rows, comp


def pre_post_analysis(df):
    x = df.copy()
    x["period"] = np.where(x.post_treatment.eq(1), "Post-treatment", "Pre-treatment")
    days = x.groupby("period").date.nunique().to_dict()
    summary = x.groupby(["marketplace", "period"]).agg(
        revenue=("revenue", "sum"), units_sold=("units_sold", "sum"),
        average_price=("selling_price", "mean"), average_demand=("demand", "mean"),
        observations=("product_id", "size")
    ).reset_index()
    summary["days"] = summary.period.map(days).astype(int)
    summary["average_daily_revenue"] = summary.revenue / summary.days
    summary["average_daily_units_sold"] = summary.units_sold / summary.days
    summary["average_revenue_per_observation"] = summary.revenue / summary.observations
    save_csv(summary, "pre_post_analysis.csv")
    total = x.groupby("period").agg(
        total_revenue=("revenue", "sum"), total_units_sold=("units_sold", "sum"),
        average_price=("selling_price", "mean"),
        observations=("product_id", "size"), days=("date", "nunique")
    ).reset_index()
    total["average_daily_revenue"] = total.total_revenue / total.days
    total["average_daily_units_sold"] = total.total_units_sold / total.days
    total["average_revenue_per_observation"] = total.total_revenue / total.observations
    save_csv(total, "pre_post_summary.csv")
    return summary, total


def other_summaries(df):
    corr = df.select_dtypes(include=np.number).corr()
    corr.to_csv(TAB / "correlation_matrix.csv")
    monthly = df.assign(month=df.date.dt.month).groupby("month").agg(
        demand=("demand", "mean"), units_sold=("units_sold", "sum"),
        revenue=("revenue", "sum")
    ).reset_index()
    monthly["month_name"] = monthly.month.map(lambda m: calendar.month_name[int(m)])
    save_csv(monthly, "monthly_demand_summary.csv")
    weekday = df.assign(weekday=df.date.dt.day_name()).groupby("weekday").agg(
        average_demand=("demand", "mean"), total_units_sold=("units_sold", "sum")
    ).reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]).reset_index()
    save_csv(weekday, "weekday_demand_summary.csv")
    pf = df.groupby(["promotion", "festival"]).agg(
        average_demand=("demand", "mean"), total_units_sold=("units_sold", "sum"),
        observations=("product_id", "size")
    ).reset_index()
    save_csv(pf, "promotion_festival_summary.csv")
    return corr, monthly, weekday, pf


def create_plots(df, market, category, daily, prepost, pretotal, treatment):
    # 1-3 marketplace
    plt.figure(figsize=(10, 6)); sns.barplot(data=market, x="marketplace", y="total_revenue", palette="deep", color="steelblue"); plt.title("Total Revenue by Marketplace"); plt.xticks(rotation=20); save_plot("marketplace_revenue.png")
    plt.figure(figsize=(10, 6)); sns.barplot(data=market, x="marketplace", y="total_units_sold", palette="deep", color="steelblue"); plt.title("Total Units Sold by Marketplace"); plt.xticks(rotation=20); save_plot("marketplace_units_sold.png")
    plt.figure(figsize=(14, 6)); sns.lineplot(data=daily, x="date", y="revenue", hue="marketplace"); plt.axvline(INTERVENTION_DATE, ls="--", color="red"); plt.title("Daily Revenue Trends by Marketplace"); plt.xticks(rotation=25); save_plot("marketplace_daily_revenue_trends.png")
    # 4 contribution
    plt.figure(figsize=(8, 8)); plt.pie(market.total_revenue, labels=market.marketplace, autopct="%1.1f%%", startangle=90); plt.title("Marketplace Revenue Contribution"); save_plot("marketplace_revenue_contribution.png")
    # 5-6 category
    cu = df.groupby("category", as_index=False).units_sold.sum()
    plt.figure(figsize=(11, 6)); sns.barplot(data=cu, x="category", y="units_sold", palette="deep", color="steelblue"); plt.title("Units Sold by Category"); plt.xticks(rotation=25); save_plot("category_units_sold.png")
    cr = df.groupby("category", as_index=False).revenue.sum()
    plt.figure(figsize=(11, 6)); sns.barplot(data=cr, x="category", y="revenue", palette="deep", color="steelblue"); plt.title("Total Revenue by Category"); plt.xticks(rotation=25); save_plot("category_revenue.png")
    # 7 heatmap
    piv = category.pivot(index="category", columns="marketplace", values="revenue")
    plt.figure(figsize=(10, 7)); sns.heatmap(piv, annot=True, fmt=".2e", cmap="YlGnBu"); plt.title("Marketplace vs Category Revenue"); save_plot("marketplace_category_heatmap.png")
    # 8 correlation
    corr = df.select_dtypes(include=np.number).corr()
    plt.figure(figsize=(13, 10)); sns.heatmap(corr, cmap="coolwarm", vmin=-1, vmax=1, center=0); plt.title("Numeric Variable Correlation Heatmap"); save_plot("correlation_heatmap.png")
    # 9 Flipkart price
    flip = df[df.marketplace.eq("Flipkart")].groupby(["date", "direct_treatment"]).selling_price.mean().reset_index()
    flip["group"] = flip.direct_treatment.map({0: "Other Flipkart products", 1: "Directly treated products"})
    plt.figure(figsize=(14, 6)); sns.lineplot(data=flip, x="date", y="selling_price", hue="group"); plt.axvline(INTERVENTION_DATE, color="red", ls="--"); plt.title("Flipkart Average Selling Price Trend"); plt.xticks(rotation=25); save_plot("flipkart_price_trend.png")
    # 10 monthly
    mon = df.assign(month=df.date.dt.month).groupby("month", as_index=False).demand.mean()
    mon["month_name"] = mon.month.map(lambda m: calendar.month_abbr[int(m)])
    plt.figure(figsize=(11, 6)); sns.lineplot(data=mon, x="month_name", y="demand", marker="o"); plt.title("Average Demand by Month"); plt.xlabel("Month"); save_plot("monthly_demand.png")
    # 11-13 pre-post totals and daily normalized
    order = ["Pre-treatment", "Post-treatment"]
    for col, fname, label in [("average_price", "pre_post_average_price.png", "Average Selling Price"), ("average_daily_revenue", "pre_post_daily_revenue.png", "Average Daily Revenue"), ("average_daily_units_sold", "pre_post_daily_units.png", "Average Daily Units Sold")]:
        data = pretotal.rename(columns={"period":"period"})
        plt.figure(figsize=(8, 5)); sns.barplot(data=data, x="period", y=col, order=order, palette="deep", color="steelblue"); plt.title(f"Pre vs Post {label} (Period-normalized)"); plt.xlabel(""); save_plot(fname)
    # 14-16 marketplace pre/post
    for col, fname, label in [("average_daily_revenue", "pre_post_marketplace_revenue.png", "Average Daily Revenue"), ("average_daily_units_sold", "pre_post_marketplace_units_sold.png", "Average Daily Units Sold"), ("average_price", "pre_post_marketplace_average_price.png", "Average Selling Price")]:
        plt.figure(figsize=(11, 6)); sns.barplot(data=prepost, x="marketplace", y=col, hue="period", palette="deep", color="steelblue"); plt.title(f"Pre vs Post {label} by Marketplace"); plt.xticks(rotation=20); save_plot(fname)
    # 17-18 promotion/weekday
    pf = df.groupby(["promotion", "festival"], as_index=False).demand.mean()
    pf["condition"] = pf.apply(lambda r: f"Promotion={int(r.promotion)}, Festival={int(r.festival)}", axis=1)
    plt.figure(figsize=(10, 6)); sns.barplot(data=pf, x="condition", y="demand", palette="deep", color="steelblue"); plt.title("Demand by Promotion and Festival Status"); plt.xticks(rotation=15); save_plot("promotion_festival_demand.png")
    wd = df.assign(weekday=df.date.dt.day_name()).groupby("weekday", as_index=False).demand.mean()
    wd["weekday"] = pd.Categorical(wd.weekday, categories=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"], ordered=True); wd=wd.sort_values("weekday")
    plt.figure(figsize=(10, 5)); sns.barplot(data=wd, x="weekday", y="demand", palette="deep", color="steelblue"); plt.title("Average Demand by Weekday"); plt.xticks(rotation=20); save_plot("weekday_demand.png")
    # 19-22 treated/control
    td = df.groupby(["date", "treatment_group"]).agg(revenue=("revenue","mean"), units_sold=("units_sold","mean"), average_price=("selling_price","mean")).reset_index()
    for col, fname, label in [("revenue","treated_control_revenue_trends.png","Average Revenue"),("units_sold","treated_control_units_sold_trends.png","Average Units Sold"),("average_price","treated_control_average_price_trends.png","Average Selling Price")]:
        plt.figure(figsize=(13, 6)); sns.lineplot(data=td, x="date", y=col, hue="treatment_group"); plt.axvline(INTERVENTION_DATE, color="red", ls="--"); plt.title(f"Treated vs Control {label} Trends"); plt.xticks(rotation=25); save_plot(fname)
    plt.figure(figsize=(9, 6)); sns.boxplot(data=df, x="treatment_group", y="revenue", palette="deep", color="steelblue"); plt.title("Treated vs Control Revenue Distribution"); save_plot("treated_control_distributions.png")


def generate_report(df, validation, quality, market, pretotal, product_counts, treatment_counts):
    lines = [
        "# Exploratory Data Analysis Report", "",
        "**Prepared by:** Siddhi", "",
        "## 1. Dataset Overview", "",
        "- Dataset type: **synthetic Indian e-commerce marketplace panel** (simulated data, not observed platform transactions).",
        f"- Observations: {len(df):,}", f"- Columns: {len(df.columns)}",
        f"- Products: {df.product_id.nunique()}", f"- Marketplaces: {df.marketplace.nunique()}",
        f"- Categories: {df.category.nunique()}",
        f"- Date range: {df.date.min().date()} to {df.date.max().date()}", "",
        "The panel contains product-marketplace-day observations. The treatment allocation is part of the simulation design and is not described as completely randomized.", "",
        "## 2. Data Quality", ""
    ]
    lines += [f"- {k}: {v:,}" if isinstance(v, int) else f"- {k}: {v}" for k,v in quality.items()]
    lines += ["", "## 3. Dataset Validation", "", validation[["Check","Result","Details"]].to_markdown(index=False), "",
              "## 4. Marketplace Performance", "", market.to_markdown(index=False), "",
              "Marketplace totals aggregate the full 365-day period and are descriptive summaries, not causal estimates.", "",
              "## 5. Treatment Allocation and Exposure", "",
              "### Product counts and observations", "", product_counts.to_markdown(index=False), "",
              "### Treatment and exposure counts", "", treatment_counts.to_markdown(index=False), "",
              "The direct treatment is assigned to 20 products on Flipkart; 80 products form the control group. Spillover exposure is simulated on the other marketplaces. These design choices do not imply randomized assignment.", "",
              "## 6. Pre/Post Period Normalization", "", pretotal.to_markdown(index=False), "",
              "The pre-treatment period contains 239 days and 95,600 observations; the post-treatment period contains 126 days and 50,400 observations. Total revenue and units are retained for reference, but comparing those totals directly is misleading because the periods have unequal lengths. Average daily revenue and average daily units normalize by period days; average revenue per observation provides an additional per-row measure.", "",
              "## 7. Visualizations and Interpretation", ""]
    interpretations = {
        "marketplace_revenue":"Aggregated revenue differs across marketplaces; totals reflect the complete observation window and are descriptive.",
        "marketplace_units_sold":"This compares cumulative units sold over the same calendar window.",
        "marketplace_daily_revenue_trends":"Daily totals show time patterns; the vertical line marks the simulated intervention date.",
        "marketplace_revenue_contribution":"Shares describe each marketplace's contribution to total simulated revenue.",
        "category_units_sold":"Category totals summarize simulated unit volume.",
        "category_revenue":"Category revenue reflects both simulated prices and units sold.",
        "marketplace_category_heatmap":"The heatmap compares category revenue across marketplaces; cell values are aggregates.",
        "correlation_heatmap":"Correlations describe linear association and do not establish causal relationships.",
        "flipkart_price_trend":"The plot displays average Flipkart prices for directly treated and other products around the intervention date.",
        "monthly_demand":"Monthly averages can reflect simulated seasonality and composition.",
        "pre_post_average_price":"Average price is a mean across observations in each period.",
        "pre_post_daily_revenue":"Daily revenue is used to account for the unequal number of days in the pre/post periods.",
        "pre_post_daily_units":"Daily units sold similarly normalize the unequal period lengths.",
        "pre_post_marketplace_average_price":"Marketplace-level pre/post averages are descriptive and may reflect multiple factors.",
        "pre_post_marketplace_revenue":"Average daily revenue accounts for unequal pre-treatment and post-treatment period lengths. Marketplace comparisons remain descriptive and do not establish causal effects.",
        "pre_post_marketplace_units_sold":"Average daily units sold normalize unequal pre-treatment and post-treatment period lengths, enabling descriptive marketplace comparisons.",
        "promotion_festival_demand":"Groups summarize demand under simulated promotion and festival flags; group differences are not causal effects.",
        "weekday_demand":"Weekday averages are descriptive summaries of the synthetic data.",
        "treated_control_revenue_trends":"Treated/control trends are descriptive; treatment allocation is not stated to be completely randomized.",
        "treated_control_units_sold_trends":"The trend compares average units sold for the two product groups.",
        "treated_control_average_price_trends":"Price trends show the designed price intervention but are not themselves causal estimates.",
        "treated_control_distributions":"The boxplot compares observed revenue distributions across treatment groups."
    }
    for image_file in sorted(FIG.glob("*.png")):
        stem=image_file.stem
        lines += [f"### {stem.replace('_',' ').title()}", "", f"![{stem}](eda_figures/{image_file.name})", "", interpretations.get(stem, "Descriptive visualization of the synthetic panel."), ""]
    lines += ["## 8. Output Inventory", "",
              f"- CSV tables generated: {len(list(TAB.glob('*.csv')))}",
              f"- PNG figures generated: {len(list(FIG.glob('*.png')))}",
              "- `eda_tables/`: reproducible CSV analysis tables.",
              "- `eda_figures/`: reproducible PNG visualizations.",
              "- `EDA_ANALYSIS_REPORT.md`: this report.", "",
              "## 9. Limitations and Conclusion", "",
              "This is a synthetic dataset. Treatment allocation is defined by the simulation and is not completely randomized. Descriptive differences, trends, and correlations do not establish causal effects. Unequal pre/post observation periods require normalized measures when comparing aggregate outcomes. The EDA is intended to document data structure, quality, patterns, and treatment design before subsequent causal inference analysis.", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")


def main():
    try:
        print("Loading synthetic marketplace panel...")
        df = load_data()
        validation = validate_data(df)
        quality, quality_df, inventory, marketplace_inventory = data_quality_analysis(df)
        descriptive = descriptive_analysis(df)
        market, category, cat = marketplace_analysis(df)
        daily = daily_trend_analysis(df)
        treatment, counts, product_counts, flip, verification, spill, spill_comp = treatment_analysis(df)
        prepost, pretotal = pre_post_analysis(df)
        corr, monthly, weekday, pf = other_summaries(df)
        create_plots(df, market, category, daily, prepost, pretotal, treatment)
        generate_report(df, validation, quality, market, pretotal, product_counts, counts)
        n_csv = len(list(TAB.glob("*.csv")))
        n_png = len(list(FIG.glob("*.png")))
        print(f"EDA completed: {n_csv} CSV tables, {n_png} PNG figures.")
        if n_csv != 26 or n_png != 22:
            raise RuntimeError(f"Output inventory mismatch: expected 26 CSV/22 PNG, got {n_csv}/{n_png}")
        if not REPORT.exists() or REPORT.stat().st_size == 0:
            raise RuntimeError("Markdown report was not generated.")
        print(f"Report: {REPORT}")
    except Exception as exc:
        print("EDA EXECUTION FAILED:", exc)
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
