"""Đối chiếu Shape bằng bản gốc riêng, chạy python -m src.reference02."""

import json

from .config02 import SEED, SETTINGS, parameters
from .data import ROOT
from .reference01 import generate
from .shape import HASHES, load_shape

SNAPSHOT = ROOT / "data" / "reference02.json"


def run_reference(directory):
    """Đo fit và lưu nhãn của CLASSIX gốc trên tọa độ Shape chưa chuẩn hóa."""
    return generate(directory, SETTINGS, parameters, SEED, HASHES, load_shape, "Shape sets")


if __name__ == "__main__":
    result = run_reference(ROOT / "classix-master")
    from .outputs import result_dir
    target = result_dir(ROOT / "results/02_shape_datasets") / SNAPSHOT.name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Đã lưu nhãn đối chiếu {result['version']} ở {target}")
