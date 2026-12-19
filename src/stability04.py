"""TN04 · Độ ổn định khi chọn lại tham số trên từng tập train WDBC."""
from hashlib import sha256
import json

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from . import CLASSIX, extension04 as team, wdbc
from .experiment04 import OUTPUT
from .metrics import evaluate
from .outputs import result_dir
from .supplement import context

SEEDS = tuple(range(2026, 2036))
METHODS = ("distance", "density_union")
METRICS = ("ACC", "NMI", "ARI", "AMI", "FMI", "VM")
SPLITS = ("train_80pct", "test_20pct")


def one_split(raw, y, seed):
    """Trả bốn dòng train/test. Nhãn y chỉ dùng khi chia và chấm sau khi khóa."""
    train, test = team.split(y, seed)
    x, unseen = team.scale_split(raw, train, test)
    locks = {key: team.select_train(x, key) for key in METHODS}
    # Lưu dấu vết thứ tự mẫu vì đổi thứ tự có thể đổi hướng PC1.
    split_hash = sha256(np.asarray(train, dtype="<i8").tobytes()).hexdigest()
    rows = []
    for key, (params, count) in locks.items():
        model = CLASSIX(**params).fit(x) if params is not None else None
        common = dict(seed=seed, method=key, train_sha256=split_hash, eligible=count,
                      status="ok" if model is not None else "no_valid_train",
                      radius=(params or {}).get("radius"), min_pts=(params or {}).get("min_pts"),
                      train_silhouette=team.measure(x, model.labels_)["silhouette"]
                      if model is not None else np.nan)
        for name, ids in zip(SPLITS, (train, test)):
            row = dict(common, split=name, samples=len(ids), clusters=None, cluster_sizes=None,
                       noise=None, **dict.fromkeys(METRICS, np.nan))
            if model is not None:
                pred = model.labels_ if name == SPLITS[0] else model.predict(unseen)
                counts = np.unique(pred[pred >= 0], return_counts=True)[1]
                row.update(clusters=len(counts), cluster_sizes=json.dumps(sorted(counts.tolist())),
                           noise=int((pred < 0).sum()), **evaluate(y[ids], pred))
            rows.append(row)
    return rows


def summarize(detail):
    """Tổng hợp theo tập và chỉ số, so ARI test từng cặp seed đủ kết quả."""
    test = detail[detail.split == SPLITS[1]]
    pairs = test.pivot(index="seed", columns="method", values="ARI").dropna()
    diff = pairs[METHODS[0]] - pairs[METHODS[1]]
    rows = []
    for (key, split), block in detail.groupby(["method", "split"], sort=False):
        for metric in METRICS:
            values = block.loc[block.status == "ok", metric].dropna()
            # Một lần chia hợp lệ không đủ cho độ lệch chuẩn mẫu.
            row = dict(method=key, split=split, metric=metric, total=len(block),
                       valid=len(values), mean=values.mean(), std=values.std(ddof=1),
                       median=values.median(), min=values.min(), max=values.max())
            if split == SPLITS[1] and metric == "ARI":
                delta = diff if key == METHODS[0] else -diff
                row.update(paired=len(delta), wins=int((delta > 0).sum()),
                           ties=int((delta == 0).sum()), losses=int((delta < 0).sum()))
            rows.append(row)
    return pd.DataFrame(rows)


def run(seeds=SEEDS):
    """Chạy mỗi seed một lần, trả bảng chi tiết, tổng hợp và cấu hình tái lập."""
    seeds = list(seeds)
    if not seeds or len(set(seeds)) != len(seeds):
        raise ValueError("Cần ít nhất một seed và không lặp seed.")
    raw, y = wdbc.features().to_numpy(float), wdbc.target()
    with threadpool_limits(limits=1):
        detail = pd.DataFrame([row for seed in seeds for row in one_split(raw, y, seed)])
    config = context("experiment-04-stability", "tdpth9rx", seeds=seeds,
                     dataset="WDBC", sha256=wdbc.HASHES, features=raw.shape[1],
                     split="stratified B=0 M=1, train 455, test 114, train indices int64 little-endian",
                     scale="Z-score train only, ddof=0", methods=list(METHODS),
                     grid={k: list(team.options(k)) for k in METHODS},
                     selection="train only, k>=2, smallest>=max(10,ceil(.05*n_train)), "
                               "max finite silhouette, first on ties, no fallback",
                     prediction="refit on train, nearest starting point via CLASSIX.predict",
                     scoring="all rows, Hungarian per split, sorted cluster sizes exclude -1",
                     statistics="valid runs, sample std ddof=1, paired test ARI, exact ties",
                     missing="no_valid_train: retain rows, empty metrics")
    return detail, summarize(detail), config


def save(result, directory=None):
    """Ghi hai CSV, JSON và cặp hình riêng dưới stability, trả thư mục đích."""
    detail, summary, config = result
    folder = result_dir(OUTPUT, directory) / "stability"
    folder.mkdir(parents=True, exist_ok=True)
    for key, frame in (("detail", detail), ("summary", summary)):
        frame.to_csv(folder / f"{key}.csv", index=False, lineterminator="\n")
    (folder / "config.json").write_text(
        json.dumps(config, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf8")
    from .plots_stability04 import plot
    plot(detail, summary, folder / "figures")
    return folder


if __name__ == "__main__":
    results = run()
    print(save(results))
    print(results[1].query("metric == 'ARI'").round(6).to_string(index=False))
