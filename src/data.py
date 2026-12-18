"""Bản dữ liệu thực của CLASSIX 1.5.3, giữ nguyên thứ tự dòng."""

from hashlib import sha256
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REAL = ROOT / "data" / "real"
HASHES = {
    "Iris": "3c8964d98c6f5c02decf16f88edd0e9ec3d418da944b9fdf67f4737a6b09397e",
    "Wine": "21730e61ba56f252b5e9ba9144d095c9ec98d8b70ab20165d0515a8f37a7f515",
    "Seeds": "80c6d0797cae333cd8f63260807f26d29e7060e0e5d467e7ae88e18c711bb88b",
}
NEW_HASHES = {
    "BreastCancer": "62dce411778129f3cd79e514e076cf8baac37c12249b61b6907134c9b1b8b5b6",
}


def verify_data(name: str, path: Path, hashes: Optional[dict] = None) -> None:
    """Kiểm tra SHA-256 trước khi đọc tệp path cho bộ dữ liệu name."""
    expected = HASHES if hashes is None else hashes
    if name not in expected or sha256(path.read_bytes()).hexdigest() != expected[name]:
        raise ValueError(f"Sai bộ dữ liệu hoặc checksum không khớp cho {name}.")


def load_real(name: str, directory: Path = REAL) -> tuple:
    """Trả X chuẩn hóa Z-score từng cột và y nguyên cho Iris, Wine hoặc Seeds.

    Đọc CSV gốc từ directory. Cột cuối là nhãn. Loại Id khỏi Iris.
    Phương sai tổng thể dùng ddof=0. Không xáo trộn hàng hoặc dùng y khi chuẩn hóa.
    """
    if name not in HASHES:
        raise ValueError(f"Bộ dữ liệu chưa được hỗ trợ: {name}")
    path = Path(directory) / f"{name}.csv"
    verify_data(name, path)
    frame = pd.read_csv(path)
    if name == "Iris":
        frame = frame.drop(columns="Id")
    y = pd.factorize(frame.iloc[:, -1], sort=True)[0]
    X = frame.iloc[:, :-1].to_numpy(dtype=float)
    return (X - X.mean(axis=0)) / X.std(axis=0, ddof=0), y


def load_breast_cancer(directory: Path = REAL) -> tuple:
    """Trả X chuẩn hóa Z-score (ddof=0) và y nguyên (0=benign, 1=malignant) cho BreastCancer."""
    path = Path(directory) / "BreastCancer.csv"
    verify_data("BreastCancer", path, NEW_HASHES)
    frame = pd.read_csv(path)
    y = pd.factorize(frame.iloc[:, -1], sort=True)[0]
    X = frame.iloc[:, :-1].to_numpy(dtype=float)
    return (X - X.mean(axis=0)) / X.std(axis=0, ddof=0), y
