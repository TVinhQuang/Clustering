"""04 · WDBC, từ phân tích X đến kiểm tra hậu nghiệm sau khóa."""
from dataclasses import dataclass
import json
from math import gamma, pi
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist
from sklearn.metrics import adjusted_rand_score
from threadpoolctl import threadpool_limits

from . import wdbc
from .config04 import RULE
from .data import ROOT
from .merging import intersection_fraction
from .metrics import evaluate, noise_metrics
from .outliers import handle_outliers
from .outputs import result_dir
from .search04 import estimator, fit_locked, internal, posthoc, search
from .timing import environment, order, summarize

OUTPUT = ROOT / "results" / "04_new_dataset"
FIGURES = ("eda", "pca", "external", "internal", "sensitivity", "coverage",
           "contingency", "runtime")
# W&B chỉ nhận bảng tổng hợp, không nhận bảng nhãn từng hàng.
TABLES = ("scores", "parameter_search", "posthoc", "diagnostics", "runtime",
          "runtime_samples", "contingency", "outliers", "attributes", "correlation",
          "geometry", "variance", "search_cost", "merging")


@dataclass
class Results:
    tables: dict
    config: dict
    predictions: pd.DataFrame
    output: Path = OUTPUT
    figure_names = FIGURES
    tracked_tables = TABLES

    @property
    def scores(self):
        """Trả bảng điểm của ba cấu hình đã khóa, không gồm lưới hậu nghiệm."""
        return self.tables["scores"]

    def save(self, directory=None, *, figures=False):
        """Xuất bảng và cấu hình vào lần chạy riêng, vẽ thêm hình khi figures=True."""
        folder = result_dir(self.output, directory)
        folder.mkdir(parents=True, exist_ok=True)
        for name, frame in dict(self.tables, predictions=self.predictions).items():
            frame.to_csv(folder / f"{name}.csv", index=False, lineterminator="\n")
        (folder / "config.json").write_text(
            json.dumps(self.config, ensure_ascii=False, indent=2, allow_nan=False)+"\n",
            encoding="utf-8")
        if figures:
            from .plots04 import render
            render(self, folder / "figures")


def describe(frame, x):
    """EDA không dùng nhãn. Các khối 10 cột chỉ để mô tả hình học."""
    a = frame.describe().T
    a["dtype"] = frame.dtypes.astype(str)
    a["missing"] = frame.isna().sum()
    a["z_mean"] = x.mean(0)
    a["z_std"] = x.std(0)
    corr = frame.corr()
    rows = []
    for name, block in (("mean", x[:, :10]), ("error", x[:, 10:20]),
                        ("worst", x[:, 20:]), ("all", x)):
        d = block.shape[1]
        dist = pdist(block)
        tri = np.abs(np.corrcoef(block.T)[np.triu_indices(d, 1)])
        rows.append(dict(block=name, dimensions=d, pairs=len(dist), mean=dist.mean(),
                         std=dist.std(), cv=dist.std()/dist.mean(), q05=np.quantile(dist, .05),
                         q50=np.median(dist), q95=np.quantile(dist, .95),
                         mean_abs_corr=tri.mean(), high_corr=int((tri >= .9).sum()),
                         unit_ball=pi**(d/2)/gamma(d/2+1),
                         fraction_at_1R=intersection_fraction(1, 1, d),
                         fraction_at_1_5R=intersection_fraction(1.5, 1, d)))
    energy = np.linalg.svd(x-x.mean(0), compute_uv=False)**2
    weights = energy / energy.sum()
    variance = pd.DataFrame(dict(pc=np.arange(1, len(weights)+1), ratio=weights,
                                 cumulative=weights.cumsum()))
    return dict(attributes=a.rename_axis("feature").reset_index(),
                correlation=corr.rename_axis("feature").reset_index(),
                geometry=pd.DataFrame(rows), variance=variance)


def benchmark(frame, x, study):
    """Z-score đo riêng. Đo fit với X sẵn có, không dựng lại lưới."""
    rows = []
    params = study.locked()
    for i, methods in order(tuple(params)):
        begin = perf_counter()
        wdbc.zscore(frame)
        elapsed = perf_counter()-begin
        if i >= 0:
            rows.append(dict(dataset="WDBC", method="shared", repeat=i+1,
                             position=0, zscore_ms=elapsed*1000))
        for pos, method in enumerate(methods, 1):
            model = estimator(method, params[method])
            begin = perf_counter()
            model.fit(x)
            elapsed = perf_counter()-begin
            if not np.array_equal(model.labels_, study.labels[study.selected[method]]):
                raise RuntimeError("Nhãn không ổn định khi đo thời gian.")
            if i >= 0:
                stages = {k+"_ms": v*1000 for k, v in getattr(model, "timings_", {}).items()}
                rows.append(dict(dataset="WDBC", method=method, repeat=i+1,
                                 position=pos, fit_ms=elapsed*1000, **stages))
    raw = pd.DataFrame(rows)
    return raw, summarize(raw)


def _diagnose(method, model, x, y):
    """Từ mô hình đã khóa, X và nhãn y, trả thống kê ghép và đối chứng xử lý nhiễu."""
    row = dict(method=method, clusters=len(np.unique(model.labels_[model.labels_ >= 0])),
               noise=int((model.labels_ == -1).sum()))
    if method == "dbscan":
        return dict(row, core_samples=len(model.core_sample_indices_)), []
    g = model.group_labels_
    starts = x[model.start_indices_]
    before = model.merged_labels_[g]
    noise = handle_outliers(starts, model.group_sizes_, model.merged_labels_,
                            model.min_pts, "noise")[g]
    variants = [dict(method=method, treatment=kind, clusters=len(np.unique(z[z >= 0])),
                     **evaluate(y, z), **noise_metrics(y, z))
                for kind, z in (("before", before), ("noise", noise), ("reassign", model.labels_))]
    # Không lọc theo PC1 thì tại lượt i cần xét mọi điểm chưa gán trừ điểm mở.
    unpruned = int((np.cumsum(model.group_sizes_[::-1])-1).sum())
    n = model.distance_counts_
    pairs = model.n_groups_*(model.n_groups_-1)//2
    # Nếu đường kính một thành phần vượt ngưỡng nối thì có liên kết gián tiếp.
    limit = model.radius_ * (model.scale if method == "distance" else 2)
    diameter = max(pdist(starts[model.merged_labels_ == j]).max(initial=0)
                   for j in np.unique(model.merged_labels_))
    return dict(row, groups=model.n_groups_, components=len(np.unique(before)),
                small_points=model.n_small_points_, reassigned=model.n_small_points_-model.n_noise_,
                R=model.radius_, max_link=limit, max_component_diameter=diameter,
                distances=sum(n.values()), ball_queries=model.n_ball_queries_,
                **{f"dist_{k}": v for k, v in n.items()},
                aggregation_unpruned=unpruned, merge_pairs=pairs,
                aggregation_pruned=1-n["aggregation"]/unpruned if unpruned else np.nan,
                merging_pruned=1-n["merging"]/pairs if pairs else np.nan), variants


def paired_merging(study):
    """Đối chiếu 510 cặp giữ nguyên radius và min_pts giữa hai cách ghép."""
    t = study.table
    cols = ["candidate", "radius", "min_pts", "groups", "components", "clusters", "small_points"]
    a = t.loc[t.method == "distance", cols + ["scale"]]
    b = t.loc[t.method == "density", cols]
    pairs = a.merge(b, on=["radius", "min_pts", "groups"], suffixes=("_dist", "_dens"),
                    validate="many_to_one")
    if len(pairs) != len(a):
        raise RuntimeError("Hai cách ghép không cùng nhóm đầu vào.")
    pairs["ARI_between"] = [adjusted_rand_score(study.labels[i], study.labels[j])
                            for i, j in zip(pairs.candidate_dist, pairs.candidate_dens)]
    return pairs


def evaluate_locked(frame, x, study, fitted, eda, samples, runtime):
    """Chỉ tới đây mới nạp ground truth. Không chuyển điểm số về search."""
    for key, idx in study.selected.items():
        if not np.array_equal(fitted[key].labels_, study.labels[idx]):
            raise ValueError("Sai phân hoạch đã khóa.")
    y = wdbc.target()
    scores, stats, outliers, contingency = [], [], [], []
    predictions = dict(sample=np.arange(len(x)), truth=y)
    for method, model in fitted.items():
        z = model.labels_
        predictions[method] = z
        info = internal(x, z)
        check = noise_metrics(y, z)
        scores.append(dict(dataset="WDBC", method=method,
                           source="sklearn" if method == "dbscan" else "group",
                           candidate=study.selected[method], **evaluate(y, z),
                           ACC_strict=check["ACC_strict"],
                           **{k: v for k, v in info.items() if k != "reason"}))
        row, variants = _diagnose(method, model, x, y)
        stats.append(row)
        outliers.extend(variants)
        for group in np.unique(z):
            malignant, benign = np.bincount(y[z == group], minlength=2)
            contingency.append(dict(method=method, cluster=group, M=malignant, B=benign,
                                    size=malignant+benign))
    table = study.table
    cost = pd.DataFrame([dict(method=k, candidates=int((table.method == k).sum()),
                              valid=int(((table.method == k) & (table.reason == "valid")).sum()),
                              seconds=t) for k, t in study.seconds.items()])
    tables = dict(scores=pd.DataFrame(scores), parameter_search=table, posthoc=posthoc(study, y),
                  diagnostics=pd.DataFrame(stats), runtime=runtime, runtime_samples=samples,
                  contingency=pd.DataFrame(contingency), outliers=pd.DataFrame(outliers),
                  **eda, search_cost=cost, merging=paired_merging(study))
    config = dict(
        experiment="experiment-04-new-dataset", environment=environment(), seed=None,
        dataset=dict(name="Breast Cancer Wisconsin (Diagnostic)", doi="10.24432/C5DW2B",
                     url=wdbc.SOURCE, sha256=wdbc.HASHES, license="CC BY 4.0",
                     samples=len(x), features=list(frame), dimensions=x.shape[1],
                     order="wdbc.data, zero-based, exclude ID and diagnosis",
                     labels={"0": "M", "1": "B"}, counts=np.bincount(y).tolist(),
                     missing=int(frame.isna().sum().sum()), duplicates=int(frame.duplicated().sum())),
        preprocessing="Z-score ddof=0 full dataset, Euclidean, 30D, PCA 2D for display only",
        protocol=RULE, selected=study.selected, models=study.locked(),
        noise_scoring="all rows, -1 as label except ACC_strict (no match) and internal (omit)",
        posthoc="ARI only after locking all models, outlier alternatives for diagnosis of merging",
        timing="fit only, Z-score separate, one thread, cyclic order, search includes internal metrics "
               "and selection, shared grids and distances separate, excludes posthoc, I/O and plots")
    return Results(tables, config, pd.DataFrame(predictions))


def run_experiment():
    """Trả Results của lưới 834 cấu hình. Chỉ mở nhãn sau tìm kiếm và đo thời gian."""
    frame = wdbc.features()
    with threadpool_limits(limits=1):
        x = wdbc.zscore(frame)
        eda = describe(frame, x)
        study = search(x)
        fitted = fit_locked(x, study)
        samples, runtime = benchmark(frame, x, study)
        return evaluate_locked(frame, x, study, fitted, eda, samples, runtime)


if __name__ == "__main__":
    from .tracking import log_results

    result = run_experiment()
    result.save(figures=True)
    print(result.scores.round(6).to_string(index=False))
    print("W&B", log_results(result) or "disabled")
