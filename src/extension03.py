"""TN03 bổ sung · So đại diện tối ưu theo PC1 với đối chứng xét mọi cặp."""
import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

from . import CLASSIX, data, shape
from .ablation import merge_all_pairs, representatives
from .aggregation import aggregate
from .config03 import DATASETS, SCALES, load_ablation_case
from .experiment03 import OUTPUT
from .metrics import evaluate, noise_metrics
from .outliers import handle_outliers
from .plots import COLORS, INK, report_figure
from .preprocessing import prepare_data
from .supplement import Supplement, context


def _check(x, params, d, groups, centers, radius):
    """Đối chiếu thành phần, ID nhóm, vị trí noise và nhãn sau gán lại trên từng mẫu."""
    model = CLASSIX(**params).fit(x)
    components, edges = merge_all_pairs(centers, radius*params["scale"])
    if not (np.array_equal(model.group_labels_[d.order], groups.labels)
            and np.array_equal(model.start_indices_, d.order[groups.starts])
            and np.array_equal(components, model.merged_labels_)
            and all(tuple(sorted(e)) in edges for e in model.merge_edges_)):
        raise RuntimeError("Cửa sổ PC1 và đối chứng mọi cặp không khớp.")
    final = handle_outliers(d.points[groups.starts], np.bincount(groups.labels),
                            components, params["min_pts"], params["outliers"])
    labels = final[model.group_labels_]
    if not np.array_equal(labels, model.labels_):
        raise RuntimeError("Sai nhãn sau gán lại.")
    return model, len(edges), adjusted_rand_score(labels, model.labels_)


def run():
    """Quét 11 scale trên từng bộ, không dùng kết quả đỉnh để thay scale gốc."""
    rows, policies, shifts, models = [], [], [], {}
    with threadpool_limits(limits=1):
        for name in DATASETS:
            x, y, base, domain = load_ablation_case(name)
            models[name] = base
            d = prepare_data(x, base["extent"], base["pc1_sign"])
            radius = base["radius"] * d.mext
            groups = aggregate(d, radius)
            centers = {kind: representatives(d.points, groups.labels, groups.starts, kind)
                       for kind in ("start", "centroid")}
            movement = np.linalg.norm(centers["start"]-centers["centroid"], axis=1)/radius
            shifts.append(dict(dataset=name, domain=domain, groups=len(movement), R=radius,
                               mean_shift_over_R=movement.mean(), max_shift_over_R=movement.max(),
                               reversed_steps=int((np.diff(centers["centroid"] @ d.direction)<0).sum())))
            for scale in SCALES:
                for kind, points in centers.items():
                    params = dict(base, representative=kind, scale=scale)
                    model, edge_count, check = _check(x, params, d, groups, points, radius)
                    scores = evaluate(y, model.labels_)
                    rows.append(dict(dataset=name, method=kind, scale=scale, groups=model.n_groups_,
                                     clusters=model.n_clusters_, edges=edge_count,
                                     spanning_edges=len(model.merge_edges_),
                                     pairs_merging=model.distance_counts_["merging"],
                                     ARI_all_pairs=check, **scores, **noise_metrics(y, model.labels_)))
                    if scale == base["scale"]:
                        noise = CLASSIX(**dict(params, outliers="noise")).fit(x)
                        if not np.array_equal(noise.merged_labels_, model.merged_labels_):
                            raise RuntimeError("Đổi cách gán lại làm thay đổi bước ghép.")
                        alt = CLASSIX(**dict(params, pc1_sign="largest_loading")).fit(x)
                        policies.append(dict(dataset=name, method=kind, scale=scale,
                            small_points=noise.n_noise_, ARI_noise=adjusted_rand_score(y, noise.labels_),
                            ARI_reassign=scores["ARI"], ARI_largest_loading=adjusted_rand_score(y, alt.labels_),
                            **noise_metrics(y, noise.labels_)))
    grid = pd.DataFrame(rows)
    # Dùng ARI để mô tả đỉnh trên lưới đã quan sát, không phải luật chọn không giám sát.
    peak = grid.loc[grid.groupby(["dataset", "method"], sort=False).ARI.idxmax(),
                    ["dataset", "method", "scale", "ARI"]].reset_index(drop=True)
    config = context("experiment-03-scale-sweep", "0qeoj0lg", seed=None, models=models,
                     scales=list(SCALES), sha256={**data.HASHES, **shape.HASHES},
                     representative="start or centroid in Distance only, original starts for reassignment",
                     reference="all pairs, PC1 order re-sorted for centroids",
                     peaks="maximum observed ARI, post hoc only, first scale on ties")
    return Supplement(dict(scale_sweep=grid, representatives=pd.DataFrame(shifts),
                           outlier_policy=pd.DataFrame(policies), peaks_posthoc=peak),
                      config, OUTPUT, draw)


def draw(tables):
    """Dùng chung trục ARI và vạch mốc scale 1,5 trên chín bộ."""
    fig = report_figure((7.2, 6.5))
    axes = fig.subplots(3, 3, sharex=True, sharey=True)
    fig.subplots_adjust(left=.087, right=.975, bottom=.14, top=.815, hspace=.48, wspace=.18)
    fig.text(.047, .94, "Đổi điểm đại diện và ngưỡng ghép", size=14, weight="bold")
    fig.text(.047, .898, "ARI trên 9 bộ dữ liệu   ·   Đường dọc đánh dấu cấu hình gốc scale = 1,5", size=9)
    grid = tables["scale_sweep"]
    for ax, name in zip(axes.flat, DATASETS):
        ax.axvline(1.5, color="#8293a1", ls="--", lw=.9)
        for i, (kind, label) in enumerate([("start", "Điểm mở"), ("centroid", "Trọng tâm")]):
            t = grid[(grid.dataset == name) & (grid.method == kind)]
            ax.plot(t.scale, t.ARI, marker=["o", "s"][i], ms=3, lw=1.2, color=COLORS[i], label=label)
        ax.set_title(name, color=INK, weight="bold", size=9)
        ax.set_ylim(min(-.06, grid.ARI.min()-.04), 1.06)
        ax.set_xticks([1, 1.25, 1.5, 1.75, 2])
        ax.set_yticks([0, .5, 1])
        ax.spines[:].set_visible(False)
        ax.set_facecolor("#f2f6f8")
        ax.grid(axis="y", alpha=.22)
        ax.tick_params(length=0, pad=3, labelsize=7)
    fig.legend(*axes[0, 0].get_legend_handles_labels(), loc="lower center",
               bbox_to_anchor=(.5,.027), frameon=False, ncol=2, fontsize=9)
    fig.text(.5, .021, "Các đỉnh theo ARI là kết quả hậu nghiệm, có sử dụng nhãn thật.", ha="center", size=8)
    yield "scale_sweep", fig


if __name__ == "__main__":
    study = run()
    print(study.save())
    print(study.tables["peaks_posthoc"].round(6).to_string(index=False))
