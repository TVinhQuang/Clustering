"""Thí nghiệm 03 · Đo ảnh hưởng của việc đổi điểm đại diện khi ghép Distance."""

from dataclasses import dataclass
from importlib.metadata import version
import json
from pathlib import Path
import platform
import warnings

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score

from . import CLASSIX, config01, config02, data, shape
from .ablation import compare_representatives, components_from_edges
from .metrics import evaluate, noise_metrics
from .outliers import handle_outliers
from .outputs import result_dir

OUTPUT = data.ROOT / "results" / "03_ablation_study"
METRICS = ("ACC", "NMI", "ARI", "AMI", "FMI", "VM")
TABLES = ("scores", "comparison", "edges", "assignments")
FIGURES = ("metrics", "real", "shape_a", "shape_b", "Flame_bridge")


@dataclass
class AblationResults:
    """Bốn bảng, cấu hình và dữ liệu trong bộ nhớ để dựng hình."""

    scores: pd.DataFrame
    comparison: pd.DataFrame
    edges: pd.DataFrame
    assignments: pd.DataFrame
    config: dict
    trials: dict
    output: Path = OUTPUT
    figure_names = FIGURES

    def save(self, directory=None, *, figures=False):
        """Lưu bảng và cấu hình vào directory, tùy chọn xuất hình PNG và PDF."""
        target = result_dir(self.output, directory)
        target.mkdir(parents=True, exist_ok=True)
        for name in TABLES:
            getattr(self, name).to_csv(target / f"{name}.csv", index=False,
                                       float_format="%.15g", lineterminator="\n")
        (target / "config.json").write_text(
            json.dumps(self.config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if figures:
            from .plots03 import render
            render(self, target / "figures")


def _ari(truth, labels):
    """ARI trước gán lại có thể gồm rất nhiều thành phần một mẫu."""
    with warnings.catch_warnings():
        # Các ID nguyên là nhãn rời rạc, kể cả khi trên n/2 thành phần.
        warnings.filterwarnings("ignore", message="The number of unique classes is greater.*",
                                category=UserWarning)
        return adjusted_rand_score(truth, labels)


def _check_control(X, trial, params):
    """Dừng nếu bản xét mọi cặp khác CLASSIX tối ưu trước hoặc sau gán lại."""
    standard = CLASSIX(**params).fit(X)
    branch = trial.start
    if not (np.array_equal(standard.group_labels_, trial.groups)
            and np.array_equal(standard.start_indices_, trial.starts)
            and _ari(standard.merged_labels_, branch.components) == 1
            and np.array_equal(standard.labels_ == -1, branch.labels == -1)
            and _ari(standard.labels_, branch.labels) == 1):
        raise RuntimeError("Đối chứng điểm mở khác phân hoạch của CLASSIX Distance.")
    return _ari(standard.labels_, branch.labels)


def _score(name, y, trial, method):
    """Đo chất lượng nhãn cuối và lưu thêm ARI trước xử lý cụm nhỏ."""
    branch = getattr(trial, method)
    labels = branch.labels
    elapsed = branch.representative_s + branch.merging_s + branch.outliers_s
    return dict(
        dataset=name, method=method, source="group", groups=len(trial.starts),
        edges=len(branch.edges), components=len(np.unique(branch.components)),
        clusters=len(np.unique(labels[labels != -1])), reassigned=branch.reassigned,
        ARI_before=_ari(y, branch.components[trial.groups]),
        **evaluate(y, labels), **noise_metrics(y, labels),
        shared_s=trial.shared_s, representative_s=branch.representative_s,
        merging_s=branch.merging_s, outliers_s=branch.outliers_s,
        branch_s=elapsed, fit_s=trial.shared_s + elapsed,
    )


def _changes(name, y, trial, params):
    """Đảo từng cạnh khác biệt trên đồ thị trọng tâm rồi gán lại từ đầu.

    Mỗi lượt độc lập, chỉ đổi trạng thái một cạnh về bản điểm mở. Dùng
    cùng điểm mở để đo khoảng cách gán lại như cả hai lượt chính.
    """
    a, b = trial.start, trial.centroid
    sizes = np.bincount(trial.groups)
    for i, j in sorted(a.edges ^ b.edges):
        restored = b.edges ^ {(i, j)}
        components = components_from_edges(len(sizes), restored)
        post = handle_outliers(a.centers, sizes, components,
                               params["min_pts"], params["outliers"])
        yield dict(
            dataset=name, i=i, j=j, change="added" if (i, j) in b.edges else "removed",
            start_distance=np.linalg.norm(a.centers[i] - a.centers[j]),
            centroid_distance=np.linalg.norm(b.centers[i] - b.centers[j]),
            limit=trial.limit, components_if_reverted=len(np.unique(components)),
            clusters_if_reverted=len(np.unique(post[post != -1])),
            ARI_if_reverted=_ari(y, post[trial.groups]),
        )


def _comparison(name, trial, original_ari, start, centroid):
    """Đếm cạnh đổi trạng thái và tính chênh lệch trọng tâm trừ điểm mở."""
    a, b = trial.start, trial.centroid
    g = len(trial.starts)
    return dict(
        dataset=name, groups=g, pairs=g * (g - 1) // 2, R=trial.radius,
        limit=trial.limit, edges_start=len(a.edges), edges_centroid=len(b.edges),
        added=len(b.edges - a.edges), removed=len(a.edges - b.edges),
        clusters_start=start["clusters"], clusters_centroid=centroid["clusters"],
        ARI_vs_original=original_ari, ARI_between=_ari(a.labels, b.labels),
        ARI_start=start["ARI"], ARI_centroid=centroid["ARI"],
        **{f"delta_{k}": centroid[k] - start[k] for k in METRICS},
    )


def run_experiment():
    """Chạy 9 cặp cố định của 01–02. Không chọn lại ngưỡng theo nhãn thật."""
    config = dict(
        experiment="experiment-03-ablation", seed=None, metric="euclidean",
        shared="fixed order, PC1, greedy groups and R, original starts for reassignment",
        changed="distance merge representative only: start or arithmetic centroid",
        graph="all unordered pairs, inclusive threshold, all eligible edges",
        preprocessing="01 Z-score ddof=0 without ID, 02 raw xy",
        noise_scoring="all samples, count -1 as a label except ACC_strict and cluster count",
        timing="one observation, fit_s = shared_s + branch_s; excludes external preprocessing, "
               "control, scoring, edge reversals, plots and tracking",
        delta="centroid minus start", python=platform.python_version(),
        dependencies={k: version(k) for k in
                      ("numpy", "scipy", "pandas", "scikit-learn", "matplotlib")},
        sha256={**data.HASHES, **shape.HASHES}, models={}, datasets={},
    )
    scores, comparison, changes, assignments, trials = [], [], [], [], {}
    for cfg, load in ((config01, data.load_real), (config02, shape.load_shape)):
        for name in cfg.SETTINGS:
            X, y = load(name)
            params = cfg.parameters(name, "distance")
            config["models"][name] = params
            config["datasets"][name] = dict(samples=len(X), features=X.shape[1])
            trial = compare_representatives(X, params)
            original_ari = _check_control(X, trial, params)
            a, b = [_score(name, y, trial, method) for method in ("start", "centroid")]
            scores.extend([a, b])
            comparison.append(_comparison(name, trial, original_ari, a, b))
            changes.extend(_changes(name, y, trial, params))
            assignments.append(pd.DataFrame(dict(
                dataset=name, sample=np.arange(len(X)), truth=y, group=trial.groups,
                start_sample=trial.starts[trial.groups],
                start_component=trial.start.components[trial.groups],
                centroid_component=trial.centroid.components[trial.groups],
                start=trial.start.labels, centroid=trial.centroid.labels)))
            trials[name] = (X, y, trial)
    return AblationResults(pd.DataFrame(scores), pd.DataFrame(comparison),
                           pd.DataFrame(changes), pd.concat(assignments, ignore_index=True),
                           config, trials)


if __name__ == "__main__":
    from .tracking import log_results

    result = run_experiment()
    result.save(figures=True)
    print(result.comparison.round(6).to_string(index=False))
    print("W&B", log_results(result) or "disabled")
