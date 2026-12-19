"""Kết hợp các bước trong mục 3 của bài báo CLASSIX."""

from collections import deque
from numbers import Integral, Real
from time import perf_counter

import numpy as np

from .aggregation import aggregate
from .merging import MergeTrace, merge_groups
from .outliers import handle_outliers, nearest_starts
from .preprocessing import as_matrix, prepare_data


class CLASSIX:
    """Phân cụm bằng cách sắp xếp, gom điểm, ghép nhóm và xử lý nhiễu.

    radius là hệ số dương nhân với mext để được bán kính thực radius_.
    extent chọn 'projection' theo hình chiếu hoặc 'median_norm' theo
    trung vị khoảng cách của các mẫu đến trung bình dữ liệu.
    pc1_sign='first_nonpositive' định hướng theo mẫu đầu cho thực nghiệm.
    density_rule='union' theo công thức (4), 'min_ball' theo ngưỡng
    mật độ của quả cầu thưa hơn để đối chiếu với phiên bản 1.5.3.
    method nhận 'distance' hoặc 'density'. scale thuộc [1, 2] và chỉ
    điều chỉnh ngưỡng ghép theo khoảng cách. representative='centroid'
    chỉ thay đại diện lúc ghép Distance. Gán lại và predict vẫn dùng
    điểm mở như cấu hình mặc định 'start'. Các cụm nhỏ hơn min_pts
    được gán -1 ('noise') hoặc chuyển nhóm sang cụm lớn ('reassign').
    """

    def __init__(self, radius=0.5, *, method="distance", scale=1.5,
                 min_pts=1, outliers="noise", extent="projection",
                 pc1_sign="largest_loading", density_rule="union", representative="start"):
        """Lưu cấu hình gom, ghép và nhiễu. Kiểm tra điều kiện trên dữ liệu khi gọi fit."""
        self.radius = radius
        self.method = method
        self.scale = scale
        self.min_pts = min_pts
        self.outliers = outliers
        self.extent = extent
        self.pc1_sign = pc1_sign
        self.density_rule = density_rule
        self.representative = representative

    def fit(self, X):
        """Học từ ma trận X gồm n mẫu, d đặc trưng và trả về chính mô hình.

        labels_ và group_labels_ theo thứ tự hàng của X. start_indices_
        là chỉ số hàng gốc của điểm khởi đầu từng nhóm, theo thứ tự tạo.
        """
        start = perf_counter()
        if (not isinstance(self.radius, Real) or isinstance(self.radius, bool)
                or not np.isfinite(self.radius) or self.radius <= 0):
            raise ValueError("radius phải là số dương hữu hạn.")
        if (not isinstance(self.min_pts, Integral) or isinstance(self.min_pts, bool)
                or self.min_pts < 0):
            raise ValueError("min_pts phải là số nguyên không âm.")
        if not isinstance(self.scale, Real) or isinstance(self.scale, bool):
            raise ValueError("scale phải là số trong [1, 2].")

        data = prepare_data(X, extent=self.extent, pc1_sign=self.pc1_sign)
        R = float(self.radius) * data.mext
        prepared = perf_counter()
        groups = aggregate(data, R)
        sizes = np.bincount(groups.labels)
        starts = data.points[groups.starts]
        aggregated = perf_counter()
        trace = MergeTrace()
        merged = merge_groups(data, groups.starts, R, self.method, self.scale, trace,
                              density_rule=self.density_rule, representative=self.representative,
                              group_labels=groups.labels)
        linked = perf_counter()
        transfers = []
        final = handle_outliers(starts, sizes, merged, self.min_pts, self.outliers, transfers)
        handled = perf_counter()

        # order ánh xạ từ chỉ số đã sắp về chỉ số gốc.
        original_groups = np.empty_like(groups.labels)
        original_groups[data.order] = groups.labels
        self.group_labels_ = original_groups
        self.labels_ = final[original_groups]
        self.start_indices_ = data.order[groups.starts]
        self.group_sizes_ = sizes
        self.merge_edges_ = trace.edges
        self.reassignment_edges_ = transfers
        self.merged_labels_ = merged
        self.pc1_ = data.direction
        self.n_clusters_ = int(final.max()) + 1  # Nhãn -1 dành cho nhiễu.
        self.n_groups_ = len(starts)
        self.mext_ = data.mext
        self.radius_ = R
        self.distance_count_ = groups.distance_count
        self.n_noise_ = int(np.count_nonzero(self.labels_ == -1))
        self.n_small_points_ = self.n_noise_ + sum(int(sizes[i]) for i, _ in transfers)
        self.n_ball_queries_ = trace.ball_queries
        self.distance_counts_ = {
            "aggregation": groups.distance_count,
            "merging": trace.distance_count,
            "reassignment": len(transfers) * (len(starts) - len(transfers)),
        }
        self._mean = data.mean
        self._starts = starts
        self._start_labels = final
        end = perf_counter()
        self.timings_ = {
            "preprocessing": prepared - start, "aggregation": aggregated - prepared,
            "merging": linked - aggregated, "outliers": handled - linked,
            "finalization": end - handled,
        }
        self.fit_time_ = end - start
        return self

    def group_path(self, source: int, target: int) -> list:
        """Trả một đường ghép giữa hai ID nhóm trước xử lý nhiễu, hoặc [].

        Chỉ duyệt các cạnh đã nối thành phần, không tính các lượt gán lại.
        """
        if not hasattr(self, "merge_edges_"):
            raise RuntimeError("Cần gọi fit trước group_path.")
        for group in (source, target):
            if not isinstance(group, Integral) or not 0 <= group < self.n_groups_:
                raise IndexError("ID nhóm nằm ngoài phạm vi.")
        neighbours = [[] for _ in range(self.n_groups_)]
        for i, j in self.merge_edges_:
            neighbours[i].append(j)
            neighbours[j].append(i)
        queue = deque([source])
        previous = {source: None}
        while queue:
            node = queue.popleft()
            if node == target:
                path = []
                while node is not None:
                    path.append(node)
                    node = previous[node]
                return path[::-1]
            for child in neighbours[node]:
                if child not in previous:
                    previous[child] = node
                    queue.append(child)
        return []

    def fit_predict(self, X) -> np.ndarray:
        """Học từ X và trả nhãn cụm cho từng hàng theo đúng thứ tự đầu vào."""
        return self.fit(X).labels_

    def predict(self, X) -> np.ndarray:
        """Gán mỗi mẫu mới trong X vào cụm của điểm khởi đầu gần nhất."""
        if not hasattr(self, "_starts"):
            raise RuntimeError("Cần gọi fit trước predict.")
        values = as_matrix(X)
        if values.shape[1] != len(self._mean):
            raise ValueError("Số đặc trưng phải giống dữ liệu dùng khi fit.")
        nearest = nearest_starts(values - self._mean, self._starts)
        return self._start_labels[nearest]
