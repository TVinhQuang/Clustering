"""Thí nghiệm 03 · Ablation study thay điểm khởi đầu bằng trọng tâm khi ghép theo khoảng cách."""

from dataclasses import dataclass
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score

from .aggregation import aggregate
from .classix import CLASSIX
from .config03 import DATASETS, HASHES, SCALES, SEED, load_ablation_case
from .data import ROOT
from .merging import group_centroids
from .metrics import evaluate, noise_metrics
from .plots import INK, _palette
from .preprocessing import prepare_data

OUTPUT = ROOT / "results" / "03_ablation_representative"


@dataclass
class AblationResults:
    """Kết quả ablation study về điểm đại diện khi ghép theo khoảng cách."""

    scores: pd.DataFrame
    comparison: pd.DataFrame
    scale_sweep: pd.DataFrame
    outliers: pd.DataFrame
    config: dict
    predictions: dict
    output: Path

    def save(self, directory=None, *, figures=False) -> None:
        """Lưu các bảng CSV, JSON cấu hình và tùy chọn biểu đồ PNG/PDF."""
        directory = Path(directory or self.output)
        directory.mkdir(exist_ok=True, parents=True)
        for key in ("scores", "comparison", "scale_sweep", "outliers"):
            getattr(self, key).to_csv(
                directory / f"{key}.csv", index=False, float_format="%.12g", lineterminator="\n"
            )
        (directory / "config.json").write_text(
            json.dumps(self.config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        if figures:
            render_ablation_figures(self, directory / "figures")


def _threshold_graph_edges(points: np.ndarray, limit: float) -> set:
    """Trả tập cạnh vô hướng (i, j) với i < j có khoảng cách Euclid <= limit."""
    if len(points) < 2:
        return set()
    diff = points[:, None, :] - points[None, :, :]
    dists = np.linalg.norm(diff, axis=2)
    rows, cols = np.where(np.triu(dists <= limit, k=1))
    return {(int(r), int(c)) for r, c in zip(rows, cols)}


def _policy_row(name: str, representative: str, X: np.ndarray, y: np.ndarray,
                params: dict, model: CLASSIX, scores: dict) -> dict:
    """So sánh outliers='noise' và 'reassign' trên cùng phân nhóm và đồ thị ghép."""
    noise = CLASSIX(**dict(params, outliers="noise", representative=representative)).fit(X)
    if not (np.array_equal(noise.group_labels_, model.group_labels_)
            and np.array_equal(noise.merged_labels_, model.merged_labels_)):
        raise RuntimeError("Kiểm tra chính sách ngoại lai đã làm thay đổi gom hoặc ghép.")
    other = {**evaluate(y, noise.labels_), **noise_metrics(y, noise.labels_)}
    return dict(
        dataset=name,
        representative=representative,
        samples=len(y),
        small_points=noise.n_noise_,
        small_ratio=other["noise_ratio"],
        **{f"{k}_noise": v for k, v in other.items()},
        **{f"{k}_reassign": scores[k] for k in other},
        ARI_gain=scores["ARI"] - other["ARI"],
    )


def run_experiment() -> AblationResults:
    """Chạy ablation study trên 9 bộ dữ liệu với các nhóm ban đầu giữ nguyên hoàn toàn."""
    config = {
        "experiment": "experiment-03-ablation-representative",
        "seed": SEED,
        "ablation_variable": "merging representative ('start' vs 'centroid') with method='distance'",
        "invariants": [
            "identical preprocessing (Z-score ddof=0 for real, raw xy for shape)",
            "identical initial groups G_0..G_{l-1} and threshold scale*R",
            "identical min_pts and outlier reassignment policy",
        ],
        "scales_swept": list(SCALES),
        "sha256": HASHES,
        "python": platform.python_version(),
        "dependencies": {
            lib: version(lib) for lib in ("numpy", "scipy", "pandas", "scikit-learn", "matplotlib")
        },
        "models": {},
        "datasets": {},
    }
    score_rows, comp_rows, sweep_rows, outlier_rows, predictions = [], [], [], [], {}

    for name in DATASETS:
        X, y, base_params, domain = load_ablation_case(name)
        config["datasets"][name] = dict(domain=domain, samples=len(y), features=X.shape[1])
        config["models"][name] = base_params

        # Tính thống kê dịch chuyển từ điểm khởi đầu tới trọng tâm trên đúng dữ liệu đã chuẩn bị.
        prep = prepare_data(X, extent=base_params["extent"], pc1_sign=base_params["pc1_sign"])
        R = float(base_params["radius"]) * prep.mext
        groups = aggregate(prep, R)
        starts_pts = prep.points[groups.starts]
        centroid_pts = group_centroids(prep.points, groups.labels, len(groups.starts))
        shifts_over_R = np.linalg.norm(centroid_pts - starts_pts, axis=1) / R if R > 0 else np.zeros(len(starts_pts))

        limit = float(base_params["scale"]) * R
        start_graph = _threshold_graph_edges(starts_pts, limit)
        centroid_graph = _threshold_graph_edges(centroid_pts, limit)

        models = {}
        scores_by_rep = {}
        for rep in ("start", "centroid"):
            model = CLASSIX(**dict(base_params, representative=rep)).fit(X)
            models[rep] = model
            row = dict(
                dataset=name,
                domain=domain,
                representative=rep,
                clusters=len(np.unique(model.labels_[model.labels_ != -1])),
                **noise_metrics(y, model.labels_),
                **evaluate(y, model.labels_),
                fit_s=model.fit_time_,
                groups=model.n_groups_,
                spanning_edges=len(model.merge_edges_),
                pairs_merging=model.distance_counts_["merging"],
            )
            score_rows.append(row)
            scores_by_rep[rep] = row
            outlier_rows.append(_policy_row(name, rep, X, y, base_params, model, row))

        # Kiểm tra bất biến cốt lõi: hai biến thể chia đúng một tập nhóm ban đầu.
        if not (
            np.array_equal(models["start"].group_labels_, models["centroid"].group_labels_)
            and np.array_equal(models["start"].start_indices_, models["centroid"].start_indices_)
        ):
            raise RuntimeError(f"Nhóm ban đầu bị thay đổi trên {name}.")

        alt_start = CLASSIX(**dict(base_params, pc1_sign="largest_loading", representative="start")).fit(X)
        alt_cent = CLASSIX(**dict(base_params, pc1_sign="largest_loading", representative="centroid")).fit(X)

        comp_rows.append(dict(
            dataset=name,
            domain=domain,
            groups=models["start"].n_groups_,
            R=R,
            mean_shift_over_R=float(shifts_over_R.mean()),
            max_shift_over_R=float(shifts_over_R.max()),
            graph_edges_start=len(start_graph),
            graph_edges_centroid=len(centroid_graph),
            common_graph_edges=len(start_graph & centroid_graph),
            start_only_graph_edges=len(start_graph - centroid_graph),
            centroid_only_graph_edges=len(centroid_graph - start_graph),
            spanning_edges_start=len(models["start"].merge_edges_),
            spanning_edges_centroid=len(models["centroid"].merge_edges_),
            clusters_start=scores_by_rep["start"]["clusters"],
            clusters_centroid=scores_by_rep["centroid"]["clusters"],
            ARI_start=scores_by_rep["start"]["ARI"],
            ARI_centroid=scores_by_rep["centroid"]["ARI"],
            ARI_delta=scores_by_rep["centroid"]["ARI"] - scores_by_rep["start"]["ARI"],
            AMI_start=scores_by_rep["start"]["AMI"],
            AMI_centroid=scores_by_rep["centroid"]["AMI"],
            AMI_delta=scores_by_rep["centroid"]["AMI"] - scores_by_rep["start"]["AMI"],
            ACC_start=scores_by_rep["start"]["ACC"],
            ACC_centroid=scores_by_rep["centroid"]["ACC"],
            ACC_delta=scores_by_rep["centroid"]["ACC"] - scores_by_rep["start"]["ACC"],
            ARI_start_vs_centroid=adjusted_rand_score(models["start"].labels_, models["centroid"].labels_),
            ARI_default_sign_start=adjusted_rand_score(y, alt_start.labels_),
            ARI_default_sign_centroid=adjusted_rand_score(y, alt_cent.labels_),
            pairs_merging_start=models["start"].distance_counts_["merging"],
            pairs_merging_centroid=models["centroid"].distance_counts_["merging"],
            merging_s_start=models["start"].timings_["merging"],
            merging_s_centroid=models["centroid"].timings_["merging"],
            fit_s_start=models["start"].fit_time_,
            fit_s_centroid=models["centroid"].fit_time_,
        ))

        predictions[name] = {
            "X": X,
            "truth": y,
            "domain": domain,
            "start": models["start"].labels_,
            "centroid": models["centroid"].labels_,
        }

        for scale in SCALES:
            for rep in ("start", "centroid"):
                m_sc = CLASSIX(**dict(base_params, scale=float(scale), representative=rep)).fit(X)
                sc_eval = evaluate(y, m_sc.labels_)
                sweep_rows.append(dict(
                    dataset=name,
                    domain=domain,
                    scale=float(scale),
                    representative=rep,
                    clusters=m_sc.n_clusters_,
                    spanning_edges=len(m_sc.merge_edges_),
                    ARI=sc_eval["ARI"],
                    AMI=sc_eval["AMI"],
                    ACC=sc_eval["ACC"],
                    FMI=sc_eval["FMI"],
                    VM=sc_eval["VM"],
                    pairs_merging=m_sc.distance_counts_["merging"],
                    fit_s=m_sc.fit_time_,
                ))

    out_dir = Path(os.getenv("CLASSIX_OUTPUT") or OUTPUT)
    return AblationResults(
        scores=pd.DataFrame(score_rows),
        comparison=pd.DataFrame(comp_rows),
        scale_sweep=pd.DataFrame(sweep_rows),
        outliers=pd.DataFrame(outlier_rows),
        config=config,
        predictions=predictions,
        output=out_dir,
    )


def _save_fig(fig: plt.Figure, directory: Path, stem: str) -> None:
    """Kiểm tra tràn khung và xuất đồng thời PNG 360 dpi và PDF vector."""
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


def render_ablation_figures(result: AblationResults, directory: Path) -> None:
    """Vẽ 3 hình tổng hợp cho Thí nghiệm 03: chênh lệch ARI, quét scale và các ca tiêu biểu."""
    directory.mkdir(parents=True, exist_ok=True)
    comp = result.comparison
    with mpl.rc_context({
        "font.family": "DejaVu Sans", "pdf.fonttype": 42,
        "text.color": INK, "axes.titlecolor": INK,
        "xtick.color": INK, "ytick.color": INK,
    }):
        # 1. Paired ARI comparison + delta at fixed scale=1.5
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 4.7), gridspec_kw={"width_ratios": [1.35, 1.0]})
        fig.subplots_adjust(left=0.14, right=0.97, top=0.75, bottom=0.14, wspace=0.34)
        fig.text(0.04, 0.925, "Ảnh hưởng của điểm đại diện khi ghép theo khoảng cách (scale = 1,5)",
                 fontsize=12.5, weight="bold")
        fig.text(0.04, 0.875, "Giữ nguyên các nhóm ban đầu, bán kính R và ngưỡng ghép; chỉ đổi đại diện từ khởi đầu sang trọng tâm",
                 fontsize=8.5, color="#415970")

        y_pos = np.arange(len(comp))[::-1]
        h = 0.34
        ax1.barh(y_pos + h / 2, comp["ARI_start"], height=h, color="#007878", label="Điểm khởi đầu (start)")
        ax1.barh(y_pos - h / 2, comp["ARI_centroid"], height=h, color="#C85610", label="Trọng tâm nhóm (centroid)")
        ax1.set_yticks(y_pos, comp["dataset"], fontsize=8.8)
        ax1.set_xlim(0, 1.08)
        ax1.set_xlabel("ARI so với nhãn thật", fontsize=9)
        ax1.set_title("Chất lượng phân cụm (ARI)", fontsize=10, weight="bold", pad=26)
        ax1.legend(loc="lower left", bbox_to_anchor=(0.0, 1.01), ncol=2, frameon=True, fontsize=8)
        ax1.set_facecolor("#F3F6F9")
        for spine in ("top", "right"):
            ax1.spines[spine].set_visible(False)

        delta = comp["ARI_delta"]
        bar_colors = ["#007878" if v >= 0 else "#A43519" for v in delta]
        ax2.barh(y_pos, delta, height=0.55, color=bar_colors)
        ax2.axvline(0, color=INK, lw=1.0)
        ax2.set_yticks(y_pos, comp["dataset"], fontsize=8.8)
        ax2.set_xlim(-1.14, 0.16)
        ax2.set_xlabel("ΔARI = ARI(centroid) − ARI(start)", fontsize=9)
        ax2.set_title("Mức thay đổi ARI", fontsize=10, weight="bold", pad=26)
        ax2.set_facecolor("#F3F6F9")
        for yp, dv in zip(y_pos, delta):
            offset = -0.025 if dv < 0 else 0.025
            ha = "right" if dv < 0 else "left"
            ax2.text(dv + offset, yp, f"{dv:+.3f}", va="center", ha=ha, fontsize=7.8)
        for spine in ("top", "right"):
            ax2.spines[spine].set_visible(False)
        _save_fig(fig, directory, "ablation_ari_delta")

        # 2. 3x3 Scale sweep (scale in [1.0, 2.0])
        fig, axes = plt.subplots(3, 3, figsize=(9.6, 7.6), sharex=True, sharey=True)
        fig.subplots_adjust(left=0.07, right=0.97, top=0.85, bottom=0.10, wspace=0.16, hspace=0.30)
        fig.text(0.05, 0.94, "Độ nhạy theo ngưỡng ghép scale ∈ [1,0; 2,0]", fontsize=13.5, weight="bold")
        fig.text(0.05, 0.895, "Ở scale = 1,0, start luôn có 0 cạnh ghép vì khoảng cách các điểm khởi đầu > R, còn centroid đã ghép được nhóm gần nhau",
                 fontsize=8.5, color="#415970")

        sweep = result.scale_sweep
        for ax, name in zip(axes.flat, DATASETS):
            sub = sweep[sweep["dataset"] == name]
            for rep, color, marker, label in (
                ("start", "#007878", "o", "start"),
                ("centroid", "#C85610", "s", "centroid"),
            ):
                part = sub[sub["representative"] == rep].sort_values("scale")
                ax.plot(part["scale"], part["ARI"], color=color, marker=marker, markersize=3.8, lw=1.6, label=label)
            ax.axvline(1.5, color="#657C8A", ls="--", lw=0.9)
            ax.set_title(name, fontsize=9.8, weight="bold", pad=6)
            ax.set_ylim(-0.05, 1.08)
            ax.set_xlim(0.95, 2.05)
            ax.set_facecolor("#F3F6F9")
            ax.tick_params(labelsize=7.5)
            for spine in ("top", "right"):
                ax.spines[spine].set_visible(False)
        axes[0, 0].legend(loc="lower right", fontsize=8, frameon=True)
        fig.text(0.5, 0.03, "Hệ số scale    ·    Đường nét đứt: scale = 1,5 theo bài báo", ha="center", fontsize=8.8)
        fig.text(0.02, 0.48, "ARI", rotation=90, va="center", fontsize=9.5)
        _save_fig(fig, directory, "scale_sweep")

        # 3. Visual comparison on the 3 datasets with largest ARI drop (Flame, Spiral, Aggregation)
        top3 = comp.assign(abs_delta=comp["ARI_delta"].abs()).nlargest(3, "abs_delta")["dataset"].tolist()
        fig, axes = plt.subplots(3, 3, figsize=(8.4, 8.5))
        fig.subplots_adjust(left=0.09, right=0.98, top=0.815, bottom=0.055, wspace=0.14, hspace=0.30)
        fig.text(0.05, 0.948, "Ba bộ dữ liệu biến động mạnh nhất khi thay điểm đại diện", fontsize=13, weight="bold")
        fig.text(0.05, 0.908, "Cùng nhóm ban đầu (R cố định) nhưng trọng tâm có thể làm cầu nối qua khe hở (Flame) hoặc đứt chuỗi cong (Spiral)",
                 fontsize=8.3, color="#415970")

        col_titles = [("truth", "Nhãn thật"), ("start", "CLASSIX · Điểm khởi đầu"), ("centroid", "CLASSIX · Trọng tâm")]
        for r_idx, name in enumerate(top3):
            sample = result.predictions[name]
            raw_x, truth = sample["X"], sample["truth"]
            xy = PCA(n_components=2, svd_solver="full").fit_transform(raw_x) if sample["domain"] == "real" else raw_x
            pad = np.ptp(xy, axis=0) * 0.065
            for c_idx, (key, title) in enumerate(col_titles):
                ax = axes[r_idx, c_idx]
                pred = sample[key]
                palette = _palette(truth, pred)
                for k_id, color in palette.items():
                    layer = xy[pred == k_id]
                    ax.scatter(*layer.T, s=8, color=color, alpha=0.9, lw=0.2, edgecolors="white")
                ax.set_xlim(xy[:, 0].min() - pad[0], xy[:, 0].max() + pad[0])
                ax.set_ylim(xy[:, 1].min() - pad[1], xy[:, 1].max() + pad[1])
                ax.set_aspect("equal", adjustable="box")
                ax.set_facecolor("#F3F6F9")
                ax.tick_params(labelsize=6.5, length=0)
                for spine in ax.spines.values():
                    spine.set_visible(False)
                if r_idx == 0:
                    ax.set_title(title, fontsize=9.8, weight="bold", pad=16)
                if c_idx == 0:
                    ax.set_ylabel(name, fontsize=9.8, weight="bold", labelpad=8)
                ax.text(0.5, 1.03, f"ARI {adjusted_rand_score(truth, pred):.3f} · {len(palette)} cụm",
                        transform=ax.transAxes, ha="center", fontsize=7.6, color="#415970")
        _save_fig(fig, directory, "representative_cases")


if __name__ == "__main__":
    from .tracking import log_results

    tables = run_experiment()
    tables.save(figures=True)
    print(tables.comparison[["dataset", "groups", "graph_edges_start", "graph_edges_centroid",
                             "clusters_start", "clusters_centroid", "ARI_start", "ARI_centroid", "ARI_delta"]].round(6).to_string(index=False))
    print("W&B", log_results(tables) or "disabled")
