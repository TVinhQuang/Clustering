"""Cấu hình cố định cho Thí nghiệm 03 · Vai trò của điểm đại diện (Ablation)."""

from .config01 import SETTINGS as REAL_SETTINGS, parameters as real_parameters
from .config02 import SETTINGS as SHAPE_SETTINGS, parameters as shape_parameters
from .data import HASHES as REAL_HASHES, load_real
from .shape import HASHES as SHAPE_HASHES, features, load_shape

SEED = 2026
DATASETS = tuple(REAL_SETTINGS) + tuple(SHAPE_SETTINGS)
SCALES = tuple(round(1.0 + 0.1 * idx, 1) for idx in range(11))
HASHES = {**REAL_HASHES, **SHAPE_HASHES}


def load_ablation_case(name: str) -> tuple:
    """Trả (X, y, params_distance, domain) cho một bộ dữ liệu trong Thí nghiệm 03."""
    if name in REAL_SETTINGS:
        X, y = load_real(name)
        return X, y, real_parameters(name, "distance"), "real"
    if name in SHAPE_SETTINGS:
        raw, y = load_shape(name)
        return features(raw, "distance"), y, shape_parameters(name, "distance"), "shape"
    raise ValueError(f"Bộ dữ liệu không thuộc Thí nghiệm 03: {name}")
