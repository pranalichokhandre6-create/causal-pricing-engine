# Causal Inference & Synthetic Control Engine for Algorithmic Pricing

## 1. Project Overview

The **Causal Inference & Synthetic Control Engine for Algorithmic Pricing** is a research-oriented project designed to estimate the causal impact of algorithmic price changes in an interconnected e-commerce marketplace environment.

Traditional A/B testing may not fully capture the effects of pricing interventions when multiple marketplaces influence each other's demand. This project explores the use of **Synthetic Control Methods (SCM)** and **Double Machine Learning (DML)** to estimate direct pricing effects and cross-marketplace spillover effects.

The project uses a synthetic Indian e-commerce environment to simulate pricing interventions and evaluate their impact on demand and revenue.

## 2. Project Objectives

- Estimate the causal impact of price changes on product demand and revenue.
- Study direct treatment effects on the treated marketplace.
- Analyse spillover effects across competing marketplaces.
- Apply Synthetic Control Methods to construct counterfactual comparisons.
- Explore Double Machine Learning for causal estimation with multiple confounding variables.
- Evaluate model performance using pre-treatment fit and causal effect metrics.

## 3. Simulated Marketplace Environment

The project simulates four e-commerce marketplaces:

- Amazon India
- Flipkart
- Meesho
- Myntra

**Important:** These marketplace names represent simulated environments. The dataset does not contain actual transaction or pricing records collected from these companies.

## 4. Dataset Configuration

| Parameter | Configuration |
|---|---|
| Dataset type | Synthetic / Simulated |
| Geographic scope | India |
| Products | 100 |
| Marketplaces | 4 |
| Categories | 5 |
| Observation period | 365 days |
| Start date | 2025-01-01 |
| End date | 2025-12-31 |
| Observation frequency | Daily |
| Total panel observations | 146,000 |
| Random seed | 42 |

### Product Categories

1. Electronics
2. Fashion
3. Home & Kitchen
4. Beauty & Personal Care
5. Grocery & Daily Essentials

Each category contains 20 products.

## 5. Treatment and Spillover Design

The project simulates a pricing intervention on Flipkart.

- Treatment marketplace: Flipkart
- Treated products: 20
- Control products: 80
- Treatment allocation: Category-stratified
- Intervention date: 2025-08-28
- Pre-treatment period: 2025-01-01 to 2025-08-27
- Post-treatment period: 2025-08-28 to 2025-12-31

### Direct Treatment Effect

The selling price of treated products on Flipkart is reduced by 10% relative to their untreated price.

### Spillover Effect

The simulation applies a 5% reduction in expected demand for the same treated products on the other three marketplaces after the intervention.

This represents a simulated cross-marketplace competitive effect.

## 6. Methodology

The project follows these main stages:

1. Synthetic data generation
2. Data validation and preprocessing
3. Causal assumptions and Directed Acyclic Graph (DAG) design
4. Treatment and control group analysis
5. Synthetic Control Method implementation
6. Double Machine Learning implementation
7. Direct treatment effect estimation and simulated spillover analysis
8. Model evaluation and comparison

### Techniques

**Synthetic Control Method (SCM)**

Used to construct a weighted counterfactual comparison for estimating the effect of the pricing intervention.

**Double Machine Learning (DML)**

Used to estimate causal effects while accounting for multiple observed confounding variables through machine learning-based nuisance models.

**Causal DAGs**

Used to represent relationships between treatment, outcomes and potential confounding variables.

## 7. Data Generation and Structure

The synthetic dataset is generated using Python scripts.

### Main Dataset Files

**products.csv**

Contains product-level information, including:

- Product ID and name
- Product category
- Base price
- Base demand
- Treatment group
- Treatment assignment

**daily_marketplace_panel.csv**

Contains daily product-marketplace observations, including:

- Date and marketplace
- Product and category
- Selling price and untreated price
- Competitor average price
- Promotion and festival indicators
- Demand and units sold
- Inventory information
- Revenue
- Direct treatment, spillover treatment and post-treatment indicators

**ground_truth_effects.csv**

Contains theoretical expected-outcome benchmarks for:

- No-intervention scenario
- Direct treatment effect
- Spillover effect

These benchmarks are intended for evaluating estimated effects against the known simulation design.


## 8. Repository Structure

```text
causal-pricing-engine/
│
├── causal_analysis/
│
├── dashboard/
│
├── data/
│   ├── raw/
│   │   ├── products.csv
│   │   ├── daily_marketplace_panel.csv
│   │   └── ground_truth_effects.csv
│   │
│   ├── processed/
│   │   ├── dml_bootstrap_results.csv
│   │   ├── dml_common_support_results.csv
│   │   ├── dml_product_level_data.csv
│   │   ├── dml_propensity_scores.csv
│   │   ├── dml_results.csv
│   │   ├── pre_treatment_trends.csv
│   │   ├── scm_counterfactual_series.csv
│   │   ├── scm_donor_screening.csv
│   │   ├── scm_ground_truth_daily_comparison.csv
│   │   ├── scm_ground_truth_summary.csv
│   │   ├── scm_model_summary.csv
│   │   ├── scm_optimized_weights.csv
│   │   ├── scm_placebo_in_space.csv
│   │   ├── scm_placebo_in_space_summary.csv
│   │   ├── scm_placebo_in_time.csv
│   │   ├── scm_robustness_results.csv
│   │   ├── scm_statistical_significance.csv
│   │   └── treatment_control_comparison.csv
│   │
│   ├── DATA_DICTIONARY.md
│   └── DATA_SOURCES.md
│
├── data_generation/
│   ├── generation_config.json
│   ├── product_generator.py
│   └── daily_panel_generator.py
│
├── dml/
│   ├── dml_data_preparation.py
│   ├── dml_model.py
│   ├── dml_propensity_diagnostics.py
│   ├── dml_common_support_analysis.py
│   └── dml_bootstrap_inference.py
│
├── evaluation/
│   ├── treatment_control_validation.py
│   ├── pre_treatment_trend_analysis.py
│   ├── scm_donor_screening.py
│   ├── scm_placebo_in_time.py
│   ├── scm_ground_truth_comparison.py
│   ├── scm_placebo_in_space.py
│   ├── scm_statistical_significance.py
│   └── scm_robustness_checks.py
│
├── preprocessing/
│
├── reports/
│   ├── causal_dag.md
│   ├── DATA_VALIDATION_REPORT.md
│   ├── DML_ANALYSIS_REPORT.md
│   ├── research_design.md
│   ├── SCM_DML_COMPARISON.md
│   ├── system_architecture.md
│   └── TREATMENT_CONTROL_VALIDATION.md
│
├── synthetic_control/
│   └── scm_weight_optimization.py
│
├── main.py
├── run_analysis_pipeline.py
├── requirements.txt
├── README.md
└── .gitignore
```

**Note:** The dashboard, causal_analysis and preprocessing directories are currently placeholders. Dashboard development remains future work.


## 9. Installation and Setup

### Prerequisites

- Python 3.12 (recommended and tested)
- Git
- Visual Studio Code (recommended)

### Step 1: Clone the Repository

```bash
git clone https://github.com/pranalichokhandre6-create/causal-pricing-engine.git
```

### Step 2: Open the Project Folder

```bash
cd causal-pricing-engine
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

## 10. Data Generation

Run the following scripts from the project root directory in the specified order:

```bash
python data_generation/product_generator.py
```

```bash
python data_generation/daily_panel_generator.py
```

The scripts generate the product-level dataset and daily marketplace panel, along with the ground-truth effects file.

The generated files are stored in `data/raw/`.

## 11. Data Validation

The generated dataset has passed the following structural and integrity checks:

- Correct product and category counts
- Correct treatment allocation
- No duplicate panel records
- Correct direct treatment count
- Correct spillover treatment count
- No negative inventory
- Units sold do not exceed starting inventory
- Correct revenue calculation
- No duplicate ground-truth records
- Matching panel and ground-truth keys

**Validation result:** All 10 implemented checks passed.

Refer to `reports/DATA_VALIDATION_REPORT.md` for details.

## 12. Important Research Limitations

- The dataset is synthetic and does not represent actual marketplace transactions.
- Ground-truth expected revenue is a theoretical benchmark and is not inventory-capped realized revenue.
- The current generator does not implement paired counterfactual simulations with identical exogenous conditions and separately evolving inventory paths.
- Post-treatment variables such as competitor average price and inventory may be affected by treatment. They must be handled carefully during causal modelling.
- SCM donor units must be screened for spillover exposure and pre-treatment fit.
- Passing structural validation checks does not establish causal validity or guarantee accurate model estimates.

## 13. Project Status

The following components have been implemented and tested:

- Synthetic dataset design and generation
- Product-level and daily marketplace panel generation
- Direct treatment and cross-marketplace spillover simulation
- Research design and causal DAG documentation
- Data dictionary and data source documentation
- Dataset structural validation
- Treatment and control group analysis
- Pre-treatment trend analysis
- SCM donor screening and category-level synthetic control implementation
- Placebo-in-time and placebo-in-space analysis
- SCM statistical significance and robustness checks
- Double Machine Learning implementation for direct treatment effects
- Propensity score diagnostics and common support analysis
- Bootstrap inference with 300 successful iterations
- Automated analysis pipeline containing 14 scripts
- Research reports and system architecture documentation

The complete analysis pipeline has been executed successfully, with all 14 scripts passing.

### Current Limitations and Future Work

- Separate DoWhy estimation and refutation workflows are not yet implemented.
- Separate causal estimation of spillover effects is not yet implemented.
- Paired counterfactual simulations with independently evolving inventory paths are not implemented.
- Dashboard development and result visualisation remain future work.
- Further improvements to treatment-control balance and causal identification assumptions are required.

All generated marketplace data is synthetic and should not be interpreted as actual commercial marketplace evidence.

## 14. Team and Repository

**Repository:** [Causal Pricing Engine](https://github.com/pranalichokhandre6-create/causal-pricing-engine)

This project is developed as a collaborative research project focused on causal inference, synthetic control methods and algorithmic pricing in e-commerce marketplaces.
AMAZON SALES DATASET

Data Cleaning, Feature Engineering & Exploratory Data Analysis Report

1. Executive Summary

This project focuses on cleaning, transforming, and analyzing the Amazon Sales Dataset using Python and Pandas.

The original dataset ("amazon.csv") contains 1,465 records and 16 columns. After performing data cleaning and removing duplicate product records, the final dataset contains 1,351 unique product listings and 21 columns.

The main objective of this project is to prepare a clean and structured dataset for further statistical analysis, price optimization research, customer sentiment analysis, and business intelligence reporting.

Dataset Summary:

Description| Details
Original Records| 1,465
Original Columns| 16
Duplicate Records Removed| 114
Cleaned Records| 1,351
Final Columns| 21
New Engineered Features| 5

2. Data Quality Issues Identified

During the initial examination of the raw dataset, several data quality issues were identified.

2.1 Duplicate Product Entries

A total of 114 duplicate product records were identified using the "product_id" column. These duplicate records appeared across overlapping promotional lists and category pages.

2.2 Formatting and Data Type Issues

Important numerical columns were stored as text strings instead of numeric values. These included:

- Discounted Price
- Actual Price
- Discount Percentage
- Rating Count

Currency symbols (₹), percentage signs (%), and commas were removed to make numerical calculations possible.

2.3 Missing and Invalid Values

- One product record contained an invalid pipe character (|) in the rating field.
- Two records contained missing values in the rating_count field.
- These invalid and missing values required appropriate cleaning and imputation.

2.4 Hierarchical Category Strings

Product categories were stored as multiple levels of information separated by pipe symbols (|). These category strings were divided into main categories and subcategories.

3. Data Cleaning and Feature Engineering

The dataset was cleaned and transformed using Python and Pandas.

Column| Cleaning Process| Result
product_id| Removed duplicates| 1,351 unique products
discounted_price| Removed ₹ symbols and commas| Numeric price values
actual_price| Removed ₹ symbols and commas| Numeric price values
discount_percentage| Removed percentage signs| Numeric percentage values
rating| Handled invalid values using median| Valid numerical ratings
rating_count| Converted to numeric and handled missing values| Integer counts
category| Extracted main and subcategories| Structured categories
Text Columns| Removed unnecessary whitespace| Standardized text

Rating Cleaning:

The invalid rating value in row index 1279, associated with product ID "B08L12N5H1" (Eureka Forbes Car Vac), was converted to a missing value and imputed using the dataset median of 4.1.

Rating Count Cleaning:

Two missing rating_count values associated with product IDs "B0B94JPY2N" and "B0BQRJ3C47" were filled with zero.

4. Cleaned Dataset Summary Statistics

After cleaning, descriptive statistics were calculated for 1,351 unique product records.

Metric| Mean| Median| Minimum| Maximum
Discounted Price (INR)| ₹3,304.80| ₹899.00| ₹39| ₹77,990
Actual Price (INR)| ₹5,691.18| ₹1,795.00| ₹39| ₹139,900
Discount Percentage| 46.69%| 49.00%| 0%| 94%
Product Rating| 4.09| 4.10| 2.00| 5.00
Rating Count| 17,618.37| 4,736| 0| 426,973

Key Observations:

- The average discounted product price is ₹3,304.80.
- The average actual product price is ₹5,691.18.
- The average discount percentage is 46.69%.
- The average customer rating is 4.09 out of 5.
- The pricing and rating-count distributions show substantial differences between their median and maximum values.

These findings indicate positive skewness in product pricing and customer engagement metrics.

5. Top Product Categories Analysis

The product category analysis was performed using the newly created "main_category" column.

Rank| Main Category| Unique Products| Share
1| Electronics| 490| 36.27%
2| Home & Kitchen| 448| 33.16%
3| Computers & Accessories| 375| 27.76%
4| Office Products| 31| 2.29%
5| Musical Instruments| 2| 0.15%
-| Others| 5| 0.37%

Category Analysis Findings:

Electronics, Home & Kitchen, and Computers & Accessories are the three largest product categories.

Together, these categories account for 97.19% of the total product listings.

This indicates that these three categories contain the majority of products in the dataset and are important areas for further product and pricing analysis.

6. Feature Engineering

Five new features were created to improve the analytical value of the dataset.

1. discounted_price_inr

Stores the cleaned discounted product price in Indian Rupees as a numerical value.

2. actual_price_inr

Stores the cleaned actual product price in Indian Rupees as a numerical value.

3. discount_percentage_num

Stores discount percentages in numerical format on a 0–100 scale.

4. main_category

Represents the main product category extracted from the original hierarchical category column.

5. sub_category

Represents the specific product category extracted from the final level of the original category hierarchy.

7. Tools and Technologies Used

The following tools and technologies were used in this project:

- Python – Data processing and analysis.
- Pandas – Data cleaning and manipulation.
- NumPy – Numerical operations.
- Microsoft Excel – Dataset inspection.
- GitHub – Project collaboration and version control.

8. Project Deliverables

The main output of this project is the cleaned dataset:

File Name: "amazon_cleaned.csv"

Final Dataset Size: 1,351 rows × 21 columns.

The cleaned dataset retains the 16 standardized original attributes and includes five additional engineered features.

The final dataset is prepared for further analysis using:

- Python Data Science Workflows
- SQL Data Warehousing
- Microsoft Excel
- Power BI
- Tableau

9. Conclusion

The Amazon Sales Dataset project successfully demonstrates the importance of data cleaning, data transformation, and feature engineering.

The original dataset contained 1,465 records and 16 columns. After removing 114 duplicate records, handling invalid and missing values, standardizing numerical fields, and extracting product categories, the final dataset contains 1,351 unique product listings and 21 columns.

The cleaned dataset provides a structured foundation for exploratory data analysis, product pricing research, and business intelligence applications.

It can also support further research into algorithmic pricing when combined with suitable additional data, such as historical prices, product demand, sales quantities, and competitor pricing information.

10. Final Project Output

Original Dataset: "amazon.csv"

Cleaned Dataset: "amazon_cleaned.csv"

Analysis Report: Amazon Sales Dataset – Data Cleaning & Exploratory Analysis Report

Project Status: Data Cleaning and Exploratory Analysis Completed.
