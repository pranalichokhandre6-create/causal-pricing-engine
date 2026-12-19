
from pathlib import Path
import sys
import traceback

import numpy as np
import pandas as pd

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns


# ============================================================
# 1. PROJECT PATHS
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "data" / "raw" / "daily_marketplace_panel.csv"

FIG = ROOT / "reports" / "eda_figures"
TAB = ROOT / "reports" / "eda_tables"

REPORT = ROOT / "reports" / "EDA_ANALYSIS_REPORT.md"


# ============================================================
# 2. EXPECTED DATASET CONFIGURATION
# ============================================================

INTERVENTION_DATE = pd.Timestamp("2025-08-28")

EXPECTED_ROWS = 146_000
EXPECTED_PRODUCTS = 100
EXPECTED_MARKETPLACES = 4
EXPECTED_CATEGORIES = 5
EXPECTED_DAYS = 365

EXPECTED_DIRECT_ROWS = 2_520
EXPECTED_SPILLOVER_ROWS_PER_MARKETPLACE = 2_520
EXPECTED_TOTAL_SPILLOVER_ROWS = 7_560

MARKETPLACES = [
    "Amazon India",
    "Flipkart",
    "Meesho",
    "Myntra"
]

REQUIRED_COLUMNS = [
    "date",
    "product_id",
    "category",
    "marketplace",
    "base_price",
    "selling_price",
    "untreated_price",
    "competitor_avg_price",
    "base_demand",
    "demand",
    "units_sold",
    "revenue",
    "promotion",
    "festival",
    "seasonal_factor",
    "starting_inventory",
    "ending_inventory",
    "treatment_group",
    "direct_treatment",
    "spillover_treatment",
    "post_treatment"
]


# ============================================================
# 3. OUTPUT DIRECTORY SETUP
# ============================================================

FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)
REPORT.parent.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

print("=" * 65)
print("CAUSAL PRICING ENGINE - EXPLORATORY DATA ANALYSIS")
print("=" * 65)


# ============================================================
# 4. LOAD DATASET
# ============================================================

def load_data():

    if not DATA.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA}"
        )

    df = pd.read_csv(DATA)

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    print("\nDataset loaded successfully.")
    print("Shape:", df.shape)

    return df


# ============================================================
# 5. DATASET VALIDATION
# ============================================================

def validate_data(df):

    results = []

    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    results.append({
        "Check": "Required columns",
        "Result": "PASS" if not missing_columns else "FAIL",
        "Details": (
            "All required columns present"
            if not missing_columns
            else str(missing_columns)
        )
    })

    checks = {
        "Total rows": (
            len(df),
            EXPECTED_ROWS
        ),
        "Unique products": (
            df["product_id"].nunique(),
            EXPECTED_PRODUCTS
        ),
        "Marketplaces": (
            df["marketplace"].nunique(),
            EXPECTED_MARKETPLACES
        ),
        "Categories": (
            df["category"].nunique(),
            EXPECTED_CATEGORIES
        ),
        "Unique dates": (
            df["date"].nunique(),
            EXPECTED_DAYS
        )
    }

    for name, (actual, expected) in checks.items():

        results.append({
            "Check": name,
            "Result": "PASS" if actual == expected else "FAIL",
            "Details": f"Actual: {actual}, Expected: {expected}"
        })

    validation = pd.DataFrame(results)

    validation.to_csv(
        TAB / "dataset_validation.csv",
        index=False
    )

    return validation


# ============================================================
# 6. BASIC DATA QUALITY ANALYSIS
# ============================================================

def data_quality_analysis(df):

    quality = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2),
        "Unique Values": df.nunique().values
    })

    quality.to_csv(
        TAB / "data_quality_summary.csv",
        index=False
    )

    duplicate_rows = df.duplicated().sum()

    duplicate_keys = df.duplicated(
        subset=["date", "product_id", "marketplace"]
    ).sum()

    revenue_mismatch = (
        ~np.isclose(
            df["revenue"],
            df["selling_price"] * df["units_sold"],
            rtol=1e-5,
            atol=0.01
        )
    ).sum()

    inventory_violations = (
        df["units_sold"] > df["starting_inventory"]
    ).sum()

    summary = {
        "Total duplicate rows": int(duplicate_rows),
        "Duplicate product-marketplace-date records": int(duplicate_keys),
        "Revenue mismatches": int(revenue_mismatch),
        "Inventory violations": int(inventory_violations),
        "Total missing values": int(df.isnull().sum().sum())
    }

    pd.DataFrame(
        list(summary.items()),
        columns=["Metric", "Value"]
    ).to_csv(
        TAB / "data_quality_checks.csv",
        index=False
    )

    return summary, quality


# ============================================================
# 7. DESCRIPTIVE STATISTICS
# ============================================================

def descriptive_analysis(df):

    numeric = df.select_dtypes(
        include=np.number
    )

    descriptive = numeric.describe().T

    descriptive.to_csv(
        TAB / "descriptive_statistics.csv"
    )

    return descriptive


# ============================================================
# 8. MARKETPLACE ANALYSIS
# ============================================================

def marketplace_analysis(df):

    marketplace = df.groupby(
        "marketplace"
    ).agg(
        total_revenue=("revenue", "sum"),
        total_units_sold=("units_sold", "sum"),
        average_selling_price=("selling_price", "mean"),
        average_demand=("demand", "mean"),
        total_products=("product_id", "nunique")
    ).reset_index()

    marketplace.to_csv(
        TAB / "marketplace_summary.csv",
        index=False
    )

    category = df.groupby(
        ["marketplace", "category"]
    ).agg(
        revenue=("revenue", "sum"),
        units_sold=("units_sold", "sum"),
        average_price=("selling_price", "mean")
    ).reset_index()

    category.to_csv(
        TAB / "marketplace_category_summary.csv",
        index=False
    )

    return marketplace, category


# ============================================================
# 9. DAILY TREND ANALYSIS
# ============================================================

def daily_trend_analysis(df):

    daily = df.groupby(
        ["date", "marketplace"]
    ).agg(
        revenue=("revenue", "sum"),
        units_sold=("units_sold", "sum"),
        average_price=("selling_price", "mean")
    ).reset_index()

    daily.to_csv(
        TAB / "daily_marketplace_trends.csv",
        index=False
    )

    return daily


# ============================================================
# 10. TREATMENT ANALYSIS
# ============================================================

def treatment_analysis(df):

    treatment = df.groupby(
        ["marketplace", "treatment_group"]
    ).agg(
        total_revenue=("revenue", "sum"),
        total_units_sold=("units_sold", "sum"),
        average_price=("selling_price", "mean"),
        average_demand=("demand", "mean")
    ).reset_index()

    treatment.to_csv(
        TAB / "treatment_group_summary.csv",
        index=False
    )

    direct_rows = int(df["direct_treatment"].sum())

    spillover_rows = int(df["spillover_treatment"].sum())

    post_rows = int(df["post_treatment"].sum())

    treatment_counts = pd.DataFrame({
        "Metric": [
            "Direct treatment rows",
            "Spillover treatment rows",
            "Post treatment rows"
        ],
        "Count": [
            direct_rows,
            spillover_rows,
            post_rows
        ]
    })

    treatment_counts.to_csv(
        TAB / "treatment_counts.csv",
        index=False
    )

    return treatment, treatment_counts


# ============================================================
# 11. PRE-POST ANALYSIS
# ============================================================

def pre_post_analysis(df):

    pre_post = df.groupby(
        ["marketplace", "post_treatment"]
    ).agg(
        revenue=("revenue", "sum"),
        units_sold=("units_sold", "sum"),
        average_price=("selling_price", "mean"),
        average_demand=("demand", "mean")
    ).reset_index()

    pre_post["period"] = pre_post[
        "post_treatment"
    ].map({
        0: "Pre-treatment",
        1: "Post-treatment"
    })

    pre_post.to_csv(
        TAB / "pre_post_analysis.csv",
        index=False
    )

    return pre_post


# ============================================================
# 12. VISUALIZATION HELPER
# ============================================================

def save_plot(filename):

    plt.tight_layout()

    plt.savefig(
        FIG / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


# ============================================================
# 13. MARKETPLACE VISUALIZATIONS
# ============================================================

def create_marketplace_plots(marketplace, category, daily):

    # Revenue comparison

    plt.figure(figsize=(10, 6))

    sns.barplot(
        data=marketplace,
        x="marketplace",
        y="total_revenue"
    )

    plt.title("Total Revenue by Marketplace")
    plt.xlabel("Marketplace")
    plt.ylabel("Total Revenue")
    plt.xticks(rotation=20)

    save_plot("marketplace_revenue.png")


    # Units sold comparison

    plt.figure(figsize=(10, 6))

    sns.barplot(
        data=marketplace,
        x="marketplace",
        y="total_units_sold"
    )

    plt.title("Total Units Sold by Marketplace")
    plt.xlabel("Marketplace")
    plt.ylabel("Units Sold")
    plt.xticks(rotation=20)

    save_plot("marketplace_units_sold.png")


    # Daily revenue trend

    plt.figure(figsize=(14, 6))

    sns.lineplot(
        data=daily,
        x="date",
        y="revenue",
        hue="marketplace"
    )

    plt.title("Daily Revenue Trends by Marketplace")
    plt.xlabel("Date")
    plt.ylabel("Revenue")
    plt.xticks(rotation=30)

    plt.axvline(
        INTERVENTION_DATE,
        linestyle="--",
        color="red",
        label="Intervention"
    )

    save_plot("marketplace_daily_revenue_trends.png")


    # Revenue contribution

    plt.figure(figsize=(8, 8))

    plt.pie(
        marketplace["total_revenue"],
        labels=marketplace["marketplace"],
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Marketplace Revenue Contribution")

    save_plot("marketplace_revenue_contribution.png")


    # Category units sold

    category_units = category.groupby(
        "category"
    )["units_sold"].sum().reset_index()

    plt.figure(figsize=(12, 6))

    sns.barplot(
        data=category_units,
        x="category",
        y="units_sold"
    )

    plt.title("Units Sold by Category")
    plt.xticks(rotation=30)

    save_plot("category_units_sold.png")


    # Marketplace category heatmap

    heatmap_data = category.pivot(
        index="category",
        columns="marketplace",
        values="revenue"
    )

    plt.figure(figsize=(10, 7))

    sns.heatmap(
        heatmap_data,
        annot=True,
        fmt=".0f",
        cmap="YlGnBu"
    )

    plt.title("Marketplace vs Category Revenue Heatmap")

    save_plot("marketplace_category_heatmap.png")


# ============================================================
# 14. PRE-POST VISUALIZATIONS
# ============================================================

def create_pre_post_plots(pre_post):

    metrics = [
        ("revenue", "Revenue"),
        ("units_sold", "Units Sold"),
        ("average_price", "Average Selling Price")
    ]

    for column, label in metrics:

        plt.figure(figsize=(11, 6))

        sns.barplot(
            data=pre_post,
            x="marketplace",
            y=column,
            hue="period"
        )

        plt.title(
            f"Pre vs Post Treatment - {label}"
        )

        plt.xlabel("Marketplace")
        plt.ylabel(label)
        plt.xticks(rotation=20)

        save_plot(
            f"pre_post_marketplace_{column}.png"
        )


# ============================================================
# 15. TREATED VS CONTROL VISUALIZATIONS
# ============================================================

def create_treatment_plots(df):

    daily = df.groupby(
        ["date", "treatment_group"]
    ).agg(
        revenue=("revenue", "mean"),
        units_sold=("units_sold", "mean"),
        average_price=("selling_price", "mean")
    ).reset_index()

    # Trend comparison

    for metric, label in [
        ("revenue", "Average Revenue"),
        ("units_sold", "Average Units Sold"),
        ("average_price", "Average Selling Price")
    ]:

        plt.figure(figsize=(13, 6))

        sns.lineplot(
            data=daily,
            x="date",
            y=metric,
            hue="treatment_group"
        )

        plt.axvline(
            INTERVENTION_DATE,
            color="red",
            linestyle="--",
            label="Intervention"
        )

        plt.title(
            f"Treated vs Control - {label}"
        )

        plt.xticks(rotation=30)

        save_plot(
            f"treated_control_{metric}_trends.png"
        )


    # Distribution comparison

    plt.figure(figsize=(10, 6))

    sns.boxplot(
        data=df,
        x="treatment_group",
        y="revenue"
    )

    plt.title("Treated vs Control Revenue Distribution")

    save_plot("treated_control_distributions.png")


# ============================================================
# 16. REPORT GENERATION
# ============================================================

def generate_report(
    df,
    validation,
    quality_summary,
    marketplace,
    treatment_counts
):

    lines = []

    lines.append("# Exploratory Data Analysis Report\n")
    lines.append("**Prepared by:** Siddhi\n")

    lines.append("## 1. Dataset Overview\n")

    lines.append(f"- Total rows: {len(df)}")
    lines.append(f"- Total columns: {len(df.columns)}")
    lines.append(f"- Products: {df['product_id'].nunique()}")
    lines.append(f"- Marketplaces: {df['marketplace'].nunique()}")
    lines.append(f"- Categories: {df['category'].nunique()}")
    lines.append(
        f"- Date range: {df['date'].min().date()} to {df['date'].max().date()}"
    )

    lines.append("\n## 2. Data Quality\n")

    for key, value in quality_summary.items():
        lines.append(f"- {key}: {value}")

    lines.append("\n## 3. Dataset Validation\n")

    lines.append(
        validation.to_markdown(index=False)
    )

    lines.append("\n## 4. Marketplace Performance\n")

    lines.append(
        marketplace.to_markdown(index=False)
    )

    lines.append("\n## 5. Treatment Analysis\n")

    lines.append(
        treatment_counts.to_markdown(index=False)
    )

    lines.append("\n## 6. Visualizations\n")

    for image in sorted(FIG.glob("*.png")):
        lines.append(
            f"\n### {image.stem.replace('_', ' ').title()}\n"
        )
        lines.append(
            f"![{image.stem}](eda_figures/{image.name})\n"
        )

    lines.append("\n## 7. Output Files\n")

    lines.append("- `eda_tables/`: CSV analysis tables")
    lines.append("- `eda_figures/`: EDA visualizations")
    lines.append("- `EDA_ANALYSIS_REPORT.md`: Complete EDA report")

    lines.append(
        "\n## 8. Conclusion\n"
    )

    lines.append(
        "The exploratory data analysis examines dataset structure, "
        "data quality, marketplace performance, category-level patterns, "
        "daily trends, and pre/post treatment differences. "
        "These findings provide descriptive insights for subsequent "
        "causal inference analysis. Descriptive comparisons alone do not "
        "establish causal effects.\n"
    )

    REPORT.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )


# ============================================================
# 17. MAIN EXECUTION
# ============================================================

def main():

    try:

        df = load_data()

        print("\nRunning data validation...")

        validation = validate_data(df)

        print(validation.to_string(index=False))


        print("\nRunning data quality analysis...")

        quality_summary, quality = data_quality_analysis(df)

        for key, value in quality_summary.items():
            print(f"{key}: {value}")


        print("\nGenerating descriptive statistics...")

        descriptive = descriptive_analysis(df)


        print("\nRunning marketplace analysis...")

        marketplace, category = marketplace_analysis(df)


        print("\nRunning daily trend analysis...")

        daily = daily_trend_analysis(df)


        print("\nRunning treatment analysis...")

        treatment, treatment_counts = treatment_analysis(df)


        print("\nRunning pre-post analysis...")

        pre_post = pre_post_analysis(df)


        print("\nGenerating marketplace visualizations...")

        create_marketplace_plots(
            marketplace,
            category,
            daily
        )


        print("\nGenerating pre-post visualizations...")

        create_pre_post_plots(pre_post)


        print("\nGenerating treatment visualizations...")

        create_treatment_plots(df)


        print("\nGenerating Markdown report...")

        generate_report(
            df,
            validation,
            quality_summary,
            marketplace,
            treatment_counts
        )


        print("\n" + "=" * 65)
        print("EDA EXECUTION COMPLETED SUCCESSFULLY")
        print("=" * 65)

        print(f"\nFigures saved in: {FIG}")
        print(f"Tables saved in: {TAB}")
        print(f"Report saved in: {REPORT}")

        print("\nGenerated figures:", len(list(FIG.glob("*.png"))))
        print("Generated tables:", len(list(TAB.glob("*.csv"))))


    except Exception as error:

        print("\nEDA EXECUTION FAILED")
        print("Error:", error)

        traceback.print_exc()

        sys.exit(1)


if __name__ == "__main__":
    main()
