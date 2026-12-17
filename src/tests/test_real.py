"""Mốc đối chiếu chỉ dùng để kiểm thử, không dùng khi phân cụm."""

import unittest
from pathlib import Path

import numpy as np
from numpy.testing import assert_allclose
from sklearn.metrics import adjusted_rand_score

from src import CLASSIX
from src.data import load_real, verify_data
from src.metrics import evaluate, relative_error
from src.experiment01 import parameters, run_experiment


class InputTests(unittest.TestCase):
    def test_shapes_labels_and_scaling(self):
        for name, shape in [("Iris", (150, 4)), ("Wine", (178, 13)), ("Seeds", (210, 7))]:
            X, y = load_real(name)
            self.assertEqual(X.shape, shape)
            self.assertEqual(len(np.unique(y)), 3)
            assert_allclose(X.mean(axis=0), 0, atol=1e-12)
            assert_allclose(X.std(axis=0), 1)
        with self.assertRaises(ValueError):
            load_real("../other")

    def test_hash_check(self):
        with self.assertRaises(ValueError):
            verify_data("Wine", Path(__file__))


class MetricTests(unittest.TestCase):
    def test_permuted_labels(self):
        scores = evaluate([0, 0, 1, 1], [8, 8, 3, 3])
        self.assertEqual(set(scores), {"ACC", "NMI", "ARI", "AMI", "FMI", "VM"})
        assert_allclose(list(scores.values()), 1)

    def test_noise_counts_as_a_label_even_for_matching(self):
        scores = evaluate([0, 0, 1, 1, 2, 2], [7, 7, -1, -1, 4, 4])
        self.assertEqual(scores["ACC"], 1)
        self.assertEqual(scores["ARI"], 1)
        self.assertEqual(evaluate([0, 0, 1, 1], [9, 9, 3, -1])["ACC"], 0.75)

    def test_all_noise_and_invalid_data(self):
        self.assertEqual(evaluate([1, 1, 2, 2], [-1]*4)["ACC"], 0.5)
        for a, b in [([], []), ([0], [0, 1]), ([0], [[1]])]:
            with self.assertRaises(ValueError):
                evaluate(a, b)

    def test_error_expressed_as_percent(self):
        self.assertAlmostEqual(relative_error(0.45, 0.5), 10)
        self.assertTrue(np.isnan(relative_error(0.1, 0)))


class Table2Tests(unittest.TestCase):
    def test_real_regression(self):
        expected = {"Iris": (0.56420417, 0.83398295), "Wine": (0.46867970, 0.79922196),
                    "Seeds": (0.69518387, 0.70588924)}
        for name, targets in expected.items():
            X, y = load_real(name)
            for method, target in zip(("distance", "density"), targets):
                with self.subTest(name=name, method=method):
                    labels = CLASSIX(**parameters(name, method)).fit_predict(X)
                    self.assertAlmostEqual(adjusted_rand_score(y, labels), target, places=7)

    def test_snapshot_matches_all_six_and_paper_coverage(self):
        result = run_experiment()
        self.assertEqual(len(result.scores), 15)
        self.assertEqual(len(result.comparison), 36)
        self.assertEqual(len(result.diagnostics), 6)
        assert_allclose(result.diagnostics["ARI_vs_author"], 1)
        self.assertEqual(set(result.comparison.metric), {"ARI", "AMI", "FMI", "VM"})
        self.assertEqual(len(result.comparison.drop_duplicates(["dataset","method","metric"])),36)
        baseline = result.scores.query("method == 'dbscan'")
        assert_allclose(baseline.ARI, [0.55175539, 0.43585317, 0.39882282], atol=1e-7)
        self.assertTrue((baseline.noise > 0).all())
        self.assertEqual(result.comparison.query(
            "dataset == 'Iris' and method == 'density' and metric == 'ARI'"
        ).paper.item(), 0.83)
