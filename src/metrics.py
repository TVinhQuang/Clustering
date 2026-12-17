"""Đánh giá phân cụm trên toàn bộ mẫu, tính -1 như một nhãn dự đoán."""

import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import (
    adjusted_mutual_info_score,
    adjusted_rand_score,
    fowlkes_mallows_score,
    normalized_mutual_info_score,
    v_measure_score,
)
from sklearn.metrics.cluster import contingency_matrix


def evaluate(y_true, labels) -> dict:
    """Trả sáu độ đo cho hai dãy nhãn cùng chiều dài, kể cả các điểm nhiễu.

    ACC ghép một-một kể cả khi số cụm khác số lớp. Các mẫu trong
    cụm không ghép được vẫn nằm trong mẫu số.
    """
    y, pred = np.asarray(y_true), np.asarray(labels)
    if y.ndim != 1 or pred.shape != y.shape or not y.size:
        raise ValueError("Cần hai dãy nhãn một chiều cùng độ dài và không rỗng.")
    table = contingency_matrix(y, pred)
    rows, cols = linear_sum_assignment(table, maximize=True)
    return {
        "ACC": float(table[rows, cols].sum() / y.size),
        "NMI": normalized_mutual_info_score(y, pred, average_method="arithmetic"),
        "ARI": adjusted_rand_score(y, pred),
        "AMI": adjusted_mutual_info_score(y, pred, average_method="arithmetic"),
        "FMI": fowlkes_mallows_score(y, pred),
        "VM": v_measure_score(y, pred, beta=1.0),
    }


def relative_error(measured: float, published: float) -> float:
    """Sai lệch tương đối tuyệt đối theo %, không xác định khi mốc gốc bằng 0."""
    return 100 * abs(measured - published) / abs(published) if published else np.nan


def noise_metrics(y_true, labels) -> dict:
    """Ghép Hungarian chỉ trên dự đoán hợp lệ, chia cho tổng số mẫu kể cả nhiễu."""
    y, pred = np.asarray(y_true), np.asarray(labels)
    if not y.size or y.ndim != 1 or y.shape != pred.shape:
        raise ValueError("Cần hai dãy nhãn cùng độ dài và không rỗng.")
    valid = pred != -1
    hits = 0
    if valid.any():
        table = contingency_matrix(y[valid], pred[valid])
        hits = table[linear_sum_assignment(table, maximize=True)].sum()
    return dict(ACC_strict=float(hits / y.size), noise=int((~valid).sum()),
                noise_ratio=float((~valid).mean()), coverage=float(valid.mean()))
