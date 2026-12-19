"""Benchmark ghép Distance riêng, không gọi thí nghiệm đảo cạnh."""
import json
from pathlib import Path
from time import perf_counter_ns

import matplotlib as mpl
import numpy as np
import pandas as pd

from . import config01, config02, data, shape
from .ablation import merge_all_pairs, representatives
from .outputs import result_dir
from .aggregation import aggregate
from .outliers import handle_outliers
from .plots import COLORS, INK, report_figure
from .preprocessing import prepare_data
from .timing import environment, order, summarize

OUTPUT = data.ROOT / "results" / "03_ablation_study"


def _measure(x, params, expected):
    """Trả các lượt đo sau gom trên X và so nhãn với expected ngoài vùng đo."""
    # Chuẩn bị và gom một lần cho cả hai nhánh, ngoài đồng hồ.
    d = prepare_data(x, params["extent"], params["pc1_sign"])
    radius = d.mext * params["radius"]
    grouped = aggregate(d, radius)
    sizes = np.bincount(grouped.labels)
    starts = d.points[grouped.starts]
    original = np.empty_like(grouped.labels)
    original[d.order] = grouped.labels
    limit = radius * params["scale"]

    def one(kind):
        """Đo một nhánh theo đại diện kind, tách tính tâm, ghép và xử lý cụm nhỏ."""
        begin = perf_counter_ns()
        reps = representatives(d.points, grouped.labels, grouped.starts, kind)
        ready = perf_counter_ns()
        components, edges = merge_all_pairs(reps, limit)
        merged = perf_counter_ns()
        transfers = []
        final = handle_outliers(starts, sizes, components, params["min_pts"],
                                params["outliers"], transfers)
        labels = final[original]
        end = perf_counter_ns()
        if not np.array_equal(labels, expected[kind]):
            raise RuntimeError(f"Phân hoạch {kind} khác assignments.csv")
        return dict(representative_ms=(ready-begin)/1e6, merging_ms=(merged-ready)/1e6,
                    outliers_ms=(end-merged)/1e6, branch_ms=(end-begin)/1e6)

    for i, methods in order(("start", "centroid")):
        for position, kind in enumerate(methods, 1):
            timing = one(kind)
            if i >= 0:
                yield dict(method=kind, repeat=i+1, position=position, **timing)


def _plot(summary, folder):
    """Vẽ trung vị và khoảng tứ phân vị từ bảng tổng hợp vào thư mục hình."""
    folder.mkdir(exist_ok=True)
    fig = report_figure((7.2, 4.5))
    axes = fig.subplots(1, 2, sharey=True)
    fig.subplots_adjust(left=.15, right=.97, bottom=.16, top=.78, wspace=.16)
    fig.text(.05, .92, "Chi phí đổi đại diện khi ghép Distance", weight="bold", color=INK, size=14)
    fig.text(.05, .86, "Trung vị và khoảng Q1–Q3 của 20 lượt  ·  Cùng nhóm đầu vào", size=9)
    for ax, stage, title in zip(axes, ("representative", "branch"),
                                ("Tính đại diện", "Toàn nhánh sau gom")):
        for j, (kind, name) in enumerate((("start", "Điểm mở"), ("centroid", "Trọng tâm"))):
            t = summary[(summary.method == kind) & (summary.stage == stage)]
            y = np.arange(len(t))
            ax.errorbar(t.median_ms, y + (j-.5)*.35, fmt="o", ms=4, color=COLORS[j],
                        xerr=[t.median_ms-t.q1_ms, t.q3_ms-t.median_ms], capsize=2, label=name)
            ax.set_yticks(y, t.dataset, fontsize=8)
        ax.set_title(title, fontsize=10)
        ax.tick_params(labelsize=8)
        ax.set_xlabel("Thời gian (ms, thang log)", fontsize=8)
        ax.set_xscale("log")
        ax.xaxis.set_major_locator(mpl.ticker.LogLocator(base=10, subs=[1., 2., 5.]))
        ax.xaxis.set_major_formatter(mpl.ticker.StrMethodFormatter("{x:g}"))
        ax.xaxis.set_minor_formatter(mpl.ticker.NullFormatter())
        ax.grid(axis="x", alpha=.25, which="both")
        ax.spines[["top", "right", "left"]].set_visible(False)
    axes[0].invert_yaxis()
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=2,
               fontsize=8, frameon=False)
    with mpl.rc_context({"pdf.fonttype": 42}):
        fig.savefig(folder / "runtime.png", dpi=360)
        fig.savefig(folder / "runtime.pdf", metadata={"CreationDate": None})


def benchmark(directory=None, *, assignments=None, figures=True):
    """Đọc bảng gốc hoặc nhãn từ notebook. Chỉ ghi các tệp runtime riêng."""
    folder = result_dir(OUTPUT, directory)
    folder.mkdir(parents=True, exist_ok=True)
    if assignments is None:
        assignments = pd.read_csv(OUTPUT / "assignments.csv")
    rows, models = [], {}
    for cfg, load in ((config01, data.load_real), (config02, shape.load_shape)):
        for name in cfg.SETTINGS:
            x, _ = load(name)
            expected = assignments[assignments.dataset == name].sort_values("sample")
            models[name] = cfg.parameters(name, "distance")
            rows.extend(dict(dataset=name, **row) for row in _measure(x, models[name], expected))
    samples = pd.DataFrame(rows)
    summary = summarize(samples)
    config = dict(**environment(), models=models, unit="ms",
                  scope="representatives + all-pairs Distance + outlier treatment and label mapping",
                  excluded="loading, Z-score, PC1, aggregation, checks, reversal, scoring, I/O, W&B")
    samples.to_csv(folder / "runtime_samples.csv", index=False)
    summary.to_csv(folder / "runtime_summary.csv", index=False)
    (folder / "runtime_config.json").write_text(json.dumps(config, indent=2)+"\n", encoding="utf-8")
    if figures:
        _plot(summary, folder / "figures")
    return summary


if __name__ == "__main__":
    print(benchmark().query("stage == 'branch'").round(5).to_string(index=False))
