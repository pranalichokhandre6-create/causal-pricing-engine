# Data Sources

## 1. Primary Dataset

Dataset name:
Synthetic Indian E-Commerce Marketplace Dataset

Source type:
Self-generated synthetic dataset.

External data dependency:
None for the initial simulation.

## 2. Simulated Marketplaces

1. Amazon India
2. Flipkart
3. Meesho
4. Myntra

These names represent simulated marketplace environments.
No actual marketplace transaction data is being collected.

## 3. Dataset Configuration

- Products: 100
- Marketplaces: 4
- Duration: 365 days
- Frequency: Daily
- Expected observations: 146,000
- Random seed: 42

## 4. Generation Method

Data will be generated using Python.

The generator will simulate:

- Product metadata
- Marketplace-specific pricing
- Daily demand
- Units sold
- Revenue
- Discounts and promotions
- Inventory
- Seasonality
- Controlled price interventions
- Cross-marketplace spillovers

## 5. Ground-Truth Information

The generator will maintain known direct and
spillover effects in a separate evaluation file.

These values will be used to validate causal
estimation methods.

They will not be used as model input features.

## 6. Reproducibility

The random seed will be fixed at 42.

The generation configuration and treatment
assignment will be saved with the dataset.

## 7. Data Authenticity and Limitations

All observations are synthetically generated.

The dataset does not represent actual sales,
prices, inventory, or transactions from the
named e-commerce marketplaces.

The results will be interpreted as simulated
experimental findings.