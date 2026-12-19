import marimo

__generated_with = "0.19.11"
app = marimo.App(width="medium", app_title="CLASSIX · Dữ liệu thực")


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    mo.md(r"""
    # 01 · Tái hiện một phần Bảng 2 của CLASSIX

    **Câu hỏi.** Với cùng dữ liệu và tham số đã công bố, hai cách ghép nhóm
    cho kết quả nào so với DBSCAN? Bản cài đặt của nhóm có chia cụm giống
    phiên bản tham khảo 1.5.3 không?

    Đọc [bài báo, trang 15](https://arxiv.org/pdf/2202.01456v2#page=15).
    Ta dùng ba bộ dữ liệu, ba phương pháp và bốn chỉ số gốc. ACC và NMI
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
    if (_here / "src" / "experiment01.py").is_file():
        sys.path.insert(0, str(_here))
    elif (_here.parent / "src" / "experiment01.py").is_file():
        sys.path.insert(0, str(_here.parent))

    from src import CLASSIX
    from src.config01 import SETTINGS, parameters
    from src.data import load_real
    from src.experiment01 import OUTPUT, run_experiment
    from src.tracking import log_results
    return CLASSIX, Image, OUTPUT, Path, SETTINGS, load_real, log_results, os, parameters, pd, run_experiment


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Kiểm tra đầu vào

    Mỗi tệp CSV được kiểm tra SHA-256 trước khi dùng. Tách nhãn ở cột cuối
    và bỏ Id của Iris. Giữ thứ tự hàng, trừ trung bình từng cột và chia cho
    độ lệch chuẩn tổng thể. X chỉ chứa đặc trưng. Nhãn y phục vụ chấm điểm.
    """)
    return


@app.cell
def _(SETTINGS, load_real, pd):
    datasets = {name: load_real(name) for name in SETTINGS}
    pd.DataFrame([
        {"Dữ liệu": name, "Mẫu": x.shape[0], "Đặc trưng": x.shape[1],
         "Số lớp": len(set(y)), "Độ lệch chuẩn nhỏ nhất": x.std(axis=0).min()}
        for name, (x, y) in datasets.items()
    ])
    return (datasets,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Cố định tham số

    Các tham số theo `compare_best_params` trong `exps/run_real_world.py`.
    DBSCAN dùng khoảng cách Euclid và `min_samples=5`. CLASSIX dùng PC1,
    hình chiếu hàng đầu không dương, trung vị khoảng cách tới tâm và
    gán lại nhóm nhỏ. Hệ số 1,5 chỉ áp dụng khi ghép theo khoảng cách.
    Dấu trống trong bảng là tham số không áp dụng.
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

    Chín dòng `sklearn` và `group` là lần chạy mới. Sáu dòng `author`
    được tính lại từ nhãn tham khảo lưu trong `data/reference01.json`.
    Có thể tái tạo tệp này bằng `python -m src.reference01` tại gốc dự án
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
    ## 4. Đối chiếu Bảng 2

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
    ## 5. Vì sao hướng PC1 ảnh hưởng kết quả?

    `ARI_default_sign` dùng hệ số lớn nhất theo trị tuyệt đối dương.
    `ARI` dùng quy ước theo mẫu đầu. Cả hai cột chấm với nhãn thật.
    `ARI_vs_author` đo sự đồng thuận của hai bản cài đặt.
    Đảo hướng PC1 có thể đổi điểm mở nhóm và cả chuỗi ghép sau đó.
    """)
    return


@app.cell
def _(result):
    result.diagnostics[["dataset", "method", "groups", "R", "small_points",
                        "noise", "ARI_default_sign", "ARI", "ARI_vs_author"]].round(6)
    return


@app.cell
def _(CLASSIX, datasets, parameters):
    _model = CLASSIX(**parameters("Iris", "density")).fit(datasets["Iris"][0])
    _path = _model.group_path(0, 1)
    print("Iris Density, đường ghép giữa hai nhóm", _path)
    print("Chỉ số mẫu mở nhóm, đếm từ 0", _model.start_indices_[_path])
    print("Số điểm trong từng nhóm trên đường đi", _model.group_sizes_[_path])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6. Thời gian và số phép đo

    Thời gian tính bằng giây cho một lần fit, không gồm đọc CSV, chuẩn hóa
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

    Trên Seeds Distance, 175/210 điểm thuộc cụm nhỏ. Nếu để nhiễu thì chỉ
    16,67% mẫu có cụm hợp lệ. Gán lại giúp ARI tăng từ 0,0181 lên 0,6952.
    Vì thế không thể quy kết quả cuối cho riêng bước ghép khoảng cách.
    Density có ARI cao nhất trên cả ba bộ, nhưng AMI trên Seeds thấp hơn
    Distance. Các cấu hình khác nhau cả radius và min_pts.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 9. Xuất bảng, hình và xem phân hoạch

    Đầu ra gồm bốn CSV, cấu hình JSON, các hình PNG 360 dpi và PDF vector.
    W&B mặc định tắt. Đặt WANDB_MODE thành offline hoặc online trước
    khi chạy nếu cần ghi kết quả. Màu căn theo nhãn thật sau khi fit.
    PCA hai chiều chỉ dùng vẽ hình. Mô hình vẫn fit trên đầy đủ đặc trưng.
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
    preview("Iris")
    return


@app.cell
def _(preview):
    preview("Wine")
    return


@app.cell
def _(preview):
    preview("Seeds")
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
