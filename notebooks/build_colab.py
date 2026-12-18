"""Xuất notebook marimo và đính kèm đầu vào để Colab chạy độc lập."""

from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import nbformat

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = {
    "01_real_datasets": 2,
    "02_shape_datasets": 5,
    "03_ablation_representative": None,
    "04_new_dataset": None,
}
FILES = [
    "src/__init__.py", "src/classix.py", "src/preprocessing.py", "src/aggregation.py",
    "src/merging.py", "src/outliers.py", "src/data.py", "src/metrics.py",
    "src/config01.py", "src/reference01.py", "src/tracking.py",
    "src/benchmark.py", "src/plots.py",
]


def inputs(name):
    number = name[:2]
    files = FILES + [f"src/experiment{number}.py"]
    if number == "01":
        return files + [f"data/reference01.json", f"data/table{EXPERIMENTS[name]}.csv",
                        *(f"data/real/{d}.csv" for d in ("Iris", "Wine", "Seeds"))]
    if number == "02":
        datasets = ("Aggregation", "Compound", "Flame", "Jain", "Pathbased", "Spiral")
        return files + ["src/config02.py", "src/reference02.py", "src/shape.py",
                        "data/reference02.json", f"data/table{EXPERIMENTS[name]}.csv",
                        *(f"data/shape/{d}.txt" for d in datasets)]
    if number == "03":
        shape_datasets = ("Aggregation", "Compound", "Flame", "Jain", "Pathbased", "Spiral")
        return files + ["src/config02.py", "src/config03.py", "src/shape.py",
                        *(f"data/real/{d}.csv" for d in ("Iris", "Wine", "Seeds")),
                        *(f"data/shape/{d}.txt" for d in shape_datasets)]
    return files + ["src/config04.py", "data/real/BreastCancer.csv"]


INTRO = """### Chạy độc lập trên Google Colab

Chọn **Run all** trong phiên Python mới. Nếu không có thư mục dự án,
ô sau tạo một thư mục riêng chứa mã của nhóm, dữ liệu và nhãn đối chiếu
đã đính kèm. Không cần GitHub, mã gốc hay tài khoản W&B. Nếu chạy trong
dự án, notebook ưu tiên mã đang có. Kết quả lưu trong `results/__NAME__`.
Các phiên bản dùng cho báo cáo nằm trong `requirements.txt` của dự án.
W&B mặc định tắt. Để ghi online, cài wandb==0.24.2 và gọi
`wandb.login()` sau khi import wandb trong một ô riêng trước khi chạy.
Đặt WANDB_MODE, WANDB_ENTITY và WANDB_PROJECT qua os.environ.
Không lưu khóa trong notebook.
"""

BOOT = '''#@title Chuẩn bị thư viện và tệp đi kèm
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile

_packages = {"numpy": "numpy>=1.26,<3", "scipy": "scipy>=1.11,<2",
             "pandas": "pandas>=2.1,<4", "sklearn": "scikit-learn>=1.4,<2",
             "matplotlib": "matplotlib>=3.8,<4", "PIL": "Pillow>=10"}
if os.getenv("WANDB_MODE", os.getenv("CLASSIX_WANDB_MODE", "disabled")) != "disabled":
    _packages["wandb"] = "wandb==0.24.2"
_missing = [spec for key, spec in _packages.items() if not importlib.util.find_spec(key)]
if _missing:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", *_missing])

_base = next((p for p in (Path.cwd(), Path.cwd().parent)
              if (p / "src" / "experiment__NUMBER__.py").is_file()), None)
if _base is None:
    _base = Path(tempfile.mkdtemp(prefix="classix-__NUMBER__-", dir=Path.cwd()))
    os.environ.setdefault("CLASSIX_OUTPUT", str(Path.cwd() / "results" / "__NAME__"))
    # Các tệp của dự án ở dạng văn bản UTF-8, giữ nguyên dấu xuống dòng của dữ liệu.
    _files = {
__FILES__
    }
    for _name, _content in _files.items():
        _target = _base / _name
        _target.parent.mkdir(parents=True, exist_ok=True)
        _target.write_bytes(_content.encode("utf-8"))
sys.path.insert(0, str(_base))
print("Mã và dữ liệu", _base)
'''


def build(name):
    """Sinh lại .ipynb từ .py, loại riêng ô import marimo sau khi xuất Markdown."""
    source = ROOT / "notebooks" / f"{name}.py"
    scratch = ROOT / ".tmp"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=scratch) as work:
        exported = Path(work) / "export.ipynb"
        subprocess.run([sys.executable, "-m", "marimo", "export", "ipynb",
                        str(source), "--sort", "top-down", "-o", str(exported)],
                       check=True, cwd=ROOT)
        notebook = nbformat.read(exported, as_version=4)
    cells = [c for c in notebook.cells if c.source.strip() != "import marimo as mo"]
    files = []
    for rel in inputs(name):
        content = (ROOT / rel).read_bytes().decode("utf-8")
        files.append(f"        {rel!r}: {content!r},")
    boot = BOOT.replace("__NUMBER__", name[:2]).replace("__NAME__", name)
    setup = nbformat.v4.new_code_cell(boot.replace("__FILES__", "\n".join(files)))
    setup.metadata["cellView"] = "form"
    cells[1:1] = [nbformat.v4.new_markdown_cell(INTRO.replace("__NAME__", name)), setup]
    notebook.cells = cells
    for i, cell in enumerate(cells):
        cell.id = f"cell-{i:02d}-" + sha256(cell.source.encode()).hexdigest()[:8]
    notebook.metadata.kernelspec = dict(name="python3", display_name="Python 3", language="python")
    nbformat.validate(notebook)
    nbformat.write(notebook, source.with_suffix(".ipynb"))


if __name__ == "__main__":
    for experiment in EXPERIMENTS:
        build(experiment)
