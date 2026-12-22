import sys
import unittest
from pathlib import Path

import numpy as np
from scipy.stats import norm
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evaluation"))
sys.path.insert(0, str(ROOT / "causal_analysis"))

from spillover_effect_analysis import (
    load_configuration,
    validate_exposure,
    product_changes,
)

OUTPUT = ROOT / "reports/spillover_diagnostics"

MARKETS = {"Amazon India", "Meesho", "Myntra"}
OUTCOMES = {"demand", "units_sold", "revenue"}


class SpilloverAnalysisTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.panel = pd.read_csv(
            ROOT / "data/raw/daily_marketplace_panel.csv"
        )

        cls.truth = pd.read_csv(
            ROOT / "data/raw/ground_truth_effects.csv"
        )

        cls.config = load_configuration()

        cls.exposure = pd.read_csv(
            OUTPUT / "spillover_exposure_validation.csv"
        )

        cls.products = pd.read_csv(
            OUTPUT / "spillover_product_level_changes.csv"
        )

        cls.effects = pd.read_csv(
            OUTPUT / "spillover_effect_estimates.csv"
        )

        cls.benchmarks = pd.read_csv(
            OUTPUT / "spillover_expected_benchmarks.csv"
        )

        cls.comparison = pd.read_csv(
            OUTPUT / "spillover_benchmark_comparison.csv"
        )

        cls.dowhy = pd.read_csv(
            OUTPUT / "spillover_dowhy_identification.csv"
        )

    def test_01_raw_dataset_size(self):

        self.assertEqual(len(self.panel), 146000)
        self.assertEqual(len(self.truth), 146000)

    def test_02_unique_panel_keys(self):

        keys = ["product_id", "marketplace", "day_number"]

        self.assertFalse(
            self.panel.duplicated(keys).any()
        )

    def test_03_direct_treatment_count(self):

        self.assertEqual(
            self.panel["direct_treatment"].sum(),
            2520
        )

    def test_04_direct_marketplace(self):

        active = self.panel.loc[
            self.panel["direct_treatment"] == 1,
            "marketplace"
        ]

        self.assertEqual(set(active), {"Flipkart"})

    def test_05_spillover_count(self):

        self.assertEqual(
            self.panel["spillover_treatment"].sum(),
            7560
        )

    def test_06_spillover_marketplaces(self):

        active = self.panel.loc[
            self.panel["spillover_treatment"] == 1
        ]

        self.assertEqual(
            set(active["marketplace"]),
            MARKETS
        )

        counts = active.groupby("marketplace").size()

        self.assertTrue((counts == 2520).all())

    def test_07_no_simultaneous_exposure(self):

        overlap = (
            (self.panel["direct_treatment"] == 1)
            & (self.panel["spillover_treatment"] == 1)
        )

        self.assertFalse(overlap.any())

    def test_08_valid_exposure(self):

        result = validate_exposure(
            self.panel.copy(),
            self.config
        )

        self.assertIsNotNone(result)

    def test_09_invalid_spillover_rejected(self):

        bad = self.panel.copy()

        index = bad.index[
            bad["spillover_treatment"] == 1
        ][0]

        bad.loc[index, "spillover_treatment"] = 0

        with self.assertRaises((ValueError, AssertionError)):
            validate_exposure(bad, self.config)

    def test_10_invalid_direct_exposure_rejected(self):

        bad = self.panel.copy()

        index = bad.index[
            bad["direct_treatment"] == 1
        ][0]

        bad.loc[index, "direct_treatment"] = 0

        with self.assertRaises((ValueError, AssertionError)):
            validate_exposure(bad, self.config)

    def test_11_product_level_sample_size(self):

        self.assertEqual(len(self.products), 900)

    def test_12_product_level_unique_keys(self):

        keys = ["marketplace", "outcome", "product_id"]

        self.assertFalse(
            self.products.duplicated(keys).any()
        )

    def test_13_product_level_reconstruction(self):

        for market in sorted(MARKETS):
            for outcome in sorted(OUTCOMES):

                with self.subTest(
                    market=market,
                    outcome=outcome
                ):

                    result = product_changes(
                        self.panel,
                        market,
                        outcome
                    )

                    self.assertEqual(len(result), 100)

    def test_14_placebo_sample_size(self):

        result = product_changes(
            self.panel,
            "Amazon India",
            "revenue",
            placebo=True
        )

        self.assertEqual(len(result), 100)

    def test_15_effect_estimate_count(self):

        self.assertEqual(len(self.effects), 9)

        self.assertEqual(
            set(self.effects["marketplace"]),
            MARKETS
        )

        self.assertEqual(
            set(self.effects["outcome"]),
            OUTCOMES
        )

    def test_16_effect_unique_keys(self):

        self.assertFalse(
            self.effects.duplicated(
                ["marketplace", "outcome"]
            ).any()
        )

    def test_17_treatment_sample_counts(self):

        self.assertTrue(
            (self.effects["products"] == 100).all()
        )

        self.assertTrue(
            (self.effects["treated_products"] == 20).all()
        )

        self.assertTrue(
            (self.effects["control_products"] == 80).all()
        )

    def test_18_finite_effect_estimates(self):

        numeric = self.effects.select_dtypes(
            include="number"
        )

        self.assertTrue(
            np.isfinite(numeric.to_numpy()).all()
        )

    def test_19_positive_standard_errors(self):

        self.assertTrue(
            (
                self.effects["hc3_standard_error"] > 0
            ).all()
        )

    def test_20_exploratory_interval_reconstruction(self):

        e = self.effects

        effect = e["adjusted_change_contrast"]

        se = e["hc3_standard_error"]

        np.testing.assert_allclose(
            e["exploratory_ci_lower"],
            effect - norm.ppf(0.975) * se,
            rtol=1e-8,
            atol=1e-6
        )

        np.testing.assert_allclose(
            e["exploratory_ci_upper"],
            effect + norm.ppf(0.975) * se,
            rtol=1e-8,
            atol=1e-6
        )

    def test_21_inference_label(self):

        self.assertEqual(
            set(self.effects["inference"]),
            {"exploratory_product_level_HC3"}
        )

    def test_22_benchmark_coverage(self):

        self.assertEqual(len(self.benchmarks), 9)

        self.assertEqual(len(self.comparison), 9)

        self.assertFalse(
            self.comparison.duplicated(
                ["marketplace", "outcome"]
            ).any()
        )

    def test_23_benchmark_difference_reconstruction(self):

        c = self.comparison

        expected = (
            c["adjusted_change_contrast"]
            - c["expected_ground_truth_effect"]
        ).abs()

        np.testing.assert_allclose(
            c["absolute_benchmark_difference"],
            expected,
            rtol=1e-9,
            atol=1e-6
        )

    def test_24_current_synthetic_effect_direction(self):

        self.assertTrue(
            (
                self.effects["adjusted_change_contrast"] < 0
            ).all()
        )

        self.assertTrue(
            (
                self.comparison["expected_ground_truth_effect"] < 0
            ).all()
        )

    def test_25_dowhy_model_coverage(self):

        self.assertEqual(len(self.dowhy), 9)

        self.assertFalse(
            self.dowhy.duplicated(
                ["marketplace", "outcome"]
            ).any()
        )

    def test_26_specified_graph_identification(self):

        self.assertTrue(
            self.dowhy[
                "identified_under_specified_graph"
            ].all()
        )

    def test_27_independent_ols_reconstruction(self):

        np.testing.assert_allclose(
            self.dowhy["dowhy_estimated_effect"],
            self.dowhy["independent_ols_effect"],
            rtol=1e-8,
            atol=1e-6
        )

    def test_28_refutation_simulation_count(self):

        self.assertTrue(
            (self.dowhy["refutation_simulations"] == 30).all()
        )

        self.assertEqual(
            self.dowhy["refutation_simulations"].sum(),
            270
        )

    def test_29_refutation_difference_reconstruction(self):

        d = self.dowhy

        expected = (
            d["random_common_cause_effect"]
            - d["dowhy_estimated_effect"]
        ).abs()

        np.testing.assert_allclose(
            d["random_common_cause_difference"],
            expected,
            rtol=1e-9,
            atol=1e-6
        )

    def test_30_latent_confounding_not_identified(self):

        self.assertFalse(
            self.dowhy["latent_backdoor_identified"].any()
        )

    def test_31_dowhy_target_label(self):

        self.assertEqual(
            set(self.dowhy["target_units_requested"]),
            {"att"}
        )

    def test_32_dag_artifact(self):

        path = OUTPUT / "spillover_assumed_dag.dot"

        self.assertTrue(path.is_file())

        text = path.read_text(encoding="utf-8")

        self.assertIn("assigned", text)
        self.assertIn("change", text)
        self.assertIn("base_price", text)
        self.assertIn("base_demand", text)

    def test_33_expected_artifacts(self):

        expected = {
            "spillover_exposure_validation.csv",
            "spillover_product_level_changes.csv",
            "spillover_effect_estimates.csv",
            "spillover_expected_benchmarks.csv",
            "spillover_benchmark_comparison.csv",
            "spillover_dowhy_identification.csv",
            "spillover_assumed_dag.dot"
        }

        self.assertEqual(
            {p.name for p in OUTPUT.iterdir() if p.is_file()},
            expected
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
