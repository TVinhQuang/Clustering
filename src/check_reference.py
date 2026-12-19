"""Tải và kiểm tra bản Python CLASSIX dùng để đối chiếu TN01 và TN02."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote
from urllib.request import urlopen
import warnings

from sklearn.metrics import adjusted_rand_score

from .data import HASHES as REAL_HASHES, ROOT
from .shape import HASHES as SHAPE_HASHES

VERSION = "1.5.3"
COMMIT = "45150d36d092dd17ddfb972edb5e796118771d3f"
BASE = f"https://raw.githubusercontent.com/nla-group/classix/{COMMIT}/"
SOURCES = {
    "LICENSE": "d06a94ed82e37b62dd2b77f8ddfea69f2b439d66099a5526f5cab1896f0cd3bc",
    "classix/__init__.py": "f2fe91ad7fdbeb27fedbf97176bb433e67e7aee1b8d3f62a6c9950ec619b8aeb",
    "classix/aggregate_ed.py": "16eb4b09403032e473f8446a5a0d9e9e06838f536ecc59b7062a551c7ed4c62a",
    "classix/aggregate_md.py": "c5ff9f5b1945ec8111c14ccd7bfeff015574508445ff8783085d32e3bb4b231f",
    "classix/aggregate_td.py": "736515ff4d7a4119aa4bc91ff0c0f9fd5db10438aa5007e2d9a26f4c69ed270b",
    "classix/clustering.py": "76fa6ae9db7c10eec2de5adfe16700c9516433393d34fa3e2d05a0ce619d0ff0",
    "classix/merge_ed.py": "47bb9b12695b17fd307d0349665328091291cff9fc8fff394757b7c806b07639",
    "classix/merge_md.py": "44d29b9c67cea55ede14c2568d31f21aa3c4ecdcfa88949a155c941d96c144de",
    "classix/merge_td.py": "24a59dbd47fd7796d045fb250cfe495ba7932f098da5971a1174fbd6a2febce5",
    "exps/run_real_world.py": "9768b9d5bb271040fc7ce94b8deef22d1515f5924810767fbb0b97d5b544dccf",
    "exps/run_shape_bk.py": "858bc63229efa6067cdccff89169759ebdc6d97977507fc16718e427ed68dedf",
    **{f"exps/data/Real_data/{k}.csv": v for k, v in REAL_HASHES.items()},
    **{f"exps/data/Shape sets/{k}.txt": v for k, v in SHAPE_HASHES.items()},
}


def same_partition(fresh, group, saved):
    """So cách chia cụm, cho phép hai bản đánh số nhãn khác nhau."""
    return adjusted_rand_score(fresh, group) == 1 and adjusted_rand_score(fresh, saved) == 1


def compare(directory):
    """Chạy lại cả hai bản cài đặt, so với nhãn đã lưu và báo từng sai lệch."""
    from . import experiment01, experiment02, reference01, reference02

    print("Đang đối chiếu với bản Python của tác giả, không dùng Cython.")
    errors = []
    for number, reference, experiment in [
        ("01", reference01, experiment01), ("02", reference02, experiment02)
    ]:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", r"This CLASSIX installation is not using Cython\.",
                                    UserWarning, r"classix\.clustering$")
            fresh = reference.run_reference(directory)
        saved = json.loads(reference.SNAPSHOT.read_text(encoding="utf-8"))
        for field in ("version", "clustering_sha256", "hashes", "seed"):
            if fresh[field] != saved[field]:
                raise ValueError(f"TN{number} khác bản lưu ở trường {field}.")
        group = experiment.run_experiment().predictions
        count = 0
        for name in experiment.SETTINGS:
            for method in ("distance", "density"):
                new = fresh["predictions"][name][method]
                old = saved["predictions"][name][method]
                if new["parameters"] == old["parameters"] and same_partition(
                    new["labels"], group[name][method], old["labels"]
                ):
                    count += 1
                else:
                    errors.append(f"TN{number} {name} {method}")
        print(f"TN{number} khớp {count}/{2 * len(experiment.SETTINGS)} phân hoạch.")
    if errors:
        raise ValueError("Cấu hình hoặc phân hoạch không khớp: " + ", ".join(errors))


def prepare(directory: Path, *, run_comparison=False):
    """Chỉ cài bản mới khi đủ tệp đúng SHA-256. Không sửa bản có sẵn."""
    local = directory.exists()
    scratch = directory.parent / ".tmp"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=scratch) as tmp:
        # Chạy từ bản sao riêng để tránh nạp tệp Cython hoặc mã khác trên máy.
        staged = Path(tmp) / "classix-master"
        for name, expected in SOURCES.items():
            if local:
                data = (directory / name).read_bytes()
            else:
                try:
                    with urlopen(BASE + quote(name), timeout=30) as response:
                        data = response.read(1_000_000)
                except OSError as exc:
                    raise OSError(f"Không tải được {name}. {exc}") from exc
            if sha256(data).hexdigest() != expected:
                raise ValueError(f"SHA-256 không khớp cho {name}.")
            path = staged / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        print(f"CLASSIX {VERSION} ({COMMIT[:7]}) khớp SHA-256 của {len(SOURCES)} tệp.")
        if run_comparison:
            compare(staged)
        if not local:
            staged.rename(directory)
            print(f"Đã lưu bản đối chiếu tại {directory}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", action="store_true",
                        help="Chạy lại TN01 và TN02 với mã tác giả và mã nhóm.")
    args = parser.parse_args()
    try:
        prepare(ROOT / "classix-master", run_comparison=args.compare)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Đối chiếu dừng. {exc}\n")
