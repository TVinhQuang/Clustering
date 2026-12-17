"""Test riêng thực nghiệm 02 và phần mở rộng dùng chung."""

import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose

from src import metrics, tracking
from src import experiment01


class NoiseTests(unittest.TestCase):
    def test_noise_cannot_claim_a_class(self):
        row = metrics.noise_metrics([0, 0, 1, 1], [-1, -1, 5, 5])
        self.assertEqual(row, dict(ACC_strict=0.5, noise=2, noise_ratio=0.5, coverage=0.5))

    def test_every_sample_is_noise(self):
        self.assertEqual(metrics.noise_metrics([0, 1], [-1, -1])["ACC_strict"], 0)

    def test_policy_only_changes_after_merging(self):
        r = experiment01.run_experiment()
        a = r.outliers.query("dataset=='Seeds' and method=='distance'").iloc[0]
        self.assertEqual(a.small_points, 175)
        self.assertAlmostEqual(a.coverage_noise, 35 / 210)
        self.assertAlmostEqual(a.ARI_reassign, 0.69518386945)
        self.assertTrue((r.scores.ACC_strict <= r.scores.ACC).all())


class ShapeTests(unittest.TestCase):
    def test_density_rule_is_explicit(self):
        from src import CLASSIX
        # Bán kính 1, hai quả cầu 1D cách 1,5. Một điểm ở phần giao.
        # Mật độ giao lớn hơn mật độ cầu nhỏ, thấp hơn mật độ vùng hợp.
        X = [[0]] * 7 + [[0.75], [1.5]]
        radius = 1 / 0.25
        standard = CLASSIX(radius=radius, method="density").fit(X)
        other = CLASSIX(radius=radius, method="density", density_rule="min_ball").fit(X)
        self.assertEqual(standard.n_clusters_, 2)
        self.assertEqual(other.n_clusters_, 1)
        assert_allclose(standard.group_labels_, other.group_labels_)

    def test_inputs_and_order(self):
        from src.shape import load_shape, features
        for name, n, k in (("Aggregation", 788, 7), ("Compound", 399, 6),
                           ("Flame", 240, 2), ("Jain", 373, 2),
                           ("Pathbased", 300, 3), ("Spiral", 312, 3)):
            x, y = load_shape(name)
            self.assertEqual(x.shape, (n, 2))
            self.assertEqual(len(np.unique(y)), k)
            assert_allclose(features(x, "density"), x)
            z = features(x, "dbscan")
            assert_allclose(z.std(axis=0, ddof=1), 1)
            assert_allclose(z.mean(axis=0), 0, atol=1e-12)
        assert_allclose(load_shape("Compound")[0][0], [26.75, 22.15])
        with self.assertRaises(ValueError):
            load_shape("../D31")

    def test_shape_benchmark(self):
        from src.experiment02 import run_experiment
        r = run_experiment()
        self.assertEqual(len(r.scores), 30)
        self.assertEqual(len(r.comparison), 72)
        self.assertEqual(len(r.diagnostics), 12)
        self.assertTrue((r.scores.fit_s > 0).all())
        assert_allclose(r.comparison.abs_error, abs(r.comparison.delta))
        self.assertEqual(r.comparison.author.notna().sum(), 48)
        self.assertTrue((r.diagnostics.ARI_vs_author == 1).all())
        self.assertTrue(r.comparison.same_at_2dp.all())
        # Thứ tự ID cụm có thể đổi thứ tự cộng số thực khi tính AMI.
        assert_allclose(r.comparison.self_author_abs_error.dropna(), 0, atol=1e-12)
        self.assertTrue((r.outliers.query("dataset == 'Compound'").ARI_gain < 0).all())
        assert_allclose(r.scores.coverage + r.scores.noise_ratio, 1)

    def test_logged_values_and_group(self):
        from src.experiment02 import run_experiment
        r = run_experiment()
        logged = tracking.scalar_values(r)
        row = r.scores.query("dataset=='Compound' and method=='dbscan'").iloc[0]
        self.assertEqual(logged["Compound/dbscan_sklearn/coverage"], row.coverage)
        self.assertEqual(r.config["experiment"], "experiment-02-shape-datasets")
        with patch.dict("os.environ", {"WANDB_MODE": "disabled"}):
            self.assertIsNone(tracking.log_results(r))
