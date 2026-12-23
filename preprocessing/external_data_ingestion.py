
"""Validate and ingest authorized external marketplace CSV data.

This is an independent ingestion adapter. It does not replace
the validated synthetic datasets or establish causal identification.
"""

from pathlib import Path
from datetime import datetime, timezone

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import tempfile

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

KEYS = ["date", "region", "product_id", "marketplace"]

MATCH_KEYS = ["date", "region", "product_id", "currency"]

TRANSACTION_COLUMNS = [
    "date", "region", "product_id", "category",
    "marketplace", "currency", "selling_price",
    "units_sold", "gross_revenue"
]

TELEMETRY_COLUMNS = [
    "date", "region", "product_id",
    "marketplace", "currency", "observed_price"
]


def require(condition, message):

    if not condition:
        raise ValueError(message)


def read_csv(path, required_columns):

    path = Path(path)

    require(
        path.is_file(),
        f"Input file does not exist: {path.name}"
    )

    payload = path.read_bytes()

    frame = pd.read_csv(
        io.BytesIO(payload),
        dtype=str,
        keep_default_na=False
    )

    require(
        len(frame) > 0,
        f"Input file is empty: {path.name}"
    )

    require(
        len(frame.columns) == len(required_columns)
        and set(frame.columns) == set(required_columns),
        f"Unexpected input schema: {path.name}"
    )

    frame = frame[required_columns].copy()

    for column in frame.columns:

        frame[column] = frame[column].str.strip()

        require(
            frame[column].ne("").all(),
            f"Missing input value in {column}"
        )

    return frame, hashlib.sha256(payload).hexdigest()


def validate_common(frame):

    require(
        not frame.duplicated(KEYS).any(),
        "Duplicate date-region-product-marketplace keys."
    )

    require(
        frame["date"].str.fullmatch(
            r"\d{4}-\d{2}-\d{2}"
        ).all(),
        "Dates must use YYYY-MM-DD format."
    )

    pd.to_datetime(
        frame["date"],
        format="%Y-%m-%d",
        errors="raise"
    )

    require(
        frame["currency"].str.fullmatch(
            r"[A-Z]{3}"
        ).all(),
        "Currency must use a three-letter uppercase code."
    )


def numeric(frame, columns):

    for column in columns:

        frame[column] = pd.to_numeric(
            frame[column],
            errors="raise"
        )

        values = frame[column].to_numpy(dtype=float)

        require(
            np.isfinite(values).all(),
            f"Non-finite numeric values: {column}"
        )


def validate_transactions(frame):

    validate_common(frame)

    numeric(
        frame,
        ["selling_price", "units_sold", "gross_revenue"]
    )

    require(
        frame["selling_price"].gt(0).all(),
        "Selling prices must be positive."
    )

    require(
        frame["units_sold"].ge(0).all()
        and frame["gross_revenue"].ge(0).all(),
        "Units sold and gross revenue cannot be negative."
    )

    units = frame["units_sold"].to_numpy(dtype=float)

    require(
        np.equal(units, np.floor(units)).all(),
        "Units sold must be integer quantities."
    )

    expected_revenue = (
        frame["selling_price"] * frame["units_sold"]
    )

    rounding_tolerance = (
        0.005 * frame["units_sold"] + 0.01
    )

    require(
        (
            (frame["gross_revenue"] - expected_revenue).abs()
            <= rounding_tolerance
        ).all(),
        "Revenue and volume-weighted selling price are inconsistent."
    )

    require(
        frame.groupby("product_id")["category"]
        .nunique().eq(1).all(),
        "Product category mappings are inconsistent."
    )

    return frame


def validate_telemetry(frame):

    validate_common(frame)

    numeric(frame, ["observed_price"])

    require(
        frame["observed_price"].gt(0).all(),
        "Observed telemetry prices must be positive."
    )

    return frame


def join_competitor_prices(transactions, telemetry):

    telemetry_group = telemetry.groupby(
        MATCH_KEYS, as_index=False
    ).agg(
        telemetry_price_sum=("observed_price", "sum"),
        telemetry_market_count=("marketplace", "nunique")
    )

    panel = transactions.merge(
        telemetry_group,
        on=MATCH_KEYS,
        how="left",
        validate="many_to_one"
    )

    own = telemetry[
        MATCH_KEYS + ["marketplace", "observed_price"]
    ].rename(
        columns={
            "observed_price": "own_observed_price"
        }
    )

    panel = panel.merge(
        own,
        on=MATCH_KEYS + ["marketplace"],
        how="left",
        validate="one_to_one"
    )

    own_present = panel["own_observed_price"].notna()

    panel["competitor_price_count"] = (
        panel["telemetry_market_count"].fillna(0)
        - own_present.astype(int)
    )

    require(
        panel["competitor_price_count"].gt(0).all(),
        "At least one matching competitor price is required per transaction row."
    )

    require(
        len(panel) == len(transactions),
        "Unexpected transaction row expansion."
    )

    panel["competitor_avg_price"] = (
        panel["telemetry_price_sum"]
        - panel["own_observed_price"].fillna(0)
    ) / panel["competitor_price_count"]

    require(
        np.isfinite(panel["competitor_avg_price"]).all()
        and panel["competitor_avg_price"].gt(0).all(),
        "Invalid matched competitor prices."
    )

    panel["competitor_price_count"] = (
        panel["competitor_price_count"].astype(int)
    )

    return panel[
        TRANSACTION_COLUMNS + [
            "own_observed_price",
            "competitor_avg_price",
            "competitor_price_count"
        ]
    ].sort_values(KEYS).reset_index(drop=True)


def ingest(
    transactions_path,
    telemetry_path,
    transaction_source,
    telemetry_source,
    source_type,
    authorized,
    run_name,
    output_root=ROOT / "data/external_ingested"
):

    require(
        authorized is True,
        "Authorization to use the supplied data must be confirmed."
    )

    require(
        source_type in {"observed", "synthetic_fixture"},
        "Source type must be observed or synthetic_fixture."
    )

    require(
        transaction_source.strip()
        and telemetry_source.strip(),
        "Source provenance descriptions are required."
    )

    require(
        re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}",
            run_name
        ) is not None,
        "Invalid output run name."
    )

    output_root = Path(output_root).resolve()

    destination = output_root / run_name

    require(
        not destination.exists(),
        "Output run already exists."
    )

    transactions, transaction_hash = read_csv(
        transactions_path,
        TRANSACTION_COLUMNS
    )

    telemetry, telemetry_hash = read_csv(
        telemetry_path,
        TELEMETRY_COLUMNS
    )

    transactions = validate_transactions(transactions)

    telemetry = validate_telemetry(telemetry)

    panel = join_competitor_prices(
        transactions, telemetry
    )

    report = {
        "status": "SUCCESS",
        "created_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "declared_source_type": source_type,
        "source_authenticity_independently_verified": False,
        "authorization_declared_by_operator": authorized,
        "transaction_source": transaction_source,
        "telemetry_source": telemetry_source,
        "transaction_sha256": transaction_hash,
        "telemetry_sha256": telemetry_hash,
        "transaction_records": len(transactions),
        "telemetry_records": len(telemetry),
        "ingested_records": len(panel),
        "matched_competitor_records": int(
            panel["competitor_price_count"].gt(0).sum()
        ),
        "products": int(panel["product_id"].nunique()),
        "regions": sorted(panel["region"].unique().tolist()),
        "marketplaces": sorted(
            panel["marketplace"].unique().tolist()
        ),
        "currencies": sorted(
            panel["currency"].unique().tolist()
        ),
        "date_min": panel["date"].min(),
        "date_max": panel["date"].max(),
        "minimum_competitor_count": int(
            panel["competitor_price_count"].min()
        ),
        "maximum_competitor_count": int(
            panel["competitor_price_count"].max()
        ),
        "own_telemetry_missing_records": int(
            panel["own_observed_price"].isna().sum()
        ),
        "synthetic_analysis_replaced": False,
        "causal_identification_established": False,
        "telemetry_interpretation": (
            "Contemporaneous descriptive prices; "
            "not automatically pretreatment confounders."
        )
    }

    output_root.mkdir(parents=True, exist_ok=True)

    temporary = Path(tempfile.mkdtemp(
        prefix=".external_ingestion_",
        dir=output_root
    ))

    try:

        panel_path = temporary / "external_marketplace_panel.csv"

        panel.to_csv(panel_path, index=False)

        report["output_sha256"] = hashlib.sha256(
            panel_path.read_bytes()
        ).hexdigest()

        (temporary / "ingestion_report.json").write_text(
            json.dumps(report, indent=2) + "\n",
            encoding="utf-8"
        )

        require(
            not destination.exists(),
            "Output run already exists."
        )

        os.rename(temporary, destination)

    finally:

        if temporary.exists():

            shutil.rmtree(temporary)

    return destination, report


def main():

    parser = argparse.ArgumentParser(
        description="Ingest authorized external marketplace data."
    )

    parser.add_argument("--transactions", required=True)
    parser.add_argument("--telemetry", required=True)

    parser.add_argument(
        "--transaction-source", required=True
    )

    parser.add_argument(
        "--telemetry-source", required=True
    )

    parser.add_argument(
        "--source-type",
        choices=["observed", "synthetic_fixture"],
        required=True
    )

    parser.add_argument("--run-name", required=True)

    parser.add_argument(
        "--confirm-authorized",
        action="store_true"
    )

    args = parser.parse_args()

    destination, report = ingest(
        args.transactions,
        args.telemetry,
        args.transaction_source,
        args.telemetry_source,
        args.source_type,
        args.confirm_authorized,
        args.run_name
    )

    print(json.dumps(report, indent=2))

    print("Ingestion output:", destination)

    print("EXTERNAL DATA INGESTION COMPLETED.")


if __name__ == "__main__":

    main()
