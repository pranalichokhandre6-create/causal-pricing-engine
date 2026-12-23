
from pathlib import Path

import hashlib
import json
import sys
import tempfile
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "preprocessing"))

from external_data_ingestion import (
    ingest,
    TRANSACTION_COLUMNS,
    TELEMETRY_COLUMNS
)


class ExternalDataIngestionTests(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()

        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name)

        self.transactions = self.root / "transactions.csv"

        self.telemetry = self.root / "telemetry.csv"

        self.output = self.root / "ingested"

        self.tx = pd.DataFrame([
            [
                "2025-01-01", "East", "P001", "Electronics",
                "Flipkart", "INR", 100, 2, 200
            ],
            [
                "2025-01-01", "West", "P001", "Electronics",
                "Flipkart", "INR", 120, 0, 0
            ]
        ], columns=TRANSACTION_COLUMNS)

        self.prices = pd.DataFrame([
            [
                "2025-01-01", "East", "P001",
                "Flipkart", "INR", 100
            ],
            [
                "2025-01-01", "East", "P001",
                "Amazon India", "INR", 105
            ],
            [
                "2025-01-01", "East", "P001",
                "Meesho", "INR", 95
            ],
            [
                "2025-01-01", "West", "P001",
                "Myntra", "INR", 130
            ]
        ], columns=TELEMETRY_COLUMNS)

        self.save()

    def save(self):

        self.tx.to_csv(
            self.transactions,
            index=False
        )

        self.prices.to_csv(
            self.telemetry,
            index=False
        )

    def execute(self, **overrides):

        args = {
            "transactions_path": self.transactions,
            "telemetry_path": self.telemetry,
            "transaction_source": "Controlled synthetic fixture",
            "telemetry_source": "Controlled synthetic telemetry",
            "source_type": "synthetic_fixture",
            "authorized": True,
            "run_name": "fixture_run",
            "output_root": self.output
        }

        args.update(overrides)

        return ingest(**args)

    def reject(self, **overrides):

        with self.assertRaises(ValueError):

            self.execute(**overrides)

        self.assertFalse(
            (self.output / "fixture_run").exists()
        )

    def test_01_successful_ingestion(self):

        destination, report = self.execute()

        self.assertEqual(report["status"], "SUCCESS")

        self.assertEqual(report["ingested_records"], 2)

        self.assertEqual(
            report["matched_competitor_records"], 2
        )

        self.assertTrue(
            (destination / "external_marketplace_panel.csv").is_file()
        )

        self.assertTrue(
            (destination / "ingestion_report.json").is_file()
        )

    def test_02_competitor_average_excludes_own_price(self):

        destination, _ = self.execute()

        panel = pd.read_csv(
            destination / "external_marketplace_panel.csv"
        )

        east = panel[panel["region"].eq("East")].iloc[0]

        self.assertEqual(east.competitor_price_count, 2)

        self.assertEqual(east.competitor_avg_price, 100)

    def test_03_region_isolation_and_missing_own_telemetry(self):

        destination, report = self.execute()

        panel = pd.read_csv(
            destination / "external_marketplace_panel.csv"
        )

        west = panel[panel["region"].eq("West")].iloc[0]

        self.assertEqual(west.competitor_price_count, 1)

        self.assertEqual(west.competitor_avg_price, 130)

        self.assertTrue(pd.isna(west.own_observed_price))

        self.assertEqual(
            report["own_telemetry_missing_records"], 1
        )

    def test_04_missing_transaction_schema(self):

        self.tx = self.tx.drop(columns=["region"])

        self.save()

        self.reject()

    def test_05_missing_telemetry_schema(self):

        self.prices = self.prices.drop(
            columns=["observed_price"]
        )

        self.save()

        self.reject()

    def test_06_duplicate_transactions(self):

        self.tx = pd.concat(
            [self.tx, self.tx.iloc[[0]]],
            ignore_index=True
        )

        self.save()

        self.reject()

    def test_07_duplicate_telemetry(self):

        self.prices = pd.concat(
            [self.prices, self.prices.iloc[[0]]],
            ignore_index=True
        )

        self.save()

        self.reject()

    def test_08_missing_input_values(self):

        self.tx.loc[0, "region"] = ""

        self.save()

        self.reject()

    def test_09_invalid_dates(self):

        self.tx.loc[0, "date"] = "2025-02-30"

        self.save()

        self.reject()

    def test_10_negative_sales_and_revenue(self):

        self.tx.loc[0, "units_sold"] = -2

        self.tx.loc[0, "gross_revenue"] = -200

        self.save()

        self.reject()

    def test_11_fractional_units_rejected(self):

        self.tx["units_sold"] = (
            self.tx["units_sold"].astype(float)
        )

        self.tx.loc[0, "units_sold"] = 2.5

        self.tx.loc[0, "gross_revenue"] = 250

        self.save()

        self.reject()

    def test_12_nonfinite_telemetry(self):

        self.prices["observed_price"] = (
            self.prices["observed_price"].astype(float)
        )

        self.prices.loc[0, "observed_price"] = np.inf

        self.save()

        self.reject()

    def test_13_invalid_revenue_reconciliation(self):

        self.tx.loc[0, "gross_revenue"] = 250

        self.save()

        self.reject()

    def test_14_missing_competitor_coverage(self):

        self.prices = self.prices[
            self.prices["region"].ne("West")
        ]

        self.save()

        self.reject()

    def test_15_currency_mismatch(self):

        self.prices.loc[
            self.prices["region"].eq("West"), "currency"
        ] = "USD"

        self.save()

        self.reject()

    def test_16_no_cross_date_or_product_matching(self):

        original = self.prices.copy()

        for column, value in [
            ("date", "2025-01-02"),
            ("product_id", "P002")
        ]:

            self.prices = original.copy()

            self.prices.loc[
                self.prices["region"].eq("West"),
                column
            ] = value

            self.save()

            self.reject()

    def test_17_authorization_and_provenance(self):

        self.reject(authorized=False)

        self.reject(transaction_source="")

        self.reject(telemetry_source="")

        self.reject(source_type="unknown")

        self.reject(run_name="../invalid")

    def test_18_existing_output_preserved(self):

        destination, _ = self.execute()

        panel_path = destination / "external_marketplace_panel.csv"

        original = panel_path.read_bytes()

        with self.assertRaises(ValueError):

            self.execute()

        self.assertEqual(
            panel_path.read_bytes(),
            original
        )

    def test_19_manifest_and_fingerprints(self):

        destination, _ = self.execute()

        report = json.loads(
            (destination / "ingestion_report.json")
            .read_text(encoding="utf-8")
        )

        self.assertEqual(
            report["declared_source_type"],
            "synthetic_fixture"
        )

        self.assertFalse(
            report["source_authenticity_independently_verified"]
        )

        self.assertFalse(
            report["causal_identification_established"]
        )

        self.assertEqual(
            report["transaction_sha256"],
            hashlib.sha256(
                self.transactions.read_bytes()
            ).hexdigest()
        )

        self.assertEqual(
            report["telemetry_sha256"],
            hashlib.sha256(
                self.telemetry.read_bytes()
            ).hexdigest()
        )

        self.assertEqual(
            report["output_sha256"],
            hashlib.sha256(
                (
                    destination / "external_marketplace_panel.csv"
                ).read_bytes()
            ).hexdigest()
        )

    def test_20_synthetic_dataset_preservation(self):

        paths = [
            ROOT / "data/raw/products.csv",
            ROOT / "data/raw/daily_marketplace_panel.csv",
            ROOT / "data/raw/ground_truth_effects.csv"
        ]

        before = [
            hashlib.sha256(p.read_bytes()).hexdigest()
            for p in paths
        ]

        self.execute()

        after = [
            hashlib.sha256(p.read_bytes()).hexdigest()
            for p in paths
        ]

        self.assertEqual(before, after)


if __name__ == "__main__":

    unittest.main(verbosity=2)
