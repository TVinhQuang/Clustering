"""Gom điểm theo Thuật toán 1 và bất đẳng thức (2) của CLASSIX."""

from dataclasses import dataclass

import numpy as np

from .preprocessing import PreparedData, window_end


@dataclass(frozen=True)
class Groups:
    """Nhãn nhóm và chỉ số điểm khởi đầu đều theo thứ tự sau sắp xếp."""

    labels: np.ndarray
    starts: np.ndarray
    distance_count: int


def aggregate(data: PreparedData, R: float) -> Groups:
    """Gom data theo bán kính thực R, trả nhóm và số khoảng cách đã tính.

    Mỗi điểm chỉ được gán một lần. Khi R bằng 0 chỉ gom điểm trùng nhau.
    """
    if not np.isfinite(R) or R < 0:
        raise ValueError("R phải hữu hạn và không âm.")
    labels = np.full(len(data.points), -1, dtype=int)
    starts = []
    count = 0
    for i, point in enumerate(data.points):
        if labels[i] != -1:
            continue
        group = len(starts)
        starts.append(i)
        labels[i] = group

        # Sau stop, chênh lệch hình chiếu đã lớn hơn R. Bên trong
        # đoạn này vẫn phải xét khoảng cách Euclid ở đủ các chiều.
        stop = window_end(data.scores, i, R)
        candidates = np.flatnonzero(labels[i + 1:stop] == -1) + i + 1
        if candidates.size:
            distances = np.linalg.norm(data.points[candidates] - point, axis=1)
            labels[candidates[distances <= R]] = group
            count += candidates.size

    return Groups(labels, np.asarray(starts), count)
