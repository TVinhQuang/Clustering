"""Xử lý cụm ít mẫu và tra cứu điểm bắt đầu gần nhất (mục 3.4–3.5)."""

import numpy as np
from typing import Optional
from scipy.spatial.distance import cdist


def nearest_starts(points: np.ndarray, starts: np.ndarray) -> np.ndarray:
    """Trả chỉ số trong starts gần từng hàng của points, ưu tiên chỉ số nhỏ.

    Đo lần lượt theo mẫu để không tạo ma trận khoảng cách giữa tất cả các cặp.
    """
    return np.array([cdist(row[None, :], starts, "sqeuclidean").argmin()
                     for row in points], dtype=int)


def handle_outliers(starts: np.ndarray, sizes: np.ndarray, labels: np.ndarray,
                    min_pts: int, policy: str, edges: Optional[list] = None) -> np.ndarray:
    """Trả nhãn mới theo nhóm dựa trên tổng số mẫu trong từng cụm.

    starts là tọa độ điểm đầu, sizes là số mẫu và labels là nhãn cụm
    của từng nhóm. Với cụm dưới min_pts, 'noise' gán -1 và 'reassign'
    chuyển từng nhóm sang cụm đủ lớn có điểm khởi đầu gần nhất.
    edges nhận các cặp nhóm nguồn và nhóm đích nếu thực hiện gán lại.
    """
    if policy not in ("noise", "reassign"):
        raise ValueError("outliers phải là 'noise' hoặc 'reassign'.")
    totals = np.bincount(labels, weights=sizes)
    keep = totals[labels] >= min_pts
    result = np.full(len(labels), -1, dtype=int)
    if not keep.any():
        return result
    result[keep] = np.unique(labels[keep], return_inverse=True)[1]
    if policy == "reassign" and not keep.all():
        nearest = nearest_starts(starts[~keep], starts[keep])
        result[~keep] = result[keep][nearest]
        if edges is not None:
            targets = np.flatnonzero(keep)[nearest]
            edges.extend(zip(np.flatnonzero(~keep).tolist(), targets.tolist()))
    return result
