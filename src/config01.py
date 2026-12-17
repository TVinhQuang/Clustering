"""Tham số cố định từ compare_best_params trong exps/run_real_world.py."""

SEED = 2026
# eps của DBSCAN, (radius, min_pts) theo khoảng cách và theo mật độ.
SETTINGS = {
    "Iris":  dict(eps=0.8,   distance=(0.225, 4), density=(0.275, 7)),
    "Wine":  dict(eps=2.425, distance=(0.425, 4), density=(0.58, 7)),
    "Seeds": dict(eps=0.875, distance=(0.15, 9),  density=(0.25, 7)),
}


def parameters(name: str, method: str) -> dict:
    """Trả bản sao tham số dùng khi chạy phương pháp method trên bộ name."""
    setting = SETTINGS[name]
    if method == "dbscan":
        return dict(eps=setting["eps"], min_samples=5, n_jobs=1, metric="euclidean")
    radius, min_pts = setting[method]
    return dict(radius=radius, method=method, min_pts=min_pts, scale=1.5,
                extent="median_norm", outliers="reassign", pc1_sign="first_nonpositive")
