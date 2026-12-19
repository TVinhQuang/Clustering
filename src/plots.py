"""Hình 2 × 2 và bản đồ nhiệt cho báo cáo. Không thay đổi nhãn phân cụm."""

from pathlib import Path

import matplotlib as mpl
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score
from sklearn.metrics.cluster import contingency_matrix

COLORS = ["#007878", "#C85610", "#7153B5", "#2272BF", "#B5346A", "#698423",
          "#946529", "#CB9228", "#426077", "#864468"]
NAMES = {"truth": "Nhãn thật", "dbscan": "DBSCAN", "distance": "CLASSIX Distance",
         "density": "CLASSIX Density"}
INK = "#142D43"


def report_figure(figsize):
    """Tạo hình để lưu tệp mà không cần Tk hoặc đổi backend của notebook."""
    fig = Figure(figsize=figsize)
    FigureCanvasAgg(fig)
    return fig


def palette(y, labels):
    """Ghép màu theo giao lớn nhất, dùng màu riêng cho cụm thừa, tách nhiễu."""
    valid = labels != -1
    groups = np.unique(labels[valid])
    if not len(groups):
        return {}
    counts = contingency_matrix(y[valid], labels[valid])
    rows, cols = linear_sum_assignment(counts, maximize=True)
    ids = np.unique(y[valid])
    palette = {groups[c]: COLORS[np.searchsorted(np.unique(y), ids[r])] for r, c in zip(rows, cols)}
    spare = iter([c for c in COLORS if c not in palette.values()])
    for label in groups:
        if label not in palette:
            palette[label] = next(spare, "#657C8A")
    return palette


def _scatter(name, samples, project):
    """Vẽ bốn phân hoạch trên cùng tọa độ, phép chiếu chỉ phục vụ hiển thị."""
    x, truth = samples["X"], samples["truth"]
    if project:
        pca = PCA(n_components=2, svd_solver="full")
        xy = pca.fit_transform(x)
        variance = pca.explained_variance_ratio_.sum()
        note = f"PCA 2D  /  {variance:.1%} phương sai  ·  Fit trên {x.shape[1]} đặc trưng"
    else:
        xy = x
        note = "Hai tọa độ gốc  /  cùng tỷ lệ trục trong cả bốn khung"
    fig = report_figure((7.2, 6.45))
    axes = fig.subplots(2, 2, sharex=True, sharey=True)
    fig.subplots_adjust(left=.074, right=.98, top=.805, bottom=.105, wspace=.12, hspace=.44)
    fig.text(.055, .936, name, fontsize=17, weight="bold")
    fig.text(.055, .893, f"{len(x)} mẫu    ·    {note}", fontsize=9, color="#415970")
    pad = np.ptp(xy, axis=0) * .065
    for ax, (method, label) in zip(axes.flat, NAMES.items()):
        pred = samples[method]
        colors = palette(truth, pred)
        noise = pred == -1
        for k, color in colors.items():
            layer = xy[pred == k]
            ax.scatter(*layer.T, s=11 if len(x) < 450 else 7, color=color, alpha=.9,
                       linewidth=.2, edgecolors="white", zorder=2)
        if noise.any():
            ax.scatter(*xy[noise].T, marker="x", color="#293544", linewidth=.8, s=12, zorder=3)
        ax.set_xlim(xy[:, 0].min()-pad[0], xy[:, 0].max()+pad[0])
        ax.set_ylim(xy[:, 1].min()-pad[1], xy[:, 1].max()+pad[1])
        ax.set_aspect("equal", adjustable="box")
        ax.set_title(label, fontsize=10.5, weight="bold", pad=19)
        ax.text(.5, 1.032, f"ARI {adjusted_rand_score(truth, pred):.3f}    ·    "
                f"{len(colors)} cụm    ·    {noise.sum()} nhiễu",
                transform=ax.transAxes, ha="center", fontsize=8.5, color="#415970")
        ax.set_facecolor("#F3F6F9")
        ax.tick_params(labelsize=7, length=0, pad=3)
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.text(.5, .031, "Màu biểu thị cụm, căn theo nhãn thật để dễ so sánh.    ×  Điểm nhiễu",
             ha="center", fontsize=8.5)
    return fig


def _heatmap(result, errors):
    """Vẽ từng ô bằng số thực tế, thang điểm chung cho từng loại biểu đồ."""
    cols = ["ARI", "AMI", "FMI", "VM"] if errors else ["ACC", "NMI", "ARI", "AMI", "FMI", "VM"]
    scores = result.scores.query("source != 'author'").set_index(["dataset", "method"])
    if errors:
        cells = result.comparison.pivot(index=["dataset", "method"], columns="metric",
                                        values="relative_error_pct").reindex(scores.index)
    else:
        cells = scores
    values = cells[cols].to_numpy()
    size = 1.58 + len(values) * .305
    fig = report_figure((7.2, size))
    ax = fig.subplots()
    fig.subplots_adjust(left=.37, right=.97, top=1-1.21/size, bottom=.35/size)
    title = "Sai lệch tương đối (%)" if errors else "Chất lượng phân cụm"
    tip = "So với giá trị in trong bài báo  ·  Càng thấp càng tốt" if errors else (
        "Tất cả mẫu, kể cả nhiễu  ·  Càng cao càng tốt")
    fig.text(.035, 1-.34/size, title, fontsize=15, weight="bold")
    fig.text(.035, 1-.61/size, tip, fontsize=9, color="#415970")
    colors = ["#FFF6EC", "#FFD096", "#A43519"] if errors else ["#EEF5FA", "#9BD9D1", "#00535D"]
    scale = max(1., float(values.max())) if errors else 1.
    ax.imshow(values, vmin=0, vmax=scale, aspect="auto",
              cmap=LinearSegmentedColormap.from_list("scores", colors))
    ax.set_xticks(range(len(cols)), cols, weight="bold")
    ax.xaxis.tick_top()
    ax.set_yticks([])
    ax.tick_params(length=0, pad=6, labelsize=9)
    for i, (dataset, method) in enumerate(scores.index):
        if i % 3 == 0:
            ax.text(-.565, i + 1, dataset, transform=ax.get_yaxis_transform(),
                    va="center", fontsize=9.4, weight="bold")
            if i:
                ax.axhline(i-.5, lw=3, color="white")
        ax.text(-.04, i, NAMES[method].removeprefix("CLASSIX "),
                transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=9)
        for j, v in enumerate(values[i]):
            ax.text(j, i, f"{v:.3f}", ha="center", va="center", fontsize=8.7,
                    color="white" if v/scale >= .76 else INK)
    for spine in ax.spines.values():
        spine.set_visible(False)
    return fig


def render(result, directory: Path):
    """Xuất mỗi hình thành PNG 360 dpi và PDF vector nhúng phông chữ."""
    directory.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                         "text.color": INK, "axes.titlecolor": INK,
                         "xtick.color": INK, "ytick.color": INK}):
        for name in [*result.predictions, "metrics", "relative_error"]:
            if name in result.predictions:
                project = result.config["experiment"].startswith("experiment-01")
                fig = _scatter(name, result.predictions[name], project)
            else:
                fig = _heatmap(result, errors=name == "relative_error")
            fig.canvas.draw()
            for axis in fig.axes:
                for label in axis.texts:
                    box = label.get_window_extent(fig.canvas.get_renderer())
                    if box.x0 < 0 or box.x1 > fig.bbox.width:
                        raise ValueError(f"Nhãn tràn khung trên hình {name}")
            fig.savefig(directory / f"{name}.png", dpi=360)
            fig.savefig(directory / f"{name}.pdf", metadata={"CreationDate": None})
            fig.clear()
