"""Quy ước chung cho hai phép đo lặp 03 và 04, đơn vị ms."""
from importlib.metadata import version
import os
import platform

import pandas as pd
from threadpoolctl import threadpool_info

WARMUPS, REPEATS = 3, 20


def order(methods):
    """Số lượt âm là khởi động. Xoay cả thứ tự, kể cả qua biên khởi động."""
    for i in range(WARMUPS + REPEATS):
        offset = i % len(methods)
        yield i - WARMUPS, methods[offset:] + methods[:offset]


def environment():
    """Trả phiên bản phần mềm, thông tin máy và giao thức đo thời gian của phiên."""
    return dict(
        python=platform.python_version(), platform=platform.platform(),
        cpu=platform.processor() or platform.machine(), logical_cpus=os.cpu_count(),
        dependencies={k: version(k) for k in
                      ("numpy", "scipy", "pandas", "scikit-learn", "matplotlib", "threadpoolctl")},
        pools=[{k: pool.get(k) for k in ("internal_api", "num_threads", "version")}
               for pool in threadpool_info()],
        warmups=WARMUPS, repeats=REPEATS, schedule="cyclic rotation, warmups excluded",
        clock="perf_counter, milliseconds", quartiles="linear interpolation",
    )


def summarize(frame):
    """Tính các phân vị từ từng mẫu thời gian, không cộng trung vị nhiều bước."""
    rows = []
    for (dataset, method), group in frame.groupby(["dataset", "method"], sort=False):
        for col in frame.filter(regex="_ms$"):
            values = group[col].dropna()
            if not values.empty:
                q1, median, q3 = values.quantile([.25, .5, .75])
                rows.append(dict(dataset=dataset, method=method, stage=col[:-3], n=len(values),
                                 median_ms=median, q1_ms=q1, q3_ms=q3, iqr_ms=q3-q1))
    return pd.DataFrame(rows)
