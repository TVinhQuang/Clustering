"""Hình thực nghiệm 03. Chỉ dùng PCA và nhãn thật sau khi đã phân cụm."""

import matplotlib as mpl
from matplotlib.patches import Rectangle
import numpy as np
from sklearn.decomposition import PCA

from .plots import INK, palette, report_figure
from .experiment03 import METRICS

BLUE = "#136585"
RED = "#B64219"
GREEN = "#007862"
GRAY = "#476074"


def _header(fig, title, note):
    """Đặt tiêu đề và ghi chú về phạm vi so sánh lên hình fig."""
    fig.text(.04, .94, title, weight="bold", size=16)
    fig.text(.04, .895, note, color=GRAY, size=9)


def _metrics(result):
    """So độ lớn ARI và sáu chênh lệch. Giữ số nhỏ để thấy cả hai dấu."""
    frame = result.comparison
    fig = report_figure((9, 5.6))
    _header(fig, "Ảnh hưởng của điểm đại diện", "Chín bộ dữ liệu   /   "
            "Δ = trọng tâm − điểm mở    ·    Giá trị dương có lợi cho trọng tâm")
    ax = fig.add_axes([.035, .135, .935, .70])
    ax.set(xlim=(0, 12), ylim=(len(frame) - .46, -1.16))
    ax.axis("off")
    for x, label, color in [(0.07, "Dữ liệu", INK), (2.32, "ARI mở", BLUE),
                             (3.45, "ARI tâm", RED)]:
        ax.text(x, -.80, label, ha="left" if x < 1 else "center",
                weight="bold", size=9, color=color)
    for col, metric in enumerate(METRICS):
        ax.text(4.76 + 1.30 * col, -.80, "Δ" + metric, size=9, weight="bold", ha="center")
    for i, row in enumerate(frame.itertuples()):
        if i % 2 == 0:
            ax.add_patch(Rectangle((0, i-.46), 4.04, .92, color="#F0F4F7"))
        ax.text(.07, i, row.dataset, va="center", size=9.2, weight="bold")
        for pos, value, color in [(2.32, row.ARI_start, BLUE), (3.45, row.ARI_centroid, RED)]:
            ax.text(pos, i, f"{value:.4f}", color=color, size=9.2, va="center", ha="center")
        for col, metric in enumerate(METRICS):
            delta = getattr(row, f"delta_{metric}")
            x = 4.76 + 1.30 * col
            color = GREEN if delta > 0 else RED
            alpha = .045 + .94 * min(abs(delta)/.52, 1.) ** .55
            ax.add_patch(Rectangle((x-.632, i-.46), 1.264, .92, fc=color, alpha=alpha))
            label = f"{delta:+.4f}" if abs(delta) > 5e-5 else "0"
            ax.text(x, i, label, va="center", ha="center", size=9.1,
                    color="white" if alpha >= .72 else INK)
    fig.text(.04, .055, "Hai cột ARI là điểm tuyệt đối. Sáu cột Δ dùng màu cam cho mức giảm, "
             "màu xanh cho mức tăng.", size=8.8, color=GRAY)
    return fig


def _panels(result, names, project):
    """Vẽ cùng tọa độ cho ba phân hoạch trong từng hàng."""
    fig = report_figure((8.4, 8.55))
    axes = fig.subplots(3, 3)
    _header(fig, "Dữ liệu thực" if project else "Dữ liệu Shape",
            "Chiếu PCA để vẽ, giữ đủ chiều khi phân cụm." if project else
            "Tọa độ gốc với cùng tỷ lệ hai trục. Đọc từng hàng từ trái sang phải.")
    fig.subplots_adjust(left=.076, right=.97, top=.795, bottom=.079, wspace=.12, hspace=.4)
    for x, label in zip((.214, .523, .83), ("Nhãn thật", "Điểm mở", "Trọng tâm")):
        fig.text(x, .843, label, ha="center", weight="bold", size=11)
    rows = result.scores.set_index(["dataset", "method"])
    for axes_row, name in zip(axes, names):
        X, y, trial = result.trials[name]
        xy = PCA(n_components=2, svd_solver="full").fit_transform(X) if project else X
        for ax, key, labels in zip(axes_row, ("truth", "start", "centroid"),
                                   (y, trial.start.labels, trial.centroid.labels)):
            colors = palette(y, labels)
            for k, color in colors.items():
                ax.scatter(*xy[labels == k].T, s=10 if len(y) < 450 else 6,
                           c=color, ec="white", linewidths=.18)
            if np.any(labels == -1):
                ax.scatter(*xy[labels == -1].T, s=12, marker="x", c=INK)
            ax.set_aspect("equal", adjustable="box")
            ax.set_facecolor("#F3F6F9")
            ax.set(xticks=[], yticks=[])
            for spine in ax.spines.values():
                spine.set_visible(False)
            if key == "truth":
                title = f"{name}  ·  {len(colors)} lớp"
            else:
                r = rows.loc[(name, key)]
                title = f"ARI {r.ARI:.4f}  ·  {int(r.clusters)} cụm"
            ax.set_title(title, fontsize=9.3, weight="bold" if key == "truth" else "normal")
    fig.text(.5, .028, "Màu được ghép với lớp thật sau khi chấm điểm. Mỗi màu biểu thị một cụm.",
             ha="center", size=8.8, color=GRAY)
    return fig


def flame_edges(result):
    """Lấy các cạnh mới trên Flame mà bỏ riêng từng cạnh sẽ đổi số cụm."""
    rows = result.edges.query("dataset == 'Flame' and change == 'added'")
    count = result.comparison.set_index("dataset").loc["Flame", "clusters_centroid"]
    return rows.loc[rows.clusters_if_reverted != count]


def _bridge(result):
    """Phóng to các đại diện có liên kết làm đổi số cụm trên Flame."""
    X, _, trial = result.trials["Flame"]
    changed = flame_edges(result)
    ids = np.union1d(changed.i, changed.j)
    coords = [v.centers + X.mean(axis=0) for v in (trial.start, trial.centroid)]
    focus = np.vstack([c[ids] for c in coords]) if len(ids) else X
    lo, hi = focus.min(axis=0) - .8, focus.max(axis=0) + .8
    fig = report_figure((8.4, 6.4))
    axes = fig.subplots(1, 2)
    _header(fig, "Flame  /  Các cạnh nối hai vùng", f"Ngưỡng ghép {trial.limit:.4f}    ·    "
            "Chỉ vẽ các cạnh mới mà bỏ riêng từng cạnh sẽ đổi số cụm cuối.")
    fig.subplots_adjust(left=.055, right=.945, top=.79, bottom=.35, wspace=.12)
    for col, (ax, points, color) in enumerate(zip(axes, coords, [BLUE, RED])):
        ax.scatter(*X.T, c="#A1B3C5", s=15, ec="white", lw=.4)
        ax.set(xlim=(lo[0], hi[0]), ylim=(lo[1], hi[1]), xticks=[], yticks=[])
        ax.set_aspect("equal", adjustable="box")
        ax.set_facecolor("#F1F5F8")
        for spine in ax.spines.values():
            spine.set_visible(False)
        for e in changed.itertuples():
            ax.plot(*points[[e.i, e.j]].T, color=color, ls="-" if col else "--", lw=2)
        for idx in ids:
            ax.scatter(*points[idx], c=color, s=80, ec="white", lw=1.2, zorder=3)
            ax.annotate(str(idx), points[idx], xytext=(0, 11), textcoords="offset points",
                        color=color, size=10, weight="bold", ha="center")
        label = "Trọng tâm  ·  Có cạnh" if col else "Điểm mở  ·  Chưa nối"
        ax.set_title(label, size=11, color=color, weight="bold", pad=9)
    xs = [.12, .29, .48, .69, .87]
    for x, label in zip(xs, ["ID nhóm", "D điểm mở", "D trọng tâm", "Cụm khi bỏ", "ARI khi bỏ"]):
        fig.text(x, .273, label, ha="center", weight="bold", size=9.3)
    for n, e in enumerate(changed.itertuples()):
        for x, label in zip(xs, [f"{e.i} – {e.j}", f"{e.start_distance:.4f}",
                                f"{e.centroid_distance:.4f}", str(e.clusters_if_reverted),
                                f"{e.ARI_if_reverted:.4f}"]):
            fig.text(x, .211 - .052*n, label, ha="center", size=10)
    fig.text(.5, .055, "D là khoảng cách Euclid. Mỗi hàng chỉ bỏ một cạnh của đồ thị trọng tâm, "
             "sau đó gán lại cụm nhỏ.", ha="center", size=8.6, color=GRAY)
    return fig


def render(result, directory):
    """Ghi 5 hình PNG 360 dpi và PDF vector, đóng từng hình sau khi xuất."""
    directory.mkdir(parents=True, exist_ok=True)
    names = list(result.trials)
    with mpl.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                         "text.color": INK, "axes.titlecolor": INK}):
        for i, stem in enumerate(result.figure_names):
            if stem == "metrics":
                fig = _metrics(result)
            elif stem == "Flame_bridge":
                fig = _bridge(result)
            else:
                fig = _panels(result, names[3*i-3:3*i], stem == "real")
            try:
                fig.savefig(directory / f"{stem}.png", dpi=360)
                fig.savefig(directory / f"{stem}.pdf", metadata={"CreationDate": None})
            finally:
                fig.clear()
