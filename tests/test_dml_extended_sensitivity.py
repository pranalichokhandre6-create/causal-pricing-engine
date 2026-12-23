import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "dml"))

import dml_extended_feature_sensitivity as model


class ExtendedDMLTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.config = model.load_config(ROOT)
        cls.data = model.load_data()

        cls.panel = pd.read_csv(
            ROOT / "data/raw/daily_marketplace_panel.csv"
        )

        cls.extended = model.prepare_features(
            cls.data, cls.panel, cls.config
        )

        cls.effects, cls.diagnostics, cls.nuisance = (
            model.analyze(cls.extended, cls.config)
        )

        cls.output = ROOT / "reports/dml_extended_diagnostics"

    def test_01_feature_inventory(self):

        self.assertEqual(len(model.NUMERIC_FEATURES), 5)
        self.assertEqual(len(model.EXTENDED_FEATURES), 18)
        self.assertEqual(len(set(model.EXTENDED_FEATURES)), 18)

    def test_02_product_coverage(self):

        self.assertEqual(len(self.extended), 100)
        self.assertTrue(self.extended["product_id"].is_unique)

    def test_03_finite_features(self):

        self.assertTrue(
            np.isfinite(
                self.extended[model.EXTENDED_FEATURES]
                .to_numpy(dtype=float)
            ).all()
        )

    def test_04_primary_feature_preservation(self):

        pd.testing.assert_frame_equal(
            self.data[model.NUMERIC_FEATURES],
            self.extended[model.NUMERIC_FEATURES]
        )

    def test_05_post_treatment_exclusion(self):

        altered = self.panel.copy()

        day = self.config["treatment"]["intervention_day"]

        mask = altered["day_number"] >= day

        for column in [
            "revenue", "units_sold",
            "selling_price", "competitor_avg_price",
            "demand"
        ]:

            altered.loc[mask, column] *= 10

        result = model.prepare_features(
            self.data, altered, self.config
        )

        pd.testing.assert_frame_equal(
            result,
            self.extended
        )

    def test_06_invalid_exposure_rejected(self):

        altered = self.panel.copy()

        market = self.config["treatment"]["treatment_marketplace"]

        index = altered.index[
            altered["marketplace"].eq(market)
            & altered["day_number"].eq(1)
        ][0]

        altered.loc[index, "direct_treatment"] = 1

        with self.assertRaises(ValueError):

            model.prepare_features(
                self.data, altered, self.config
            )

    def test_07_missing_history_rejected(self):

        market = self.config["treatment"]["treatment_marketplace"]

        index = self.panel.index[
            self.panel["marketplace"].eq(market)
            & self.panel["day_number"].eq(1)
        ][0]

        altered = self.panel.drop(index)

        with self.assertRaises(ValueError):

            model.prepare_features(
                self.data, altered, self.config
            )

    def test_08_independent_feature_reconstruction(self):

        row = self.extended.iloc[0]

        group = self.panel.loc[
            self.panel["product_id"].eq(row["product_id"])
            & self.panel["marketplace"].eq(
                self.config["treatment"]["treatment_marketplace"]
            )
            & self.panel["day_number"].lt(
                self.config["treatment"]["intervention_day"]
            )
        ]

        np.testing.assert_allclose(
            row["pre_price_std"],
            group["selling_price"].std(ddof=1)
        )

        np.testing.assert_allclose(
            row["pre_competitor_price_mean"],
            group["competitor_avg_price"].mean()
        )

        np.testing.assert_allclose(
            row["pre_revenue_trend"],
            np.polyfit(
                group["day_number"],
                group["revenue"],
                1
            )[0],
            rtol=1e-9,
            atol=1e-8
        )

    def test_09_primary_model_reproduction(self):

        reference = self.diagnostics.loc[
            self.diagnostics["specification"].eq(
                "primary_feature_reference"
            )
        ].drop(columns="specification")

        original = pd.read_csv(
            ROOT / "data/processed/dml_ate_cate_diagnostics.csv"
        )

        pd.testing.assert_frame_equal(
            reference.reset_index(drop=True),
            original,
            check_exact=False,
            rtol=1e-9,
            atol=1e-6
        )

    def test_10_out_of_fold_coverage(self):

        self.assertEqual(len(self.diagnostics), 400)

        self.assertFalse(
            self.diagnostics.duplicated([
                "specification", "outcome", "product_id"
            ]).any()
        )

        for _, group in self.diagnostics.groupby([
            "specification", "outcome"
        ]):

            self.assertEqual(len(group), 100)
            self.assertEqual(group["treatment"].sum(), 20)
            self.assertEqual(group["fold"].nunique(), 5)

        fold_counts = self.diagnostics.groupby(
            "product_id"
        )["fold"].nunique()

        self.assertTrue(fold_counts.eq(1).all())

    def test_11_aipw_score_reconstruction(self):

        d = self.diagnostics

        y = d["observed_outcome_change"]
        t = d["treatment"]

        mu0 = d["predicted_untreated_change"]
        mu1 = d["predicted_treated_change"]

        e = d["propensity_score"].clip(
            model.LOWER,
            model.UPPER
        )

        expected = (
            mu1 - mu0
            + t * (y - mu1) / e
            - (1 - t) * (y - mu0) / (1 - e)
        )

        np.testing.assert_allclose(
            d["aipw_score"],
            expected,
            rtol=1e-12,
            atol=1e-8
        )

    def test_12_ate_cate_aggregation(self):

        self.assertEqual(len(self.effects), 24)

        for _, group in self.effects.groupby([
            "specification", "outcome"
        ]):

            ate = group.loc[
                group["estimand"].eq("ATE")
            ].iloc[0]

            cate = group.loc[
                group["estimand"].eq("CATE")
            ]

            self.assertEqual(len(cate), 5)

            expected = np.average(
                cate["estimated_effect"],
                weights=cate["total_products"]
            )

            np.testing.assert_allclose(
                ate["estimated_effect"],
                expected,
                rtol=1e-12,
                atol=1e-8
            )

    def test_13_propensity_validation(self):

        d = self.diagnostics

        self.assertTrue(
            d["propensity_score"].between(0, 1).all()
        )

        np.testing.assert_allclose(
            d["propensity_clipped"],
            d["propensity_score"].clip(
                model.LOWER,
                model.UPPER
            )
        )

    def test_14_nuisance_metrics(self):

        self.assertEqual(len(self.nuisance), 8)

        for _, row in self.nuisance.iterrows():

            group = self.diagnostics.loc[
                self.diagnostics["specification"].eq(
                    row["specification"]
                )
                & self.diagnostics["outcome"].eq(
                    row["outcome"]
                )
            ]

            treatment = int(row["treatment_group"])

            selected = group.loc[
                group["treatment"].eq(treatment)
            ]

            column = (
                "predicted_treated_change"
                if treatment == 1
                else "predicted_untreated_change"
            )

            errors = (
                selected["observed_outcome_change"]
                - selected[column]
            )

            self.assertEqual(
                len(selected),
                row["observations"]
            )

            np.testing.assert_allclose(
                row["out_of_fold_mae"],
                np.mean(np.abs(errors))
            )

            np.testing.assert_allclose(
                row["out_of_fold_rmse"],
                np.sqrt(np.mean(errors ** 2))
            )

            np.testing.assert_allclose(
                row["propensity_brier_score"],
                np.mean(
                    (group["treatment"]
                     - group["propensity_score"]) ** 2
                )
            )

    def test_15_artifact_reproducibility(self):

        artifacts = {
            "dml_extended_pre_treatment_features.csv":
                self.extended[
                    ["product_id", "category"]
                    + model.EXTENDED_FEATURES
                ],

            "dml_extended_feature_effects.csv":
                self.effects,

            "dml_extended_feature_diagnostics.csv":
                self.diagnostics,

            "dml_extended_feature_nuisance_metrics.csv":
                self.nuisance
        }

        for name, expected in artifacts.items():

            actual = pd.read_csv(self.output / name)

            pd.testing.assert_frame_equal(
                actual,
                expected.reset_index(drop=True),
                check_exact=False,
                rtol=1e-9,
                atol=1e-6
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)
