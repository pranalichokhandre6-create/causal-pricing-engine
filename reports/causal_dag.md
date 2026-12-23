
# Causal Directed Acyclic Graph (DAG)

## 1. Purpose

This DAG represents the assumed causal relationships between treatment assignment, pricing intervention, product characteristics, demand, inventory, units sold and revenue in the simulated Indian e-commerce marketplace environment.

The DAG supports the research design for estimating the direct pricing intervention effect and understanding cross-marketplace spillover effects.

## 2. Causal DAG Diagram

```mermaid
flowchart TD

    CAT[Product Category] --> TA[Treatment Assignment]
    BP[Base Price] --> TA
    BD[Base Demand] --> TA

    TA --> DTE[Direct Treatment Exposure]
    POST[Post-Intervention Period] --> DTE

    DTE --> PI[Price Intervention]
    PI --> SP[Selling Price]

    CAT --> ED[Expected Demand]
    BP --> ED
    BD --> ED
    SP --> ED

    PROMO[Promotion] --> ED
    FEST[Festival] --> ED
    SEAS[Seasonal Factor] --> ED
    WEEK[Weekday Effects] --> ED
    MF[Marketplace Demand Factor] --> ED

    ED --> DEM[Realized Demand]
    INV[Starting Inventory] --> US[Units Sold]
    DEM --> US

    SP --> REV[Revenue]
    US --> REV

    PI --> SO[Cross-Marketplace Spillover]
    SO --> CD[Competitor Marketplace Demand]
    CD --> CU[Competitor Marketplace Units Sold]
    CU --> CR[Competitor Marketplace Revenue]
```

## 3. Variable Classification

| Variable | Causal Role |
|---|---|
| Treatment Assignment | Treatment selection mechanism |
| Post-Intervention Period | Intervention timing |
| Direct Treatment Exposure | Direct treatment indicator |
| Price Intervention | Treatment mechanism |
| Selling Price | Mediator |
| Expected Demand | Intermediate demand prediction |
| Realized Demand | Demand-generation outcome |
| Units Sold | Primary outcome |
| Revenue | Primary outcome |
| Product Category | Baseline selection variable and outcome predictor |
| Base Price | Baseline selection variable and outcome predictor |
| Base Demand | Baseline selection variable and outcome predictor |
| Promotion | Time-varying demand predictor |
| Festival | Time-varying demand predictor |
| Seasonal Factor | Time-varying demand predictor |
| Weekday Effects | Time-varying demand predictor |
| Marketplace Demand Factor | Marketplace-level demand predictor |
| Starting Inventory | Constraint on observed units sold |
| Cross-Marketplace Spillover | Spillover mechanism |
| Competitor Marketplace Demand | Spillover outcome mechanism |

## 4. Direct Treatment Effect

The direct treatment effect measures the impact of a 10% price reduction on treated products listed on Flipkart.

Treatment exposure is active when both conditions hold:

- The product is assigned to the treatment group.
- The observation belongs to the post-intervention period beginning on 28 August 2025 (Day 240).

The price intervention changes the selling price, which affects expected demand, realized demand, units sold and revenue.

The direct treatment analysis uses Flipkart marketplace observations.

## 5. Cross-Marketplace Spillover Effect

The simulated intervention also affects the demand of the same treated products on Amazon India, Meesho and Myntra.

The simulation applies a 5% reduction in expected demand on these other marketplaces after the intervention.

This represents a cross-marketplace spillover mechanism.

The spillover effect is conceptually distinct from the direct Flipkart treatment effect and should be evaluated separately.

## 6. Confounding and Variable Adjustment

The treatment assignment mechanism depends on product category, base price and base demand.

These baseline characteristics should be considered when evaluating treatment-control comparability and selecting adjustment variables.

Promotion, festival, seasonality and weekday effects influence demand. They are time-varying outcome predictors and are not automatically treatment confounders.

Selling price is a post-treatment mediator and should not be controlled for when estimating the total effect of the pricing intervention.

Competitor average price may be affected by the intervention and should not automatically be treated as a pre-treatment confounder.

Inventory can constrain observed units sold. However, inventory measured after treatment may be affected by previous sales and should not automatically be adjusted for as a baseline covariate.

## 7. Research Assumptions and Limitations

1. Treatment assignment is category-stratified and weighted, not completely random.
2. Baseline product characteristics may influence both treatment selection and outcomes.
3. The intervention begins on Day 240.
4. Selling price acts as a mediator between the intervention and demand.
5. Starting inventory constrains observed units sold.
6. Cross-marketplace spillover is simulated through a demand adjustment.
7. The dataset is synthetic and does not represent actual marketplace transaction records.
8. The DAG represents assumed causal relationships and does not independently establish causal identification.
9. The current DML implementation estimates the direct effect using Flipkart observations; it does not separately estimate the spillover effect.

## 8. Research Use

This DAG guides:

- Synthetic Control Method donor selection.
- Double Machine Learning covariate selection.
- Identification of baseline confounders.
- Avoidance of inappropriate post-treatment adjustment.
- Separate interpretation of direct and spillover effects.
- Evaluation of causal assumptions and limitations.

The DAG should be interpreted together with the synthetic data-generation process, research design and validation results.

## 9. Implemented Direct DoWhy Assessment

The reduced-form direct-effect causal graph is generated by
causal_analysis/direct_dowhy_analysis.py.

![Direct-effect assumed DAG](direct_dowhy_diagnostics/direct_assumed_dag.png)

The specified graph identifies a baseline adjustment set containing
base price, base demand and category indicators.

The direct DoWhy estimate is an assumption-dependent additive effect.
The alternative latent-confounding graph does not establish
backdoor identification.

Graph identification and random-common-cause refutation do not
independently prove that the assumed causal structure is correct.

See [ATE and CATE Analysis Report](ATE_CATE_ANALYSIS_REPORT.md).
