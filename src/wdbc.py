"""WDBC, UCI 17. Hai tệp tách biệt để chưa cần đọc nhãn khi tìm tham số."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd

from .data import REAL

SOURCE = "https://archive.ics.uci.edu/static/public/17/breast+cancer+wisconsin+diagnostic.zip"
HASHES = {
    "wdbc.data": "d606af411f3e5be8a317a5a8b652b425aaf0ff38ca683d5327ffff94c3695f4a",
    "WDBC.csv": "ae64e5b7766be9401e88c4d2e35945964704ef24276119bf78546ec9847361b2",
    "WDBC_labels.csv": "876367de31bb18b36015d31e87fd83f020b10547be713312ee3a2b0c259e8629",
}
FIELDS = ("radius", "texture", "perimeter", "area", "smoothness", "compactness",
          "concavity", "concave_points", "symmetry", "fractal_dimension")
COLUMNS = ([f"mean_{name}" for name in FIELDS] + [f"{name}_error" for name in FIELDS]
           + [f"worst_{name}" for name in FIELDS])


def _read(directory, name):
    """Xác thực tệp name trong directory theo SHA-256 rồi trả bảng CSV."""
    path = Path(directory) / name
    if sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"SHA-256 không khớp cho {name}")
    return pd.read_csv(path)


def features(directory=REAL):
    """Đọc bảng 569 × 30 đã kiểm tra thứ tự cột, không chứa ID hay nhãn."""
    frame = _read(directory, "WDBC.csv")
    if frame.shape != (569, 30) or list(frame) != COLUMNS or not np.isfinite(frame).all().all():
        raise ValueError("WDBC phải có đúng 569 hàng và 30 đặc trưng hữu hạn.")
    return frame


def target(directory=REAL):
    """Trả mảng nhãn M=0 và B=1 theo thứ tự mẫu, tách khỏi bước tìm kiếm."""
    labels = _read(directory, "WDBC_labels.csv").diagnosis.map({"M": 0, "B": 1})
    if labels.isna().any() or labels.value_counts().to_dict() != {0: 212, 1: 357}:
        raise ValueError("Sai nhãn WDBC.")
    return labels.to_numpy(dtype=int)


def zscore(frame):
    """Chuẩn hóa từng cột của bảng đầy đủ với ddof=0, trả ma trận số thực."""
    values = np.asarray(frame, dtype=float)
    if values.ndim != 2 or not values.size or not np.isfinite(values).all() or np.any(values.std(0) == 0):
        raise ValueError("Cần ma trận hữu hạn, các cột có phương sai dương.")
    x = (values - values.mean(0)) / values.std(0, ddof=0)
    if not np.isfinite(x).all():
        raise ValueError("Z-score không hữu hạn.")
    return x
