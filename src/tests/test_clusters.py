"""Kiểm tra ghép nhóm và xử lý nhiễu với các cụm tính được bằng tay."""

import unittest

import numpy as np
from numpy.testing import assert_array_equal

from src.aggregation import aggregate
from src.merging import merge_groups
from src.outliers import handle_outliers
from src.preprocessing import prepare_data


def merge_at_unit_radius(X, method):
    """Trả nhãn của từng nhóm khởi đầu với R = 1."""
    data = prepare_data(X)
    groups = aggregate(data, 1)
    return merge_groups(data, groups.starts, 1, method, 1.5)


class MergeTests(unittest.TestCase):
    def test_transitive_distance_links_including_threshold(self):
        labels = merge_at_unit_radius([[0], [1.5], [3], [5]], "distance")
        assert_array_equal(labels, [0, 0, 0, 1])

    def test_close_starts_with_empty_overlap_stay_separate(self):
        assert_array_equal(merge_at_unit_radius([[0], [1.5]], "density"), [0, 1])

    def test_bridge_point_is_counted_in_both_balls(self):
        X = [[0], [0.75], [1.5]]
        assert_array_equal(merge_at_unit_radius(X, "density"), [0, 0])

    def test_intersection_and_union_have_equal_density(self):
        # Độ dài giao 0,5, độ dài hợp 3,5. Mật độ hai vùng đều bằng 2.
        X = [[0]] * 3 + [[0.75]] + [[1.5]] * 3
        assert_array_equal(merge_at_unit_radius(X, "density"), [0, 0])

    def test_overlap_volume_changes_with_dimension(self):
        X = np.array([[0]] * 4 + [[0.75]] + [[1.5]] * 3)
        assert_array_equal(merge_at_unit_radius(X, "density"), [0, 1])
        plane = np.column_stack([X, np.zeros(len(X))])
        assert_array_equal(merge_at_unit_radius(plane, "density"), [0, 0])

    def test_tangent_balls_have_no_positive_intersection_volume(self):
        assert_array_equal(merge_at_unit_radius([[0], [1], [2]], "density"), [0, 1])


class OutlierTests(unittest.TestCase):
    def setUp(self):
        self.starts = np.array([[0.], [4.], [6.], [10.]])
        self.sizes = np.array([4, 1, 1, 3])
        self.labels = np.array([0, 1, 1, 2])

    def test_counts_points_after_merging(self):
        labels = handle_outliers(self.starts, self.sizes, self.labels, 2, "noise")
        assert_array_equal(labels, [0, 1, 1, 2])

    def test_noise_label_and_compact_surviving_labels(self):
        labels = handle_outliers(self.starts, self.sizes, self.labels, 3, "noise")
        assert_array_equal(labels, [0, -1, -1, 1])
        assert_array_equal(self.labels, [0, 1, 1, 2])

    def test_reassigns_per_group_to_nearest_retained_start(self):
        labels = handle_outliers(self.starts, self.sizes, self.labels, 3, "reassign")
        assert_array_equal(labels, [0, 0, 1, 1])

    def test_no_large_cluster_remains(self):
        labels = handle_outliers(self.starts, self.sizes, self.labels, 5, "reassign")
        assert_array_equal(labels, [-1, -1, -1, -1])
