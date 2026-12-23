
from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "evaluation"))

from scm_market_level_diagnostics import (
    load_panel,
    build_market_trajectories,
    fit_market_scm,
    analyze,
    SPECIFICATIONS
)


class MarketSCMDiagnosticsTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.panel, cls.config = load_panel(ROOT)

        cls.summary, cls.daily, cls.weights = analyze(
            cls.panel, cls.config
        )

        cls.category = "Electronics"

        cls.series, cls.markets = build_market_trajectories(
            cls.panel, cls.config, cls.category
        )

        cls.y = cls.series["treated_revenue"].to_numpy()

        cls.X = cls.series[cls.markets].to_numpy()

        cls.days = cls.series["day_number"].to_numpy()

    def test_01_summary_coverage(self):

        self.assertEqual(len(self.summary), 10)

        self.assertEqual(
            set(self.summary["specification"]),
            set(SPECIFICATIONS)
        )

        self.assertFalse(
            self.summary.duplicated([
                "category", "specification"
            ]).any()
        )

    def test_02_daily_coverage(self):

        self.assertEqual(self.daily.shape, (3650, 8))

        self.assertFalse(
            self.daily.duplicated([
                "category", "specification", "date"
            ]).any()
        )

    def test_03_marketplace_weight_coverage(self):

        self.assertEqual(self.weights.shape, (60, 6))

        self.assertEqual(
            set(self.weights["donor_marketplace"]),
            {"Amazon India", "Meesho", "Myntra"}
        )

    def test_04_weights_are_valid(self):

        self.assertTrue(
            self.weights["weight"].between(0, 1).all()
        )

        totals = self.weights.groupby([
            "category", "specification", "fit_phase"
        ])["weight"].sum()

        np.testing.assert_allclose(
            totals, 1.0, atol=1e-10
        )

    def test_05_unexposed_donor_eligibility(self):

        donors = self.panel[
            self.panel["marketplace"].isin(self.markets)
            & self.panel["treatment_group"].eq("control")
        ]

        self.assertTrue(
            donors["direct_treatment"].eq(0).all()
        )

        self.assertTrue(
            donors["spillover_treatment"].eq(0).all()
        )

    def test_06_exposed_donor_rejected(self):

        invalid = self.panel.copy()

        mask = (
            invalid["category"].eq(self.category)
            & invalid["marketplace"].isin(self.markets)
            & invalid["treatment_group"].eq("control")
        )

        index = invalid.index[mask][0]

        invalid.loc[index, "spillover_treatment"] = 1

        with self.assertRaises(ValueError):

            build_market_trajectories(
                invalid, self.config, self.category
            )

    def test_07_incomplete_donor_coverage_rejected(self):

        mask = (
            self.panel["category"].eq(self.category)
            & self.panel["marketplace"].isin(self.markets)
            & self.panel["treatment_group"].eq("control")
        )

        invalid = self.panel.drop(
            self.panel.index[mask][0]
        )

        with self.assertRaises(ValueError):

            build_market_trajectories(
                invalid, self.config, self.category
            )

    def test_08_training_holdout_periods(self):

        self.assertTrue(
            self.summary["training_days"].eq(179).all()
        )

        self.assertTrue(
            self.summary["holdout_days"].eq(60).all()
        )

        self.assertTrue(
            self.summary["full_pre_days"].eq(239).all()
        )

        self.assertTrue(
            self.summary["post_days"].eq(126).all()
        )

    def test_09_holdout_leakage_protection(self):

        train = self.days <= 179

        modified_y = self.y.copy()

        modified_X = self.X.copy()

        modified_y[~train] *= 10

        modified_X[~train] *= 3

        for specification in SPECIFICATIONS:

            w1, f1, _ = fit_market_scm(
                self.y, self.X, train, specification
            )

            w2, f2, _ = fit_market_scm(
                modified_y, modified_X,
                train, specification
            )

            np.testing.assert_allclose(
                w1, w2, rtol=0, atol=1e-12
            )

            np.testing.assert_allclose(
                f1, f2, rtol=0, atol=1e-12
            )

    def test_10_post_treatment_leakage_protection(self):

        pre = self.days < 240

        modified_y = self.y.copy()

        modified_X = self.X.copy()

        modified_y[~pre] *= 100

        modified_X[~pre] *= 50

        for specification in SPECIFICATIONS:

            w1, f1, _ = fit_market_scm(
                self.y, self.X, pre, specification
            )

            w2, f2, _ = fit_market_scm(
                modified_y, modified_X,
                pre, specification
            )

            np.testing.assert_allclose(
                w1, w2, rtol=0, atol=1e-12
            )

            np.testing.assert_allclose(
                f1, f2, rtol=0, atol=1e-12
            )

    def test_11_raw_calibration_identity(self):

        raw = self.weights[
            self.weights["specification"].eq(
                "raw_marketplace_convex"
            )
        ]

        np.testing.assert_allclose(
            raw["level_calibration_factor"], 1
        )

    def test_12_calibrated_pretreatment_mean(self):

        pre = self.days < 240

        _, _, predicted = fit_market_scm(
            self.y,
            self.X,
            pre,
            "pre_period_level_calibrated"
        )

        np.testing.assert_allclose(
            predicted[pre].mean(),
            self.y[pre].mean(),
            rtol=1e-12
        )

    def test_13_full_series_and_mspe_reconstruction(self):

        for row in self.summary.itertuples():

            series = self.daily[
                self.daily["category"].eq(row.category)
                & self.daily["specification"].eq(row.specification)
            ]

            pre = series[series["day_number"].lt(240)]

            post = series[series["day_number"].ge(240)]

            np.testing.assert_allclose(
                series["revenue_gap"],
                series["treated_revenue"]
                - series["synthetic_revenue"]
            )

            np.testing.assert_allclose(
                np.mean(pre["revenue_gap"] ** 2),
                row.full_pre_mspe
            )

            np.testing.assert_allclose(
                post["revenue_gap"].mean(),
                row.mean_post_gap
            )

            np.testing.assert_allclose(
                post["revenue_gap"].sum(),
                row.total_post_gap
            )

    def test_14_holdout_error_reconstruction(self):

        for row in self.summary.itertuples():

            series, markets = build_market_trajectories(
                self.panel,
                self.config,
                row.category
            )

            weights = self.weights[
                self.weights["category"].eq(row.category)
                & self.weights["specification"].eq(row.specification)
                & self.weights["fit_phase"].eq("pre_holdout_training")
            ].set_index("donor_marketplace").loc[markets]

            X = series[markets].to_numpy()

            y = series["treated_revenue"].to_numpy()

            predicted = (
                X * weights["level_calibration_factor"].to_numpy()
            ) @ weights["weight"].to_numpy()

            holdout = (
                series["day_number"].between(180, 239)
                .to_numpy()
            )

            mspe = np.mean(
                (y[holdout] - predicted[holdout]) ** 2
            )

            np.testing.assert_allclose(
                mspe,
                row.holdout_mspe,
                rtol=1e-9,
                atol=1e-6
            )

    def test_15_stored_artifact_reproduction(self):

        folder = ROOT / "reports/scm_market_diagnostics"

        stored_summary = pd.read_csv(
            folder / "scm_market_model_summary.csv"
        )

        stored_daily = pd.read_csv(
            folder / "scm_market_counterfactual_series.csv"
        )

        stored_weights = pd.read_csv(
            folder / "scm_market_optimized_weights.csv"
        )

        pd.testing.assert_frame_equal(
            self.summary,
            stored_summary[self.summary.columns],
            check_exact=False,
            rtol=1e-9,
            atol=1e-6
        )

        pd.testing.assert_frame_equal(
            self.daily,
            stored_daily,
            check_exact=False,
            rtol=1e-9,
            atol=1e-6
        )

        pd.testing.assert_frame_equal(
            self.weights,
            stored_weights,
            check_exact=False,
            rtol=1e-9,
            atol=1e-6
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
