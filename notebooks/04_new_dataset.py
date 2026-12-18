import marimo

__generated_with = "0.19.11"
app = marimo.App(width="medium", app_title="CLASSIX · Dữ liệu mới Breast Cancer")


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    mo.md(r"""
    # 04 · Đánh giá trên dữ liệu mới: Breast Cancer Wisconsin (Diagnostic)

    **Câu hỏi.** Trên một bộ dữ liệu thực mới ngoài bài báo ($n = 569$ mẫu,
    $d = 30$ thuộc tính, 2 lớp Benign/Malignant) chưa có bộ siêu tham số công bố sẵn,
    CLASSIX Distance và Density hoạt động ra sao so với DBSCAN và K-Means++ khi
    tham số được chọn **hoàn toàn không dùng nhãn thật**? Tác động của số chiều
    $d = 30$ lên công thức mật độ vùng giao (Mục 3.3.2) thể hiện như thế nào?
    """)
    return


@app.cell
def _():
    import os
    import sys
    from pathlib import Path
    import pandas as pd
    from PIL import Image

    _here = Path.cwd()
    if (_here / "src" / "experiment04.py").is_file():
        sys.path.insert(0, str(_here))
    elif (_here.parent / "src" / "experiment04.py").is_file():
        sys.path.insert(0, str(_here.parent))

    from src.data import load_breast_cancer
    from src.experiment04 import OUTPUT, run_experiment
    from src.tracking import log_results
    return Image, OUTPUT, Path, load_breast_cancer, log_results, os, pd, run_experiment


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Kiểm tra đầu vào và chuẩn hóa Z-score

    Tệp `data/real/BreastCancer.csv` được kiểm tra SHA-256 trước khi nạp.
    30 đặc trưng được chuẩn hóa Z-score (`ddof=0`) không rò rỉ nhãn; giữ
    nguyên thứ tự hàng gốc.
    """)
    return


@app.cell
def _(load_breast_cancer, pd):
    _X, _y = load_breast_cancer()
    pd.DataFrame([{
        "Dữ liệu": "BreastCancer",
        "Mẫu": _X.shape[0],
        "Đặc trưng": _X.shape[1],
        "Benign (0)": int((_y == 0).sum()),
        "Malignant (1)": int((_y == 1).sum()),
        "Độ lệch chuẩn nhỏ nhất": float(_X.std(axis=0).min()),
    }])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Chọn siêu tham số không giám sát và đối chiếu hậu nghiệm

    Tiêu chí chọn mù nhãn: tối đa hóa **Silhouette nội bộ** trong số các cấu hình
    tạo ít nhất 2 cụm, mỗi cụm có ít nhất 5% số mẫu ($\ge 29$ mẫu) và độ phủ
    $\ge 80\%$ (nới xuống $\ge 50\%$ nếu phương pháp không có ứng viên đạt $80\%$,
    như DBSCAN trong không gian 30 chiều). Bảng dưới báo cáo cả lựa chọn không
    ràng buộc (minh họa bẫy mảnh ngoại lai) và cận trên Oracle hậu nghiệm.
    """)
    return


@app.cell
def _(run_experiment):
    result = run_experiment()
    result.scores[[
        "method", "selection", "params", "clusters", "min_cluster_size",
        "coverage", "silhouette", "ACC", "NMI", "ARI", "AMI", "FMI", "VM", "fit_s",
    ]].round(6)
    return (result,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Chẩn đoán 30 chiều, chính sách ngoại lai và tổng quát hóa ngoài mẫu
    """)
    return


@app.cell
def _(result):
    result.diagnostics[[
        "method", "radius", "min_pts", "groups", "edges", "R",
        "small_points", "positive_overlap_pairs", "mean_f", "max_f",
        "ARI", "ARI_default_sign", "fit_s",
    ]].round(6)
    return


@app.cell
def _(result):
    result.outliers[["method", "small_points", "small_ratio", "coverage_noise",
                     "ARI_noise", "ARI_reassign", "ARI_gain"]].round(6)
    return


@app.cell
def _(result):
    result.generalization.round(6)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. Lưu kết quả và xem hình minh họa
    """)
    return


@app.cell
def _(OUTPUT, Path, log_results, os, result):
    output_dir = Path(os.getenv("CLASSIX_OUTPUT", str(OUTPUT)))
    result.save(output_dir, figures=True)
    _run_id = log_results(result, directory=output_dir)
    print("Thư mục kết quả", output_dir)
    print("W&B", _run_id or "disabled")
    return (output_dir,)


@app.cell
def _(Image, output_dir):
    def preview(name):
        with Image.open(output_dir / "figures" / f"{name}.png") as image:
            image.thumbnail((920, 1080), Image.Resampling.LANCZOS)
            return image.copy()
    return (preview,)


@app.cell
def _(preview):
    preview("BreastCancer_pca")
    return


@app.cell
def _(preview):
    preview("sensitivity_curves")
    return


@app.cell
def _(preview):
    preview("metrics_comparison")
    return


if __name__ == "__main__":
    app.run()
