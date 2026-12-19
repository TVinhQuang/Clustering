"""Biểu đồ ghép cặp theo seed, cùng thang ARI cho cả hai phương pháp."""
import matplotlib as mpl
import numpy as np

from .plots import COLORS, INK, report_figure

LABELS = ("Distance", "Density union")


def plot(detail, summary, directory):
    """Xuất PNG và PDF vector từ bảng từng lượt và thống kê ARI test đã tính."""
    from .stability04 import METHODS, SPLITS
    directory.mkdir(parents=True, exist_ok=True)
    test = detail[detail.split == SPLITS[1]]
    ari = test.pivot(index="seed", columns="method", values="ARI").loc[:, list(METHODS)]
    stats = summary[(summary.split == SPLITS[1]) & (summary.metric == "ARI")].set_index("method")
    with mpl.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "font.size": 8,
                         "text.color": INK, "axes.titlecolor": INK, "axes.axisbelow": True}):
        fig = report_figure((8.6, 4.65))
        fig.text(.055, .914, "WDBC   /   ARI trên tập kiểm tra qua từng lần chia", size=14, weight="bold")
        fig.text(.055, .85, "455 mẫu huấn luyện   ·   114 mẫu kiểm tra   ·   Chọn lại tham số trên từng tập huấn luyện",
                 size=9, color="#405E73")
        left, right = fig.subplots(1, 2, sharey=True, gridspec_kw={"width_ratios": [2.25, 1]})
        fig.subplots_adjust(left=.08, right=.965, bottom=.275, top=.705, wspace=.09)
        for ax, title in zip((left, right), ("So sánh trên cùng tập kiểm tra", "Phân phối ARI")):
            ax.set_title(title, loc="left", pad=10, fontsize=9, weight="bold")
            ax.set_facecolor("#F3F6F9")
            ax.spines[:].set_visible(False)
            ax.grid(axis="y", color="#D5E0E8", lw=.6)
            ax.tick_params(length=0, pad=5)
        left.set_ylabel("ARI", color=INK)
        low = ari.min().min()
        left.set_ylim(min(-.035, low-.04) if np.isfinite(low) else -.035, 1.02)
        pos = np.arange(len(ari))
        left.set_xticks(pos, ari.index, fontsize=7)
        left.set_xlim(-.55, len(pos)-.45)
        # Lệch nhẹ theo trục ngang để thấy cả hai ký hiệu khi ARI gần bằng nhau.
        for j, pair in enumerate(ari.to_numpy()):
            left.plot([j-.10, j+.10], pair, lw=1.35, color="#92A9B8")
        right.set_xticks([0, 1], LABELS, fontsize=7.5)
        right.set_xlim(-.55, 1.55)
        for i, key in enumerate(METHODS):
            col, marker = COLORS[i], ("o", "s")[i]
            left.scatter(pos+(i-.5)*.20, ari[key], s=36 if not i else 26, color=col, marker=marker,
                         edgecolors="white", linewidths=.65, label=LABELS[i], zorder=3+i)
            vals = ari[key].dropna().to_numpy()
            if vals.size:
                right.boxplot(vals, positions=[i], widths=.46, manage_ticks=False,
                              showfliers=False, patch_artist=True,
                              boxprops=dict(facecolor=col+"24", edgecolor=col),
                              medianprops=dict(color=col, linewidth=1.5),
                              capprops=dict(color=col), whiskerprops=dict(color=col))
                jitter = np.linspace(-.13, .13, len(vals))
                right.scatter(i+jitter, vals, marker=marker, s=16, color=col,
                              edgecolors="white", linewidths=.45, zorder=3)
            row = stats.loc[key]
            score = f"{row['mean']:.3f} ± {row['std']:.3f}" if row.valid > 1 else "N/A"
            fig.text(.08+i*.32, .137, f"{LABELS[i]}   {score}", color=col, size=9, weight="bold")
        fig.text(.96, .137, "Trung bình ± độ lệch chuẩn mẫu", ha="right", size=8)
        a, b = (stats.loc[key] for key in METHODS)
        note = (f"{int(a.paired)}/{len(pos)} cặp hợp lệ   ·   Distance thắng {int(a.wins)}"
                f"   ·   Density union thắng {int(b.wins)}   ·   Hòa {int(a.ties)}")
        fig.text(.08, .055, note, fontsize=8.5)
        left.legend(loc="upper right", bbox_to_anchor=(1.02, 1.25), frameon=False,
                    ncol=2, handletextpad=.15, columnspacing=.75, fontsize=7.5)
        fig.savefig(directory / "stability.png", dpi=320)
        fig.savefig(directory / "stability.pdf", metadata={"CreationDate": None})
        fig.clear()
