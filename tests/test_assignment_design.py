"""Regression tests for assignment-design diagnostics."""

from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "evaluation"))

from assignment_design_diagnostics import (
    inclusion_probabilities,
    effective_sample_size,
    weighted_mean,
    build_assignment_data,
    weight_diagnostics,
    balance_diagnostics,
    estimate_effects,
    marketplace_effects
)


class AssignmentDesignTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.products = pd.read_csv(
            ROOT / "data/raw/products.csv"
        )

        cls.assignment = build_assignment_data(
            cls.products, 4
        )

        cls.panel = pd.read_csv(
            ROOT / "data/raw/daily_marketplace_panel.csv"
        )

        cls.pre = pd.read_csv(
            ROOT / "data/processed/dml_product_level_data.csv"
        )

    def test_01_equal_weights(self):

        result = inclusion_probabilities(
            [1, 1, 1, 1], 2
        )

        np.testing.assert_allclose(
            result, [0.5, 0.5, 0.5, 0.5]
        )

    def test_02_single_selection(self):

        result = inclusion_probabilities(
            [1, 2, 3], 1
        )

        np.testing.assert_allclose(
            result, [1/6, 2/6, 3/6]
        )

    def test_03_weighted_two_selection(self):

        result = inclusion_probabilities(
            [1, 2, 3], 2
        )

        expected = [
            (1/6) + (2/6)*(1/4) + (3/6)*(1/3),

            (2/6) + (1/6)*(2/5) + (3/6)*(2/3),

            (3/6) + (1/6)*(3/5) + (2/6)*(3/4)
        ]

        np.testing.assert_allclose(
            result, expected
        )

    def test_04_invalid_weights(self):

        for weights in [
            [1, 0, 2],
            [1, -1, 2],
            [1, float("nan"), 2],
            [1, float("inf"), 2]
        ]:

            with self.subTest(weights=weights):

                with self.assertRaises(ValueError):

                    inclusion_probabilities(weights, 1)

    def test_05_invalid_selection_count(self):

        for count in [0, -1, 3, 4, 1.5]:

            with self.subTest(count=count):

                with self.assertRaises(ValueError):

                    inclusion_probabilities(
                        [1, 2, 3], count
                    )

    def test_06_scale_invariance(self):

        first = inclusion_probabilities(
            [1, 2, 3, 4], 2
        )

        second = inclusion_probabilities(
            [10, 20, 30, 40], 2
        )

        np.testing.assert_allclose(first, second)

    def test_07_effective_sample_size(self):

        self.assertAlmostEqual(
            effective_sample_size([2, 2, 2]), 3
        )

        self.assertAlmostEqual(
            effective_sample_size([1, 2, 3]),
            36 / 14
        )

    def test_08_weighted_mean(self):

        self.assertAlmostEqual(
            weighted_mean([10, 20, 30], [1, 2, 1]),
            20
        )

    def test_09_product_inventory(self):

        self.assertEqual(len(self.assignment), 100)

        self.assertTrue(
            self.assignment["product_id"].is_unique
        )

        self.assertEqual(
            self.assignment["treatment"].sum(), 20
        )

    def test_10_category_probability_totals(self):

        totals = self.assignment.groupby("category")[
            "inclusion_probability"
        ].sum()

        self.assertEqual(len(totals), 5)

        np.testing.assert_allclose(
            totals.to_numpy(),
            np.full(5, 4.0)
        )

    def test_11_probability_bounds(self):

        p = self.assignment["inclusion_probability"]

        self.assertTrue(((p > 0) & (p < 1)).all())

    def test_12_duplicate_products_rejected(self):

        invalid = pd.concat([
            self.products,
            self.products.iloc[[0]]
        ])

        with self.assertRaises(ValueError):

            build_assignment_data(invalid, 4)

    def test_13_incorrect_weights_rejected(self):

        invalid = self.products.copy()

        invalid.loc[0, "selection_weight"] *= 2

        with self.assertRaises(ValueError):

            build_assignment_data(invalid, 4)

    def test_14_weight_diagnostics(self):

        result = weight_diagnostics(
            self.assignment
        )

        self.assertEqual(result.shape, (12, 9))

        self.assertTrue(
            (
                result["effective_sample_size"]
                <= result["products"] + 1e-10
            ).all()
        )

    def test_15_balance_diagnostics(self):

        data = self.assignment.merge(
            self.pre[[
                "product_id",
                "pre_avg_price",
                "pre_avg_units_sold",
                "pre_avg_revenue"
            ]],
            on="product_id",
            validate="one_to_one"
        )

        result = balance_diagnostics(data)

        self.assertEqual(result.shape, (5, 7))

        self.assertEqual(
            int(result["improved"].sum()), 4
        )

        self.assertEqual(
            int(result["below_0_10"].sum()), 2
        )

    def test_16_controlled_effect_estimation(self):

        data = pd.DataFrame({
            "treatment": [1, 1, 0, 0],
            "inclusion_probability": [0.5] * 4,
            "outcome": [15, 25, 10, 20]
        })

        result = estimate_effects(data, "outcome")

        for value in result.values():

            self.assertAlmostEqual(value, 5)

    def test_17_hajek_constant_outcome(self):

        data = pd.DataFrame({
            "treatment": [1, 0, 1, 0],
            "inclusion_probability": [
                0.2, 0.3, 0.7, 0.8
            ],
            "outcome": [100, 100, 100, 100]
        })

        result = estimate_effects(data, "outcome")

        self.assertAlmostEqual(
            result["hajek_contrast"], 0
        )

    def test_18_marketplace_estimates(self):

        result = marketplace_effects(
            self.panel, self.assignment
        )

        self.assertEqual(result.shape, (12, 8))

        self.assertEqual(
            result["marketplace"].nunique(), 4
        )

        self.assertTrue(
            (result["products"] == 100).all()
        )

        self.assertTrue(
            (result["treated_products"] == 20).all()
        )

    def test_19_duplicate_panel_rejected(self):

        invalid = pd.concat([
            self.panel,
            self.panel.iloc[[0]]
        ])

        with self.assertRaises(ValueError):

            marketplace_effects(
                invalid, self.assignment
            )

    def test_20_repeatability(self):

        repeated = build_assignment_data(
            self.products, 4
        )

        pd.testing.assert_frame_equal(
            self.assignment, repeated
        )


    def test_21_incorrect_exposure_rejected(self):

        invalid = self.panel.copy()

        invalid.loc[0, "direct_treatment"] = 1

        with self.assertRaises(ValueError):

            marketplace_effects(
                invalid, self.assignment
            )

    def test_22_inconsistent_assignment_rejected(self):

        invalid = self.panel.copy()

        invalid.loc[0, "treatment_group"] = "treated"

        with self.assertRaises(ValueError):

            marketplace_effects(
                invalid, self.assignment
            )

    def test_23_missing_day_rejected(self):

        invalid = self.panel.iloc[1:].copy()

        with self.assertRaises(ValueError):

            marketplace_effects(
                invalid, self.assignment
            )

    def test_24_nonfinite_outcome_rejected(self):

        invalid = self.panel.copy()

        invalid.loc[0, "revenue"] = np.nan

        with self.assertRaises(ValueError):

            marketplace_effects(
                invalid, self.assignment
            )

    def test_25_incorrect_period_flag_rejected(self):

        invalid = self.panel.copy()

        invalid.loc[0, "post_treatment"] = 1

        with self.assertRaises(ValueError):

            marketplace_effects(
                invalid, self.assignment
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)
