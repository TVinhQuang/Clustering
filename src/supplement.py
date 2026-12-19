"""Lưu riêng kết quả mở rộng, giữ nguyên các tệp và run tham chiếu."""
from dataclasses import dataclass
from pathlib import Path
import json

import matplotlib as mpl
from typing import Callable

from .timing import environment
from .outputs import result_dir

REVISION = "a0d30885fa3ca34136614eb2bb890927f087da8f"
PROJECT = "fastthe51-c-nh-n/classix-reproduction"


def context(name, parent, **settings):
    """Ghi các phiên bản dùng để tái lập, loại đường dẫn máy và thông tin CPU."""
    env = environment()
    return dict(experiment=name, source_commit=REVISION, parent_run=parent,
                parent_url=f"https://wandb.ai/{PROJECT}/runs/{parent}",
                python=env["python"], dependencies=env["dependencies"], **settings)


@dataclass
class Supplement:
    tables: dict
    config: dict
    output: Path
    draw: Callable

    def save(self, directory=None):
        """Xuất bảng, mô tả và hình vào thư mục con riêng của notebook."""
        folder = result_dir(self.output, directory) / "supplement"
        figures = folder / "figures"
        figures.mkdir(parents=True, exist_ok=True)
        for key, frame in self.tables.items():
            frame.to_csv(folder / f"{key}.csv", index=False, lineterminator="\n")
        (folder / "config.json").write_text(
            json.dumps(self.config, indent=2, ensure_ascii=False, allow_nan=False)+"\n",
            encoding="utf-8")
        with mpl.rc_context({"pdf.fonttype": 42, "font.family": "DejaVu Sans",
                             "font.size": 8, "text.color": "#142D43"}):
            for name, fig in self.draw(self.tables):
                fig.savefig(figures / f"{name}.png", dpi=360)
                fig.savefig(figures / f"{name}.pdf", metadata={"CreationDate": None})
                fig.clear()
        return folder
