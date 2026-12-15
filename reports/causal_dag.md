# Causal Directed Acyclic Graph (DAG)

## 1. Purpose

This DAG represents the assumed causal relationships between pricing intervention, product characteristics, demand, units sold and revenue in the simulated e-commerce marketplace environment.

## 2. Causal DAG Diagram

```mermaid
flowchart TD

    A[Product Category] --> T[Treatment Assignment]
    B[Base Price] --> T
    C[Base Demand] --> T

    A --> D[Expected Demand]
    B --> D
    C --> D

    P[Promotion] --> D
    F[Festival] --> D
    S[Seasonal Factor] --> D
    W[Weekday Effects] --> D

    T --> I[Price Intervention]
    I --> SP[Selling Price]
    SP --> D

    D --> U[Units Sold]
    INV[Starting Inventory] --> U

    SP --> R[Revenue]
    U --> R

    I --> X[Cross-Marketplace Spillover]
    X --> D2[Competitor Marketplace Demand]

    D2 --> U2[Competitor Marketplace Units Sold]
    U2 --> R2[Competitor Marketplace Revenue]
```

## 3. Variable Classification

| Variable | Causal Role |
|---|---|
| Treatment Assignment | Treatment selection |
| Price Intervention | Intervention |
| Selling Price | Mediator |
| Units Sold | Primary outcome |
| Revenue | Primary outcome |
| Product Category | Potential confounder |
| Base Price | Potential confounder |
| Base Demand | Potential confounder |
| Promotion | Potential confounder |
| Festival | Potential confounder |
| Seasonal Factor | Potential confounder |
| Weekday Effects | Potential confounder |
| Starting Inventory | Outcome constraint |
| Cross-Marketplace Spillover | Spillover mechanism |

## 4. Direct Effect

The direct effect measures how the 10% price reduction on Flipkart affects the demand and revenue of treated products on Flipkart.

## 5. Spillover Effect

The spillover effect measures the impact of the pricing intervention on the same treated products across Amazon India, Meesho and Myntra.

## 6. Important Assumptions and Limitations

1. Treatment assignment is category-stratified and weighted, not completely random.
2. Product characteristics may influence both treatment selection and baseline outcomes.
3. Selling price is a mediator between the intervention and demand.
4. Starting inventory can constrain observed units sold.
5. Competitor average price may be affected by treatment and should not automatically be used as a pre-treatment confounder.
6. The diagram represents proposed causal assumptions and requires further validation before causal estimation.

## 7. Research Use

This DAG will guide the selection of variables for Synthetic Control Methods and Double Machine Learning. It will also help identify variables that should not be adjusted for because they may be affected by treatment.