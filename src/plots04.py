"""Tám hình WDBC. Mọi nội dung lấy từ bảng hoặc X đã kiểm tra SHA-256."""
import matplotlib as mpl
import numpy as np

from .plots import COLORS, INK, _scatter, report_figure
from .wdbc import features, zscore

METHODS = ("dbscan", "distance", "density")
NAMES = ("DBSCAN", "Distance", "Density")
TINTS = (COLORS[3], COLORS[0], COLORS[1])


def _base(height, title, note):
    """Trả khung hình cao height inch, kèm tiêu đề và chú giải ngắn."""
    fig = report_figure((7.2, height))
    fig.text(.04, 1-.32/height, title, size=13, weight="bold")
    fig.text(.04, 1-.56/height, note, size=8.5, color="#415970")
    return fig


def _tidy(ax):
    """Định dạng trục ax theo cùng quy ước màu, lưới và đường viền."""
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(length=2, labelsize=8)
    ax.grid(axis="y", alpha=.18)
    ax.set_axisbelow(True)


def eda(r):
    """Trả hình mô tả đặc trưng, tương quan và phương sai từ kết quả WDBC r."""
    frame = features()
    y = r.predictions.truth
    fig = _base(6.2, "WDBC   /   Cấu trúc dữ liệu",
                f"{len(y)} mẫu   ·   {frame.shape[1]} đặc trưng   ·   Mỗi khối gồm 10 đại lượng cùng thứ tự")
    grid = fig.add_gridspec(3, 2, width_ratios=[1.55, 1], left=.10, right=.965,
                            top=.81, bottom=.09, hspace=.75, wspace=.32)
    ax = fig.add_axes([.10, .305, .45, .52])
    im = ax.imshow(r.tables["correlation"].iloc[:, 1:].to_numpy(dtype=float),
                   cmap="RdBu_r", vmin=-1, vmax=1)
    for i in (9.5, 19.5):
        ax.axhline(i, lw=1, color="white")
        ax.axvline(i, lw=1, color="white")
    for set_ticks in (ax.set_xticks, ax.set_yticks):
        set_ticks([4.5, 14.5, 24.5], ["TB", "SE", "Cực trị"])
    ax.set_title("Tương quan Pearson", size=10)
    fig.colorbar(im, cax=fig.add_axes([.10, .217, .45, .021]),
                 orientation="horizontal", ticks=[-1, -.5, 0, .5, 1])
    ax = fig.add_subplot(grid[0, 1])
    counts = np.bincount(y)
    bars = ax.bar(["M", "B"], counts, width=.58, color=COLORS[:2])
    ax.bar_label(bars, fontsize=8)
    ax.set_ylim(0, max(counts)*1.25)
    ax.set_title("Số mẫu theo nhãn thật", size=9)
    _tidy(ax)
    for i, (column, label) in enumerate([("worst_area", "Diện tích cực trị"), ("fractal_dimension_error", "SE chiều fractal")], 1):
        ax = fig.add_subplot(grid[i, 1])
        v = frame[column]
        bins = np.linspace(v.min(), v.max(), 22)
        ax.hist(v, bins, color=TINTS[i], alpha=.85, edgecolor="white")
        ax.set_title(label + "  ·  thang gốc", fontsize=9, pad=21)
        mu, sd = v.mean(), v.std(ddof=0)
        top = ax.secondary_xaxis("top", functions=(lambda t, m=mu, s=sd: (t-m)/s,
                                                    lambda t, m=mu, s=sd: t*s+m))
        top.tick_params(labelsize=7, length=2, colors=COLORS[2])
        _tidy(ax)
    fig.text(.1, .14, "TB   Trung bình     SE   Sai số chuẩn", fontsize=8)
    fig.text(.1, .10, "Trục trên màu tím biểu diễn Z-score.", fontsize=8, color=COLORS[2])
    fig.text(.1, .06, "Hai thang dùng chung số mẫu trong mỗi khoảng.", fontsize=7.5)
    return fig


def pca(r):
    """Trả hình chiếu 2D của các nhãn đã tính trên đủ 30 chiều trong r."""
    data = {k: r.predictions[k].to_numpy() for k in ("truth", *METHODS)}
    return _scatter("WDBC   /   Phân hoạch", dict(X=zscore(features()), **data), True)


def external(r):
    """Trả hình so điểm ngoại tại tính trên toàn bộ mẫu của r, kể cả nhiễu."""
    fig = _base(3.15, "Độ khớp với nhãn thật", "Tất cả mẫu   ·   ACC nghiêm ngặt không cho phép ghép nhãn nhiễu")
    keys = ["ACC", "ACC_strict", "NMI", "ARI", "AMI", "FMI", "VM"]
    m = r.scores.set_index("method").loc[list(METHODS), keys].to_numpy()
    ax = fig.subplots()
    fig.subplots_adjust(left=.145, right=.975, top=.64, bottom=.1)
    ax.imshow(m, aspect="auto", cmap="PuBuGn", vmin=0, vmax=1)
    ax.set_xticks(range(7), ["ACC", "ACC strict", *keys[2:]])
    ax.set_yticks(range(3), NAMES)
    ax.tick_params(top=True, labeltop=True, bottom=False, labelbottom=False,
                   length=0, pad=6, labelsize=8)
    for (i, j), v in np.ndenumerate(m):
        ax.text(j, i, f"{v:.4f}", ha="center", va="center", fontsize=8,
                color="white" if v > .56 else INK,
                weight="bold" if v == max(m[:, j]) else "normal")
    ax.spines[:].set_visible(False)
    return fig


def internal_plot(r):
    """Trả hình so sánh các chỉ số nội tại trên mẫu được phủ của từng phương pháp."""
    fig = _base(3.35, "Hình học trên các mẫu được gán cụm", "Loại −1 khi tính cả ba chỉ số   ·   Số mẫu trong ngoặc")
    axes = fig.subplots(1, 3, sharey=True)
    fig.subplots_adjust(left=.185, right=.975, bottom=.12, top=.65, wspace=.24)
    t = r.scores.set_index("method").loc[list(METHODS)]
    for ax, key, title in zip(axes, ["silhouette", "DB", "CH"],
                              ["Silhouette ↑", "Davies–Bouldin ↓", "Calinski–Harabasz ↑"]):
        bars = ax.barh(range(3), t[key], height=.55, color=TINTS)
        ax.bar_label(bars, fmt="%.3f" if key != "CH" else "%.1f", fontsize=8, padding=2)
        ax.set_xlim(0, t[key].max()*1.45)
        ax.set_title(title, size=8.5)
        ax.set_yticks(range(3), [f"{m} ({n})" for m, n in zip(NAMES, t.n_internal)])
        _tidy(ax)
    axes[0].invert_yaxis()
    return fig


def coverage(r):
    """Trả hình tỷ lệ mẫu có cụm và mẫu nhiễu theo kết quả đã khóa r."""
    fig = _base(2.8, "Độ phủ và nhiễu", "CLASSIX gán lại nhóm nhỏ   ·   DBSCAN giữ nhiễu   ·   Độ phủ cao không đảm bảo ARI cao")
    ax = fig.subplots()
    fig.subplots_adjust(left=.15, right=.97, bottom=.18, top=.72)
    for i, k in enumerate(METHODS):
        row = r.scores.set_index("method").loc[k]
        ax.barh(i, 100, height=.61, color="#CFD9DF")
        ax.barh(i, 100*row.coverage, height=.61, color=TINTS[i])
        ax.text(2, i, f"{row.coverage:.2%} có cụm     /     {row.noise} nhiễu ({row.noise_ratio:.2%})",
                va="center", color="white", fontsize=9, weight="bold")
    ax.set_yticks(range(3), NAMES)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.xaxis.set_major_formatter(mpl.ticker.PercentFormatter())
    _tidy(ax)
    return fig


def contingency(r):
    """Trả hình bảng chéo giữa lớp thật và cụm dự đoán từ kết quả r."""
    fig = _base(3.45, "Nhãn thật trong mỗi cụm", "Số mẫu   ·   M ác tính, B lành tính   ·   Mã cụm độc lập giữa các phương pháp")
    axes = fig.subplots(1, 3)
    fig.subplots_adjust(left=.115, right=.98, top=.65, bottom=.13, wspace=.55)
    for ax, k, name in zip(axes, METHODS, NAMES):
        frame = r.tables["contingency"].query("method == @k").sort_values("cluster", key=lambda s: s.where(s >= 0, np.inf))
        m = frame[["M", "B"]].to_numpy()
        ax.imshow(m, cmap="Blues", vmin=0, vmax=360, aspect="auto")
        ax.set_xticks([0, 1], ["M", "B"])
        ax.set_yticks(range(len(m)), ["Nhiễu" if j == -1 else f"Cụm {j}" for j in frame.cluster])
        ax.set_ylim(2.5, -.5)
        ax.set_title(name, fontsize=10)
        ax.tick_params(length=0, labelsize=8)
        ax.spines[:].set_visible(False)
        for (i, j), v in np.ndenumerate(m):
            ax.text(j, i, str(v), ha="center", va="center", color="white" if v>180 else INK)
    return fig


def sensitivity(r):
    """Mỗi hàng quét một biến quanh lựa chọn. Giữ phân vị khi đổi min_samples."""
    t = r.tables["parameter_search"].merge(r.tables["posthoc"], on=["candidate", "method"])
    fig = _base(8.6, "Độ nhạy quanh cấu hình đã chọn",
                "Mỗi hàng thay đổi một tham số   ·   Chấm cam là lựa chọn chính   ·   ARI chỉ tính sau khi khóa")
    axes = fig.subplots(7, 4, squeeze=False)
    fig.subplots_adjust(left=.20, right=.975, top=.86, bottom=.10, wspace=.46, hspace=.82)
    specs = [("dbscan", "eps"), ("dbscan", "min_samples"), ("distance", "radius"),
             ("distance", "scale"), ("distance", "min_pts"), ("density", "radius"), ("density", "min_pts")]
    for i, (method, param) in enumerate(specs):
        g = t[t.method == method].copy()
        g["quantile_id"] = g.groupby("min_samples").cumcount()
        winner = g[g.selected].iloc[0]
        fixed = ["min_samples", "quantile_id"] if method == "dbscan" else ["radius", "min_pts", "scale"]
        for col in fixed:
            if col != param and not (param == "eps" and col == "quantile_id") and g[col].notna().any():
                g = g[g[col] == winner[col]]
        for j, field in enumerate(["objective", "clusters", "noise", "ARI"]):
            ax = axes[i, j]
            ax.plot(g[param], g[field], ".-", lw=.9, ms=3.5, color=COLORS[0])
            ax.scatter(winner[param], winner[field], color=COLORS[1], s=18, zorder=4)
            width = g[param].max() - g[param].min()
            ax.set_xlim(g[param].min()-.05*width, g[param].max()+.05*width)
            if field in ("noise", "clusters"):
                ax.set_ylim(-.05*max(1, g[field].max()), max(1, 1.1*g[field].max()))
                ax.yaxis.set_major_locator(mpl.ticker.MaxNLocator(nbins=3, integer=True))
            ax.tick_params(labelsize=7, length=2, pad=1.5)
            ax.spines[["top", "right"]].set_visible(False)
            ax.grid(alpha=.2)
            if i == 0:
                ax.set_title(["Điểm chọn", "Số cụm", "Nhiễu", "ARI"][j], fontsize=9, pad=8)
            if j == 0:
                ax.text(-.51, .5, NAMES[METHODS.index(method)]+"\n"+param, ha="right",
                        va="center", transform=ax.transAxes, fontsize=8)
    fig.text(.04, .044, "Trục ngang theo tham số ghi bên trái. Với min_samples, giữ phân vị của eps, nên eps thay đổi.", fontsize=8)
    fig.text(.04, .021, "Khoảng trống ở cột điểm chọn là cấu hình bị loại. Mỗi ô có thang dọc riêng.", fontsize=8)
    return fig


def runtime(r):
    """Trả hình thời gian fit trung vị và phân vị, tách khỏi chi phí tìm kiếm."""
    fig = _base(4.3, "Thời gian fit và từng bước của CLASSIX",
                "Trung vị và Q1–Q3 theo ms   ·   3 lượt khởi động, 20 lượt đo   ·   Không gồm Z-score và tìm tham số")
    axes = fig.subplots(1, 2, gridspec_kw=dict(width_ratios=[1, 1.2]))
    fig.subplots_adjust(left=.145, right=.975, top=.74, bottom=.23, wspace=.65)
    df = r.tables["runtime"]
    for j, (ax, title) in enumerate(zip(axes, ("Toàn bộ fit", "Các bước CLASSIX"))):
        stages = ["preprocessing", "aggregation", "merging", "outliers", "finalization"]
        for i, method in enumerate(METHODS):
            if j and i == 0:
                continue
            f = df[df.method == method].set_index("stage").loc[stages if j else ["fit"]]
            y = np.arange(5)+(i-1.5)*.32 if j else [i]
            ax.errorbar(f.median_ms, y, xerr=[f.median_ms-f.q1_ms, f.q3_ms-f.median_ms],
                        fmt="o", ms=5, capsize=3, color=TINTS[i], label=NAMES[i])
        ax.set_yticks(range(5 if j else 3), ["Chuẩn bị", "Gom", "Ghép", "Cụm nhỏ", "Nhãn"] if j else NAMES)
        ax.invert_yaxis()
        if j:
            ax.set_xscale("log")
        else:
            ax.set_xlim(left=0)
        ax.set_xlabel("ms, thang log" if j else "ms", size=8)
        ax.set_title(title, fontsize=10)
        _tidy(ax)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=3, frameon=False, fontsize=8)
    return fig


def render(result, directory):
    """Ghi các hình từ result dưới dạng PNG và PDF trong directory."""
    directory.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({"font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42,
                         "text.color": INK, "axes.titlecolor": INK, "axes.labelcolor": INK}):
        plots = [eda, pca, external, internal_plot, sensitivity, coverage, contingency, runtime]
        for name, draw in zip(result.figure_names, plots, strict=True):
            fig = draw(result)
            fig.savefig(directory / f"{name}.png", dpi=360)
            fig.savefig(directory / f"{name}.pdf", metadata={"CreationDate": None})
            fig.clear()
