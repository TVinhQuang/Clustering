"""Tìm kiếm nội tại. Chỉ posthoc nhận nhãn sau khi đã khóa."""
from dataclasses import dataclass
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist, squareform
from sklearn.cluster import DBSCAN
from sklearn.metrics import (adjusted_rand_score, calinski_harabasz_score,
                             davies_bouldin_score, silhouette_score)

from . import CLASSIX
from .config04 import COVERAGE, grids


def internal(x, labels, distances=None):
    """Đánh giá hình học trên tập được phủ. Giữ số đo cả khi loại vì ngưỡng."""
    x, labels = np.asarray(x), np.asarray(labels)
    if (x.ndim != 2 or not x.size or labels.shape != (len(x),)
            or not np.isfinite(x).all() or not np.isfinite(labels).all()):
        raise ValueError("Cần ma trận hữu hạn và một nhãn cho mỗi mẫu.")
    keep = labels != -1
    z = labels[keep]
    counts = np.unique(z, return_counts=True)[1]
    k, n = len(counts), len(z)
    c = n / len(x)
    s = db = ch = objective = np.nan
    if 2 <= k < n:
        d = squareform(pdist(x)) if distances is None else distances
        s = silhouette_score(d[np.ix_(keep, keep)], z, metric="precomputed")
        db = davies_bouldin_score(x[keep], z)
        ch = calinski_harabasz_score(x[keep], z)
    if not n:
        reason = "all_noise"
    elif k == 1:
        reason = "single_cluster"
    elif k >= n or k > np.sqrt(n):
        reason = "fragmented"
    elif c < COVERAGE:
        reason = "low_coverage"
    elif not np.isfinite(s):
        reason = "undefined"
    else:
        reason = "valid"
        objective = c*(s+1)-1
    return dict(n_internal=n, clusters=k, noise=len(x)-n, coverage=c,
                noise_ratio=(len(x)-n)/len(x), smallest=int(min(counts, default=0)),
                largest=int(max(counts, default=0)), silhouette=s, DB=db, CH=ch,
                reason=reason, objective=objective)


def select(table):
    """Chọn mã có J hữu hạn lớn nhất, phá hòa theo độ phủ rồi thứ tự quét."""
    valid = table.loc[np.isfinite(table.objective)].copy()
    if valid.empty:
        raise ValueError("Không có cấu hình hợp lệ, dừng trước khi đọc nhãn.")
    valid["priority"] = valid.objective.round(12)
    return int(valid.sort_values(["priority", "coverage", "candidate"],
                                 ascending=[False, False, True]).candidate.iloc[0])


@dataclass
class Search:
    table: pd.DataFrame
    params: list
    labels: list
    selected: dict
    seconds: dict

    def locked(self):
        """Trả bản sao tham số theo phương pháp để chạy lại sau khi khóa."""
        return {key: self.params[idx].copy() for key, idx in self.selected.items()}


def estimator(method, params):
    """Khởi tạo DBSCAN hoặc CLASSIX chưa fit từ tên nhánh và tham số đã lưu."""
    if method not in {"dbscan", "distance", "density", "density_union", "density_min_ball"}:
        raise ValueError(f"Phương pháp chưa hỗ trợ: {method}")
    return DBSCAN(**params) if method == "dbscan" else CLASSIX(**params)


def search(x, grid=None):
    """Một lần fit đầy đủ mỗi cấu hình. Khoảng cách chung chỉ dùng để chấm điểm."""
    start = perf_counter()
    if grid is None:
        grid = grids(x)
    distances = squareform(pdist(x))
    seconds = {"shared": perf_counter()-start}
    rows, params, labels, chosen = [], [], [], {}
    for method, candidates in grid.items():
        begin = perf_counter()
        offset = len(rows)
        for p in candidates:
            model = estimator(method, p).fit(x)
            row = dict(candidate=len(rows), method=method, **internal(x, model.labels_, distances))
            for key in ("eps", "min_samples", "radius", "scale", "min_pts"):
                if key in p:
                    row[key] = p[key]
            if method != "dbscan":
                row.update(R=model.radius_, groups=model.n_groups_,
                           components=len(np.unique(model.merged_labels_)),
                           small_points=model.n_small_points_)
            rows.append(row)
            labels.append(model.labels_.copy())
            params.append(p.copy())
        try:
            chosen[method] = select(pd.DataFrame(rows[offset:]))
        except ValueError as exc:
            raise ValueError(f"{method} — {exc}") from exc
        seconds[method] = perf_counter()-begin
    table = pd.DataFrame(rows)
    table["selected"] = table.candidate.isin(chosen.values())
    return Search(table, params, labels, chosen, seconds)


def fit_locked(x, study):
    """So khớp từng hàng, kể cả chỉ số cụm và vị trí noise."""
    fitted = {}
    for key, params in study.locked().items():
        model = estimator(key, params).fit(x)
        if not np.array_equal(model.labels_, study.labels[study.selected[key]]):
            raise RuntimeError("Nhãn fit lại khác nhãn khi chọn cấu hình.")
        fitted[key] = model
    return fitted


def posthoc(study, y):
    """Bảng riêng sau khóa, không thay đổi bảng chọn tham số."""
    return study.table[["candidate", "method"]].assign(
        ARI=[adjusted_rand_score(y, pred) for pred in study.labels])
