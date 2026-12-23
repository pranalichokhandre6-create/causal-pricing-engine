"""Regression tests for cross-fitted ATE and category CATE."""

from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "dml"))

from dml_ate_cate_model import (
    aipw_score,
    estimate_ate_cate,
    load_data
)


class ATECATETests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.data = load_data()

        cls.folder = ROOT / "data" / "processed"

        cls.ate = pd.read_csv(
            cls.folder / "dml_ate_results.csv"
        )

        cls.cate = pd.read_csv(
            cls.folder / "dml_cate_results.csv"
        )

        cls.diag = pd.read_csv(
            cls.folder / "dml_ate_cate_diagnostics.csv"
        )

        cls.metrics = pd.read_csv(
            cls.folder / "dml_ate_cate_nuisance_metrics.csv"
        )

    def test_01_constant_known_effect(self):

        scores = aipw_score(
            [10, 17, 10, 17],
            [0, 1, 0, 1],
            [10, 10, 10, 10],
            [17, 17, 17, 17],
            [0.5, 0.5, 0.5, 0.5]
        )

        np.testing.assert_allclose(scores, 7)

    def test_02_known_heterogeneous_effect(self):

        scores = aipw_score(
            [10, 15, 20, 30],
            [0, 1, 0, 1],
            [10, 10, 20, 20],
            [15, 15, 30, 30],
            [0.5, 0.5, 0.5, 0.5]
        )

        np.testing.assert_allclose(
            scores, [5, 5, 10, 10]
        )

        self.assertAlmostEqual(scores.mean(), 7.5)

    def test_03_correct_outcomes_wrong_propensity(self):

        scores = aipw_score(
            [10, 17],
            [0, 1],
            [10, 10],
            [17, 17],
            [0.1, 0.9]
        )

        np.testing.assert_allclose(scores, 7)

    def test_04_correct_propensity_wrong_outcomes(self):

        scores = aipw_score(
            [10, 17],
            [0, 1],
            [3, 3],
            [5, 5],
            [0.5, 0.5]
        )

        self.assertAlmostEqual(scores.mean(), 7)

    def test_05_independent_score_calculation(self):

        e = self.diag["propensity_clipped"]

        t = self.diag["treatment"]

        y = self.diag["observed_outcome_change"]

        mu0 = self.diag["predicted_untreated_change"]

        mu1 = self.diag["predicted_treated_change"]

        expected = (
            mu1 - mu0
            + t * (y - mu1) / e
            - (1 - t) * (y - mu0) / (1 - e)
        )

        np.testing.assert_allclose(
            self.diag["aipw_score"],
            expected,
            rtol=1e-12,
            atol=1e-8
        )

    def test_06_propensity_clipping(self):

        scores = aipw_score(
            [10, 17],
            [0, 1],
            [10, 10],
            [17, 17],
            [1, 0]
        )

        np.testing.assert_allclose(scores, 7)

    def test_07_invalid_treatment_rejected(self):

        with self.assertRaises(ValueError):

            aipw_score(
                [10, 17],
                [0, 2],
                [10, 10],
                [17, 17],
                [0.5, 0.5]
            )

    def test_08_invalid_propensity_rejected(self):

        with self.assertRaises(ValueError):

            aipw_score(
                [10, 17],
                [0, 1],
                [10, 10],
                [17, 17],
                [0.5, 1.1]
            )

    def test_09_output_dimensions(self):

        self.assertEqual(len(self.ate), 2)
        self.assertEqual(len(self.cate), 10)
        self.assertEqual(len(self.diag), 200)
        self.assertEqual(len(self.metrics), 4)

    def test_10_unique_out_of_fold_predictions(self):

        self.assertFalse(
            self.diag.duplicated(
                ["product_id", "outcome"]
            ).any()
        )

        for outcome, group in self.diag.groupby("outcome"):

            self.assertEqual(group["product_id"].nunique(), 100)

            self.assertEqual(set(group["fold"]), {1, 2, 3, 4, 5})

            self.assertTrue(
                group.groupby("fold").size().eq(20).all()
            )

    def test_11_ate_reconstruction(self):

        for _, row in self.ate.iterrows():

            scores = self.diag.loc[
                self.diag["outcome"] == row["outcome"],
                "aipw_score"
            ]

            np.testing.assert_allclose(
                scores.mean(),
                row["estimated_effect"],
                rtol=1e-12,
                atol=1e-8
            )

    def test_12_cate_reconstruction(self):

        for _, row in self.cate.iterrows():

            mask = (
                self.diag["outcome"].eq(row["outcome"])
                & self.diag["category"].eq(row["category"])
            )

            scores = self.diag.loc[mask, "aipw_score"]

            self.assertEqual(len(scores), 20)

            np.testing.assert_allclose(
                scores.mean(),
                row["estimated_effect"],
                rtol=1e-12,
                atol=1e-8
            )

    def test_13_cate_aggregation_recovers_ate(self):

        for _, row in self.ate.iterrows():

            group = self.cate[
                self.cate["outcome"] == row["outcome"]
            ]

            expected = np.average(
                group["estimated_effect"],
                weights=group["total_products"]
            )

            np.testing.assert_allclose(
                expected,
                row["estimated_effect"],
                rtol=1e-12,
                atol=1e-8
            )

    def test_14_existing_att_nuisance_consistency(self):

        original = pd.read_csv(
            self.folder / "dml_att_diagnostics.csv"
        )

        joined = self.diag.merge(
            original,
            on=["product_id", "outcome"],
            suffixes=("_new", "_old"),
            validate="one_to_one"
        )

        self.assertEqual(len(joined), 200)

        for column in [
            "fold",
            "propensity_score",
            "predicted_untreated_change"
        ]:

            np.testing.assert_allclose(
                joined[f"{column}_new"],
                joined[f"{column}_old"],
                rtol=1e-12,
                atol=1e-8
            )

    def test_15_nuisance_metrics(self):

        self.assertTrue(
            self.metrics["out_of_fold_rmse"].ge(0).all()
        )

        self.assertTrue(
            self.metrics["out_of_fold_mae"].ge(0).all()
        )

        self.assertTrue(
            self.metrics["propensity_brier_score"]
            .between(0, 1).all()
        )

        self.assertTrue(
            self.metrics["propensity_roc_auc"]
            .between(0, 1).all()
        )

    def test_16_complete_reproducibility(self):

        regenerated = estimate_ate_cate(self.data)

        for filename, frame in regenerated.items():

            original = pd.read_csv(
                self.folder / filename
            )

            pd.testing.assert_frame_equal(
                original,
                frame,
                check_exact=False,
                rtol=1e-12,
                atol=1e-8
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)

