"""Ghép nhóm theo khoảng cách hoặc mật độ (mục 3.3)."""

from dataclasses import dataclass, field
from typing import Optional

import numpy as np
from scipy.spatial import cKDTree
from scipy.special import betainc

from .preprocessing import PreparedData, window_end


@dataclass
class MergeTrace:
    """Các cạnh nối hai thành phần khác nhau và khối lượng công việc khi ghép."""

    edges: list = field(default_factory=list)
    distance_count: int = 0
    ball_queries: int = 0


def intersection_fraction(distance: float, R: float, d: int) -> float:
    """Tỷ lệ thể tích giao trên một quả cầu d chiều, hai tâm cách distance."""
    if distance >= 2 * R:
        return 0.0
    x = 1 - (distance / (2 * R)) ** 2
    # Tích phân lát cắt (d-1) chiều cho tham số (d+1)/2.
    return float(betainc((d + 1) / 2, 0.5, x))


def _dense_overlap(left: set, right: set, distance: float, R: float, d: int,
                   rule: str = "union") -> bool:
    """So mật độ phần giao với vùng hợp (4) hoặc với quả cầu thưa hơn."""
    if distance >= 2 * R:
        return False
    intersection = len(left & right)
    if intersection == 0:
        return False
    union = len(left) + len(right) - intersection

    # f = thể tích giao / thể tích một quả cầu. Khi đó thể tích hợp
    # tính theo cùng đơn vị là 2 - f. Nhân chéo để tránh chia số rất nhỏ.
    f = intersection_fraction(distance, R, d)
    if rule == "min_ball":
        # Hai quả cầu cùng thể tích V. Nhân hai vế với fV để tránh chia.
        return intersection >= f * min(len(left), len(right))
    return intersection * (2 - f) >= union * f * (1 - 8 * np.finfo(float).eps)


def group_centroids(points: np.ndarray, group_labels: np.ndarray, n_groups: int) -> np.ndarray:
    """Tính trọng tâm từng nhóm theo đúng thứ tự ID nhóm 0..n_groups-1."""
    counts = np.bincount(group_labels, minlength=n_groups)
    if np.any(counts == 0):
        raise ValueError("Mỗi nhóm phải chứa ít nhất một điểm.")
    centroids = np.zeros((n_groups, points.shape[1]), dtype=float)
    np.add.at(centroids, group_labels, points)
    return centroids / counts[:, None]


def merge_groups(data: PreparedData, starts: np.ndarray, R: float,
                 method: str, scale: float, trace: Optional[MergeTrace] = None,
                 density_rule: str = "union", *, representative: str = "start",
                 group_labels: Optional[np.ndarray] = None) -> np.ndarray:
    """Trả nhãn thành phần liên thông cho từng nhóm trong thứ tự starts.

    starts chứa chỉ số trên data đã sắp. Với 'distance', ngưỡng ghép
    là scale × R và representative chọn 'start' (điểm khởi đầu) hoặc
    'centroid' (trọng tâm nhóm, sắp lại theo hình chiếu PC1 để lọc đúng).
    Với 'density', xét các cặp có phần giao thể tích dương.
    Nếu truyền trace, ghi cạnh thực đã ghép và số cặp đo tường minh.
    """
    if density_rule not in ("union", "min_ball"):
        raise ValueError("density_rule phải là 'union' hoặc 'min_ball'.")
    if method not in ("distance", "density"):
        raise ValueError("method phải là 'distance' hoặc 'density'.")
    if representative not in ("start", "centroid"):
        raise ValueError("representative phải là 'start' hoặc 'centroid'.")
    if representative == "centroid" and method != "distance":
        raise ValueError("representative='centroid' chỉ áp dụng cho method='distance'.")
    if representative == "centroid" and group_labels is None:
        raise ValueError("Cần truyền group_labels khi representative='centroid'.")
    if not 1 <= scale <= 2:
        raise ValueError("scale phải thuộc [1, 2].")
    if representative == "start":
        points = data.points[starts]
        scores = data.scores[starts]
        order = None
    else:
        centroids = group_centroids(data.points, group_labels, len(starts))
        centroid_scores = centroids @ data.direction
        order = np.argsort(centroid_scores, kind="stable")
        points = centroids[order]
        scores = centroid_scores[order]
    parent = np.arange(len(starts))
    if R == 0 or len(starts) < 2:
        return parent

    def root(i):
        # Nén đường đi khi tìm đại diện của một thành phần liên thông.
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    limit = scale * R if method == "distance" else 2 * R
    if method == "density":
        # Đếm mọi mẫu trong quả cầu, kể cả mẫu đã được gán cho nhóm khác.
        tree = cKDTree(data.points)
        balls = [set(ids) for ids in tree.query_ball_point(points, R)]
        if trace is not None:
            trace.ball_queries += len(points)

    for i, point in enumerate(points):
        stop = window_end(scores, i, limit)
        if stop <= i + 1:
            continue
        distances = np.linalg.norm(points[i + 1:stop] - point, axis=1)
        if trace is not None:
            trace.distance_count += len(distances)
        orig_i = i if order is None else int(order[i])
        for offset in np.flatnonzero(distances <= limit):
            j = i + 1 + offset
            orig_j = j if order is None else int(order[j])
            a, b = root(orig_i), root(orig_j)
            if a == b:
                continue
            if method == "density" and not _dense_overlap(
                balls[orig_i], balls[orig_j], distances[offset], R, points.shape[1], density_rule
            ):
                continue
            parent[max(a, b)] = min(a, b)
            if trace is not None:
                trace.edges.append((orig_i, int(orig_j)))

    roots = [root(i) for i in range(len(starts))]
    return np.unique(roots, return_inverse=True)[1]
