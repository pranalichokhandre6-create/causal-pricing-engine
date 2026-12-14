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
7. Direct and spillover effect estimation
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
│   ├── DATA_DICTIONARY.md
│   └── DATA_SOURCES.md
│
├── data_generation/
│   ├── generation_config.json
│   ├── product_generator.py
│   └── daily_panel_generator.py
│
├── dml/
├── evaluation/
├── preprocessing/
├── reports/
│   ├── research_design.md
│   └── DATA_VALIDATION_REPORT.md
│
├── synthetic_control/
│
├── main.py
├── requirements.txt
└── README.md
```

## 9. Installation and Setup

### Prerequisites

- Python 3.10 or later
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

The following initial components have been completed:

- Synthetic dataset design
- Product and daily panel generation
- Treatment and spillover simulation
- Research design documentation
- Data dictionary
- Dataset validation
- GitHub repository setup

Further work includes causal assumption validation, SCM implementation, DML implementation, model evaluation and result visualisation.

## 14. Team and Repository

**Repository:** [Causal Pricing Engine](https://github.com/pranalichokhandre6-create/causal-pricing-engine)

This project is developed as a collaborative research project focused on causal inference, synthetic control methods and algorithmic pricing in e-commerce marketplaces.
