"""Biểu đồ hậu nghiệm của TN04. Không nội suy qua cấu hình thiếu."""
import matplotlib as mpl
import numpy as np

from .plots import INK, report_figure
from .plots04 import METHODS, NAMES, TINTS


def plot(summary, stem):
    """Ghi đường ARI, NMI, Silhouette và độ phủ theo τ, để trống điểm thiếu."""
    stem.parent.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                         "text.color": INK, "axes.titlecolor": INK}):
        fig = report_figure((7.2, 5.7))
        axes = fig.subplots(2, 2)
        fig.subplots_adjust(left=.085, right=.965, top=.765, bottom=.18, hspace=.55, wspace=.24)
        fig.text(.05, .935, "WDBC   /   Ngưỡng kích thước cụm", size=14, weight="bold")
        fig.text(.05, .885, "Phân tích hậu nghiệm   ·   0% là quy tắc gốc   ·   Chọn bằng J trước khi chấm nhãn",
                 size=8.5)
        ticks = np.sort(summary.tau.unique()) * 100
        for ax, (key, title) in zip(axes.flat, [("ARI", "ARI"), ("NMI", "NMI"),
                                               ("silhouette", "Silhouette"), ("coverage", "Độ phủ")]):
            for i, method in enumerate(METHODS):
                s = summary[summary.method == method].sort_values("tau")
                # Vòng tròn lớn và hình thoi nhỏ vẫn phân biệt được khi phủ trùng 100%.
                ax.plot(100*s.tau, s[key], color=TINTS[i], label=NAMES[i], lw=1.5,
                        ls=["-", "-", "--"][i], marker=["s", "o", "D"][i], ms=[4.8, 8, 4][i],
                        mfc="white" if i == 1 else TINTS[i], mew=1.25)
                for level in s.loc[s.candidate.isna(), "tau"]:
                    ax.text(level*100, .12, "N/A", ha="center", va="center", color=TINTS[i],
                            fontsize=8, weight="bold", transform=ax.get_xaxis_transform())
            ax.set_title(title, fontsize=10, weight="bold")
            ax.set_xticks(ticks, [f"{v:g}%".replace(".", ",") for v in ticks])
            ax.set_xlim(-.6, 10.95)
            if key == "coverage":
                ax.set_ylim(.455, 1.065)
                ax.yaxis.set_major_formatter(mpl.ticker.PercentFormatter(1, decimals=0))
            else:
                ax.set_ylim(-.045, .76)
            ax.tick_params(length=0, pad=4, labelsize=8)
            ax.grid(axis="y", alpha=.23)
            ax.spines[:].set_visible(False)
            ax.set_facecolor("#F4F7FA")
        fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="upper center",
                   bbox_to_anchor=(.5, .875), ncol=3, fontsize=9, frameon=False)
        fig.text(.5, .084, "τ   /   Cỡ cụm nhỏ nhất chia cho số mẫu có cụm", ha="center", size=9)
        fig.text(.5, .035, "N/A   DBSCAN không có cấu hình hợp lệ ở 10%. Hai biến thể CLASSIX cùng phủ 100%.",
                 ha="center", size=8)
        fig.savefig(stem.with_suffix(".png"), dpi=360)
        fig.savefig(stem.with_suffix(".pdf"), metadata={"CreationDate": None})
        fig.clear()
