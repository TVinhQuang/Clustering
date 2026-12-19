"""Quy trình đánh giá dùng chung, tách biệt việc fit và việc đọc số liệu gốc."""

from dataclasses import dataclass
from importlib.metadata import version
import json
from pathlib import Path
import platform
from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.metrics import adjusted_rand_score

from .classix import CLASSIX
from .metrics import evaluate, noise_metrics, relative_error
from .reference01 import read_reference
from .outputs import result_dir


@dataclass
class Results:
    """Kết quả chạy, nhãn để vẽ và thông tin tái lập."""

    scores: pd.DataFrame
    comparison: pd.DataFrame
    diagnostics: pd.DataFrame
    config: dict
    outliers: pd.DataFrame
    predictions: dict
    output: Path

    def save(self, directory=None, *, figures=False) -> None:
        """Lưu bảng CSV, JSON và tùy chọn hình vẽ vào directory hoặc thư mục chuẩn."""
        directory = result_dir(self.output, directory)
        directory.mkdir(exist_ok=True, parents=True)
        for key in ("scores", "comparison", "diagnostics", "outliers"):
            getattr(self, key).to_csv(directory / f"{key}.csv", index=False,
                                      float_format="%.12g", lineterminator="\n")
        (directory / "config.json").write_text(
            json.dumps(self.config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        if figures:
            from .plots import render
            render(self, directory / "figures")


def _score(name, method, source, y, labels, elapsed, groups=None):
    """Chấm trên mọi mẫu, tách thêm ACC nghiêm ngặt và tỷ lệ nhiễu."""
    return dict(dataset=name, method=method, source=source,
                clusters=len(np.unique(labels[labels != -1])),
                **noise_metrics(y, labels), **evaluate(y, labels), fit_s=elapsed, groups=groups)


def _policy_check(X, y, params, model, row):
    """Chỉ thay chính sách ngoại lai. Kiểm tra các nhãn trước xử lý phải trùng."""
    noise = CLASSIX(**dict(params, outliers="noise")).fit(X)
    if not (np.array_equal(noise.group_labels_, model.group_labels_) and
            np.array_equal(noise.merged_labels_, model.merged_labels_)):
        raise RuntimeError("Lượt kiểm tra ngoại lai đã thay đổi bước gom hoặc ghép.")
    other = {**evaluate(y, noise.labels_), **noise_metrics(y, noise.labels_)}
    return dict(dataset=row["dataset"], method=row["method"], samples=len(y),
                small_points=noise.n_noise_, small_ratio=other["noise_ratio"],
                **{f"{k}_noise": v for k, v in other.items()},
                **{f"{k}_reassign": row[k] for k in other},
                ARI_gain=row["ARI"] - other["ARI"])


def _compare(name, method, scores, paper, author):
    """Chênh lệch giữa từng nguồn và số in trong bài, chỉ với bốn độ đo gốc."""
    for metric, published in paper.loc[(name, method)].items():
        value = scores[metric]
        ref = author.get(metric, np.nan)
        yield dict(dataset=name, method=method, metric=metric, paper=published,
                   measured=value, author=ref, delta=value - published,
                   abs_error=abs(value - published),
                   relative_error_pct=relative_error(value, published),
                   author_abs_error=abs(ref - published),
                   author_relative_error_pct=relative_error(ref, published),
                   self_author_abs_error=abs(value - ref),
                   same_at_2dp=round(value, 2) == published)


def run_benchmark(*, experiment, output, settings, params_for, loader, hashes, snapshot,
                  paper_path, seed, preprocessing, transform):
    """Chạy bộ cấu hình cố định, trả Results. Không tối ưu theo nhãn thật."""
    archive = json.loads(snapshot.read_text(encoding="utf-8"))
    paper = pd.read_csv(paper_path).set_index(["dataset", "method"])
    config = {
        "experiment": experiment, "seed": seed, "preprocessing": preprocessing,
        "metric": "euclidean", "noise_scoring": "include -1 as one label",
        "strict_accuracy": "exclude -1 from matching, divide by all samples",
        "runtime": "seconds, one fit excluding external preprocessing and evaluation",
        "distance_scope": "explicit pairs only, cKDTree queries reported separately",
        "density_default": "union", "reference_density": "min_ball",
        "sha256": hashes, "reference_version": archive["version"],
        "reference_source_sha256": archive["clustering_sha256"],
        "python": platform.python_version(),
        "dependencies": {lib: version(lib) for lib in
                         ("numpy", "scipy", "pandas", "scikit-learn", "matplotlib")},
        "models": {}, "datasets": {},
    }
    rows, comparisons, diagnostics, effects, predictions = [], [], [], [], {}
    for name in settings:
        raw, y = loader(name)
        config["datasets"][name] = dict(samples=len(y), features=raw.shape[1])
        config["models"][name] = {}
        predictions[name] = {"X": raw, "truth": y}
        for method in ("dbscan", "distance", "density"):
            params = params_for(name, method)
            config["models"][name][method] = params
            X = transform(raw, method)
            baseline = method == "dbscan"
            model = (DBSCAN if baseline else CLASSIX)(**params)
            start = perf_counter()
            model.fit(X)
            elapsed = perf_counter() - start
            predictions[name][method] = model.labels_
            scores = _score(name, method, "sklearn" if baseline else "group", y, model.labels_,
                            elapsed if baseline else model.fit_time_, getattr(model, "n_groups_", None))
            rows.append(scores)
            author = {}
            if not baseline:
                reference = read_reference(name, method, archive, hashes, params_for)
                saved = archive["predictions"][name][method]
                author = _score(name, method, "author", y, reference, saved["fit_s"], saved["groups"])
                rows.append(author)
                effects.append(_policy_check(X, y, params, model, scores))
                other_sign = CLASSIX(**dict(params, pc1_sign="largest_loading")).fit(X)
                union_ari = np.nan
                if method == "density":
                    union = CLASSIX(**dict(params, density_rule="union")).fit(X)
                    union_ari = adjusted_rand_score(y, union.labels_)
                diagnostics.append(dict(
                    dataset=name, method=method, groups=model.n_groups_,
                    edges=len(model.merge_edges_), mext=model.mext_, R=model.radius_,
                    small_points=model.n_small_points_, noise=model.n_noise_,
                    reassigned=model.n_small_points_ - model.n_noise_,
                    ARI_vs_author=adjusted_rand_score(reference, model.labels_),
                    ARI_default_sign=adjusted_rand_score(y, other_sign.labels_),
                    ARI_union=union_ari, ARI=scores["ARI"], ball_queries=model.n_ball_queries_,
                    **{f"pairs_{k}": v for k, v in model.distance_counts_.items()},
                    **{f"{k}_s": v for k, v in model.timings_.items()},
                    fit_s=model.fit_time_,
                ))
            comparisons.extend(_compare(name, method, scores, paper, author))
    return Results(pd.DataFrame(rows), pd.DataFrame(comparisons), pd.DataFrame(diagnostics),
                   config, pd.DataFrame(effects), predictions, output)
