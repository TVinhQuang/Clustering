"""Kiểm thử Thí nghiệm 03 (ablation điểm đại diện) và Thí nghiệm 04 (Breast Cancer)."""

import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose

from src import experiment03, experiment04, tracking
from src.data import NEW_HASHES, load_breast_cancer, verify_data


class BreastCancerInputTests(unittest.TestCase):
    def test_shape_classes_and_zscore(self):
        X, y = load_breast_cancer()
        self.assertEqual(X.shape, (569, 30))
        vals, cnts = np.unique(y, return_counts=True)
        self.assertEqual(vals.tolist(), [0, 1])
        self.assertEqual(cnts.tolist(), [357, 212])
        assert_allclose(X.mean(axis=0), 0, atol=1e-12)
        assert_allclose(X.std(axis=0), 1)

    def test_sha256_verification_rejects_mismatch(self):
        with self.assertRaises(ValueError):
            verify_data("BreastCancer", Path(__file__), NEW_HASHES)


class Experiment03Tests(unittest.TestCase):
    def test_ablation_invariants_and_scale_one_behavior(self):
        res = experiment03.run_experiment()
        self.assertEqual(len(res.scores), 18)
        self.assertEqual(len(res.comparison), 9)
        self.assertEqual(len(res.scale_sweep), 198)
        self.assertEqual(len(res.outliers), 18)

        # Ở scale = 1.0, mọi cặp điểm khởi đầu đều cách nhau > R nên start không có cạnh ghép.
        at_one = res.scale_sweep.query("scale == 1.0")
        self.assertTrue((at_one.query("representative == 'start'")["spanning_edges"] == 0).all())
        self.assertTrue((at_one.query("representative == 'centroid'")["spanning_edges"] > 0).all())

        # Bất biến: start tái khớp điểm từ thực nghiệm 01 và 02.
        flame = res.comparison.query("dataset == 'Flame'").iloc[0]
        self.assertAlmostEqual(flame["ARI_start"], 0.869513387546, places=6)
        self.assertAlmostEqual(flame["ARI_centroid"], 0.0, places=6)

        vals = tracking.scalar_values(res)
        self.assertIn("Flame/ablation/ARI_delta", vals)
        with patch.dict("os.environ", {"WANDB_MODE": "disabled"}):
            self.assertIsNone(tracking.log_results(res))


class Experiment04Tests(unittest.TestCase):
    def test_unsupervised_selection_and_generalization(self):
        res = experiment04.run_experiment()
        self.assertTrue((res.grid_search["clusters"] >= 0).all())

        dist_row = res.scores.query("method == 'distance' and selection == 'unsupervised_balanced'").iloc[0]
        km_row = res.scores.query("method == 'kmeans'").iloc[0]
        dens_u = res.scores.query("method == 'density_union' and selection == 'unsupervised_balanced'").iloc[0]
        dens_m = res.scores.query("method == 'density_min_ball' and selection == 'unsupervised_balanced'").iloc[0]

        self.assertGreater(dist_row["ARI"], km_row["ARI"])
        self.assertEqual(dist_row["coverage"], 1.0)
        self.assertAlmostEqual(dens_u["ARI"], dens_m["ARI"], places=12)

        diag_d = res.diagnostics.query("method == 'density_union'").iloc[0]
        self.assertLess(diag_d["max_f"], 0.01)

        # Kiểm tra tổng quát hóa 80/20 không bị suy biến về 1 cụm.
        self.assertTrue((res.generalization["clusters"] == 2).all())
        self.assertTrue((res.generalization["ARI"] > 0.55).all())

        vals = tracking.scalar_values(res)
        self.assertIn("distance/unsupervised_balanced/ARI", vals)
        with patch.dict("os.environ", {"WANDB_MODE": "disabled"}):
            self.assertIsNone(tracking.log_results(res))
