"""Đối chiếu vét cạn 240 bộ ngẫu nhiên × hai kiểu ghép, seed 1984."""

import math
import unittest

import numpy as np
from numpy.testing import assert_array_equal

from src.aggregation import aggregate
from src.merging import merge_groups
from src.preprocessing import prepare_data


def all_pairs_groups(distances, radius):
    """Gom tuần tự với ma trận khoảng cách đầy đủ, không cắt theo hình chiếu."""
    free = set(range(len(distances)))
    starts = []
    labels = np.full(len(distances), -1)
    while free:
        first = min(free)
        members = {j for j in free if distances[first, j] <= radius}
        labels[list(members)] = len(starts)
        free.difference_update(members)
        starts.append(first)
    return starts, labels


def connected_pairs(starts, distances, radius, d, method):
    """Duyệt mọi cặp nhóm và tính bao đóng bắc cầu độc lập với union-find."""
    k = len(starts)
    connected = np.eye(k, dtype=bool)
    for a, i in enumerate(starts):
        for b in range(a):
            j = starts[b]
            dist = distances[i, j]
            if method == "distance":
                edge = dist <= 1.5 * radius
            elif dist >= 2 * radius:
                edge = False
            else:
                u = dist / (2 * radius)
                if d == 1:
                    f = 1 - u
                elif d == 2:
                    f = 2 * (math.acos(u) - u * math.sqrt(1 - u**2)) / math.pi
                else:
                    f = (2 + u) * (1 - u)**2 / 2
                left, right = distances[i] <= radius, distances[j] <= radius
                edge = (left & right).sum() / f >= (left | right).sum() / (2 - f)
            connected[a, b] = connected[b, a] = edge
    for mid in range(k):
        connected |= connected[:, mid, None] & connected[mid, None, :]
    return connected


class ExhaustiveTests(unittest.TestCase):
    def test_480_partitions(self):
        rng = np.random.default_rng(1984)
        for d in (1, 2, 3):
            for trial in range(80):
                data = prepare_data(rng.normal(size=(rng.integers(2, 36), d)))
                p = data.points
                R = float(rng.uniform(0.04, 2.5))
                distances = np.linalg.norm(p[:, None, :] - p[None, :, :], axis=2)
                starts, groups = all_pairs_groups(distances, R)
                actual = aggregate(data, R)
                assert_array_equal(actual.labels, groups)
                assert_array_equal(actual.starts, starts)
                for method in ("distance", "density"):
                    with self.subTest(d=d, trial=trial, method=method):
                        expected = connected_pairs(starts, distances, R, d, method)
                        labels = merge_groups(data, actual.starts, R, method, 1.5)
                        assert_array_equal(expected, labels[:, None] == labels[None, :])
