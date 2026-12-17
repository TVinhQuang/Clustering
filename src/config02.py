"""Shape, thứ tự và tham số từ rn_cluster_shape trong exps/run_shape_bk.py."""

SEED = 0
# Tên, (eps, min_samples), (radius, min_pts) Distance và Density.
SETTINGS = {
    "Aggregation": ((0.125, 5), (0.1, 0), (0.25, 6)),
    "Compound": ((0.2, 6), (0.1, 2), (0.125, 6)),
    "Flame": ((0.275, 5), (0.2, 9), (0.2, 3)),
    "Jain": ((0.3, 4), (0.3, 0), (0.425, 0)),
    "Pathbased": ((0.225, 8), (0.15, 10), (0.25, 9)),
    "Spiral": ((0.325, 5), (0.25, 5), (0.325, 0)),
}


def parameters(name: str, method: str) -> dict:
    """Trả cấu hình của method cho tập name, giữ min_pts=0 khi không lọc."""
    db, distance, density = SETTINGS[name]
    if method == "dbscan":
        return dict(eps=db[0], min_samples=db[1], metric="euclidean", n_jobs=1)
    radius, threshold = {"distance": distance, "density": density}[method]
    opts = dict(radius=radius, method=method, min_pts=threshold, scale=1.5,
                extent="median_norm", pc1_sign="first_nonpositive", outliers="reassign")
    if method == "density":
        opts["density_rule"] = "min_ball"
    return opts
