from pathlib import Path
import sys
import unittest
import tempfile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from dml import dml_balance_overlap_diagnostics as md


class BalanceOverlapTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.data = md.load_data()

        cls.results = md.analyse(cls.data)

        cls.summary = cls.results[
            "dml_balance_method_summary.csv"
        ]

        cls.balance = cls.results[
            "dml_balance_by_covariate.csv"
        ]

        cls.weights = cls.results[
            "dml_balance_control_weights.csv"
        ]

        cls.contrasts = cls.results[
            "dml_weighted_change_sensitivity.csv"
        ]

        cls.membership = cls.results[
            "dml_att_support_membership.csv"
        ]

    def test_01_normalization(self):

        np.testing.assert_allclose(
            md.normalize([1, 2, 3]),
            [1/6, 2/6, 3/6]
        )

    def test_02_negative_weights_rejected(self):

        with self.assertRaises(ValueError):
            md.normalize([1, -1, 2])

    def test_03_zero_weights_rejected(self):

        with self.assertRaises(ValueError):
            md.normalize([0, 0, 0])

    def test_04_nonfinite_weights_rejected(self):

        with self.assertRaises(ValueError):
            md.normalize([1, np.nan])

    def test_05_uniform_weight_ess(self):

        self.assertAlmostEqual(
            md.effective_sample_size(np.ones(80)),
            80
        )

    def test_06_concentrated_weight_ess(self):

        self.assertAlmostEqual(
            md.effective_sample_size([1, 0, 0]),
            1
        )

    def test_07_dataset_structure(self):

        self.assertEqual(len(self.data), 100)

        self.assertEqual(
            self.data["treatment"].eq(1).sum(), 20
        )

        self.assertEqual(
            self.data["treatment"].eq(0).sum(), 80
        )

    def test_08_common_support_membership(self):

        support = self.membership[
            self.membership["within_att_common_support"]
        ]

        self.assertEqual(len(support), 73)

        self.assertEqual(
            support["treatment"].eq(1).sum(), 16
        )

        self.assertEqual(
            support["treatment"].eq(0).sum(), 57
        )

    def test_09_output_inventory(self):

        self.assertEqual(len(self.results), 5)

        self.assertEqual(len(self.summary), 8)
        self.assertEqual(len(self.balance), 80)
        self.assertEqual(len(self.weights), 548)
        self.assertEqual(len(self.contrasts), 16)
        self.assertEqual(len(self.membership), 100)

    def test_10_method_success(self):

        self.assertTrue(
            self.summary["status"].eq("success").all()
        )

    def test_11_weight_normalization(self):

        totals = self.weights.groupby(
            ["sample", "method"]
        )["normalized_control_weight"].sum()

        np.testing.assert_allclose(
            totals, 1.0, atol=1e-10
        )

        self.assertTrue(
            self.weights[
                "normalized_control_weight"
            ].ge(0).all()
        )

    def test_12_ess_reconstruction(self):

        for key, group in self.weights.groupby(
            ["sample", "method"]
        ):

            sample, method = key

            expected = self.summary[
                self.summary["sample"].eq(sample)
                & self.summary["method"].eq(method)
            ]["effective_control_sample_size"].iloc[0]

            w = group["normalized_control_weight"].to_numpy()

            independent = w.sum() ** 2 / np.sum(w ** 2)

            np.testing.assert_allclose(
                independent, expected
            )

    def test_13_existing_att_ess(self):

        original = pd.read_csv(
            ROOT / "data/processed/dml_att_results.csv"
        )

        current = self.summary[
            self.summary["sample"].eq("full_sample")
            & self.summary["method"].eq("att_propensity_odds")
        ]["effective_control_sample_size"].iloc[0]

        np.testing.assert_allclose(
            original["effective_control_sample_size"],
            current,
            rtol=1e-9,
            atol=1e-6
        )

    def test_14_continuous_balance_target(self):

        selected = self.balance[
            self.balance["method"].eq(
                "minimum_dispersion_balance"
            )
            & self.balance["covariate"].isin(md.FEATURES)
        ]

        self.assertEqual(len(selected), 10)

        self.assertTrue(
            selected["absolute_smd"]
            .le(md.BALANCE_TARGET + 1e-6).all()
        )

    def test_15_exact_category_balance(self):

        selected = self.balance[
            self.balance["method"].eq(
                "minimum_dispersion_balance"
            )
            & self.balance["covariate"].str.startswith(
                "category:"
            )
        ]

        self.assertEqual(len(selected), 10)

        self.assertTrue(
            selected["absolute_smd"].le(1e-6).all()
        )

    def test_16_independent_smd_reconstruction(self):

        data = self.data

        treated_full = data[data["treatment"].eq(1)]
        controls_full = data[data["treatment"].eq(0)]

        for row in self.balance.itertuples():

            sample = data

            if row.sample == "att_common_support":

                lower, upper = md.common_support(data)

                sample = data[
                    data["propensity_score"].between(lower, upper)
                ]

            treated = sample[sample["treatment"].eq(1)]

            w = self.weights[
                self.weights["sample"].eq(row.sample)
                & self.weights["method"].eq(row.method)
            ]

            controls = sample[
                sample["treatment"].eq(0)
            ].merge(
                w, on="product_id", validate="one_to_one"
            )

            def values(frame):

                if row.covariate.startswith("category:"):

                    category = row.covariate.split(":", 1)[1]

                    return frame["category"].eq(
                        category
                    ).astype(float)

                return frame[row.covariate]

            scale = np.sqrt(
                (
                    values(treated_full).var(ddof=1)
                    + values(controls_full).var(ddof=1)
                ) / 2
            )

            independent = (
                values(treated).mean()
                - np.average(
                    values(controls),
                    weights=controls[
                        "normalized_control_weight"
                    ]
                )
            ) / scale

            np.testing.assert_allclose(
                independent,
                row.smd,
                atol=1e-9
            )

    def test_17_no_outcome_information_in_weights(self):

        changed = self.data.copy()

        for outcome in md.OUTCOMES:

            changed[outcome] = (
                -changed[outcome] + 1000
            )

        result = md.analyse(changed)

        for name in [
            "dml_balance_control_weights.csv",
            "dml_balance_by_covariate.csv",
            "dml_balance_method_summary.csv"
        ]:

            pd.testing.assert_frame_equal(
                result[name],
                self.results[name]
            )

    def test_18_weighted_contrast_reconstruction(self):

        for row in self.contrasts.itertuples():

            self.assertAlmostEqual(
                row.treated_mean_change
                - row.weighted_control_mean_change,
                row.weighted_change_contrast,
                places=7
            )

        self.assertTrue(
            self.contrasts["interpretation"].eq(
                "exploratory_weighted_change_contrast"
            ).all()
        )

    def test_19_distinct_estimands(self):

        sizes = self.summary.groupby(
            "sample"
        )["treated_n"].first()

        self.assertEqual(sizes["full_sample"], 20)

        self.assertEqual(
            sizes["att_common_support"], 16
        )

    def test_20_infeasible_balance_reported(self):

        treated = pd.DataFrame({
            feature: [100.0]
            for feature in md.FEATURES
        })

        controls = pd.DataFrame({
            feature: [0.0, 1.0, 2.0]
            for feature in md.FEATURES
        })

        treated["category"] = "A"
        controls["category"] = "A"

        weights, status = md.balance_weights(
            treated,
            controls,
            np.ones(len(md.FEATURES) + 1),
            ["A"]
        )

        self.assertIsNone(weights)
        self.assertEqual(status, "infeasible")

    def test_21_output_reproducibility(self):

        original = md.OUTPUT

        try:

            with tempfile.TemporaryDirectory() as tmp:

                md.OUTPUT = Path(tmp)

                md.main()

                for file in original.glob("*.csv"):

                    regenerated = md.OUTPUT / file.name

                    pd.testing.assert_frame_equal(
                        pd.read_csv(file),
                        pd.read_csv(regenerated),
                        check_exact=False,
                        rtol=1e-9,
                        atol=1e-9
                    )

        finally:

            md.OUTPUT = original


if __name__ == "__main__":

    unittest.main(verbosity=2)
