import marimo

__generated_with = "0.19.11"
app = marimo.App(width="medium", app_title="CLASSIX · Ablation điểm đại diện")


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    mo.md(r"""
    # 03 · Vai trò của điểm đại diện (Ablation study tự thiết kế)

    **Câu hỏi.** Trong pha ghép theo khoảng cách của CLASSIX, mỗi nhóm ban đầu
    $G_i$ được đại diện bởi **điểm khởi đầu** $x_{s(i)}$ (điểm đầu tiên chưa gán
    theo thứ tự PC1). Nếu giữ nguyên toàn bộ tiền xử lý, tập nhóm ban đầu $G_0, \dots, G_{\ell-1}$,
    bán kính $R$, ngưỡng ghép $\text{scale}\cdot R$ và chính sách ngoại lai, chỉ thay
    đại diện ghép từ $x_{s(i)}$ sang **trọng tâm nhóm** $\mu_i = \frac{1}{|G_i|}\sum_{x\in G_i}x$,
    chất lượng phân cụm, cấu trúc đồ thị ghép và độ nhạy theo `scale` thay đổi thế nào?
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
    if (_here / "src" / "experiment03.py").is_file():
        sys.path.insert(0, str(_here))
    elif (_here.parent / "src" / "experiment03.py").is_file():
        sys.path.insert(0, str(_here.parent))

    from src.config03 import DATASETS, load_ablation_case
    from src.experiment03 import OUTPUT, run_experiment
    from src.tracking import log_results
    return DATASETS, Image, OUTPUT, Path, load_ablation_case, log_results, os, pd, run_experiment


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Dữ liệu và cấu hình cố định

    Dùng toàn bộ 9 bộ dữ liệu từ Thực nghiệm 01 (Iris, Wine, Seeds) và 02
    (Aggregation, Compound, Flame, Jain, Pathbased, Spiral) với đúng tham số
    `distance` đã công bố và `scale = 1,5`. Không tối ưu lại theo nhãn thật.
    """)
    return


@app.cell
def _(DATASETS, load_ablation_case, pd):
    pd.DataFrame([
        {
            "Dữ liệu": name,
            "Miền": domain,
            "Mẫu": X.shape[0],
            "Đặc trưng": X.shape[1],
            "radius": params["radius"],
            "min_pts": params["min_pts"],
        }
        for name in DATASETS
        for X, y, params, domain in [load_ablation_case(name)]
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Chạy ablation và kiểm tra bất biến nhóm ban đầu

    Mã thực nghiệm kiểm tra `group_labels_` và `start_indices_` của hai biến thể
    `start` và `centroid` phải trùng khớp tuyệt đối trên cả 9 bộ dữ liệu.
    Khi ghép trọng tâm, các trọng tâm được sắp lại theo hình chiếu PC1 của chính
    chúng vì $\mu_i^T v_1$ không còn đơn điệu theo thứ tự nhóm ban đầu ở $d \ge 2$.
    """)
    return


@app.cell
def _(run_experiment):
    result = run_experiment()
    result.comparison[[
        "dataset", "groups", "mean_shift_over_R", "graph_edges_start", "graph_edges_centroid",
        "common_graph_edges", "clusters_start", "clusters_centroid",
        "ARI_start", "ARI_centroid", "ARI_delta", "ARI_start_vs_centroid",
    ]].round(6)
    return (result,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Quét hệ số `scale` trong $[1,0; 2,0]$ và chính sách ngoại lai

    Với `start`, hai điểm khởi đầu khác nhau luôn cách nhau $> R$ nên tại
    `scale = 1,0` đồ thị ghép luôn có 0 cạnh. Ngược lại, trọng tâm $\mu_i$ dịch
    vào bên trong nhóm nên các cặp trọng tâm có thể cách nhau $\le R$ ngay ở
    `scale = 1,0`. Bảng dưới tóm tắt đỉnh ARI đạt được khi quét `scale`.
    """)
    return


@app.cell
def _(result):
    _sw = result.scale_sweep
    _idx = _sw.groupby(["dataset", "representative"])["ARI"].idxmax()
    _sw.loc[_idx, ["dataset", "representative", "scale", "clusters", "ARI", "AMI", "ACC"]].sort_values(
        ["dataset", "representative"]
    ).round(6)
    return


@app.cell
def _(result):
    result.outliers[["dataset", "representative", "small_points", "coverage_noise",
                     "ARI_noise", "ARI_reassign", "ARI_gain"]].round(6)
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
    preview("ablation_ari_delta")
    return


@app.cell
def _(preview):
    preview("scale_sweep")
    return


@app.cell
def _(preview):
    preview("representative_cases")
    return


if __name__ == "__main__":
    app.run()
