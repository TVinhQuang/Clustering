"""Tình huống tính tay ở docs/02_classix_by_hand.md và các ca biên."""

import unittest

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

from src.aggregation import aggregate
from src.preprocessing import prepare_data


POINTS = np.array([[0, 0], [0.4, 0], [0.6, 2], [0.6, -2], [1.2, 0], [5, 0]])


class PreparationTests(unittest.TestCase):
    def test_stable_projection_and_centering(self):
        X = POINTS[[5, 3, 0, 1, 4, 2]]
        original = X.copy()
        data = prepare_data(X)
        assert_array_equal(X, original)
        assert_allclose(data.mean, [1.3, 0])
        assert_allclose(data.direction, [1, 0], atol=1e-14)
        assert_array_equal(data.order, [2, 3, 1, 5, 4, 0])
        assert_allclose(data.scores, [-1.3, -0.9, -0.7, -0.7, -0.1, 3.7])
        assert_allclose(data.points, original[data.order] - [1.3, 0])
        self.assertAlmostEqual(data.mext, 0.7)

    def test_extent_uses_smallest_interval_covering_half_the_points(self):
        # Các trị tuyệt đối sau khi sắp xếp là 1, 2, 3, 6.
        self.assertAlmostEqual(prepare_data([[-3], [-2], [-1], [6]]).mext, 2)
        self.assertAlmostEqual(prepare_data([[-3], [-1], [0], [1], [3]]).mext, 1)

    def test_rotated_axis(self):
        data = prepare_data([[3, 6], [1, 2], [2, 4]])
        assert_allclose(data.direction, np.array([1, 2]) / np.sqrt(5))
        assert_allclose(data.scores, [-np.sqrt(5), 0, np.sqrt(5)], atol=1e-14)

    def test_rejects_invalid_matrices(self):
        for X in ([], [[]], [1, 2], [[np.nan]], [[np.inf]], [[1 + 2j]]):
            with self.subTest(X=X), self.assertRaises(ValueError):
                prepare_data(X)


class AggregationTests(unittest.TestCase):
    def test_skip_far_points_but_stop_at_projection_limit(self):
        groups = aggregate(prepare_data(POINTS), 1)
        assert_array_equal(groups.starts, [0, 2, 3, 4, 5])
        assert_array_equal(groups.labels, [0, 0, 1, 2, 3, 4])
        self.assertEqual(groups.distance_count, 6)

    def test_boundary_is_included_after_two_rejections(self):
        groups = aggregate(prepare_data(POINTS), 1.2)
        assert_array_equal(groups.labels, [0, 0, 1, 2, 0, 3])
        assert_array_equal(groups.starts, [0, 2, 3, 5])
        self.assertEqual(groups.distance_count, 5)

    def test_first_start_keeps_point_nearer_to_later_start(self):
        groups = aggregate(prepare_data([[0], [0.9], [1.1]]), 1)
        assert_array_equal(groups.labels, [0, 0, 1])

    def test_zero_extent_groups_only_duplicates(self):
        data = prepare_data([[-4], [0], [0], [0], [4]])
        self.assertEqual(data.mext, 0)
        assert_array_equal(aggregate(data, 0).labels, [0, 1, 1, 1, 2])
