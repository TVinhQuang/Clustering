"""Hồi quy quy ước trục, tính giải thích được và phép đo."""

import unittest

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from scipy.integrate import quad

from src import CLASSIX
from src.preprocessing import prepare_data
from src import merging


class OrientationTests(unittest.TestCase):
    def test_positive_first_projection_changes_greedy_start(self):
        X = [[3], [1.6], [0]]
        self.assertEqual(prepare_data(X).order[0], 2)
        data = prepare_data(X, pc1_sign="first_nonpositive")
        self.assertEqual(data.order[0], 0)
        self.assertLess(data.scores[0], 0)
        self.assertEqual(CLASSIX(pc1_sign="first_nonpositive").fit(X).start_indices_[0], 0)

    def test_negative_projection_stays_negative(self):
        data = prepare_data([[-2], [0], [2]], pc1_sign="first_nonpositive")
        assert_array_equal(data.scores, [-2, 0, 2])

    def test_zero_first_score_does_not_zero_the_axis(self):
        data = prepare_data([[0, 0], [-3, 0], [3, 0]], pc1_sign="first_nonpositive")
        assert_allclose(data.direction, [1, 0])
        assert_array_equal(data.scores, [-3, 0, 3])

    def test_invalid_sign(self):
        with self.assertRaises(ValueError):
            CLASSIX(pc1_sign="other").fit([[1]])


class ExplanationTests(unittest.TestCase):
    def test_spanning_forest_and_disconnected_path(self):
        # mext = 2, R = 1, ba điểm đầu nối thành chuỗi.
        model = CLASSIX(radius=0.5).fit([[0], [1.5], [3], [9.5]])
        assert_array_equal(model.group_sizes_, [1, 1, 1, 1])
        self.assertEqual(model.merge_edges_, [(0, 1), (1, 2)])
        self.assertEqual(model.group_path(2, 0), [2, 1, 0])
        self.assertEqual(model.group_path(0, 3), [])
        self.assertEqual(model.group_path(3, 3), [3])
        with self.assertRaises(IndexError):
            model.group_path(-1, 0)
        self.assertEqual(model.distance_counts_["merging"], 2)

    def test_reassignment_is_not_a_merge(self):
        model = CLASSIX(radius=0.1, min_pts=2, outliers="reassign").fit([[0], [0], [5]])
        assert_array_equal(model.group_sizes_, [2, 1])
        self.assertEqual(model.group_path(1, 0), [])
        self.assertEqual(model.reassignment_edges_, [(1, 0)])
        self.assertEqual(model.n_noise_, 0)
        self.assertEqual(model.n_small_points_, 1)
        self.assertEqual(model.distance_counts_["reassignment"], 1)
        model.outliers = "noise"
        model.fit([[0], [0], [5]])
        self.assertEqual(model.n_noise_, 1)
        self.assertEqual(model.distance_counts_["reassignment"], 0)
        self.assertEqual(model.reassignment_edges_, [])

    def test_density_path_counters_and_timing(self):
        model = CLASSIX(radius=1 / 0.75, method="density").fit([[0], [0.75], [1.5]])
        self.assertEqual(model.group_path(0, 1), [0, 1])
        self.assertEqual(model.distance_counts_, dict(aggregation=1, merging=1, reassignment=0))
        self.assertEqual(model.distance_count_, 1)
        self.assertEqual(model.n_ball_queries_, 2)
        self.assertEqual(set(model.timings_), {"preprocessing", "aggregation", "merging",
                                              "outliers", "finalization"})
        self.assertTrue(all(t >= 0 for t in model.timings_.values()))
        self.assertAlmostEqual(sum(model.timings_.values()), model.fit_time_, places=8)

    def test_volume_by_independent_cross_sections(self):
        # Tích phân diện tích lát cắt vuông góc với đoạn nối hai tâm.
        for d in [1, 2, 3, 4, 7, 13]:
            for u in [0., 0.25, 0.5, 0.75, 0.99, 1.0]:
                with self.subTest(d=d, u=u):
                    def section(t):
                        return (1 - t * t) ** ((d - 1) / 2)
                    ratio = quad(section, u, 1)[0] / quad(section, 0, 1)[0]
                    self.assertAlmostEqual(merging.intersection_fraction(4*u, 2, d),
                                           ratio, places=10)
