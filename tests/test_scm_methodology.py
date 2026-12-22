from pathlib import Path
import sys
import unittest
import tempfile

import numpy as np
import pandas as pd

from scipy.stats import poisson

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from evaluation import scm_methodology_diagnostics as md


class SCMMethodologyTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.panel = pd.read_csv(
            ROOT / "data/raw/daily_marketplace_panel.csv"
        )

        cls.truth = pd.read_csv(
            ROOT / "data/raw/ground_truth_effects.csv"
        )

        cls.scm = pd.read_csv(
            ROOT / "data/processed/scm_counterfactual_series.csv"
        )

        cls.output = ROOT / "reports/scm_diagnostics"

        cls.placebo = pd.read_csv(
            cls.output / "scm_multiple_placebo_windows.csv"
        )

        cls.daily = pd.read_csv(
            cls.output / "scm_ground_truth_diagnostic_daily.csv"
        )

        cls.summary = pd.read_csv(
            cls.output / "scm_ground_truth_diagnostic_summary.csv"
        )

    def test_01_zero_inventory(self):

        result = md.expected_capped_sales(
            [5, 10, 100],
            [0, 0, 0]
        )

        np.testing.assert_array_equal(
            result, [0, 0, 0]
        )

    def test_02_zero_demand(self):

        result = md.expected_capped_sales(
            [0, 0, 0],
            [1, 10, 100]
        )

        np.testing.assert_array_equal(
            result, [0, 0, 0]
        )

    def test_03_single_inventory_unit(self):

        rate = np.array([0.1, 1, 5, 20])

        result = md.expected_capped_sales(
            rate,
            np.ones(len(rate))
        )

        np.testing.assert_allclose(
            result,
            1 - np.exp(-rate),
            rtol=1e-10,
            atol=1e-10
        )

    def test_04_independent_poisson_calculation(self):

        for rate in [0.1, 1, 5, 20, 100, 500]:

            for stock in [0, 1, 5, 20, 100, 1000]:

                demand = np.arange(stock)

                independent = (
                    np.sum(
                        demand * poisson.pmf(demand, rate)
                    )
                    + stock * poisson.sf(stock - 1, rate)
                )

                calculated = md.expected_capped_sales(
                    rate,
                    stock
                )

                np.testing.assert_allclose(
                    calculated,
                    independent,
                    rtol=1e-9,
                    atol=1e-9
                )

    def test_05_large_inventory(self):

        np.testing.assert_allclose(
            md.expected_capped_sales(10, 1000),
            10
        )

    def test_06_expected_sales_bounds(self):

        rate = np.array([1, 5, 10, 50, 100])

        stock = np.array([0, 1, 5, 20, 50])

        result = md.expected_capped_sales(rate, stock)

        self.assertTrue((result >= 0).all())
        self.assertTrue((result <= rate + 1e-8).all())
        self.assertTrue((result <= stock + 1e-8).all())

    def test_07_negative_demand_rejected(self):

        with self.assertRaises(ValueError):
            md.expected_capped_sales(-1, 10)

    def test_08_negative_inventory_rejected(self):

        with self.assertRaises(ValueError):
            md.expected_capped_sales(5, -1)

    def test_09_non_integer_inventory_rejected(self):

        with self.assertRaises(ValueError):
            md.expected_capped_sales(5, 2.5)

    def test_10_non_finite_input_rejected(self):

        with self.assertRaises(ValueError):
            md.expected_capped_sales(np.nan, 10)

        with self.assertRaises(ValueError):
            md.expected_capped_sales(5, np.inf)

    def test_11_model_classification(self):

        result = md.classify_models()

        self.assertEqual(len(result), 3)

        self.assertEqual(
            result["uses_generator_expected_demand"].sum(),
            2
        )

        observed = result[
            result["model"].eq("original_realized_scm")
        ]

        self.assertFalse(
            observed["uses_generator_expected_demand"].iloc[0]
        )

    def test_12_placebo_window_coverage(self):

        self.assertEqual(len(self.placebo), 15)

        self.assertEqual(
            set(self.placebo["fake_intervention_day"]),
            {120, 150, 180}
        )

        self.assertTrue(
            self.placebo["evaluation_days"].eq(60).all()
        )

        self.assertTrue(
            self.placebo.groupby("category").size().eq(3).all()
        )

    def test_13_no_treatment_contamination(self):

        self.assertTrue(
            self.placebo["evaluation_end_day"]
            .lt(md.INTERVENTION).all()
        )

        np.testing.assert_array_equal(
            self.placebo["training_days"],
            self.placebo["fake_intervention_day"] - 1
        )

    def test_14_original_placebo_reconstruction(self):

        original = pd.read_csv(
            ROOT / "data/processed/scm_placebo_in_time.csv"
        )

        current = self.placebo[
            self.placebo["fake_intervention_day"].eq(180)
        ]

        original = original.sort_values("category")
        current = current.sort_values("category")

        for previous, new in [
            ("fake_pre_days", "training_days"),
            ("fake_post_days", "evaluation_days"),
            ("active_donors", "active_donors"),
            ("pre_treatment_rmse", "pre_rmse"),
            ("mean_placebo_gap", "mean_placebo_gap"),
            ("total_placebo_gap", "total_placebo_gap")
        ]:

            np.testing.assert_allclose(
                original[previous],
                current[new],
                rtol=1e-9,
                atol=1e-6
            )

        np.testing.assert_allclose(
            original["placebo_post_mspe"],
            current["placebo_rmse"] ** 2,
            rtol=1e-9,
            atol=1e-6
        )

    def test_15_placebo_total_consistency(self):

        np.testing.assert_allclose(
            self.placebo["mean_placebo_gap"]
            * self.placebo["evaluation_days"],
            self.placebo["total_placebo_gap"],
            rtol=1e-9,
            atol=1e-6
        )

    def test_16_placebo_rmse_ratio(self):

        np.testing.assert_allclose(
            self.placebo["placebo_rmse"]
            / self.placebo["pre_rmse"],
            self.placebo["placebo_to_pre_rmse_ratio"],
            rtol=1e-9,
            atol=1e-9
        )

    def test_17_ground_truth_coverage(self):

        self.assertEqual(len(self.daily), 630)

        self.assertFalse(
            self.daily.duplicated(
                ["category", "date"]
            ).any()
        )

        self.assertTrue(
            self.daily["treated_products"].eq(4).all()
        )

        self.assertTrue(
            self.daily.groupby("category").size().eq(126).all()
        )

    def test_18_original_ground_truth_reconstruction(self):

        original = pd.read_csv(
            ROOT / "data/processed/scm_ground_truth_summary.csv"
        ).sort_values("category")

        current = self.summary[
            self.summary["category"].ne("OVERALL")
        ].sort_values("category")

        for previous, new in [
            ("mean_scm_gap", "mean_realized_scm_gap"),
            ("mean_ground_truth_gap",
             "mean_unconstrained_expected_gap"),
            ("mae", "mae_vs_unconstrained")
        ]:

            np.testing.assert_allclose(
                original[previous],
                current[new],
                rtol=1e-9,
                atol=1e-6
            )

    def test_19_benchmark_difference(self):

        np.testing.assert_allclose(
            self.daily["conditional_inventory_gap"]
            - self.daily["unconstrained_expected_gap"],
            self.daily["benchmark_difference"],
            rtol=1e-9,
            atol=1e-8
        )

    def test_20_stock_limitation_rate(self):

        direct = self.panel[
            self.panel["direct_treatment"].eq(1)
        ]

        independent = (
            direct["demand"] > direct["starting_inventory"]
        ).mean()

        overall = self.summary[
            self.summary["category"].eq("OVERALL")
        ].iloc[0]

        np.testing.assert_allclose(
            independent,
            overall["mean_stock_limitation_rate"]
        )

    def test_21_overall_summary_reconstruction(self):

        overall = self.summary[
            self.summary["category"].eq("OVERALL")
        ].iloc[0]

        reconstructed = (
            self.daily["revenue_gap"]
            - self.daily["conditional_inventory_gap"]
        ).abs().mean()

        np.testing.assert_allclose(
            reconstructed,
            overall["mae_vs_conditional_inventory"]
        )

        self.assertEqual(
            overall["observations"],
            len(self.daily)
        )

    def test_22_output_reproducibility(self):

        original_output = md.OUTPUT

        try:

            with tempfile.TemporaryDirectory() as directory:

                md.OUTPUT = Path(directory)

                md.main()

                names = list(original_output.glob("*.csv"))

                self.assertEqual(len(names), 4)

                for original in names:

                    regenerated = md.OUTPUT / original.name

                    if original.read_bytes() != regenerated.read_bytes():

                        # Permit independently verified numerical
                        # rounding differences while preserving
                        # schema, shape, ordering and values.

                        pd.testing.assert_frame_equal(
                            pd.read_csv(original),
                            pd.read_csv(regenerated),
                            check_exact=False,
                            rtol=1e-12,
                            atol=1e-8
                        )

        finally:

            md.OUTPUT = original_output

    def test_23_observed_only_placebo_inputs(self):

        columns = [
            "marketplace",
            "category",
            "product_id",
            "day_number",
            "treatment_group",
            "revenue"
        ]

        independent = md.placebo_diagnostics(
            self.panel[columns].copy()
        )

        pd.testing.assert_frame_equal(
            independent,
            self.placebo,
            check_exact=False,
            rtol=1e-9,
            atol=1e-6
        )



    def test_24_daily_replenishment_consistency(self):

        checked = md.validate_daily_replenishment(
            self.panel,
            True
        )

        self.assertEqual(checked, 146000)

    def test_25_disabled_replenishment_rejected(self):

        with self.assertRaises(ValueError):

            md.validate_daily_replenishment(
                self.panel,
                False
            )

    def test_26_inventory_target_mismatch_rejected(self):

        sample = self.panel.head(5).copy()

        sample.loc[
            sample.index[0],
            "starting_inventory"
        ] += 1

        with self.assertRaises(ValueError):

            md.validate_daily_replenishment(
                sample,
                True
            )

    def test_27_non_finite_inventory_rejected(self):

        sample = self.panel.head(5).copy()

        sample["starting_inventory"] = (
            sample["starting_inventory"].astype(float)
        )

        sample.loc[
            sample.index[0],
            "starting_inventory"
        ] = float("nan")

        with self.assertRaises(ValueError):

            md.validate_daily_replenishment(
                sample,
                True
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
