import marimo

__generated_with = "0.19.11"
app = marimo.App(width="medium", app_title="CLASSIX · Hình dạng cụm")


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    mo.md(r"""
    # 02 · Tái hiện một phần Bảng 5 của CLASSIX

    **Câu hỏi.** Với cùng dữ liệu và tham số đã công bố, hai cách ghép nhóm
    cho kết quả nào so với DBSCAN? Bản cài đặt của nhóm có chia cụm giống
    phiên bản tham khảo 1.5.3 không?

    Đọc [bài báo, mục 5.4, trang 17–19](https://arxiv.org/pdf/2202.01456v2#page=17).
    Ta dùng sáu bộ Shape, ba phương pháp và bốn chỉ số gốc. ACC và NMI
    được bổ sung theo đề môn học. Không dò tham số theo nhãn trong lần chạy này.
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
    if (_here / "src" / "experiment02.py").is_file():
        sys.path.insert(0, str(_here))
    elif (_here.parent / "src" / "experiment02.py").is_file():
        sys.path.insert(0, str(_here.parent))

    from src.config02 import SETTINGS, parameters
    from src.shape import load_shape
    from src.experiment02 import OUTPUT, run_experiment
    from src.tracking import log_results
    return Image, OUTPUT, Path, SETTINGS, load_shape, log_results, os, parameters, pd, run_experiment


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Kiểm tra đầu vào

    Sáu tệp TXT từ thư mục Shape sets của tác giả được kiểm tra SHA-256.
    Hai cột đầu là tọa độ, cột cuối là lớp. Giữ thứ tự dòng. Mục 5.4 mô tả
    Z-score, nhưng trong hàm chạy Shape, CLASSIX nhận tọa độ gốc và tự
    chuẩn bị dữ liệu. DBSCAN nhận Z-score từng cột với ddof = 1. Ở đây
    ta bám theo đầu vào thực tế của mỗi lời gọi fit.
    """)
    return


@app.cell
def _(SETTINGS, load_shape, pd):
    datasets = {name: load_shape(name) for name in SETTINGS}
    pd.DataFrame([
        {"Dữ liệu": name, "Mẫu": x.shape[0], "Đặc trưng": x.shape[1],
         "Số lớp": len(set(y))}
        for name, (x, y) in datasets.items()
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Cố định tham số

    Các giá trị theo `rn_cluster_shape` trong `exps/run_shape_bk.py`.
    Khoảng cách Euclid, bán kính R = radius × trung vị khoảng cách tới tâm.
    Định hướng PC1 theo hàng đầu, gán lại cụm nhỏ, scale = 1,5 chỉ cho
    Distance. Density dùng cùng một tiêu chí min_ball cho cả sáu bộ.
    Seed 0 cho bản đối chiếu. Dấu trống trong bảng là tham số không áp dụng.
    """)
    return


@app.cell
def _(SETTINGS, parameters, pd):
    pd.DataFrame([
        {"dataset": name, "method": method, **parameters(name, method)}
        for name in SETTINGS for method in ("dbscan", "distance", "density")
    ]).astype(object).fillna("—")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Chạy và chấm điểm

    Mười tám dòng `sklearn` và `group` là lần chạy mới. Mười hai dòng `author`
    được tính lại từ nhãn tham khảo lưu trong `data/reference02.json`.
    Có thể tái tạo tệp này bằng `python -m src.reference02` tại gốc dự án
    khi đã có bản gốc cục bộ. Mô hình của nhóm không đọc nhãn tham khảo khi fit.

    Đánh giá trên tất cả các mẫu, kể cả nhiễu. Nhãn −1 là một nhãn dự đoán
    khi chấm điểm và bị loại khỏi số cụm. ACC dùng ghép Hungarian một-một.
    NMI dùng trung bình cộng nên bằng V-Measure với β = 1.
    ACC_strict loại −1 khỏi phép ghép và vẫn chia cho toàn bộ số mẫu.
    Coverage bằng 1 trừ tỷ lệ nhiễu. Cột groups của DBSCAN để trống.
    Thời gian của bản tác giả lấy từ lần tạo nhãn tham khảo.
    """)
    return


@app.cell
def _(run_experiment):
    result = run_experiment()
    result.scores.round(6)
    return (result,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. Đối chiếu Bảng 5

    Mỗi dòng ứng với một chỉ số đã in trong bài. Cột `delta` là kết quả
    chạy trừ số gốc. Sai lệch tương đối là 100 × |delta| / |số gốc|.
    Giá trị gốc bằng 0 thì không xác định. So sánh dùng số chưa làm tròn.
    DBSCAN không có bản CLASSIX tham khảo nên cột `author` để trống.
    `abs_error` đo độ lệch tuyệt đối. Hai cột `author_…` so bản tham khảo
    với bài báo, còn `self_author_abs_error` so trực tiếp hai bản cài đặt.
    """)
    return


@app.cell
def _(result):
    comparison = result.comparison
    comparison.round(6)
    return (comparison,)


@app.cell
def _(comparison):
    _max = comparison.loc[comparison.relative_error_pct.idxmax()]
    print(f"{comparison.same_at_2dp.sum()}/{len(comparison)} giá trị khớp ở hai chữ số.")
    print(f"Sai lệch lớn nhất {_max.relative_error_pct:.4f}% tại "
          f"{_max.dataset}, {_max.method}, {_max.metric}.")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5. Kiểm tra tiêu chí ghép theo mật độ

    Công thức (4) so mật độ phần giao với vùng hợp (`union`). Bản tác giả
    1.5.3 so với mật độ thấp hơn của hai quả cầu (`min_ball`). Cột ARI_union
    giúp thấy mức khác biệt trên Flame và Pathbased khi chỉ thay quy tắc.
    ARI chấm theo nhãn thật, còn ARI_vs_author so hai phân hoạch.
    ARI_default_sign cho thấy tác động của việc đổi quy ước dấu PC1.
    """)
    return


@app.cell
def _(result):
    result.diagnostics[["dataset", "method", "groups", "R", "small_points",
                        "noise", "ARI_default_sign", "ARI_union", "ARI", "ARI_vs_author"]].round(6)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6. Thời gian và số phép đo

    Thời gian tính bằng giây cho một lần fit, không gồm đọc dữ liệu, chuẩn hóa
    Z-score, chấm điểm hoặc lần chạy đổi dấu. Các cột `pairs_` đếm cặp đo
    trực tiếp. `ball_queries` là số tâm truy vấn cKDTree. Không suy ra số
    phép tính khoảng cách bên trong cây từ số truy vấn. Thời gian có thể đổi
    theo máy và không đủ để xếp hạng tốc độ.
    """)
    return


@app.cell
def _(result):
    result.diagnostics.filter(regex="^dataset$|^method$|_s$|^pairs_|^ball_queries$").round(7)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 7. Cụm nhỏ và độ phủ

    Giữ nguyên bước gom và bước ghép. Với `noise`, các mẫu trong cụm nhỏ
    cùng nhận nhãn −1. Với `reassign`, từng nhóm được gán cho cụm lớn
    có điểm mở gần nhất. ARI_gain là mức thay đổi khi chuyển sang gán lại.
    Đây là kiểm tra phụ. Thực nghiệm 03 về điểm đại diện vẫn tách riêng.
    """)
    return


@app.cell
def _(result):
    result.outliers[["dataset", "method", "small_points", "small_ratio",
                     "coverage_noise", "coverage_reassign", "ARI_noise",
                     "ARI_reassign", "ARI_gain"]].round(6)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 8. Đọc kết quả

    Trên Compound, DBSCAN dẫn đầu theo ARI nhưng loại 80/399 điểm.
    Gán lại các nhóm nhỏ của CLASSIX làm ARI giảm ở cả hai biến thể.
    Trên Pathbased, DBSCAN để 134/300 điểm ở nhãn −1. ACC của DBSCAN
    giảm từ 0,9133 xuống 0,5500 nếu chỉ cho cụm hợp lệ tham gia ghép.
    Density gán đủ mọi điểm, ACC_strict đạt 0,8733. Xem thêm số cụm
    vì Distance chia Pathbased thành năm cụm trong khi có ba lớp.

    Trên Jain cả hai biến thể đạt ARI bằng 1. Trên Spiral, Density và DBSCAN
    cũng đạt 1. Không có phương pháp dẫn đầu duy nhất trên mọi bộ dữ liệu.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 9. Xuất bảng, hình và xem phân hoạch

    Đầu ra gồm bốn CSV, cấu hình JSON, các hình PNG 360 dpi và PDF vector.
    W&B mặc định tắt. Đặt WANDB_MODE thành offline hoặc online trước
    khi chạy nếu cần ghi kết quả. Màu căn theo nhãn thật sau khi fit.
    Các khung dùng cùng tọa độ gốc với tỷ lệ hai trục bằng nhau.
    Dấu × chỉ các mẫu nhiễu. Hai hình cuối so sánh điểm và sai lệch.
    """)
    return


@app.cell
def _(OUTPUT, Path, log_results, os, result):
    from src.outputs import result_dir
    output_dir = result_dir(OUTPUT, os.getenv("CLASSIX_OUTPUT") or OUTPUT / "notebook")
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
    preview("Aggregation")
    return


@app.cell
def _(preview):
    preview("Compound")
    return


@app.cell
def _(preview):
    preview("Flame")
    return


@app.cell
def _(preview):
    preview("Jain")
    return


@app.cell
def _(preview):
    preview("Pathbased")
    return


@app.cell
def _(preview):
    preview("Spiral")
    return


@app.cell
def _(preview):
    preview("metrics")
    return


@app.cell
def _(preview):
    preview("relative_error")
    return


if __name__ == "__main__":
    app.run()
