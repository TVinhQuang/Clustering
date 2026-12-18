"""Thí nghiệm 04 · Đánh giá CLASSIX trên dữ liệu mới Breast Cancer Wisconsin (Diagnostic)."""

from dataclasses import dataclass
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import platform
from time import perf_counter

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from sklearn.cluster import DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (
    adjusted_rand_score,
    calinski_harabasz_score,
    davies_bouldin_score,
    silhouette_score,
)
from sklearn.model_selection import train_test_split

from .classix import CLASSIX
from .config04 import (
    DATASET,
    DBSCAN_GRID,
    DENSITY_GRID,
    DISTANCE_GRID,
    MIN_CLUSTER_FRAC,
    MIN_COVERAGE,
    SEED,
)
from .data import NEW_HASHES, ROOT, REAL, verify_data
from .merging import intersection_fraction
from .metrics import evaluate, noise_metrics
from .preprocessing import window_end
from .plots import INK, _palette

OUTPUT = ROOT / "results" / "04_new_dataset"


@dataclass
class NewDatasetResults:
    """Kết quả đánh giá trên dữ liệu mới Breast Cancer Wisconsin (Diagnostic)."""

    scores: pd.DataFrame
    grid_search: pd.DataFrame
    diagnostics: pd.DataFrame
    outliers: pd.DataFrame
    generalization: pd.DataFrame
    config: dict
    predictions: dict
    output: Path

    def save(self, directory=None, *, figures=False) -> None:
        """Lưu các bảng CSV, JSON cấu hình và tùy chọn hình vẽ PNG/PDF."""
        directory = Path(directory or self.output)
        directory.mkdir(exist_ok=True, parents=True)
        for key in ("scores", "grid_search", "diagnostics", "outliers", "generalization"):
            getattr(self, key).to_csv(
                directory / f"{key}.csv", index=False, float_format="%.12g", lineterminator="\n"
            )
        (directory / "config.json").write_text(
            json.dumps(self.config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        if figures:
            render_new_dataset_figures(self, directory / "figures")


def _internal_metrics(X: np.ndarray, labels: np.ndarray) -> dict:
    """Tính Silhouette, Calinski-Harabasz, Davies-Bouldin trên các mẫu khác nhiễu."""
    valid = labels != -1
    unique_valid, counts = np.unique(labels[valid], return_counts=True)
    if len(unique_valid) < 2 or not valid.any():
        return dict(
            clusters=len(unique_valid),
            min_cluster_size=int(counts.min()) if len(counts) else 0,
            silhouette=np.nan,
            calinski_harabasz=np.nan,
            davies_bouldin=np.nan,
        )
    Xv, yv = X[valid], labels[valid]
    return dict(
        clusters=len(unique_valid),
        min_cluster_size=int(counts.min()),
        silhouette=float(silhouette_score(Xv, yv)),
        calinski_harabasz=float(calinski_harabasz_score(Xv, yv)),
        davies_bouldin=float(davies_bouldin_score(Xv, yv)),
    )


def _select_unsupervised(frame: pd.DataFrame, method: str, n_samples: int) -> tuple:
    """Chọn cấu hình hoàn toàn không dùng nhãn thật y; ưu tiên cụm cân đối và độ phủ cao."""
    sub = frame[(frame["method"] == method) & (frame["clusters"] >= 2)].copy()
    if sub.empty:
        raise RuntimeError(f"Không có cấu hình nào tạo >= 2 cụm cho {method}.")
    min_bal = max(10, math.ceil(MIN_CLUSTER_FRAC * n_samples))
    strict = sub[(sub["min_cluster_size"] >= min_bal) & (sub["coverage"] >= MIN_COVERAGE)]
    if not strict.empty:
        best = strict.sort_values(["silhouette", "coverage"], ascending=[False, False]).iloc[0]
        return best, "unsupervised_balanced"
    relaxed = sub[(sub["min_cluster_size"] >= 10) & (sub["coverage"] >= 0.50)]
    if not relaxed.empty:
        best = relaxed.sort_values(["silhouette", "coverage"], ascending=[False, False]).iloc[0]
        return best, "unsupervised_relaxed_cov50"
    best = sub.sort_values(["silhouette", "coverage"], ascending=[False, False]).iloc[0]
    return best, "unsupervised_fallback"


def _intersection_stats(model: CLASSIX, X: np.ndarray) -> dict:
    """Thống kê tỷ lệ giao thể tích f(d=30) giữa các cặp quả cầu có giao dương."""
    from .preprocessing import prepare_data
    from .aggregation import aggregate

    data = prepare_data(X, extent=model.extent, pc1_sign=model.pc1_sign)
    R = float(model.radius) * data.mext
    groups = aggregate(data, R)
    pts = data.points[groups.starts]
    scores = data.scores[groups.starts]
    d = pts.shape[1]
    tree = cKDTree(data.points)
    balls = [set(ids) for ids in tree.query_ball_point(pts, R)]
    fracs, inter_counts = [], []
    for i, pt in enumerate(pts):
        stop = window_end(scores, i, 2 * R)
        if stop <= i + 1:
            continue
        dists = np.linalg.norm(pts[i + 1:stop] - pt, axis=1)
        for off in np.flatnonzero(dists < 2 * R):
            j = i + 1 + off
            inter = len(balls[i] & balls[j])
            if inter > 0:
                fracs.append(intersection_fraction(float(dists[off]), R, d))
                inter_counts.append(inter)
    if not fracs:
        return dict(positive_overlap_pairs=0, mean_f=np.nan, median_f=np.nan, max_f=np.nan, mean_inter_pts=np.nan)
    return dict(
        positive_overlap_pairs=len(fracs),
        mean_f=float(np.mean(fracs)),
        median_f=float(np.median(fracs)),
        max_f=float(np.max(fracs)),
        mean_inter_pts=float(np.mean(inter_counts)),
    )


def _score_row(method: str, source: str, selection: str, param_str: str,
               X: np.ndarray, y: np.ndarray, labels: np.ndarray,
               elapsed: float, groups=None) -> dict:
    """Tổng hợp đầy đủ 6 chỉ số ngoài, độ phủ, cụm và 3 chỉ số nội bộ."""
    internal = _internal_metrics(X, labels)
    return dict(
        dataset=DATASET,
        method=method,
        source=source,
        selection=selection,
        params=param_str,
        **internal,
        **noise_metrics(y, labels),
        **evaluate(y, labels),
        fit_s=elapsed,
        groups=groups,
    )


def run_experiment() -> NewDatasetResults:
    """Chạy toàn bộ quy trình đánh giá trên Breast Cancer Wisconsin (Diagnostic)."""
    csv_path = REAL / "BreastCancer.csv"
    verify_data("BreastCancer", csv_path, NEW_HASHES)
    frame = pd.read_csv(csv_path)
    y = pd.factorize(frame.iloc[:, -1], sort=True)[0]  # 0=benign, 1=malignant
    raw_X = frame.iloc[:, :-1].to_numpy(dtype=float)
    X = (raw_X - raw_X.mean(axis=0)) / raw_X.std(axis=0, ddof=0)
    n_samples, n_features = X.shape

    config = {
        "experiment": "experiment-04-new-dataset",
        "dataset": DATASET,
        "samples": n_samples,
        "features": n_features,
        "classes": {"0": "benign (357)", "1": "malignant (212)"},
        "seed": SEED,
        "preprocessing": "Z-score, ddof=0, original row order, no label leakage",
        "unsupervised_selection": (
            f"maximize Silhouette subject to clusters >= 2, min_cluster_size >= ceil({MIN_CLUSTER_FRAC}*n), "
            f"coverage >= {MIN_COVERAGE} (with explicit relaxed fallback if empty)"
        ),
        "sha256": NEW_HASHES,
        "python": platform.python_version(),
        "dependencies": {
            lib: version(lib) for lib in ("numpy", "scipy", "pandas", "scikit-learn", "matplotlib")
        },
        "grids": {
            "dbscan": DBSCAN_GRID,
            "distance": DISTANCE_GRID,
            "density": DENSITY_GRID,
        },
    }

    grid_rows = []
    # 1. Quét lưới DBSCAN
    for ms in DBSCAN_GRID["min_samples"]:
        for eps in DBSCAN_GRID["eps"]:
            t0 = perf_counter()
            labels = DBSCAN(eps=eps, min_samples=ms, metric="euclidean", n_jobs=1).fit_predict(X)
            elapsed = perf_counter() - t0
            internal = _internal_metrics(X, labels)
            nm = noise_metrics(y, labels)
            ext = evaluate(y, labels)
            grid_rows.append(dict(
                method="dbscan", param_primary=eps, param_secondary=ms,
                density_rule="—", **internal, **nm, **ext,
                groups=np.nan, edges=np.nan, small_points=nm["noise"], fit_s=elapsed,
            ))

    # 2. Quét lưới CLASSIX Distance
    for mp in DISTANCE_GRID["min_pts"]:
        for r in DISTANCE_GRID["radius"]:
            m = CLASSIX(radius=r, method="distance", min_pts=mp, scale=1.5,
                        extent="median_norm", pc1_sign="first_nonpositive", outliers="reassign").fit(X)
            internal = _internal_metrics(X, m.labels_)
            nm = noise_metrics(y, m.labels_)
            ext = evaluate(y, m.labels_)
            grid_rows.append(dict(
                method="distance", param_primary=r, param_secondary=mp,
                density_rule="—", **internal, **nm, **ext,
                groups=m.n_groups_, edges=len(m.merge_edges_),
                small_points=m.n_small_points_, fit_s=m.fit_time_,
            ))

    # 3. Quét lưới CLASSIX Density (union và min_ball)
    for rule in ("union", "min_ball"):
        method_key = f"density_{rule}"
        for mp in DENSITY_GRID["min_pts"]:
            for r in DENSITY_GRID["radius"]:
                m = CLASSIX(radius=r, method="density", density_rule=rule, min_pts=mp,
                            extent="median_norm", pc1_sign="first_nonpositive", outliers="reassign").fit(X)
                internal = _internal_metrics(X, m.labels_)
                nm = noise_metrics(y, m.labels_)
                ext = evaluate(y, m.labels_)
                grid_rows.append(dict(
                    method=method_key, param_primary=r, param_secondary=mp,
                    density_rule=rule, **internal, **nm, **ext,
                    groups=m.n_groups_, edges=len(m.merge_edges_),
                    small_points=m.n_small_points_, fit_s=m.fit_time_,
                ))

    grid_df = pd.DataFrame(grid_rows)

    # Chọn cấu hình không giám sát, so sánh thêm với K-Means++ (k=2), Silhouette không ràng buộc và Oracle
    score_rows, diag_rows, outlier_rows = [], [], []
    predictions = {"X": X, "truth": y}

    # K-Means++ k=2 làm mốc tham khảo cho dữ liệu hai lớp dạng cầu
    t0 = perf_counter()
    km = KMeans(n_clusters=2, n_init=10, random_state=SEED).fit(X)
    km_s = perf_counter() - t0
    score_rows.append(_score_row("kmeans", "sklearn", "fixed_k2", "n_clusters=2", X, y, km.labels_, km_s))

    # DBSCAN không giám sát & oracle
    db_best, db_sel = _select_unsupervised(grid_df, "dbscan", n_samples)
    db_eps, db_ms = float(db_best["param_primary"]), int(db_best["param_secondary"])
    t0 = perf_counter()
    db_lbl = DBSCAN(eps=db_eps, min_samples=db_ms, metric="euclidean", n_jobs=1).fit_predict(X)
    db_s = perf_counter() - t0
    predictions["dbscan"] = db_lbl
    score_rows.append(_score_row("dbscan", "sklearn", db_sel, f"eps={db_eps}, min_samples={db_ms}", X, y, db_lbl, db_s))

    # CLASSIX Distance không giám sát, bản Centroid ablation cùng tham số, và Density
    selected_models = {}
    for method_key, base_method, rule in (
        ("distance", "distance", "union"),
        ("density_union", "density", "union"),
        ("density_min_ball", "density", "min_ball"),
    ):
        best_row, sel_tag = _select_unsupervised(grid_df, method_key, n_samples)
        r_val, mp_val = float(best_row["param_primary"]), int(best_row["param_secondary"])
        params = dict(
            radius=r_val, method=base_method, min_pts=mp_val, scale=1.5,
            extent="median_norm", pc1_sign="first_nonpositive", outliers="reassign",
        )
        if base_method == "density":
            params["density_rule"] = rule
        model = CLASSIX(**params).fit(X)
        selected_models[method_key] = (model, params)
        if method_key in ("distance", "density_union"):
            predictions["distance" if method_key == "distance" else "density"] = model.labels_
        row = _score_row(
            method_key, "group", sel_tag,
            f"radius={r_val}, min_pts={mp_val}" + (f", rule={rule}" if base_method == "density" else ""),
            X, y, model.labels_, model.fit_time_, model.n_groups_,
        )
        score_rows.append(row)

        # Chẩn đoán chi tiết + đối chiếu hướng PC1 mặc định + thống kê thể tích giao trong 30D
        alt_sign = CLASSIX(**dict(params, pc1_sign="largest_loading")).fit(X)
        inter_stats = _intersection_stats(model, X) if base_method == "density" else dict(
            positive_overlap_pairs=np.nan, mean_f=np.nan, median_f=np.nan, max_f=np.nan, mean_inter_pts=np.nan
        )
        diag_rows.append(dict(
            dataset=DATASET,
            method=method_key,
            radius=r_val,
            min_pts=mp_val,
            groups=model.n_groups_,
            edges=len(model.merge_edges_),
            mext=model.mext_,
            R=model.radius_,
            small_points=model.n_small_points_,
            noise=model.n_noise_,
            reassigned=model.n_small_points_ - model.n_noise_,
            ARI=row["ARI"],
            ARI_default_sign=adjusted_rand_score(y, alt_sign.labels_),
            ball_queries=model.n_ball_queries_,
            **inter_stats,
            **{f"pairs_{k}": v for k, v in model.distance_counts_.items()},
            **{f"{k}_s": v for k, v in model.timings_.items()},
            fit_s=model.fit_time_,
        ))

        # Kiểm tra chính sách ngoại lai noise vs reassign
        noise_model = CLASSIX(**dict(params, outliers="noise")).fit(X)
        if not (np.array_equal(noise_model.group_labels_, model.group_labels_)
                and np.array_equal(noise_model.merged_labels_, model.merged_labels_)):
            raise RuntimeError("Thay đổi chính sách ngoại lai làm lệch gom/ghép.")
        noise_eval = {**evaluate(y, noise_model.labels_), **noise_metrics(y, noise_model.labels_)}
        outlier_rows.append(dict(
            dataset=DATASET,
            method=method_key,
            samples=n_samples,
            small_points=noise_model.n_noise_,
            small_ratio=noise_eval["noise_ratio"],
            **{f"{k}_noise": v for k, v in noise_eval.items()},
            **{f"{k}_reassign": row[k] for k in noise_eval},
            ARI_gain=row["ARI"] - noise_eval["ARI"],
        ))

    # Liên kết với Thực nghiệm 03: kiểm tra thay thế trọng tâm trên cấu hình Distance đã chọn
    dist_model, dist_params = selected_models["distance"]
    cent_model = CLASSIX(**dict(dist_params, representative="centroid")).fit(X)
    score_rows.append(_score_row(
        "distance_centroid", "group", "ablation_on_selected",
        f"radius={dist_params['radius']}, min_pts={dist_params['min_pts']}, rep=centroid",
        X, y, cent_model.labels_, cent_model.fit_time_, cent_model.n_groups_,
    ))

    # Thêm các dòng tham khảo Silhouette không ràng buộc & Oracle (chỉ phục vụ phân tích hậu nghiệm)
    for method_key in ("dbscan", "distance", "density_union"):
        sub = grid_df[(grid_df["method"] == method_key) & (grid_df["clusters"] >= 2)]
        unconst = sub.sort_values("silhouette", ascending=False).iloc[0]
        oracle = sub.sort_values("ARI", ascending=False).iloc[0]
        for tag, pick in (("unsupervised_unconstrained", unconst), ("oracle_posthoc", oracle)):
            score_rows.append(dict(
                dataset=DATASET,
                method=method_key,
                source="sklearn" if method_key == "dbscan" else "group",
                selection=tag,
                params=f"p1={pick['param_primary']}, p2={int(pick['param_secondary'])}",
                clusters=int(pick["clusters"]),
                min_cluster_size=int(pick["min_cluster_size"]),
                silhouette=pick["silhouette"],
                calinski_harabasz=pick["calinski_harabasz"],
                davies_bouldin=pick["davies_bouldin"],
                ACC_strict=pick["ACC_strict"],
                noise=int(pick["noise"]),
                noise_ratio=pick["noise_ratio"],
                coverage=pick["coverage"],
                ACC=pick["ACC"],
                NMI=pick["NMI"],
                ARI=pick["ARI"],
                AMI=pick["AMI"],
                FMI=pick["FMI"],
                VM=pick["VM"],
                fit_s=pick["fit_s"],
                groups=pick["groups"],
            ))

    # 4. Đánh giá tổng quát hóa ngoài mẫu (80/20 stratified split, chọn tham số riêng trên tập train)
    X_tr_raw, X_te_raw, y_tr, y_te = train_test_split(
        raw_X, y, test_size=0.2, stratify=y, random_state=SEED
    )
    mu_tr = X_tr_raw.mean(axis=0)
    sd_tr = X_tr_raw.std(axis=0, ddof=0)
    X_tr = (X_tr_raw - mu_tr) / sd_tr
    X_te = (X_te_raw - mu_tr) / sd_tr
    min_bal_tr = max(10, math.ceil(MIN_CLUSTER_FRAC * len(X_tr)))

    gen_rows = []
    for method_key, base_method, grid in (
        ("distance", "distance", DISTANCE_GRID),
        ("density_union", "density", DENSITY_GRID),
    ):
        best_tr = None
        for mp in grid["min_pts"]:
            for r in grid["radius"]:
                cand = CLASSIX(
                    radius=r, method=base_method, density_rule="union", min_pts=mp,
                    scale=1.5, extent="median_norm", pc1_sign="first_nonpositive", outliers="reassign",
                ).fit(X_tr)
                internal_tr = _internal_metrics(X_tr, cand.labels_)
                if internal_tr["clusters"] >= 2 and internal_tr["min_cluster_size"] >= min_bal_tr:
                    if best_tr is None or internal_tr["silhouette"] > best_tr[0]:
                        best_tr = (internal_tr["silhouette"], r, mp, cand)
        _, tr_r, tr_mp, m_tr = best_tr
        pred_te = m_tr.predict(X_te)
        for split_name, y_s, p_s in (("train_80pct", y_tr, m_tr.labels_), ("test_20pct", y_te, pred_te)):
            ev = evaluate(y_s, p_s)
            gen_rows.append(dict(
                dataset=DATASET,
                method=method_key,
                radius=tr_r,
                min_pts=tr_mp,
                split=split_name,
                samples=len(y_s),
                clusters=len(np.unique(p_s[p_s != -1])),
                **ev,
            ))

    out_dir = Path(os.getenv("CLASSIX_OUTPUT") or OUTPUT)
    return NewDatasetResults(
        scores=pd.DataFrame(score_rows),
        grid_search=grid_df,
        diagnostics=pd.DataFrame(diag_rows),
        outliers=pd.DataFrame(outlier_rows),
        generalization=pd.DataFrame(gen_rows),
        config=config,
        predictions=predictions,
        output=out_dir,
    )


def _save_fig(fig: plt.Figure, directory: Path, stem: str) -> None:
    """Kiểm tra tràn khung và xuất PNG 360 dpi kèm PDF vector."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for axis in fig.axes:
        for label in axis.texts:
            box = label.get_window_extent(renderer)
            if box.x0 < 0 or box.x1 > fig.bbox.width:
                raise ValueError(f"Nhãn tràn khung trên hình {stem}")
    fig.savefig(directory / f"{stem}.png", dpi=360)
    fig.savefig(directory / f"{stem}.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def render_new_dataset_figures(result: NewDatasetResults, directory: Path) -> None:
    """Vẽ 3 hình cho Thí nghiệm 04: PCA 2D, đường độ nhạy và bảng so sánh chỉ số."""
    directory.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({
        "font.family": "DejaVu Sans", "pdf.fonttype": 42,
        "text.color": INK, "axes.titlecolor": INK,
        "xtick.color": INK, "ytick.color": INK,
    }):
        # 1. 2x2 PCA 2D scatter
        x = result.predictions["X"]
        truth = result.predictions["truth"]
        pca = PCA(n_components=2, svd_solver="full")
        xy = pca.fit_transform(x)
        var = pca.explained_variance_ratio_.sum()
        fig, axes = plt.subplots(2, 2, figsize=(7.4, 6.6), sharex=True, sharey=True)
        fig.subplots_adjust(left=0.075, right=0.98, top=0.805, bottom=0.105, wspace=0.12, hspace=0.42)
        fig.text(0.055, 0.936, "Breast Cancer Wisconsin (Diagnostic)", fontsize=15.5, weight="bold")
        fig.text(0.055, 0.893,
                 f"{len(x)} mẫu  ·  PCA 2D ({var:.1%} phương sai)  ·  Fit trên 30 đặc trưng chuẩn hóa Z-score",
                 fontsize=8.6, color="#415970")
        pad = np.ptp(xy, axis=0) * 0.065
        panels = [
            ("truth", "Nhãn thật (Benign / Malignant)"),
            ("dbscan", "DBSCAN (chọn không giám sát)"),
            ("distance", "CLASSIX Distance (chọn không giám sát)"),
            ("density", "CLASSIX Density (chọn không giám sát)"),
        ]
        for ax, (key, label) in zip(axes.flat, panels):
            pred = result.predictions[key]
            palette = _palette(truth, pred)
            noise = pred == -1
            for k_id, color in palette.items():
                ax.scatter(*xy[pred == k_id].T, s=8, color=color, alpha=0.88, lw=0.2, edgecolors="white", zorder=2)
            if noise.any():
                ax.scatter(*xy[noise].T, marker="x", color="#293544", lw=0.8, s=13, zorder=3)
            ax.set_xlim(xy[:, 0].min() - pad[0], xy[:, 0].max() + pad[0])
            ax.set_ylim(xy[:, 1].min() - pad[1], xy[:, 1].max() + pad[1])
            ax.set_aspect("equal", adjustable="box")
            ax.set_title(label, fontsize=9.8, weight="bold", pad=18)
            ax.text(0.5, 1.032,
                    f"ARI {adjusted_rand_score(truth, pred):.3f}  ·  {len(palette)} cụm  ·  {noise.sum()} nhiễu",
                    transform=ax.transAxes, ha="center", fontsize=8.3, color="#415970")
            ax.set_facecolor("#F3F6F9")
            ax.tick_params(labelsize=7, length=0, pad=3)
            for spine in ax.spines.values():
                spine.set_visible(False)
        fig.text(0.5, 0.031, "Màu biểu thị cụm, căn theo nhãn thật để dễ so sánh.    ×  Điểm nhiễu",
                 ha="center", fontsize=8.5)
        _save_fig(fig, directory, "BreastCancer_pca")

        # 2. Sensitivity curves (ARI & Silhouette vs radius for CLASSIX)
        grid = result.grid_search
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 4.1))
        fig.subplots_adjust(left=0.075, right=0.97, top=0.80, bottom=0.16, wspace=0.24)
        fig.text(0.05, 0.92, "Độ nhạy theo radius trên Breast Cancer (min_pts = 10)", fontsize=13, weight="bold")
        fig.text(0.05, 0.868, "Đánh dấu điểm được chọn không giám sát theo Silhouette cân bằng (k >= 2, kích thước cụm >= 5%n)",
                 fontsize=8.5, color="#415970")

        km_ari = float(result.scores.query("method == 'kmeans'")["ARI"].iloc[0])
        ax1.axhline(km_ari, color="#657C8A", ls="--", lw=1.1, label=f"K-Means++ k=2 (ARI {km_ari:.3f})")

        for method_key, color, label in (
            ("distance", "#007878", "CLASSIX Distance"),
            ("density_union", "#C85610", "CLASSIX Density (union)"),
        ):
            sub = grid[(grid["method"] == method_key) & (grid["param_secondary"] == 10)].sort_values("param_primary")
            ax1.plot(sub["param_primary"], sub["ARI"], color=color, marker="o", ms=3.8, lw=1.7, label=label)
            valid_sil = sub[sub["clusters"] >= 2]
            ax2.plot(valid_sil["param_primary"], valid_sil["silhouette"], color=color, marker="o", ms=3.8, lw=1.7, label=label)

            sel = result.scores[(result.scores["method"] == method_key) & (result.scores["selection"].str.startswith("unsupervised_b"))].iloc[0]
            sel_r = float(sel["params"].split(",")[0].split("=")[1])
            ax1.scatter([sel_r], [sel["ARI"]], s=65, color=color, edgecolor=INK, lw=1.2, zorder=5)
            ax2.scatter([sel_r], [sel["silhouette"]], s=65, color=color, edgecolor=INK, lw=1.2, zorder=5)

        ax1.set_title("ARI theo bán kính radius", fontsize=10, weight="bold")
        ax1.set_xlabel("radius", fontsize=9)
        ax1.set_ylabel("ARI", fontsize=9)
        ax1.set_ylim(-0.05, 0.92)
        ax1.set_facecolor("#F3F6F9")
        ax1.legend(loc="upper right", fontsize=7.8, frameon=True)

        ax2.set_title("Silhouette nội bộ (khi clusters >= 2)", fontsize=10, weight="bold")
        ax2.set_xlabel("radius", fontsize=9)
        ax2.set_ylabel("Silhouette", fontsize=9)
        ax2.set_ylim(-0.10, 0.50)
        ax2.set_facecolor("#F3F6F9")
        ax2.legend(loc="lower right", fontsize=7.8, frameon=True)
        for ax in (ax1, ax2):
            for spine in ("top", "right"):
                ax.spines[spine].set_visible(False)
        _save_fig(fig, directory, "sensitivity_curves")

        # 3. Metrics comparison bar chart across primary methods
        keep_sel = result.scores[
            result.scores["selection"].isin(["fixed_k2", "unsupervised_balanced", "unsupervised_relaxed_cov50", "ablation_on_selected"])
        ].copy()
        labels_map = {
            "kmeans": "K-Means++ (k=2)",
            "dbscan": "DBSCAN",
            "distance": "CLASSIX Distance",
            "density_union": "CLASSIX Density (union)",
            "density_min_ball": "CLASSIX Density (min_ball)",
            "distance_centroid": "CLASSIX Centroid (ablation)",
        }
        keep_sel["label"] = keep_sel["method"].map(labels_map)
        metric_cols = ["ACC", "NMI", "ARI", "AMI", "FMI", "VM", "coverage"]
        vals = keep_sel[metric_cols].to_numpy()
        fig, ax = plt.subplots(figsize=(8.0, 3.6))
        fig.subplots_adjust(left=0.33, right=0.97, top=0.73, bottom=0.10)
        fig.text(0.04, 0.90, "So sánh chất lượng phân cụm trên Breast Cancer Wisconsin", fontsize=13, weight="bold")
        fig.text(0.04, 0.83, "Tất cả chỉ số đánh giá trên đủ 569 mẫu, không dùng nhãn thật khi chọn tham số",
                 fontsize=8.5, color="#415970")
        from matplotlib.colors import LinearSegmentedColormap
        ax.imshow(vals, vmin=0, vmax=1, aspect="auto",
                  cmap=LinearSegmentedColormap.from_list("bc", ["#EEF5FA", "#9BD9D1", "#00535D"]))
        ax.set_xticks(range(len(metric_cols)), ["ACC", "NMI", "ARI", "AMI", "FMI", "VM", "Coverage"], weight="bold", fontsize=8.8)
        ax.xaxis.tick_top()
        ax.set_yticks(range(len(keep_sel)), keep_sel["label"], fontsize=8.8)
        ax.tick_params(length=0, pad=5)
        for i in range(vals.shape[0]):
            for j in range(vals.shape[1]):
                v = vals[i, j]
                ax.text(j, i, f"{v:.3f}", ha="center", va="center", fontsize=8.5,
                        color="white" if v >= 0.72 else INK)
        for spine in ax.spines.values():
            spine.set_visible(False)
        _save_fig(fig, directory, "metrics_comparison")


if __name__ == "__main__":
    from .tracking import log_results

    tables = run_experiment()
    tables.save(figures=True)
    cols = ["method", "selection", "clusters", "min_cluster_size", "coverage", "silhouette", "ARI", "AMI", "ACC"]
    print(tables.scores[cols].round(6).to_string(index=False))
    print("\n--- Generalization (80/20 split) ---")
    print(tables.generalization.round(6).to_string(index=False))
    print("W&B", log_results(tables) or "disabled")
