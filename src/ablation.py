"""Thực nghiệm 03. Chỉ đổi đại diện khi xét cạnh giữa các nhóm."""

from dataclasses import dataclass
from time import perf_counter

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import pdist

from .aggregation import aggregate
from .outliers import handle_outliers
from .preprocessing import prepare_data


@dataclass
class Branch:
    """Kết quả một cách ghép, nhãn mẫu theo thứ tự của dữ liệu gốc."""

    centers: np.ndarray
    edges: set
    components: np.ndarray
    labels: np.ndarray
    reassigned: int
    representative_s: float
    merging_s: float
    outliers_s: float


@dataclass
class Trial:
    """Hai biến thể dùng chung nhóm, thứ tự mẫu, bán kính và ngưỡng ghép."""

    groups: np.ndarray
    starts: np.ndarray
    radius: float
    limit: float
    shared_s: float
    start: Branch
    centroid: Branch


def representatives(points, groups, starts, kind):
    """Trả điểm đại diện theo ID nhóm. Các hàng của points và groups phải tương ứng."""
    if kind == "start":
        return points[starts]
    if kind != "centroid":
        raise ValueError("Chọn start hoặc centroid.")
    sums = np.zeros((len(starts), points.shape[1]), dtype=float)
    np.add.at(sums, groups, points)
    return sums / np.bincount(groups)[:, None]


def components_from_edges(count, edges):
    """Trả nhãn thành phần liên thông, giữ cả các nhóm không có cạnh."""
    pairs = np.asarray(sorted(edges), dtype=int).reshape(-1, 2)
    graph = csr_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])),
                       shape=(count, count))
    return connected_components(graph, directed=False, return_labels=True)[1]


def merge_all_pairs(centers, limit):
    """Xét mọi cặp một lần, trả thành phần liên thông và toàn bộ cạnh đủ gần."""
    count = len(centers)
    # pdist và triu_indices dùng cùng thứ tự (0,1), (0,2), …, (1,2), …
    keep = pdist(centers, metric="euclidean") <= limit
    rows, cols = np.triu_indices(count, 1)
    i, j = rows[keep], cols[keep]
    edges = set(zip(i.tolist(), j.tolist()))
    return components_from_edges(count, edges), edges


def compare_representatives(X, params):
    """So hai đại diện trên X với cấu hình Distance của 01 hoặc 02.

    Gom đúng một lần. Tọa độ đại diện đã trừ trung bình chung. Mọi lần
    gán lại đều dùng điểm mở gốc, kể cả khi ghép theo trọng tâm.
    """
    if params["method"] != "distance":
        raise ValueError("Thực nghiệm 03 chỉ xét ghép Distance.")
    before = perf_counter()
    data = prepare_data(X, extent=params["extent"], pc1_sign=params["pc1_sign"])
    radius = params["radius"] * data.mext
    limit = params["scale"] * radius
    grouped = aggregate(data, radius)
    sizes = np.bincount(grouped.labels)
    start_points = data.points[grouped.starts]
    original = np.empty_like(grouped.labels)
    original[data.order] = grouped.labels
    shared = perf_counter() - before

    def run_branch(kind):
        """Tạo nhánh dùng điểm mở hoặc trọng tâm, trả liên kết, nhãn và thời gian từng bước."""
        begin = perf_counter()
        centers = representatives(data.points, grouped.labels, grouped.starts, kind)
        ready = perf_counter()
        components, edges = merge_all_pairs(centers, limit)
        linked = perf_counter()
        transfers = []
        final = handle_outliers(start_points, sizes, components,
                                params["min_pts"], params["outliers"], transfers)
        labels = final[original]
        done = perf_counter()
        return Branch(centers, edges, components, labels,
                      sum(int(sizes[i]) for i, _ in transfers),
                      ready - begin, linked - ready, done - linked)

    return Trial(original, data.order[grouped.starts], radius, limit, shared,
                 run_branch("start"), run_branch("centroid"))
