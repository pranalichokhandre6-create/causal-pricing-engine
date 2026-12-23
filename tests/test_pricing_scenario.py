
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

from scipy.stats import poisson

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "evaluation"))

from pricing_scenario_simulator import (
    load_inputs,
    expected_capped_sales,
    simulate,
    aggregate_scenarios
)


class PricingScenarioTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.data, cls.config = load_inputs(ROOT)

        cls.result = simulate(
            cls.data, cls.config, 10, 1.5, 5
        )

        cls.post = cls.result[
            cls.result["post_treatment"].eq(1)
        ]

    def test_01_cohort_size(self):

        self.assertEqual(len(self.data), 29200)

    def test_02_product_count(self):

        self.assertEqual(
            self.data["product_id"].nunique(), 20
        )

    def test_03_unique_keys(self):

        self.assertFalse(
            self.data.duplicated([
                "date", "product_id", "marketplace"
            ]).any()
        )

    def test_04_post_intervention_count(self):

        self.assertEqual(len(self.post), 10080)

    def test_05_exposure_counts(self):

        self.assertEqual(
            self.data["direct_treatment"].sum(), 2520
        )

        self.assertEqual(
            self.data["spillover_treatment"].sum(), 7560
        )

    def test_06_poisson_independent_reconstruction(self):

        for mean in [0.1, 2, 10, 50, 300]:

            for capacity in [1, 2, 10, 50, 200]:

                k = np.arange(capacity)

                expected = (
                    np.sum(k * poisson.pmf(k, mean))
                    + capacity * poisson.sf(capacity - 1, mean)
                )

                actual = expected_capped_sales(
                    [mean], [capacity]
                )[0]

                self.assertAlmostEqual(
                    actual, expected, places=9
                )

    def test_07_zero_inventory(self):

        np.testing.assert_allclose(
            expected_capped_sales([20, 200], [0, 0]),
            [0, 0]
        )

    def test_08_zero_demand(self):

        np.testing.assert_allclose(
            expected_capped_sales([0, 0], [10, 100]),
            [0, 0]
        )

    def test_09_invalid_inventory(self):

        for capacity in [-1, 2.5, np.inf]:

            with self.assertRaises(ValueError):

                expected_capped_sales([10], [capacity])

    def test_10_invalid_demand(self):

        for mean in [-1, np.nan, np.inf]:

            with self.assertRaises(ValueError):

                expected_capped_sales([mean], [10])

    def test_11_default_demand_reproduction(self):

        np.testing.assert_allclose(
            self.result["scenario_expected_demand"],
            self.data["expected_demand_actual"],
            rtol=0,
            atol=0.0002
        )

    def test_12_default_price_reconstruction(self):

        np.testing.assert_allclose(
            self.result["scenario_price"],
            self.data["selling_price"],
            rtol=0,
            atol=0.011
        )

    def test_13_zero_scenario_identity(self):

        result = simulate(
            self.data, self.config, 0, 1.5, 0
        )

        for metric in [
            "price",
            "expected_demand",
            "expected_units_sold",
            "expected_revenue",
            "unconstrained_revenue"
        ]:

            np.testing.assert_allclose(
                result[f"baseline_{metric}"],
                result[f"scenario_{metric}"],
                rtol=0, atol=1e-9
            )

    def test_14_pre_treatment_identity(self):

        pre = self.result[
            self.result["post_treatment"].eq(0)
        ]

        np.testing.assert_allclose(
            pre["expected_revenue_change"], 0,
            rtol=0, atol=1e-9
        )

        np.testing.assert_allclose(
            pre["expected_units_sold_change"], 0,
            rtol=0, atol=1e-9
        )

    def test_15_direct_demand_response(self):

        mask = self.data["direct_treatment"].eq(1)

        np.testing.assert_allclose(
            self.result.loc[
                mask, "scenario_expected_demand"
            ],
            self.result.loc[
                mask, "baseline_expected_demand"
            ] * 0.9 ** (-1.5),
            rtol=0, atol=1e-10
        )

    def test_16_spillover_demand_response(self):

        mask = self.data["spillover_treatment"].eq(1)

        np.testing.assert_allclose(
            self.result.loc[
                mask, "scenario_expected_demand"
            ],
            self.result.loc[
                mask, "baseline_expected_demand"
            ] * 0.95,
            rtol=0, atol=1e-10
        )

    def test_17_competitor_prices_unchanged(self):

        mask = self.data["spillover_treatment"].eq(1)

        np.testing.assert_array_equal(
            self.result.loc[mask, "baseline_price"],
            self.result.loc[mask, "scenario_price"]
        )

    def test_18_inventory_bounds(self):

        for prefix in ["baseline", "scenario"]:

            units = self.result[
                f"{prefix}_expected_units_sold"
            ]

            demand = self.result[
                f"{prefix}_expected_demand"
            ]

            self.assertTrue((units >= 0).all())

            self.assertTrue(
                (units <= demand + 1e-10).all()
            )

            self.assertTrue(
                (
                    units <= self.result["starting_inventory"]
                    + 1e-10
                ).all()
            )

    def test_19_revenue_reconstruction(self):

        for prefix in ["baseline", "scenario"]:

            np.testing.assert_allclose(
                self.result[f"{prefix}_expected_revenue"],
                self.result[f"{prefix}_price"]
                * self.result[f"{prefix}_expected_units_sold"]
            )

    def test_20_parameter_validation(self):

        invalid_parameters = [
            (-1, 1.5, 0),
            (31, 1.5, 5),
            (10, -0.1, 5),
            (10, 3.1, 5),
            (10, 1.5, -1),
            (10, 1.5, 31),
            (0, 1.5, 5),
            (np.nan, 1.5, 5),
            (10, np.inf, 5)
        ]

        for parameters in invalid_parameters:

            with self.assertRaises(ValueError):

                simulate(
                    self.data, self.config, *parameters
                )

    def test_21_elasticity_sensitivity(self):

        low = simulate(
            self.data, self.config, 10, 0.5, 5
        )

        high = simulate(
            self.data, self.config, 10, 2, 5
        )

        mask = self.data["direct_treatment"].eq(1)

        self.assertTrue(
            (
                high.loc[mask, "scenario_expected_demand"]
                > low.loc[mask, "scenario_expected_demand"]
            ).all()
        )

        # Changing incremental elasticity holds the baseline fixed.
        np.testing.assert_array_equal(
            low["baseline_expected_demand"],
            high["baseline_expected_demand"]
        )

    def test_22_zero_spillover_scenario(self):

        result = simulate(
            self.data, self.config, 10, 1.5, 0
        )

        mask = self.data["spillover_treatment"].eq(1)

        np.testing.assert_allclose(
            result.loc[mask, "expected_revenue_change"],
            0, rtol=0, atol=1e-9
        )

    def test_23_daily_artifact_coverage(self):

        daily = aggregate_scenarios(
            self.result,
            ["date", "day_number", "category", "marketplace"]
        )

        self.assertEqual(daily.shape, (7300, 21))

        self.assertEqual(
            daily["observations"].sum(), 29200
        )

        self.assertEqual(daily["date"].nunique(), 365)

        stored = pd.read_csv(
            ROOT / "reports/pricing_scenario_diagnostics"
            / "pricing_scenario_daily.csv"
        )

        pd.testing.assert_frame_equal(
            daily.reset_index(drop=True),
            stored,
            check_exact=False,
            rtol=1e-9, atol=1e-6
        )

    def test_24_summary_aggregation(self):

        summary = aggregate_scenarios(
            self.post, ["category", "marketplace"]
        )

        self.assertEqual(summary.shape, (20, 19))

        self.assertEqual(
            summary["observations"].sum(), 10080
        )

        np.testing.assert_allclose(
            summary["expected_revenue_change"].sum(),
            self.post["expected_revenue_change"].sum(),
            rtol=1e-9, atol=1e-6
        )

        stored = pd.read_csv(
            ROOT / "reports/pricing_scenario_diagnostics"
            / "pricing_scenario_summary.csv"
        )

        pd.testing.assert_frame_equal(
            summary.reset_index(drop=True),
            stored,
            check_exact=False,
            rtol=1e-9, atol=1e-6
        )

        import json
        import tempfile
        import run_complete_project as runner

        relative = (
            "reports/pricing_scenario_diagnostics/"
            "pricing_scenario_summary.csv"
        )

        contract = json.loads(
            (ROOT / "complete_project_contracts.json")
            .read_text(encoding="utf-8")
        )["standalone_artifacts"][relative]

        self.assertTrue(
            runner.validate_standalone_artifact(
                ROOT, relative, contract
            )
        )

        with tempfile.TemporaryDirectory() as directory:

            folder = Path(directory)

            invalid = stored.copy()

            invalid.loc[
                1, ["category", "marketplace"]
            ] = invalid.loc[
                0, ["category", "marketplace"]
            ].to_numpy()

            invalid.to_csv(
                folder / "duplicate.csv", index=False
            )

            with self.assertRaises((ValueError, RuntimeError)):

                runner.validate_standalone_artifact(
                    folder, "duplicate.csv", contract
                )

    def test_25_input_preservation_and_repeatability(self):

        original = self.data.copy(deep=True)

        first = simulate(
            self.data, self.config, 15, 2, 8
        )

        second = simulate(
            self.data, self.config, 15, 2, 8
        )

        pd.testing.assert_frame_equal(first, second)

        pd.testing.assert_frame_equal(
            original, self.data
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
