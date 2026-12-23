# External Regional Transaction and Competitor Telemetry Ingestion

## 1. Scope

The external ingestion module validates and joins authorized
regional marketplace transaction data and competitor pricing
telemetry supplied in canonical CSV format.

It is separate from the existing synthetic analytical pipeline.

Actual observed datasets have not been ingested or validated.

## 2. Implementation

Module: `preprocessing/external_data_ingestion.py`

Regression suite: `tests/test_external_data_ingestion.py`

All 20 automated tests passed using controlled synthetic fixtures.

## 3. Transaction CSV Schema

| Column | Description |
|---|---|
| date | Transaction observation date |
| region | Regional market identifier |
| product_id | Consistent product identifier |
| category | Product category |
| marketplace | Observed marketplace |
| currency | Currency code |
| selling_price | Unit selling price |
| units_sold | Observed units sold |
| gross_revenue | Gross transaction revenue |

The adapter expects canonical daily transaction observations.

Source-specific column normalization must be performed before
ingestion. Gross revenue must satisfy the module's consistency
validation.

## 4. Competitor Telemetry CSV Schema

| Column | Description |
|---|---|
| date | Pricing observation date |
| region | Regional market identifier |
| product_id | Matching product identifier |
| marketplace | Marketplace providing the observed price |
| currency | Currency code |
| observed_price | Observed marketplace product price |

## 5. Validation and Matching

The adapter checks required schemas, duplicate keys, date and
numeric validity, currency consistency, product category
consistency and competitor coverage.

Matching uses date, region, product and currency.

The transaction's own marketplace is excluded when constructing
the matched competitor pricing information.

Inputs with missing required competitor coverage are rejected.

## 6. Local Execution

Inspect the supported arguments:

    python preprocessing/external_data_ingestion.py --help

For an authorized observed dataset, supply the actual local file
paths and accurate source descriptions:

    python preprocessing/external_data_ingestion.py --transactions data/external_input/transactions.csv --telemetry data/external_input/competitor_prices.csv --transaction-source "Authorized regional transaction dataset" --telemetry-source "Authorized competitor telemetry dataset" --source-type observed --run-name observed_review --confirm-authorized

This is an example command, not evidence that those datasets
currently exist.

For fixture-based testing, use the synthetic_fixture source type.

The authorization flag must only be supplied when the operator
has appropriate permission to process the actual datasets.

## 7. Data Protection and Provenance

External inputs and generated ingestion outputs are kept separate:

- `data/external_input/`
- `data/external_ingested/`

Both directories are excluded from Git.

The ingestion output includes validated merged data and provenance
information with source fingerprints.

Private transaction data must not be uploaded to the public
dashboard or committed to Git.

## 8. Analytical Limitations

Successful ingestion does not establish causal identification.

External datasets require a separate review of intervention timing,
treatment assignments, missing observations, confounders,
spillover exposure and market comparability.

The existing SCM, DML and scenario models continue to use the
validated synthetic dataset. They do not automatically run on
newly ingested external data.

## 9. Automated Testing

    python tests/test_external_data_ingestion.py

Expected result: 20 tests passed.
