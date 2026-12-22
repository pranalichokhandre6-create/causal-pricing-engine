from pathlib import Path
from tempfile import TemporaryDirectory

import copy
import json
import os
import shutil
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

import project_config as cfg

from pipeline_validation import (
    ValidationError,
    load_contracts,
    validate_configuration_contracts
)

from generator_validation import (
    validate_product_frame,
    publish_products,
    publish_panel_and_truth,
    publish_file_set
)


class ConfigGeneratorTests(unittest.TestCase):

    def setUp(self):

        self.temp = TemporaryDirectory()

        self.addCleanup(self.temp.cleanup)

        self.root = Path(self.temp.name)

        self.raw = self.root / "data/raw"

        self.raw.mkdir(parents=True)

        folder = self.root / "data_generation"

        folder.mkdir()

        self.config_path = folder / "generation_config.json"

        self.config = copy.deepcopy(cfg.CONFIG)

        self.save_config()

        shutil.copy2(
            ROOT / "validation_contracts.json",
            self.root / "validation_contracts.json"
        )

    def save_config(self):

        self.config_path.write_text(
            json.dumps(self.config),
            encoding="utf-8"
        )

    def products(self):

        return pd.read_csv(
            ROOT / "data/raw/products.csv"
        )

    def copy_raw(self):

        for name in [
            "products.csv",
            "daily_marketplace_panel.csv",
            "ground_truth_effects.csv"
        ]:

            shutil.copy2(
                ROOT / "data/raw" / name,
                self.raw / name
            )

    def snapshot(self):

        import hashlib

        return {
            path.name: hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
            for path in self.raw.glob("*.csv")
        }

    def assert_no_staging(self):

        self.assertFalse(
            list(self.raw.glob(".product_generation_*"))
        )

        self.assertFalse(
            list(self.raw.glob(".panel_generation_*"))
        )

    def test_01_default_configuration(self):

        config = cfg.load_config(self.root)

        self.assertEqual(
            config,
            cfg.CONFIG
        )

    def test_02_invalid_dataset_count(self):

        self.config["dataset"]["expected_observations"] = 1

        self.save_config()

        with self.assertRaises(ValueError):

            cfg.load_config(self.root)

    def test_03_invalid_intervention(self):

        self.config["treatment"]["intervention_day"] = 0

        self.save_config()

        with self.assertRaises(ValueError):

            cfg.load_config(self.root)

    def test_04_invalid_cross_fitting(self):

        self.config["analysis"]["dml"]["cross_fitting_folds"] = 100

        self.save_config()

        with self.assertRaises(ValueError):

            cfg.load_config(self.root)

    def test_05_invalid_bootstrap_iterations(self):

        self.config["analysis"]["dml"]["bootstrap_iterations"] = 1

        self.save_config()

        with self.assertRaises(ValueError):

            cfg.load_config(self.root)

    def test_06_invalid_promotion_probability(self):

        self.config["simulation_parameters"][
            "promotion_probability"
        ] = 1.5

        self.save_config()

        with self.assertRaises(ValueError):

            cfg.load_config(self.root)

    def test_07_invalid_placebo_period(self):

        self.config["analysis"]["scm"][
            "placebo_time_post_days"
        ] = 1000

        self.save_config()

        with self.assertRaises(ValueError):

            cfg.load_config(self.root)

    def test_08_configuration_contract_mismatch(self):

        self.config["analysis"]["dml"][
            "bootstrap_iterations"
        ] = 301

        self.save_config()

        with self.assertRaisesRegex(
            ValidationError,
            "output contract review"
        ):

            validate_configuration_contracts(
                self.root,
                load_contracts(self.root)
            )

    def test_09_valid_product_data(self):

        validate_product_frame(
            self.products(),
            self.config
        )

    def test_10_duplicate_product_id(self):

        frame = self.products()

        frame.loc[1, "product_id"] = frame.loc[0, "product_id"]

        with self.assertRaises(ValidationError):

            validate_product_frame(frame, self.config)

    def test_11_invalid_product_treatment_flag(self):

        frame = self.products()

        frame.loc[0, "treated_in_flipkart"] = (
            not bool(frame.loc[0, "treated_in_flipkart"])
        )

        with self.assertRaises(ValidationError):

            validate_product_frame(frame, self.config)

    def test_12_invalid_product_weight(self):

        frame = self.products()

        frame.loc[0, "selection_weight"] = -1

        with self.assertRaises(ValidationError):

            validate_product_frame(frame, self.config)

    def test_13_invalid_product_publication(self):

        shutil.copy2(
            ROOT / "data/raw/products.csv",
            self.raw / "products.csv"
        )

        previous = self.snapshot()

        frame = self.products()

        frame.loc[1, "product_id"] = frame.loc[0, "product_id"]

        with self.assertRaises(ValidationError):

            publish_products(
                self.root,
                self.config,
                frame.to_dict("records"),
                frame.columns.tolist()
            )

        self.assertEqual(self.snapshot(), previous)

        self.assert_no_staging()

    def test_14_invalid_panel_count(self):

        self.copy_raw()

        previous = self.snapshot()

        panel = pd.read_csv(
            self.raw / "daily_marketplace_panel.csv"
        ).iloc[:-1].copy()

        truth = pd.read_csv(
            self.raw / "ground_truth_effects.csv"
        )

        with self.assertRaises(ValidationError):

            publish_panel_and_truth(
                self.root,
                self.config,
                panel,
                truth
            )

        self.assertEqual(self.snapshot(), previous)

        self.assert_no_staging()

    def test_15_invalid_ground_truth_publication(self):

        self.copy_raw()

        previous = self.snapshot()

        panel = pd.read_csv(
            self.raw / "daily_marketplace_panel.csv"
        )

        truth = pd.read_csv(
            self.raw / "ground_truth_effects.csv"
        )

        truth.loc[0, "effect_type"] = "invalid_effect"

        with self.assertRaises(ValidationError):

            publish_panel_and_truth(
                self.root,
                self.config,
                panel,
                truth
            )

        self.assertEqual(self.snapshot(), previous)

        self.assert_no_staging()

    def test_16_invalid_panel_treatment_publication(self):

        self.copy_raw()

        previous = self.snapshot()

        panel = pd.read_csv(
            self.raw / "daily_marketplace_panel.csv"
        )

        truth = pd.read_csv(
            self.raw / "ground_truth_effects.csv"
        )

        index = panel.index[
            panel["post_treatment"].eq(0)
        ][0]

        panel.loc[index, "direct_treatment"] = 1

        with self.assertRaises(ValidationError):

            publish_panel_and_truth(
                self.root,
                self.config,
                panel,
                truth
            )

        self.assertEqual(self.snapshot(), previous)

        self.assert_no_staging()

    def test_17_multi_file_publication_rollback(self):

        stage = self.root / "stage"

        stage.mkdir()

        names = ["panel.csv", "truth.csv"]

        for name in names:

            (self.raw / name).write_bytes(b"old-data")

            (stage / name).write_bytes(b"new-data")

        def failing_replace(source, destination):

            if destination.name == "truth.csv":

                raise OSError("Controlled publication failure")

            os.replace(source, destination)

        with self.assertRaises(OSError):

            publish_file_set(
                self.raw,
                stage,
                names,
                replace_file=failing_replace
            )

        for name in names:

            self.assertEqual(
                (self.raw / name).read_bytes(),
                b"old-data"
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)
