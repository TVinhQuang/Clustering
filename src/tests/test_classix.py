"""Kiểm tra giao diện công khai và thứ tự hàng của kết quả."""

import unittest

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

from src import CLASSIX


class ClassixTests(unittest.TestCase):
    def test_six_points_in_original_order(self):
        X = [[5, 0], [0.6, 2], [0.4, 0], [0, 0], [0.6, -2], [1.2, 0]]
        for R, starts, groups in (
            (1, [3, 1, 4, 5, 0], [4, 1, 0, 0, 2, 3]),
            (1.2, [3, 1, 4, 0], [3, 1, 0, 0, 2, 0]),
        ):
            with self.subTest(R=R):
                model = CLASSIX(radius=R / 0.7)
                labels = model.fit_predict(X)
                assert_array_equal(labels, [3, 1, 0, 0, 2, 0])
                assert_array_equal(model.group_labels_, groups)
                assert_array_equal(model.start_indices_, starts)
                self.assertAlmostEqual(model.radius_, R)
                self.assertEqual(model.n_clusters_, 4)

    def test_density_with_non_unit_extent(self):
        model = CLASSIX(radius=1 / 0.75, method="density")
        assert_array_equal(model.fit_predict([[0], [0.75], [1.5]]), [0, 0, 0])

    def test_median_norm_extent_uses_full_dimensions(self):
        X = [[0, 0], [0.4, 0], [0.6, 2], [0.6, -2], [1.2, 0], [5, 0]]
        # Hai độ dài giữa dãy sau khi sắp là 1,3 và sqrt(0,7² + 2²).
        for method in ("distance", "density"):
            with self.subTest(method=method):
                model = CLASSIX(radius=1 / 0.7, method=method, extent="median_norm")
                assert_array_equal(model.fit_predict(X), [0, 0, 0, 0, 0, 1])
                self.assertAlmostEqual(model.mext_, 1.7094810050208546)

    def test_predict_uses_nearest_start_after_merging(self):
        # Trung bình 14, mext = 2,5 nên R = 1.
        model = CLASSIX(radius=0.4).fit([[10], [11.5], [13.5], [21]])
        assert_array_equal(model.labels_, [0, 0, 1, 2])
        assert_array_equal(model.predict([[12.3], [14], [20]]), [0, 1, 2])

    def test_repeated_fit_resets_state_and_noise_is_not_a_cluster(self):
        model = CLASSIX(radius=0.1, min_pts=2, outliers="noise")
        assert_array_equal(model.fit_predict([[2], [2], [8]]), [0, 0, -1])
        self.assertEqual(model.n_clusters_, 1)
        assert_array_equal(model.fit_predict([[5]]), [-1])
        self.assertEqual(model.n_clusters_, 0)

    def test_constant_input_and_zero_extent(self):
        for method in ("distance", "density"):
            model = CLASSIX(method=method).fit([[1, 2]] * 5)
            assert_array_equal(model.labels_, [0] * 5)
            assert_allclose(model.radius_, 0)
            assert_array_equal(model.fit_predict([[-3], [0], [0], [0], [3]]),
                               [0, 1, 1, 1, 2])

    def test_invalid_parameters(self):
        for args in ({"radius": 0}, {"radius": np.inf}, {"radius": -1},
                     {"scale": 0.9}, {"scale": 2.1}, {"method": "bad"},
                     {"min_pts": -1}, {"min_pts": 1.5}, {"outliers": "bad"},
                     {"extent": "unknown"}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                CLASSIX(**args).fit([[1], [2]])

    def test_predict_requires_fitted_matching_features(self):
        model = CLASSIX()
        with self.assertRaises(RuntimeError):
            model.predict([[1]])
        model.fit([[1], [2]])
        with self.assertRaises(ValueError):
            model.predict([[1, 2]])
