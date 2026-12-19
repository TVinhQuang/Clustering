"""Giao thức WDBC của nhóm. Lưới này tách biệt với 834 cấu hình đã khóa."""
from dataclasses import dataclass
from math import ceil

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from scipy.spatial.distance import pdist, squareform
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.model_selection import train_test_split
from threadpoolctl import threadpool_limits

from . import CLASSIX, wdbc
from .experiment04 import OUTPUT
from .merging import intersection_fraction
from .metrics import evaluate, noise_metrics
from .outliers import handle_outliers
from .search04 import estimator, internal
from .supplement import Supplement, context

SEED = 2026
MINIMUMS = (5, 10, 15)
METHODS = ("dbscan", "distance", "density_union", "density_min_ball")
RANGES = {"dbscan": [i/4 for i in range(6, 23)],
          "distance": [i/40 for i in range(8, 25)],
          "density": [i/40 for i in range(12, 33)]}
COMMON = dict(extent="median_norm", pc1_sign="first_nonpositive", outliers="reassign")


def options(key):
    """Duyệt cấu hình theo thứ tự m rồi bán kính, không nhận nhãn."""
    family = key.split("_")[0]
    for m in MINIMUMS:
        for value in RANGES[family]:
            if key == "dbscan":
                yield dict(eps=value, min_samples=m, metric="euclidean", n_jobs=1)
            else:
                yield dict(method=family, min_pts=m, radius=value, scale=1.5,
                           density_rule="min_ball" if key == "density_min_ball" else "union",
                           **COMMON)


def measure(x, labels, distances=None):
    """Chỉ lấy các thống kê hình học, bỏ cờ hợp lệ và J của giao thức chính."""
    values = internal(x, labels, distances)
    return {k: v for k, v in values.items() if k not in ("reason", "objective")}


def choose(grid):
    """Khóa bằng Silhouette, độ phủ và thứ tự quét. Không đọc cột ngoại tại."""
    selected = {}
    for key, g in grid.groupby("method", sort=False):
        pool = g[(g.clusters >= 2) & np.isfinite(g.silhouette)]
        selected[key] = (None, "unavailable")
        n = int(g.n_internal.iloc[0]+g.noise.iloc[0])
        for size, cov, rule in ((max(10, ceil(.05*n)), .8, "balanced"),
                                (10, .5, "relaxed"), (1, 0, "fallback")):
            allowed = pool[(pool.smallest >= size) & (pool.coverage >= cov)]
            if not allowed.empty:
                winner = allowed.sort_values(["silhouette", "coverage", "candidate"],
                                             ascending=[False, False, True]).iloc[0]
                selected[key] = (int(winner.candidate), rule)
                break
    return selected


@dataclass
class Plan:
    grid: pd.DataFrame
    params: list
    labels: list
    selected: dict


def plan(x):
    """Duyệt 228 cấu hình chỉ trên X, khóa lựa chọn trước khi mở nhãn."""
    rows, params, labels = [], [], []
    distances = squareform(pdist(x))
    for key in METHODS:
        for p in options(key):
            model = estimator(key, p).fit(x)
            z = model.labels_
            rows.append(dict(candidate=len(rows), method=key,
                             param_primary=p.get("eps", p.get("radius")),
                             param_secondary=p.get("min_samples", p.get("min_pts")),
                             **measure(x, z, distances)))
            params.append(p)
            labels.append(z.copy())
    grid = pd.DataFrame(rows)
    return Plan(grid, params, labels, choose(grid))


def split(y, seed=SEED):
    """Chia phân tầng giống bản nhóm. Đảo M/B về quy ước B=0, M=1 chỉ để chia."""
    return train_test_split(np.arange(len(y)), test_size=.2, stratify=1-y, random_state=seed)


def scale_split(raw, train, test):
    """Dùng đúng trung bình và độ lệch chuẩn tổng thể từ 455 hàng huấn luyện."""
    if not len(train) or not len(test) or np.intersect1d(train, test).size:
        raise ValueError("Hai tập phải có mẫu và không giao nhau.")
    mean, std = raw[train].mean(0), raw[train].std(0)
    if not np.isfinite(raw).all() or not np.isfinite(std).all() or np.any(std <= 0):
        raise ValueError("Cần dữ liệu hữu hạn và phương sai dương trên tập train.")
    return (raw[train]-mean)/std, (raw[test]-mean)/std


def select_train(x, key):
    """Trả tham số tốt nhất hoặc None và số ứng viên đạt yêu cầu trên X train.

    key chọn lưới Distance hoặc Density union. So Silhouette trên cùng ma trận
    khoảng cách, giữ ứng viên đầu tiên khi hòa. Không dùng nhãn hay tập test.
    """
    best, score, eligible = None, -np.inf, 0
    distances = squareform(pdist(x))
    for p in options(key):
        z = CLASSIX(**p).fit(x).labels_
        stats = measure(x, z, distances)
        if (stats["clusters"] >= 2 and stats["smallest"] >= max(10, ceil(.05*len(x)))
                and np.isfinite(stats["silhouette"])):
            eligible += 1
            if stats["silhouette"] > score:
                best, score = p, stats["silhouette"]
    return best, eligible


def holdout(raw, train, test):
    """Chọn lại từ đầu chỉ trên X train, trả tham số và nhãn train/test cho mỗi cách ghép."""
    x, unseen = scale_split(raw, train, test)
    results = {}
    for key in ("distance", "density_union"):
        params, _ = select_train(x, key)
        if params is None:
            raise ValueError(f"Không có cấu hình train hợp lệ cho {key}.")
        model = CLASSIX(**params).fit(x)
        results[key] = (params, model.labels_, model.predict(unseen))
    return results


def overlap(model, x):
    """Đếm mọi cặp có ít nhất một mẫu chung trong hai cầu ở cấu hình đã chọn."""
    centered = x-x.mean(0)
    centers = centered[model.start_indices_]
    r = model.radius_
    balls = [set(v) for v in cKDTree(centered).query_ball_point(centers, r)]
    fractions, counts = [], []
    for i, j in sorted(cKDTree(centers).query_pairs(2*r)):
        distance = np.linalg.norm(centers[i]-centers[j])
        shared = len(balls[i] & balls[j])
        if shared and distance < 2*r:
            fractions.append(intersection_fraction(distance, r, x.shape[1]))
            counts.append(shared)
    return dict(positive_overlap_pairs=len(counts),
                mean_f=np.mean(fractions) if counts else np.nan,
                median_f=np.median(fractions) if counts else np.nan,
                max_f=max(fractions, default=np.nan),
                mean_inter_pts=np.mean(counts) if counts else np.nan)


def finish(frame, x, study, y):
    """Sau khóa, chấm điểm, kiểm tra cơ chế và đánh giá dự đoán trên tập giữ lại."""
    rows, diag, overlaps, policies = [], [], [], []
    params, fits = {}, {}
    for key, (idx, rule) in study.selected.items():
        if idx is None:
            raise ValueError(f"Thiếu cấu hình của nhóm cho {key}")
        p = study.params[idx]
        model = estimator(key, p).fit(x)
        if not np.array_equal(model.labels_, study.labels[idx]):
            raise RuntimeError(f"Phân hoạch {key} khác lúc khóa.")
        params[key], fits[key] = p, (model, rule)
        if key == "dbscan":
            continue
        alt = CLASSIX(**dict(p, pc1_sign="largest_loading")).fit(x)
        diag.append(dict(method=key, radius=p["radius"], min_pts=p["min_pts"],
                         groups=model.n_groups_, R=model.radius_, small_points=model.n_small_points_,
                         ARI=adjusted_rand_score(y, model.labels_),
                         ARI_default_sign=adjusted_rand_score(y, alt.labels_),
                         ball_queries=model.n_ball_queries_))
        if key.startswith("density"):
            overlaps.append(dict(method=key, **overlap(model, x)))
        noise = handle_outliers(x[model.start_indices_], model.group_sizes_, model.merged_labels_,
                                p["min_pts"], "noise")[model.group_labels_]
        policies.append(dict(method=key, small_points=model.n_small_points_,
                             ARI_noise=adjusted_rand_score(y, noise),
                             ARI_reassign=adjusted_rand_score(y, model.labels_),
                             **noise_metrics(y, noise)))
    # Cố định tham số của Distance khi thay điểm mở bằng trọng tâm.
    params["distance_centroid"] = dict(params["distance"], representative="centroid")
    fits["distance_centroid"] = CLASSIX(**params["distance_centroid"]).fit(x), "ablation"
    params["kmeans"] = dict(n_clusters=2, init="k-means++", n_init=10, random_state=SEED)
    fits["kmeans"] = KMeans(**params["kmeans"]).fit(x), "fixed_k2"
    for key, (model, rule) in fits.items():
        z = model.labels_
        stats = measure(x, z)
        stats.update(noise_metrics(y, z))
        rows.append(dict(method=key, selection=rule, **stats, **evaluate(y, z)))
    post = study.grid.join(pd.DataFrame([evaluate(y, z) for z in study.labels]))
    eligible = post[post.clusters >= 2]
    tables = dict(scores=pd.DataFrame(rows), grid_internal=study.grid,
                  grid_posthoc=post, diagnostics=pd.DataFrame(diag), overlap=pd.DataFrame(overlaps),
                  outlier_policy=pd.DataFrame(policies))
    for name, col in (("oracle", "ARI"), ("unconstrained", "silhouette")):
        tables[name] = eligible.loc[eligible.groupby("method", sort=False)[col].idxmax()].reset_index(drop=True)

    train, test = split(y)
    predictions = holdout(frame.to_numpy(float), train, test)
    generalization = []
    for key, (p, train_z, test_z) in predictions.items():
        for name, idx, z in (("train_80pct", train, train_z), ("test_20pct", test, test_z)):
            generalization.append(dict(method=key, split=name, samples=len(idx), radius=p["radius"],
                                       min_pts=p["min_pts"], clusters=len(np.unique(z[z >= 0])),
                                       **evaluate(y[idx], z)))
    tables["generalization"] = pd.DataFrame(generalization)
    config = context("experiment-04-team-protocol", "umlozmfz", seed=SEED, dataset="WDBC",
                     sha256=wdbc.HASHES, preprocessing="Z-score ddof=0, 30D",
                     ranges=RANGES, min_values=list(MINIMUMS), models=params,
                     selection="Silhouette, coverage, grid order. k>=2, min size >=5% n and coverage>=80%, "
                               "then size>=10 and coverage>=50%, then any finite silhouette",
                     candidates={k: v[0] for k, v in study.selected.items()},
                     split="stratified B=0 M=1, train-only scaling and selection, predict held-out 20%",
                     holdout_models={k: v[0] for k, v in predictions.items()},
                     oracle="Post hoc maximum ARI among k>=2 in this grid only",
                     identical_density_labels=bool(np.array_equal(fits["density_union"][0].labels_,
                                                                 fits["density_min_ball"][0].labels_)))
    return Supplement(tables, config, OUTPUT, draw)


def run():
    """Chạy độc lập phần đối chiếu, không ghi đè giao thức gốc."""
    with threadpool_limits(limits=1):
        frame = wdbc.features()
        x = wdbc.zscore(frame)
        locked = plan(x)
        return finish(frame, x, locked, wdbc.target())


def draw(tables):
    """Đặt ARI và độ phủ cạnh nhau, tách riêng lần chia 80/20."""
    from .plots import COLORS, INK, report_figure

    fig = report_figure((7.2, 4.4))
    fig.text(.05, .925, "WDBC   /   Đối chiếu giao thức của nhóm", size=13, weight="bold")
    fig.text(.05, .862, "Lưới 228 cấu hình   ·   DBSCAN dùng điều kiện nới lỏng   ·   K-Means biết trước k = 2", size=8.5)
    left, right = fig.subplots(1, 2, gridspec_kw={"width_ratios": [1.55, 1]})
    fig.subplots_adjust(left=.20, right=.97, top=.73, bottom=.22, wspace=.43)
    t = tables["scores"].set_index("method").loc[[*METHODS, "distance_centroid", "kmeans"]]
    for j, (k, label) in enumerate([("ARI", "ARI"), ("coverage", "Độ phủ")]):
        left.barh(np.arange(len(t))+(j-.5)*.35, t[k], height=.32, label=label, color=COLORS[j])
    left.set_yticks(range(len(t)), ["DBSCAN", "Distance", "Density · union", "Density · min_ball",
                                   "Centroid", "K-Means++"])
    left.invert_yaxis()
    left.set_xlim(0, 1.02)
    left.set_title("Toàn bộ 569 mẫu", weight="bold", size=9)
    for i, (name, label) in enumerate([("train_80pct", "Train"), ("test_20pct", "Test")]):
        block = tables["generalization"].query("split == @name")
        bars = right.bar(np.arange(2)+(i-.5)*.4, block.ARI, width=.37, label=label, color=COLORS[i+2])
        right.bar_label(bars, fmt="%.3f", fontsize=7, padding=2)
    right.set_xticks([0, 1], ["Distance", "Density"])
    right.set_ylim(0, .85)
    right.set_title("ARI khi chia 80/20", size=9, weight="bold")
    for ax in (left, right):
        ax.tick_params(length=0, pad=4, labelsize=7.5)
        ax.set_facecolor("#F3F6F9")
        ax.spines[:].set_visible(False)
        ax.legend(loc="upper center", bbox_to_anchor=(.5, -.12), ncol=2, frameon=False,
                  handlelength=1, columnspacing=1, fontsize=8)
    fig.text(.5, .035, "Một lần chia phân tầng   ·   Chuẩn hóa và chọn lại trên 455 mẫu, dự đoán 114 mẫu",
             ha="center", color=INK, size=8)
    yield "team_protocol", fig


if __name__ == "__main__":
    result = run()
    print(result.save())
    print(result.tables["scores"][["method", "selection", "coverage", "ARI"]].round(6))
