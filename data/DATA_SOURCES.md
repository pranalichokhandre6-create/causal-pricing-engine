# Data Sources

## 1. Primary Dataset

Dataset name:

Synthetic Indian E-Commerce Marketplace Dataset

Source type:

Self-generated synthetic dataset.

External data dependency:

No external transaction dataset or real marketplace data is used.

## 2. Simulated Marketplaces

1. Amazon India
2. Flipkart
3. Meesho
4. Myntra

These names represent simulated marketplace environments only.

No actual marketplace transaction data is collected or used.

## 3. Dataset Configuration

- Products: 100
- Marketplaces: 4
- Duration: 365 days
- Frequency: Daily
- Expected observations: 146,000
- Random seed: 42
- Treatment marketplace: Flipkart
- Treated products: 20
- Control products: 80

## 4. Generation Method

The dataset is generated using Python scripts:

- `data_generation/product_generator.py`
- `data_generation/daily_panel_generator.py`

The generation process simulates:

- Product metadata
- Marketplace-specific pricing
- Daily demand
- Units sold
- Revenue
- Discounts and promotions
- Inventory constraints and replenishment
- Seasonality and festival effects
- Controlled price interventions
- Cross-marketplace demand spillovers

The generation parameters are maintained in:

`data_generation/generation_config.json`

## 5. Ground-Truth Information

The separate `ground_truth_effects.csv` file contains generator-calculated expected-outcome benchmarks for direct treatment and spillover scenarios.

These benchmarks are used for evaluating and comparing causal estimation methods.

They are not used as model input features.

Important limitation:

The current generator does not implement separate paired realized-outcome counterfactual simulations. Ground-truth expected revenue is not capped by inventory and should not be interpreted as realized sales revenue.

## 6. Reproducibility

The random seed is fixed at 42.

The generation configuration is stored in `data_generation/generation_config.json`.

Product-level treatment assignments are stored in `data/raw/products.csv`.

The dataset can be regenerated using the Python generation scripts.

## 7. Data Authenticity and Limitations

All observations are synthetically generated.

The dataset does not represent actual sales, prices, inventory, or transactions from the named e-commerce marketplaces.

Marketplace-specific parameters and treatment effects are simulation assumptions, not real-world statistics.

The results are interpreted as simulated experimental findings and do not establish real-world causal effects.

## Authorized External Data Ingestion Capability

A separate adapter is available for regional transaction datasets
and competitor pricing telemetry.

The adapter has been tested using synthetic fixtures only.

No actual observed marketplace dataset has been acquired,
ingested, or used for the existing analytical estimates.

External inputs and ingestion outputs are stored in ignored
local directories and are not included in Git.

See the [External Data Ingestion Guide](../reports/EXTERNAL_DATA_INGESTION_GUIDE.md).

Generator-informed expected-revenue diagnostics and what-if scenario
simulations must remain distinct from observed-outcome causal estimation.
