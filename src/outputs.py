"""Đường dẫn ghi kết quả. Các gốc results/01…04 là bản đã nghiệm thu."""
import os
from pathlib import Path

from .data import ROOT


def result_dir(output, directory=None):
    """Trả thư mục ghi cho một thực nghiệm, không tạo thư mục khi tra cứu.

    output là gốc đã khóa. Ưu tiên directory do người gọi chỉ định, sau đó
    CLASSIX_OUTPUT. Mặc định ghi vào rerun. Kiểm tra cả đường dẫn đã phân giải
    để chặn bí danh trỏ về dữ liệu hoặc các bảng và hình đã khóa.
    """
    root = Path(output).resolve()
    path = Path(directory or os.getenv("CLASSIX_OUTPUT") or root / "rerun").resolve()
    if path == root:
        path = (root / "rerun").resolve()
    if path.is_relative_to((ROOT / "data").resolve()):
        raise ValueError("Không ghi kết quả vào thư mục dữ liệu tham chiếu.")
    results = (ROOT / "results").resolve()
    if path.is_relative_to(results):
        parts = path.relative_to(results).parts
        if len(parts) < 2 or parts[1] in {"figures", "supplement", "stability", "wandb"}:
            raise ValueError("Hãy dùng thư mục chạy lại riêng, ngoài kết quả đã khóa.")
    return path
