"""Lưới đăng ký trước trong docs/07_experiment04.md. Không nhận y."""
import numpy as np
from scipy.spatial.distance import pdist, squareform

MINIMUMS = [2, 3, 5, 10, 20, 30]
QUANTILES = [i/40 for i in range(2, 39)]
FACTORS = [i/8 for i in range(4, 21)]
SCALES = [1.1, 1.25, 1.5, 1.75, 2.]
COVERAGE = .5
COMMON = dict(extent="median_norm", pc1_sign="first_nonpositive",
              density_rule="union", outliers="reassign")
RULE = dict(objective="coverage * (silhouette + 1) - 1",
            internal="non-noise only, Euclidean 30D", coverage_min=COVERAGE,
            valid="2 <= k < covered, k <= floor(sqrt(covered)), finite silhouette",
            tie="round score to 12 decimals, higher coverage, then first grid index",
            on_failure="stop before y", min_samples_or_min_pts=MINIMUMS,
            eps_quantiles=QUANTILES, eps_reference="distance to min_samples including self",
            radius_factors=FACTORS, radius_reference="median d5 including self / median_norm",
            distance_scale=SCALES, density_scale="unused", common=COMMON)


def grids(x):
    """Trả danh sách kwargs theo đúng thứ tự ưu tiên khi hòa."""
    neighbors = np.sort(squareform(pdist(x)), axis=1)
    mext = np.median(np.linalg.norm(x-x.mean(0), axis=1))
    unit = float(np.median(neighbors[:, 4]) / mext)
    dbscan, distance, density = [], [], []
    for m in MINIMUMS:
        for eps in np.quantile(neighbors[:, m-1], QUANTILES):
            dbscan.append(dict(min_samples=m, eps=float(eps), n_jobs=1, metric="euclidean"))
        for factor in FACTORS:
            params = dict(radius=factor*unit, min_pts=m, **COMMON)
            density.append(dict(method="density", **params))
            for scale in SCALES:
                distance.append(dict(method="distance", scale=scale, **params))
    return dict(dbscan=dbscan, distance=distance, density=density)
