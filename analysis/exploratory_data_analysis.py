
from pathlib import Path
import warnings
import traceback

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

FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["savefig.dpi"] = 200

def save_plot(name):
    plt.tight_layout()
    plt.savefig(FIG / f"{name}.png", bbox_inches="tight")
    plt.close()

def save_table(df, name):
    df.to_csv(TAB / f"{name}.csv", index=False)

def main():
    print("=" * 55)
    print("STARTING EXPLORATORY DATA ANALYSIS")
    print("=" * 55)

    if not DATA.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA}")

    df = pd.read_csv(DATA)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    print("Dataset loaded:", df.shape)
    print("Date range:", df["date"].min(), "to", df["date"].max())

    required = [
        "date", "product_id", "category", "marketplace",
        "selling_price", "revenue", "demand", "units_sold",
        "promotion", "festival", "seasonal_factor",
        "starting_inventory", "ending_inventory",
        "treatment_group", "direct_treatment",
        "spillover_treatment", "post_treatment"
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    report = [
        "# Exploratory Data Analysis Report",
        "",
        "**Prepared by:** Siddhi",
        "",
        "## 1. Dataset Overview",
        f"- Rows: {len(df)}",
        f"- Columns: {len(df.columns)}",
        f"- Products: {df['product_id'].nunique()}",
        f"- Marketplaces: {df['marketplace'].nunique()}",
        f"- Categories: {df['category'].nunique()}",
        f"- Date range: {df['date'].min().date()} to {df['date'].max().date()}",
        "- Analysis is descriptive and does not establish causality.",
        "- Dataset is synthetic; results may not generalize to real marketplaces.",
        ""
    ]

    # 1. Basic exploration
    print("\n1/11 Basic exploration")
    overview = pd.DataFrame({
        "metric": ["rows", "columns", "products", "marketplaces", "categories"],
        "value": [
            len(df), len(df.columns), df["product_id"].nunique(),
            df["marketplace"].nunique(), df["category"].nunique()
        ]
    })
    save_table(overview, "basic_overview")

    missing_table = df.isna().sum().reset_index()
    missing_table.columns = ["column", "missing_values"]
    save_table(missing_table, "missing_values")

    duplicates = df.duplicated().sum()
    report += [
        "### Data quality",
        f"- Duplicate rows: {duplicates}",
        f"- Total missing values: {int(df.isna().sum().sum())}",
        ""
    ]

    # 2. Marketplace analysis
    print("2/11 Marketplace analysis")
    market = df.groupby("marketplace").agg(
        average_price=("selling_price", "mean"),
        total_revenue=("revenue", "sum"),
        average_demand=("demand", "mean"),
        average_units_sold=("units_sold", "mean")
    ).reset_index()
    save_table(market, "marketplace_summary")

    market.set_index("marketplace")[
        ["total_revenue", "average_demand"]
    ].plot(kind="bar", secondary_y="average_demand")
    plt.title("Marketplace Revenue and Average Demand")
    save_plot("marketplace_comparison")

    report += ["## 2. Marketplace Comparison", market.to_string(index=False), ""]

    # 3. Category analysis
    print("3/11 Category analysis")
    category = df.groupby("category").agg(
        average_price=("selling_price", "mean"),
        total_revenue=("revenue", "sum"),
        average_demand=("demand", "mean"),
        average_units_sold=("units_sold", "mean")
    ).reset_index()
    save_table(category, "category_summary")

    category.sort_values("total_revenue").plot(
        x="category", y="total_revenue", kind="barh", legend=False
    )
    plt.title("Revenue by Category")
    plt.xlabel("Total Revenue")
    save_plot("category_revenue")

    report += ["## 3. Category Analysis", category.to_string(index=False), ""]

    # 4. Pre and post intervention
    print("4/11 Pre/Post analysis")
    prepost = df.groupby("post_treatment").agg(
        average_price=("selling_price", "mean"),
        average_demand=("demand", "mean"),
        average_units_sold=("units_sold", "mean"),
        total_revenue=("revenue", "sum")
    ).reset_index()
    save_table(prepost, "pre_post_summary")

    report += ["## 4. Pre/Post Descriptive Comparison",
               prepost.to_string(index=False), ""]

    # 5. Treated vs control
    print("5/11 Treated vs control")
    treated = df.groupby("treatment_group").agg(
        average_price=("selling_price", "mean"),
        average_demand=("demand", "mean"),
        average_units_sold=("units_sold", "mean"),
        total_revenue=("revenue", "sum")
    ).reset_index()
    save_table(treated, "treated_control_summary")

    report += ["## 5. Treated vs Control",
               treated.to_string(index=False), ""]

    # 6. Flipkart intervention
    print("6/11 Flipkart intervention")
    flip = df[df["marketplace"] == "Flipkart"].copy()
    flip_summary = flip.groupby("post_treatment").agg(
        average_price=("selling_price", "mean"),
        average_untreated_price=("untreated_price", "mean"),
        average_demand=("demand", "mean"),
        total_revenue=("revenue", "sum")
    ).reset_index()
    save_table(flip_summary, "flipkart_pre_post")

    report += ["## 6. Flipkart Intervention Period",
               flip_summary.to_string(index=False), ""]

    plt.figure()
    flip.groupby("date")["selling_price"].mean().plot()
    plt.title("Flipkart Average Selling Price Over Time")
    plt.ylabel("Average Selling Price")
    save_plot("flipkart_price_trend")

    # 7. Correlation analysis
    print("7/11 Correlation analysis")
    numeric = df.select_dtypes(include="number")
    corr = numeric.corr()
    save_table(corr.reset_index(), "correlation_matrix")

    plt.figure(figsize=(12, 9))
    sns.heatmap(corr, cmap="coolwarm", center=0)
    plt.title("Correlation Matrix")
    save_plot("correlation_heatmap")

    report += ["## 7. Correlation Analysis",
               "Correlation matrix saved in reports/eda_tables.", ""]

    # 8. Spillover analysis
    print("8/11 Spillover analysis")
    spill = df.groupby(
        ["marketplace", "spillover_treatment"]
    ).agg(
        average_price=("selling_price", "mean"),
        average_demand=("demand", "mean"),
        average_units_sold=("units_sold", "mean"),
        total_revenue=("revenue", "sum")
    ).reset_index()
    save_table(spill, "spillover_summary")

    report += ["## 8. Spillover Analysis",
               spill.to_string(index=False),
               "This is descriptive and does not prove causal spillover effects.", ""]

    # 9. Promotion and festival analysis
    print("9/11 Promotion and festival analysis")
    promo = df.groupby("promotion").agg(
        average_demand=("demand", "mean"),
        average_units_sold=("units_sold", "mean"),
        average_revenue=("revenue", "mean")
    ).reset_index()
    festival = df.groupby("festival").agg(
        average_demand=("demand", "mean"),
        average_units_sold=("units_sold", "mean"),
        average_revenue=("revenue", "mean")
    ).reset_index()

    save_table(promo, "promotion_summary")
    save_table(festival, "festival_summary")

    report += ["## 9. Promotion Analysis", promo.to_string(index=False),
               "", "### Festival Analysis", festival.to_string(index=False), ""]

    # 10. Seasonality analysis
    print("10/11 Seasonality analysis")
    df["month"] = df["date"].dt.month
    df["weekday"] = df["date"].dt.day_name()

    monthly = df.groupby("month").agg(
        average_demand=("demand", "mean"),
        average_revenue=("revenue", "mean"),
        average_seasonal_factor=("seasonal_factor", "mean")
    ).reset_index()

    weekday = df.groupby("weekday").agg(
        average_demand=("demand", "mean"),
        average_revenue=("revenue", "mean")
    ).reindex([
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    ]).reset_index()

    save_table(monthly, "monthly_seasonality")
    save_table(weekday, "weekday_seasonality")

    monthly.plot(x="month", y="average_demand", marker="o", legend=False)
    plt.title("Monthly Average Demand")
    save_plot("monthly_demand")

    report += ["## 10. Seasonality Analysis",
               monthly.to_string(index=False), "",
               "### Weekday Summary", weekday.to_string(index=False), ""]

    # 11. Inventory analysis
    print("11/11 Inventory analysis")
    inventory = df.groupby("marketplace").agg(
        average_starting_inventory=("starting_inventory", "mean"),
        average_ending_inventory=("ending_inventory", "mean"),
        average_units_sold=("units_sold", "mean"),
        average_demand=("demand", "mean")
    ).reset_index()

    save_table(inventory, "inventory_summary")

    report += ["## 11. Inventory Analysis",
               inventory.to_string(index=False), ""]

    # Final report
    report += [
        "## Limitations",
        "- The dataset is synthetic, not real marketplace data.",
        "- Pre/post periods may have unequal durations.",
        "- Treated and control groups may differ at baseline.",
        "- All comparisons are descriptive, not causal estimates.",
        "- Correlation does not imply causation.",
        "",
        "## Output Files",
        "- Figures: reports/eda_figures/",
        "- Tables: reports/eda_tables/",
        "- This report: reports/EDA_ANALYSIS_REPORT.md",
        ""
    ]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(report), encoding="utf-8")

    print("\n" + "=" * 55)
    print("EDA COMPLETED SUCCESSFULLY")
    print("Dataset shape:", df.shape)
    print("Figures folder:", FIG)
    print("Tables folder:", TAB)
    print("Report:", REPORT)
    print("=" * 55)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        print("\nEDA FAILED:")
        traceback.print_exc()
