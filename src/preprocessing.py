"""Chuẩn bị dữ liệu theo mục 3.1 của bài báo CLASSIX."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PreparedData:
    """Hàng i trong points và scores ứng với hàng order[i] của dữ liệu gốc."""

    points: np.ndarray
    scores: np.ndarray
    order: np.ndarray
    mean: np.ndarray
    direction: np.ndarray
    mext: float


def as_matrix(X) -> np.ndarray:
    """Chuyển dữ liệu X gồm n mẫu, d đặc trưng thành ma trận thực hữu hạn."""
    if np.iscomplexobj(X):
        raise ValueError("X phải có giá trị thực.")
    values = np.asarray(X, dtype=float)
    if values.ndim != 2 or not values.size or not np.isfinite(values).all():
        raise ValueError("X phải là ma trận hai chiều không rỗng và hữu hạn.")
    return values


def prepare_data(X, extent: str = "projection", pc1_sign: str = "largest_loading") -> PreparedData:
    """Trả về dữ liệu X đã trừ trung bình, sắp theo PC1 và hệ số mext.

    Mỗi hàng là một mẫu. Giữ đủ d chiều trong points để đo khoảng cách.
    Khi hai hình chiếu bằng nhau, giữ thứ tự ban đầu của hai mẫu.
    extent chọn cách tính mext từ hình chiếu hoặc trung vị chuẩn Euclid.
    pc1_sign giữ hệ số lớn nhất theo trị tuyệt đối dương hoặc hướng
    trục sao cho hình chiếu của hàng đầu tiên không dương.
    """
    values = as_matrix(X)
    mean = values.mean(axis=0)
    centered = values - mean
    _, _, vt = np.linalg.svd(centered, full_matrices=False)
    direction = vt[0].copy()
    # Hai dấu của PC1 đều hợp lệ. Cố định dấu để tái lập thứ tự duyệt.
    if direction[np.argmax(np.abs(direction))] < 0:
        direction *= -1

    scores = centered @ direction
    if pc1_sign not in ("largest_loading", "first_nonpositive"):
        raise ValueError("pc1_sign phải là 'largest_loading' hoặc 'first_nonpositive'.")
    # Khi điểm đầu nằm trên siêu phẳng qua tâm, giữ dấu đã chọn ở trên.
    # Nhân với sign(0) sẽ làm mất toàn bộ hình chiếu.
    if pc1_sign == "first_nonpositive" and scores[0] > 0:
        direction *= -1
        scores *= -1
    order = np.argsort(scores, kind="stable")
    if extent == "projection":
        # Bán kính nhỏ nhất quanh 0 chứa ít nhất ceil(n/2) hình chiếu.
        k = (len(scores) - 1) // 2
        mext = float(np.partition(np.abs(scores), k)[k])
    elif extent == "median_norm":
        # Cách ước lượng thứ hai trong mục 3.1, trang 4.
        mext = float(np.median(np.linalg.norm(centered, axis=1)))
    else:
        raise ValueError("extent phải là 'projection' hoặc 'median_norm'.")
    return PreparedData(centered[order], scores[order], order, mean, direction, mext)


def window_end(scores: np.ndarray, i: int, limit: float) -> int:
    """Trả cận phải mở của đoạn có hình chiếu cách scores[i] tối đa limit."""
    upper = scores[i] + limit
    # Chỉ nới bước lọc để không loại sớm điểm biên do sai số làm tròn.
    margin = 8 * np.finfo(float).eps * (abs(scores[i]) + limit)
    return int(np.searchsorted(scores, upper + margin, side="right"))
