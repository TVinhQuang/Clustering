"""Kiểm thử đại diện trọng tâm (representative='centroid') và đối chiếu vét cạn."""

import unittest

import numpy as np
from numpy.testing import assert_array_equal

from src import CLASSIX
from src.aggregation import aggregate
from src.merging import group_centroids, merge_groups
from src.preprocessing import prepare_data


def _brute_force_centroid_connected(points, group_labels, n_groups, limit):
    """Tính bao đóng bắc cầu trên mọi cặp trọng tâm mà không lọc theo PC1."""
    centroids = group_centroids(points, group_labels, n_groups)
    connected = np.eye(n_groups, dtype=bool)
    for i in range(n_groups):
        for j in range(i):
            if np.linalg.norm(centroids[i] - centroids[j]) <= limit:
                connected[i, j] = connected[j, i] = True
    for mid in range(n_groups):
        connected |= connected[:, mid, None] & connected[mid, None, :]
    return connected


class CentroidAblationTests(unittest.TestCase):
    def test_start_and_centroid_diverge_both_directions_with_identical_groups(self):
        # Ca 1: Điểm khởi đầu cách nhau 1.4 <= 1.5 (ghép), trọng tâm cách 2.08 > 1.5 (tách).
        X_split = [[0.0]] * 4 + [[0.2], [1.4]] + [[2.3]] * 4
        # Đặt mext thủ công qua extent='projection' hoặc kiểm tra ở mức merge_groups với R=1.
        data = prepare_data(X_split)
        groups = aggregate(data, 1.0)
        self.assertEqual(len(groups.starts), 2)
        assert_array_equal(merge_groups(data, groups.starts, 1.0, "distance", 1.5,
                                        representative="start", group_labels=groups.labels),
                           [0, 0])
        assert_array_equal(merge_groups(data, groups.starts, 1.0, "distance", 1.5,
                                        representative="centroid", group_labels=groups.labels),
                           [0, 1])

        # Ca 2: Điểm khởi đầu cách nhau 1.6 > 1.5 (tách), trọng tâm cách 0.85 <= 1.5 (ghép).
        X_join = [[0.0], [0.9], [0.95], [0.95], [0.95], [1.6], [1.6], [1.6]]
        data_j = prepare_data(X_join)
        groups_j = aggregate(data_j, 1.0)
        self.assertEqual(len(groups_j.starts), 2)
        assert_array_equal(merge_groups(data_j, groups_j.starts, 1.0, "distance", 1.5,
                                        representative="start", group_labels=groups_j.labels),
                           [0, 1])
        assert_array_equal(merge_groups(data_j, groups_j.starts, 1.0, "distance", 1.5,
                                        representative="centroid", group_labels=groups_j.labels),
                           [0, 0])

    def test_non_monotonic_centroid_pc1_order_in_2d(self):
        # Đảm bảo PC1 là trục hoành. Nhóm 0 mở tại x=0 nhưng kéo trọng tâm tới x=0.95/2 > 0.2.
        # Nhóm 1 mở tại (0.2, 2.0) có trọng tâm x=0.2 < trọng tâm nhóm 0.
        X = np.array([
            [-10.0, 0.0],
            [0.0, 0.0],
            [0.95, 0.0],
            [0.95, 0.0],
            [0.95, 0.0],
            [0.2, 2.0],
            [10.0, 0.0],
        ])
        data = prepare_data(X)
        groups = aggregate(data, 1.0)
        centroids = group_centroids(data.points, groups.labels, len(groups.starts))
        scores = centroids @ data.direction
        # Xác nhận thứ tự hình chiếu trọng tâm bị đảo ngược so với thứ tự nhóm ban đầu.
        self.assertFalse(np.all(np.diff(scores) >= 0))
        merged = merge_groups(data, groups.starts, 1.0, "distance", 1.5,
                              representative="centroid", group_labels=groups.labels)
        expected = _brute_force_centroid_connected(data.points, groups.labels, len(groups.starts), 1.5)
        assert_array_equal(expected, merged[:, None] == merged[None, :])

    def test_classix_preserves_initial_groups_and_validates_representative(self):
        X = np.array([[0.0, 0.0], [0.9, 0.0], [0.95, 0.0], [1.6, 0.0], [1.6, 0.0], [5.0, 0.0]])
        m_start = CLASSIX(radius=0.5, method="distance", representative="start").fit(X)
        m_cent = CLASSIX(radius=0.5, method="distance", representative="centroid").fit(X)
        assert_array_equal(m_start.group_labels_, m_cent.group_labels_)
        assert_array_equal(m_start.start_indices_, m_cent.start_indices_)
        self.assertEqual(m_start.n_groups_, m_cent.n_groups_)

        with self.assertRaises(ValueError):
            CLASSIX(method="distance", representative="median").fit(X)
        with self.assertRaises(ValueError):
            CLASSIX(method="density", representative="centroid").fit(X)

    def test_exhaustive_centroid_merging_matches_all_pairs(self):
        rng = np.random.default_rng(2026)
        for d in (1, 2, 3):
            for trial in range(80):
                X = rng.normal(size=(int(rng.integers(3, 36)), d))
                data = prepare_data(X)
                R = float(rng.uniform(0.05, 2.2))
                scale = float(rng.uniform(1.0, 2.0))
                groups = aggregate(data, R)
                with self.subTest(d=d, trial=trial):
                    labels = merge_groups(
                        data, groups.starts, R, "distance", scale,
                        representative="centroid", group_labels=groups.labels,
                    )
                    expected = _brute_force_centroid_connected(
                        data.points, groups.labels, len(groups.starts), scale * R
                    )
                    assert_array_equal(expected, labels[:, None] == labels[None, :])
