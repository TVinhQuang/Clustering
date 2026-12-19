"""Tham số quét theo TN03 của nhóm, dùng lại cấu hình đã xác minh của 01–02."""
from . import config01, config02, data, shape

DATASETS = tuple(config01.SETTINGS) + tuple(config02.SETTINGS)
SCALES = tuple(i / 10 for i in range(10, 21))


def load_ablation_case(name):
    """Nạp X, y, cấu hình Distance và miền dữ liệu của một trong chín bộ."""
    if name in config01.SETTINGS:
        x, y = data.load_real(name)
        return x, y, config01.parameters(name, "distance"), "real"
    x, y = shape.load_shape(name)
    return shape.features(x, "distance"), y, config02.parameters(name, "distance"), "shape"
