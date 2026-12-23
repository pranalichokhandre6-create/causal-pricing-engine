"""Regression tests for direct DoWhy causal assessment."""

from pathlib import Path
import sys
import unittest

import numpy as np
import pandas as pd
import networkx as nx
import statsmodels.api as sm

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from causal_analysis.direct_dowhy_analysis import (
    load_data,
    prepare_direct_data,
    build_graph,
    identify_and_estimate
)


def parse_graph(text):

    graph = nx.DiGraph()

    body = text.split("{", 1)[1].rsplit("}", 1)[0]

    for edge in body.split(";"):

        if "->" in edge:

            source, target = edge.split("->")

            graph.add_edge(
                source.strip(), target.strip()
            )

    return graph


class DirectDoWhyTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.products = load_data()

        cls.folder = (
            ROOT / "reports/direct_dowhy_diagnostics"
        )

        cls.results = pd.read_csv(
            cls.folder / "direct_dowhy_identification.csv"
        )

        cls.graph = parse_graph(
            (cls.folder / "direct_assumed_dag.dot")
            .read_text(encoding="utf-8")
        )

        cls.latent_graph = parse_graph(
            (cls.folder / "direct_latent_dag.dot")
            .read_text(encoding="utf-8")
        )

    def test_01_dataset_size(self):

        self.assertEqual(len(self.products), 100)

        self.assertEqual(
            self.products["treatment"].sum(), 20
        )

    def test_02_output_coverage(self):

        self.assertEqual(len(self.results), 2)

        self.assertEqual(
            set(self.results["outcome"]),
            {"revenue_change", "units_sold_change"}
        )

        self.assertTrue(
            self.results["marketplace"]
            .eq("Flipkart").all()
        )

    def test_03_graph_is_acyclic(self):

        self.assertTrue(
            nx.is_directed_acyclic_graph(self.graph)
        )

    def test_04_treatment_outcome_edge(self):

        self.assertTrue(
            self.graph.has_edge("assigned", "change")
        )

    def test_05_baseline_confounders(self):

        for column in ["base_price", "base_demand"]:

            self.assertTrue(
                self.graph.has_edge(column, "assigned")
            )

            self.assertTrue(
                self.graph.has_edge(column, "change")
            )

    def test_06_valid_adjustment_set(self):

        for _, row in self.results.iterrows():

            data, covariates, _ = prepare_direct_data(
                self.products, row["outcome"]
            )

            adjustment = set(
                row["adjustment_set"].split(", ")
            )

            self.assertTrue(
                set(covariates).issubset(adjustment)
            )

            self.assertTrue(
                adjustment.issubset(data.columns)
            )

            self.assertNotIn("assigned", adjustment)
            self.assertNotIn("change", adjustment)

    def test_07_identification_under_assumed_graph(self):

        self.assertTrue(
            self.results[
                "identified_under_specified_graph"
            ].eq(True).all()
        )

    def test_08_ate_target_requested(self):

        self.assertTrue(
            self.results["target_units_requested"]
            .eq("ate").all()
        )

    def test_09_independent_regression_reconstruction(self):

        for _, row in self.results.iterrows():

            data, _, _ = prepare_direct_data(
                self.products, row["outcome"]
            )

            adjustment = row["adjustment_set"].split(", ")

            X = sm.add_constant(
                data[["assigned"] + adjustment],
                has_constant="add"
            )

            model = sm.OLS(
                data["change"], X
            ).fit()

            np.testing.assert_allclose(
                model.params["assigned"],
                row["dowhy_estimated_effect"],
                rtol=1e-8,
                atol=1e-6
            )

    def test_10_refutation_output_integrity(self):

        self.assertTrue(
            self.results["refutation_simulations"]
            .eq(30).all()
        )

        expected = (
            self.results["dowhy_estimated_effect"]
            - self.results["random_common_cause_effect"]
        ).abs()

        np.testing.assert_allclose(
            expected,
            self.results["random_common_cause_difference"],
            rtol=1e-8,
            atol=1e-6
        )

    def test_11_latent_graph_assessment(self):

        self.assertTrue(
            nx.is_directed_acyclic_graph(
                self.latent_graph
            )
        )

        self.assertTrue(
            self.latent_graph.has_edge(
                "latent_common_cause", "assigned"
            )
        )

        self.assertTrue(
            self.latent_graph.has_edge(
                "latent_common_cause", "change"
            )
        )

        self.assertTrue(
            self.results["latent_backdoor_identified"]
            .eq(False).all()
        )

        self.assertEqual(
            set(self.latent_graph.edges)
            - set(self.graph.edges),
            {
                ("latent_common_cause", "assigned"),
                ("latent_common_cause", "change")
            }
        )

    def test_12_dag_image_integrity(self):

        path = self.folder / "direct_assumed_dag.png"

        with Image.open(path) as image:

            self.assertEqual(image.format, "PNG")

            self.assertGreater(image.width, 0)

            self.assertGreater(image.height, 0)

            image.verify()

    def test_13_complete_model_reproducibility(self):

        for _, row in self.results.iterrows():

            result, _, _, _ = identify_and_estimate(
                self.products,
                row["outcome"]
            )

            for column in [
                "dowhy_estimated_effect",
                "independent_ols_effect",
                "random_common_cause_effect"
            ]:

                np.testing.assert_allclose(
                    row[column],
                    result[column],
                    rtol=1e-8,
                    atol=1e-6
                )


if __name__ == "__main__":

    unittest.main(verbosity=2)

