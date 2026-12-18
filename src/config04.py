"""Cấu hình lưới tìm kiếm không giám sát cho Thí nghiệm 04 · Breast Cancer Wisconsin."""

import numpy as np

SEED = 2026
DATASET = "BreastCancer"
MIN_CLUSTER_FRAC = 0.05
MIN_COVERAGE = 0.80

DBSCAN_GRID = {
    "eps": tuple(float(v) for v in np.round(np.linspace(1.5, 5.5, 17), 2)),
    "min_samples": (5, 10, 15),
}
DISTANCE_GRID = {
    "radius": tuple(float(v) for v in np.round(np.linspace(0.20, 0.60, 17), 3)),
    "min_pts": (5, 10, 15),
}
DENSITY_GRID = {
    "radius": tuple(float(v) for v in np.round(np.linspace(0.30, 0.80, 21), 3)),
    "min_pts": (5, 10, 15),
}
