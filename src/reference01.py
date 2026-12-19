"""Đối chiếu tùy chọn. Chỉ lệnh python -m src.reference01 nạp mã gốc."""

import json
from pathlib import Path
import sys
from time import perf_counter
from hashlib import sha256

import numpy as np

from .config01 import SEED, SETTINGS, parameters
from .data import HASHES, ROOT, load_real

SNAPSHOT = ROOT / "data" / "reference01.json"


def read_reference(name: str, method: str, archive: dict, hashes=HASHES, params=parameters) -> np.ndarray:
    """Đọc nhãn đã chạy, từ chối dùng lại nếu CSV hoặc cấu hình đã đổi."""
    row = archive["predictions"][name][method]
    if (archive["hashes"][name] != hashes[name]
            or row["parameters"] != params(name, method)):
        raise ValueError("Cần chạy lại đối chiếu vì dữ liệu hoặc cấu hình đã đổi.")
    return np.asarray(row["labels"], dtype=int)


def run_reference(directory: Path) -> dict:
    """Chạy sáu cấu hình từ bản tham khảo cục bộ, trả nhãn và nguồn gốc."""
    return generate(directory, SETTINGS, parameters, SEED, HASHES, load_real, "Real_data")


def generate(directory, settings, params, seed, hashes, loader, subfolder):
    """Nạp bản gốc từ directory, đo trên bộ dữ liệu và cấu hình được truyền vào."""
    directory = directory.resolve()
    module = directory / "classix" / "__init__.py"
    if not module.is_file():
        raise FileNotFoundError("Cần thư mục classix-master để tạo lại nhãn đối chiếu.")
    sys.path.insert(0, str(directory))
    try:
        import classix
        if Path(classix.__file__).resolve() != module:
            raise RuntimeError("Đã nạp nhầm một phiên bản CLASSIX khác.")
        np.random.seed(seed)
        archive = {
            "version": classix.__version__,
            "clustering_sha256": sha256((module.parent / "clustering.py").read_bytes()).hexdigest(),
            "seed": seed, "hashes": hashes, "predictions": {},
        }
        for name in settings:
            X, _ = loader(name, directory / "exps" / "data" / subfolder)
            rows = {}
            for method in ("distance", "density"):
                opts = params(name, method)
                ref = classix.CLASSIX(
                    sorting="pca", metric="euclidean", group_merging=method,
                    radius=opts["radius"], minPts=opts["min_pts"], mergeScale=opts["scale"],
                    post_alloc=opts["outliers"] == "reassign", mergeTinyGroups=True, verbose=0,
                )
                inputs = X.copy()
                start = perf_counter()
                ref.fit(inputs)
                elapsed = perf_counter() - start
                rows[method] = dict(parameters=opts, labels=ref.labels_.tolist(),
                                    mext=float(ref.dataScale_), fit_s=elapsed,
                                    groups=int(len(np.unique(ref._fit_agg_labels_))))
            archive["predictions"][name] = rows
        return archive
    finally:
        sys.path.pop(0)


if __name__ == "__main__":
    result = run_reference(ROOT / "classix-master")
    from .outputs import result_dir
    target = result_dir(ROOT / "results/01_real_datasets") / SNAPSHOT.name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    print(f"Đã lưu nhãn đối chiếu {result['version']} ở {target}")
