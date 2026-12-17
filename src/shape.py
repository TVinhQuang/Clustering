"""Dữ liệu Shape từ bản chạy của tác giả CLASSIX 1.5.3."""

from hashlib import sha256
from pathlib import Path

import pandas as pd

from .data import ROOT

SHAPE = ROOT / "data" / "shape"
HASHES = {
    "Aggregation": "216ae781417468a749f9d265a17004ac300055c7cea7b0d4d4731dde895ab187",
    "Compound": "1afe7c73f4a742a816f550fe61af12d7f5b9b3d63991a3ec185247a96bf824bd",
    "Flame": "1be9b0826ff867abe49726f5e738548dc4f000e37c4af946a497fd26b1bbb1d7",
    "Jain": "8df07103b9f0b72b523eedaac75ca445f2e9c1712c023ae13f0796c80e82660f",
    "Pathbased": "ccd8899ce5e9a0fc881b6067c392c1e480e0d8ae5b500fe18847d7f188efde34",
    "Spiral": "14aac0a6ba90a8ef01ab333e7be232f49b666c75138830e1d91d75c4d0f29902",
}


def load_shape(name: str, directory: Path = SHAPE) -> tuple:
    """Trả hai tọa độ gốc và nhãn, giữ nguyên thứ tự hàng sau khi kiểm tra tệp."""
    if name not in HASHES:
        raise ValueError("Tên tập Shape không được hỗ trợ.")
    path = Path(directory) / f"{name}.txt"
    if sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Sai checksum của {name}.")
    frame = pd.read_csv(path, header=None, sep=r"\s+")
    return frame.iloc[:, :2].to_numpy(float), frame.iloc[:, 2].to_numpy(int)


def features(X, method):
    """Trả đầu vào của từng phương pháp theo script Shape, trước bước fit."""
    if method == "dbscan":
        return (X - X.mean(axis=0)) / X.std(axis=0, ddof=1)
    return X
