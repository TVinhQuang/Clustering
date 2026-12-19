"""TN04 · Phân tích hậu nghiệm trên lưới đã lưu. Không ghi vào bảng chính."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist, squareform
from sklearn.neighbors import NearestNeighbors
from threadpoolctl import threadpool_limits

from . import wdbc
from .config04 import COMMON
from .experiment04 import OUTPUT
from .data import ROOT
from .outputs import result_dir
from .metrics import evaluate, noise_metrics
from .search04 import estimator, internal, select

# Đơn vị phần nghìn để so sánh chính xác cả khi tỷ lệ nằm đúng ngưỡng.
PER_MILLE = (0, 25, 50, 100)
KEYS = ["tau", "method"]
FLOATS = ["coverage", "objective", "eps", "radius", "scale"]
COLUMNS = ["candidate", "method", "reason", "n_internal", "smallest",
           "clusters", "min_samples", "min_pts", *FLOATS]
SUMMARY = "cluster_size_sensitivity"
REFERENCE = ROOT / "data/reference04/parameter_search.csv"
GRID_SHA256 = "f268a783f5841ef601282577a70e4b96a3d7cfd04fdf4f2db0b8ac53667c744b"


def _number(text):
    """Đọc giá trị thập phân vào float64 và giữ ô trống là NaN."""
    return float(text) if text else np.nan


def read_grid(path=None, *, source="reference"):
    """Trả lưới chỉ có cột nội tại. reference đọc bản khóa, rerun đọc CSV tính lại.

    Kiểm tra và phân tích cùng chuỗi byte. Không lặng lẽ thay nguồn khi tệp
    mất hoặc sai checksum. attrs lưu nguồn dùng để tái lập quyết định.
    """
    if source == "reference":
        if path is not None:
            raise ValueError("Không thay đường dẫn lưới tham chiếu.")
        file = REFERENCE
    elif source == "rerun":
        file = Path(path) if path is not None else result_dir(OUTPUT) / REFERENCE.name
        if file.resolve() == REFERENCE.resolve():
            raise ValueError("Dùng source='reference' cho lưới đã khóa.")
    else:
        raise ValueError("Chọn reference hoặc rerun.")
    raw = file.read_bytes()
    digest = sha256(raw).hexdigest()
    if source == "reference" and digest != GRID_SHA256:
        raise ValueError("SHA-256 của lưới 834 cấu hình không khớp.")
    t = pd.read_csv(BytesIO(raw), usecols=COLUMNS, converters={key: _number for key in FLOATS})
    if (sorted(t.candidate) != list(range(834)) or
            t.groupby("method").size().to_dict() != {"dbscan": 222, "distance": 510, "density": 102}):
        raise ValueError("Cần đủ 834 cấu hình TN04, không trùng mã.")
    t.attrs.update(source=source, sha256=digest)
    return t


def choose(table):
    """Khóa mã ứng viên ở mọi ngưỡng trước khi đọc y. Không thay đổi điểm J."""
    rows = []
    for method, block in table.groupby("method", sort=False):
        # reason do internal() của TN04 cấp, bao gồm cả điều kiện k và độ phủ.
        valid = block[(block.reason == "valid") & np.isfinite(block.objective)
                      & (block.n_internal > 0)]
        for level in PER_MILLE:
            pool = valid[1000 * valid.smallest >= level * valid.n_internal]
            winner = select(pool) if len(pool) else None
            rows.append(dict(method=method, tau=level/1000, eligible=len(pool),
                             status="selected" if len(pool) else "N/A", candidate=winner))
    return pd.DataFrame(rows).astype({"candidate": "Int64"})


def settings(table, locks):
    """Đóng gói tham số đã chọn. Giữ nguyên eps, radius và mọi quy ước TN04."""
    params = table[["method", "candidate", "objective", "eps", "min_samples", "n_internal",
                    "smallest", "clusters", "radius", "scale", "min_pts"]].rename(columns={
                        "objective": "J_grid", "n_internal": "covered_grid",
                        "smallest": "smallest_grid", "clusters": "clusters_grid"})
    chosen = locks.merge(params, on=["method", "candidate"], how="left", validate="many_to_one")
    use = (chosen.method != "dbscan") & chosen.candidate.notna()
    for key, value in COMMON.items():
        chosen[key] = np.where(use, value, None)
    return chosen


def score_locked(x, chosen, y):
    """Fit mới từng cấu hình duy nhất rồi chấm trên y, kể cả khi trùng qua nhiều tau."""
    cache, rows = {}, []
    for r in chosen.itertuples():
        row = dict(tau=r.tau, method=r.method, candidate=r.candidate, status=r.status)
        if pd.notna(r.candidate):
            if r.candidate not in cache:
                if r.method == "dbscan":
                    params = dict(eps=r.eps, min_samples=int(r.min_samples), metric="euclidean",
                                  n_jobs=1)
                else:
                    params = dict(radius=r.radius, min_pts=int(r.min_pts), method=r.method,
                                  **{key: getattr(r, key) for key in COMMON})
                    if r.method == "distance":
                        params["scale"] = r.scale
                model = estimator(r.method, params).fit(x)
                pred = model.labels_
                metrics = internal(x, pred)
                metrics.pop("reason")
                metrics.update(evaluate(y, pred), **noise_metrics(y, pred))
                metrics["min_share"] = (metrics["smallest"] / metrics["n_internal"]
                                        if metrics["n_internal"] else np.nan)
                metrics["matches_grid"] = bool(
                    metrics["n_internal"] == r.covered_grid and metrics["smallest"] == r.smallest_grid
                    and metrics["clusters"] == r.clusters_grid
                    and np.isclose(metrics["objective"], r.J_grid, atol=1e-12, rtol=1e-10))
                if r.method != "dbscan":
                    metrics["reassigned"] = model.n_small_points_ - model.n_noise_
                cache[r.candidate] = metrics
            row.update(cache[r.candidate])
        rows.append(row)
    return pd.DataFrame(rows).astype({"candidate": "Int64"})


def boundaries(x, table):
    """Đối chiếu ba ứng viên được báo khác môi trường với eps giữ nguyên.

    Đếm cạnh thực sự đổi khi truy vấn bán kính, không cộng/trừ epsilon.
    Các ID hàng bắt đầu từ 0. Đây là kiểm tra số học, không tham gia chọn.
    """
    dist = squareform(pdist(x))
    i, j = np.triu_indices(len(x), 1)
    rows = []
    for candidate in (2, 17, 124):
        row = table.set_index("candidate").loc[candidate]
        eps, m = row.eps, int(row.min_samples)
        nearest = np.argmin(np.abs(dist[i, j] - eps))
        a, b = i[nearest], j[nearest]
        for backend in ("auto", "kd_tree", "ball_tree"):
            query = NearestNeighbors(radius=eps, algorithm=backend, n_jobs=1).fit(x)
            neighbors = query.radius_neighbors(x, return_distance=False)
            adjacency = np.zeros_like(dist, dtype=bool)
            for p, ids in enumerate(neighbors):
                adjacency[p, ids] = True
            model = estimator("dbscan", dict(eps=eps, min_samples=m, algorithm=backend,
                                              n_jobs=1)).fit(x)
            noise = model.labels_ == -1
            measures = internal(x, model.labels_, dist)
            if backend == "auto":
                ref, ref_noise = adjacency, noise
            change = adjacency != ref
            rows.append(dict(candidate=candidate, backend=backend, min_samples=m, eps=eps,
                             i=a, j=b, pdist=dist[a, b], included_ij=adjacency[a, b],
                             included_ji=adjacency[b, a], neighbors_i=len(neighbors[a]),
                             neighbors_j=len(neighbors[b]), cores=len(model.core_sample_indices_),
                             covered=int((~noise).sum()), original_covered=int(row.n_internal),
                             clusters=measures["clusters"], smallest=measures["smallest"],
                             coverage=measures["coverage"], reason=measures["reason"],
                             objective=measures["objective"],
                             changed_pairs=int((change | change.T)[i, j].sum()),
                             changed_noise=int((ref_noise != noise).sum())))
    diagnostics = pd.DataFrame(rows)
    # Phép kiểm tra có điều kiện. Chỉ thay ba hàng đang đối chiếu trong bản sao.
    # Không dùng các lựa chọn này cho báo cáo điểm hậu nghiệm.
    for backend, block in diagnostics.groupby("backend"):
        copy = table.set_index("candidate").copy()
        replacements = block.set_index("candidate").rename(columns={"covered": "n_internal"})
        for key in ("n_internal", "smallest", "clusters", "coverage", "reason", "objective"):
            copy.loc[replacements.index, key] = replacements[key]
        alt = choose(copy[copy.method == "dbscan"].reset_index())
        for item in alt.itertuples():
            column = f"decision_{int(item.tau*1000)}_permille"
            diagnostics.loc[block.index, column] = item.candidate
    return diagnostics


def save(chosen, scores, probe, directory=None, *, grid):
    """Ghi quyết định, điểm, kiểm tra biên và dấu vết lưới vào lần chạy hiện tại."""
    from .plots_tau04 import plot

    folder = result_dir(OUTPUT, directory)
    if grid.attrs["source"] == "rerun":
        folder = folder / "tau_rerun"
    folder.mkdir(exist_ok=True, parents=True)
    short = chosen[KEYS + ["eligible", "J_grid"]].merge(scores, on=KEYS, validate="one_to_one")
    short = short[KEYS + ["eligible", "status", "candidate", "clusters", "smallest", "largest",
                         "n_internal", "min_share", "coverage", "J_grid", "silhouette",
                         "ARI", "NMI", "matches_grid"]]
    tables = {SUMMARY: short, "cluster_size_selection": chosen,
              "cluster_size_metrics": scores, "dbscan_boundaries": probe}
    for stem, frame in tables.items():
        frame.to_csv(folder / f"{stem}.csv", index=False, lineterminator="\n")
    plot(short, folder / "figures" / SUMMARY)
    provenance = dict(grid.attrs, rows=len(grid), per_mille=list(PER_MILLE),
                      experiment="experiment-04-size-sensitivity", parent_run="umlozmfz",
                      seed=None, selection="original J, minimum fraction of covered samples")
    (folder / "tau_config.json").write_text(json.dumps(provenance, indent=2)+"\n", encoding="utf8")
    return short


def run(directory=None, *, source="reference", path=None):
    """Tính độ nhạy trên nguồn chỉ định và trả bảng gọn sau khi chấm nhãn."""
    if source == "rerun" and path is None:
        path = result_dir(OUTPUT, directory) / REFERENCE.name
    grid = read_grid(path, source=source)
    chosen = settings(grid, choose(grid))
    with threadpool_limits(limits=1):
        x = wdbc.zscore(wdbc.features())
        scores = score_locked(x, chosen, wdbc.target())
        probe = boundaries(x, grid)
    return save(chosen, scores, probe, directory, grid=grid)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=("reference", "rerun"), default="reference")
    parser.add_argument("--grid", type=Path, help="CSV tính lại, chỉ dùng với --source rerun")
    args = parser.parse_args()
    print(run(source=args.source, path=args.grid).round(6).to_string(index=False, na_rep="N/A"))
