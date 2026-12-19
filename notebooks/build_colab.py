"""Xuất notebook marimo và đính kèm đầu vào để Colab chạy độc lập."""

import ast
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import nbformat

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = {"01_real_datasets": 2, "02_shape_datasets": 5,
               "03_ablation_study": None, "04_new_dataset": None}
FILES = [
    "src/__init__.py", "src/classix.py", "src/preprocessing.py", "src/aggregation.py",
    "src/merging.py", "src/outliers.py", "src/data.py", "src/metrics.py",
    "src/config01.py", "src/reference01.py", "src/tracking.py",
    "src/benchmark.py", "src/plots.py", "src/outputs.py",
]


def inputs(name):
    """Liệt kê đầy đủ mã nguồn và dữ liệu cần cho notebook name khi chạy riêng."""
    number = name[:2]
    datasets = ("Aggregation", "Compound", "Flame", "Jain", "Pathbased", "Spiral")
    real = [f"data/real/{d}.csv" for d in ("Iris", "Wine", "Seeds")]
    shape = [f"data/shape/{d}.txt" for d in datasets]
    if number == "04":
        core = [p for p in FILES if p not in {"src/reference01.py", "src/benchmark.py",
                                               "src/config01.py"}]
        return core + ["src/wdbc.py", "src/config04.py", "src/search04.py", "src/timing.py",
                       "src/experiment04.py", "src/plots04.py", "src/sensitivity04.py",
                       "src/plots_tau04.py", "src/extension04.py", "src/supplement.py",
                       "data/real/WDBC.csv", "data/real/WDBC_labels.csv",
                       "src/stability04.py", "src/plots_stability04.py",
                       "data/reference04/parameter_search.csv"]
    if number == "03":
        core = [p for p in FILES if p not in {"src/reference01.py", "src/benchmark.py"}]
        return core + ["src/config02.py", "src/shape.py", "src/ablation.py",
                       "src/experiment03.py", "src/plots03.py", "src/runtime03.py",
                       "src/timing.py", "src/config03.py", "src/extension03.py",
                       "src/supplement.py"] + real + shape
    files = FILES + [f"src/experiment{number}.py", f"data/reference{number}.json",
                     f"data/table{EXPERIMENTS[name]}.csv"]
    if number == "01":
        return files + real
    return files + ["src/config02.py", "src/reference02.py", "src/shape.py"] + shape


INTRO = """### Chạy độc lập trên Google Colab

Chọn **Run all** trong phiên Python mới. Nếu không có thư mục dự án,
ô sau tạo một thư mục riêng chứa mã của nhóm, dữ liệu và nhãn đối chiếu
đã đính kèm. Không cần GitHub, mã gốc hay tài khoản W&B. Nếu chạy trong
dự án, notebook ưu tiên mã đang có. Khi chạy độc lập, kết quả nằm trong
`results/__NAME__`. Trong dự án, notebook dùng thư mục con `notebook/`.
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
             "matplotlib": "matplotlib>=3.8,<4", "PIL": "Pillow>=10",
             "threadpoolctl": "threadpoolctl>=3.2"}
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


def verify(name, notebook):
    """Đọc tĩnh ô chuẩn bị, so SHA-256 từng tệp với dự án và trả số tệp đã kiểm."""
    setup = next(c.source for c in notebook.cells if c.source.startswith("#@title"))
    node = next(n for n in ast.walk(ast.parse(setup)) if isinstance(n, ast.Assign)
                and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "_files")
    embedded = ast.literal_eval(node.value)
    if set(embedded) != set(inputs(name)) or len(node.value.keys) != len(embedded):
        raise ValueError(f"{name} thiếu, thừa hoặc lặp tệp nhúng.")
    for rel, body in embedded.items():
        if sha256(body.encode("utf8")).digest() != sha256((ROOT / rel).read_bytes()).digest():
            raise ValueError(f"{name} khác nội dung tệp {rel}.")
    return len(embedded)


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
    intro = INTRO.replace("__NAME__", name)
    if name == "03_ablation_study":
        intro = intro.replace("dữ liệu và nhãn đối chiếu", "chín bộ dữ liệu và cấu hình")
    if name == "04_new_dataset":
        intro = intro.replace("dữ liệu và nhãn đối chiếu", "đặc trưng và nhãn WDBC tách riêng")
        intro += ("\nTệp data/reference04/parameter_search.csv đi kèm có kiểm tra SHA-256. "
                  "Mục 13 chạy lại mười lần chia 80/20.\n")
    cells[1:1] = [nbformat.v4.new_markdown_cell(intro), setup]
    notebook.cells = cells
    for i, cell in enumerate(cells):
        cell.id = f"cell-{i:02d}-" + sha256(cell.source.encode()).hexdigest()[:8]
    notebook.metadata.kernelspec = dict(name="python3", display_name="Python 3", language="python")
    nbformat.validate(notebook)
    target = source.with_suffix(".ipynb")
    verify(name, notebook)
    nbformat.write(notebook, target)
    print(name, verify(name, nbformat.read(target, as_version=4)), "tệp nhúng khớp SHA-256")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=EXPERIMENTS, help="Chỉ xuất một notebook")
    selected = parser.parse_args().only
    for experiment in ([selected] if selected else EXPERIMENTS):
        build(experiment)
