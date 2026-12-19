import marimo

__generated_with = "0.19.11"
app = marimo.App(width="medium", app_title="CLASSIX · Điểm mở và trọng tâm")


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    mo.md(r"""
    # 03 · Thay điểm mở nhóm bằng trọng tâm có giúp CLASSIX ghép tốt hơn?

    Đây là ablation do nhóm thiết kế cho CLASSIX Distance.
    Đầu vào là chín bộ dữ liệu của hai thực nghiệm trước. Đầu ra gồm
    hai phân hoạch trên mỗi bộ, bảng số đo, các cạnh thay đổi và hình minh họa.

    **Câu hỏi chính.** Khi chỉ đổi cách biểu diễn nhóm ở bước ghép, ARI cuối
    thay đổi bao nhiêu? Điểm mở là một mẫu có thật, trọng tâm là trung bình
    các mẫu trong nhóm. Dịch chuyển nhỏ cũng có thể làm một cặp vượt ngưỡng.

    Mốc tham khảo là [CLASSIX, mục 3](https://arxiv.org/pdf/2202.01456v2#page=3).
    Bài báo không cung cấp điểm mục tiêu cho biến thể trọng tâm của nhóm.
    """)
    return


@app.cell
def _():
    import os
    import sys
    from pathlib import Path

    import pandas as pd
    from PIL import Image

    for _folder in (Path.cwd(), Path.cwd().parent):
        if (_folder / "src" / "experiment03.py").is_file():
            sys.path.insert(0, str(_folder))
            break

    from src import config01, config02, data, shape
    from src.experiment03 import OUTPUT, run_experiment
    from src.plots03 import flame_edges
    from src.runtime03 import benchmark
    from src.tracking import log_results
    return (
        Image, OUTPUT, Path, benchmark, config01, config02, data, flame_edges,
        log_results, os, pd, run_experiment, shape,
    )


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Kiểm tra dữ liệu và khóa cấu hình

    Hàm nạp kiểm tra SHA-256, giữ nguyên hàng và tách nhãn thật. Ba bộ thực
    được chuẩn hóa Z-score với ddof = 0, bỏ Id của Iris. Sáu bộ Shape giữ
    tọa độ gốc. Nhãn thật chỉ dùng để đánh giá, căn màu sau khi phân cụm.

    Dùng nguyên cấu hình Distance từ 01 và 02. Hướng PC1 cho hình chiếu mẫu
    đầu không dương. R bằng radius nhân trung vị khoảng cách tới tâm dữ liệu.
    Hai nhánh không có bước ngẫu nhiên. Chạy lại không cần chọn seed.
    """)
    return


@app.cell
def _(config01, config02, data, pd, shape):
    _rows = []
    for _cfg, _load in ((config01, data.load_real), (config02, shape.load_shape)):
        for _name in _cfg.SETTINGS:
            _x, _y = _load(_name)
            _rows.append({"dataset": _name, "samples": len(_y), "features": _x.shape[1],
                          "classes": len(set(_y)), **_cfg.parameters(_name, "distance")})
    pd.DataFrame(_rows)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Một lần gom, hai cách ghép

    Với nhóm $G_i$, nhánh gốc dùng điểm mở $s_i$. Nhánh còn lại dùng
    $c_i = |G_i|^{-1} \sum_{x \in G_i} x$. Với đại diện $r_i$ của từng nhánh,
    nối $i$ với $j$ khi $\|r_i-r_j\|_2 \le 1.5R$.

    Xét mọi cặp để thứ tự chiếu của điểm mở không làm bỏ sót cạnh giữa
    các trọng tâm. NumPy tính trung bình. SciPy tính khoảng cách và tìm
    thành phần liên thông trên đồ thị do nhóm tạo ra. Khi gán lại cụm nhỏ,
    cả hai nhánh đo tới **điểm mở gốc**. Chỉ bước ghép đổi đại diện.

    Mỗi đối chứng phải khớp bản CLASSIX Distance dùng cửa sổ PC1 ở bước gom,
    phân hoạch sau ghép và nhãn cuối. Chương trình dừng nếu có sai lệch.
    ARI_vs_original bằng 1 thể hiện hai bản đối chứng chia cụm giống nhau.
    """)
    return


@app.cell
def _(run_experiment):
    result = run_experiment()
    result.comparison[["dataset", "groups", "pairs", "R", "limit",
                       "edges_start", "edges_centroid", "added", "removed",
                       "ARI_vs_original"]].round(5)
    return (result,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Đánh giá trước và sau khi gán lại

    Mỗi hàng là một nhánh trên một bộ dữ liệu. Đọc số thành phần trước
    xử lý cụm nhỏ, số mẫu được gán lại, số cụm cuối và sáu chỉ số. ACC
    ghép Hungarian một-một, các chỉ số còn lại theo scikit-learn.
    Nhãn −1 tham gia chấm điểm, trừ phép ghép của ACC_strict. Độ phủ
    là tỷ lệ mẫu có cụm hợp lệ. NMI trung bình cộng bằng VM khi β = 1.

    ARI_before dùng nhãn thành phần ngay sau ghép. ARI dùng nhãn cuối.
    Các chênh lệch là **trọng tâm trừ điểm mở**, theo đơn vị điểm.
    """)
    return


@app.cell
def _(result):
    result.scores[["dataset", "method", "components", "reassigned", "clusters",
                   "noise", "coverage", "ACC_strict", "ARI_before", "ACC",
                   "NMI", "ARI", "AMI", "FMI", "VM"]].round(6)
    return


@app.cell
def _(result):
    _d = result.comparison
    print(f"Điểm mở có ARI cao hơn trên {int((_d.delta_ARI < 0).sum())}/{len(_d)} bộ.")
    print(f"Trung bình ARI điểm mở {_d.ARI_start.mean():.6f}, trọng tâm {_d.ARI_centroid.mean():.6f}.")
    print(f"ΔARI trung bình {_d.delta_ARI.mean():.6f}, trung vị {_d.delta_ARI.median():.6f}.")
    _d[["dataset", "clusters_start", "clusters_centroid", "ARI_between",
        "ARI_start", "ARI_centroid", "delta_ARI", "delta_ACC",
        "delta_NMI", "delta_AMI", "delta_FMI", "delta_VM"]].round(6)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. Lưu và đọc hình

    Xuất scores, comparison, edges, assignments ở dạng CSV cùng config.json
    và năm hình PNG, PDF. W&B mặc định tắt. Khi xem bản nội bộ hãy dùng
    disabled hoặc offline. Thời gian trong bảng thay đổi giữa các lần chạy.

    PCA hai chiều chỉ phục vụ hình của ba bộ thực. Hai nhánh luôn phân cụm
    ở đủ số chiều. Hình Shape giữ nguyên tỷ lệ trục.
    """)
    return


@app.cell
def _(Image, OUTPUT, Path, os, result):
    from src.outputs import result_dir
    output_dir = result_dir(OUTPUT, os.getenv("CLASSIX_OUTPUT") or OUTPUT / "notebook")
    result.save(output_dir, figures=True)

    def preview(stem):
        with Image.open(output_dir / "figures" / f"{stem}.png") as image:
            image.thumbnail((1030, 1100), Image.Resampling.LANCZOS)
            return image.copy()

    print("Đã lưu", output_dir)
    preview("metrics")
    return output_dir, preview


@app.cell
def _(preview):
    preview("real")
    return


@app.cell
def _(mo):
    mo.md(r"""
    Trên Iris, trọng tâm đưa số cụm từ bốn về ba. NMI, AMI và FMI tăng
    nhưng ARI giảm nhẹ. Trên Wine và Seeds, ARI trước gán lại cao hơn
    ở nhánh trọng tâm, còn sau gán lại thì thấp hơn. Đọc hai giai đoạn
    giúp phát hiện sự đổi thứ hạng này.
    """)
    return


@app.cell
def _(preview):
    preview("shape_a")
    return


@app.cell
def _(preview):
    preview("shape_b")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5. Vì sao Flame chỉ còn một cụm?

    Xét các cặp được nối ở đúng một trong hai nhánh. Mỗi lượt bắt đầu từ
    đồ thị trọng tâm nguyên vẹn, đảo trạng thái **một cạnh** về như bản
    điểm mở rồi tính lại thành phần và gán lại. Không cộng dồn các lần đảo.
    Bảng dưới lọc các cạnh mới trên Flame mà bỏ riêng sẽ đổi số cụm cuối.
    ID nhóm đếm từ 0. Đây là kiểm tra sau thực nghiệm để giải thích cơ chế.
    Các điểm khi bỏ cạnh không thay thế kết quả của hai cấu hình chính.
    """)
    return


@app.cell
def _(flame_edges, result):
    print("Tổng số cặp thay đổi trên chín bộ", len(result.edges))
    flame_edges(result).round(6)
    return


@app.cell
def _(preview):
    preview("Flame_bridge")
    return


@app.cell
def _(mo):
    mo.md(r"""
    Các cạnh 34–37 và 37–43 tạo một đường nối qua nhóm 37. Sau ghép,
    nhánh trọng tâm có một thành phần chứa 236 mẫu và hai thành phần
    nhỏ, mỗi thành phần hai mẫu. Với min_pts = 9, bốn mẫu còn lại đều
    được chuyển vào thành phần lớn.

    Trên Spiral, cụm lại bị tách. Trọng tâm tạo thêm bốn cạnh và mất ba
    cạnh, nhưng số cụm tăng từ ba lên sáu. Vị trí cạnh có thể quan trọng
    hơn tổng số cạnh. Xem các hàng bị mất trên Spiral ở bảng tiếp theo.
    """)
    return


@app.cell
def _(result):
    result.edges.query("dataset == 'Spiral' and change == 'removed'").round(6)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 6. Phạm vi đo và kết luận

    Bảng chất lượng gốc giữ thời gian một lượt bằng giây. shared_s là chuẩn bị và gom dùng chung.
    branch_s gồm tính đại diện, ghép và xử lý cụm nhỏ. fit_s cộng hai
    phần để ước tính chi phí của từng nhánh. Không cộng hai fit_s để
    suy ra thời gian toàn notebook. Chưa tính tải tệp, chuẩn hóa bên
    ngoài, kiểm tra đối chứng, đảo cạnh, chấm điểm, vẽ hoặc ghi W&B.

    Với tham số gốc, điểm mở giữ ARI cuối cao hơn trên chín bộ đã chọn.
    Flame kéo trung bình xuống mạnh nên cần đọc thêm trung vị. Kết quả
    chưa cho biết điều gì xảy ra nếu mỗi biến thể chọn ngưỡng riêng
    hoặc dùng dữ liệu khác. Phép xét mọi cặp có chi phí bậc hai theo số
    nhóm. Cố định radius và scale giúp cô lập đại diện, chưa chứng minh
    các ngưỡng này tối ưu riêng cho trọng tâm.

    **Đo riêng để so sánh.** Với mỗi bộ, gom một lần và đối chiếu nhãn
    từng lượt với assignments. Luân phiên nhánh chạy trước, làm nóng
    3 lượt rồi đo 20 lượt mỗi nhánh. runtime_samples.csv lưu mẫu theo ms,
    runtime_summary.csv lưu Q1, trung vị, Q3 và IQR cho từng bước và
    toàn nhánh sau gom. runtime_config.json mô tả máy và phạm vi đo.
    Không chạy phân tích đảo cạnh trong phép đo. Các khoảng chồng lấn
    cần được đọc thận trọng, không kết luận ưu thế tốc độ phổ quát.
    """)
    return


@app.cell
def _(benchmark, output_dir, result):
    timing = benchmark(output_dir, assignments=result.assignments)
    timing.query("stage == 'branch'").round(5)
    return (timing,)


@app.cell
def _(preview, timing):
    # Đợi bảng thời gian và hình được tạo xong.
    preview("runtime") if not timing.empty else None
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 7. Nếu đổi cả ngưỡng ghép thì kết luận có còn đúng?

    **Đối chiếu bổ sung của nhóm.** Giữ nguyên thứ tự gom, bán kính và min_pts. Thử 11 giá trị scale từ 1,0 đến 2,0 cho mỗi đại diện. Với trọng tâm, sắp xếp lại theo hình chiếu PC1 trước khi cắt cửa sổ rồi trả kết quả về đúng ID nhóm. Khi gán lại vẫn dùng điểm mở.

    Mỗi lần chạy phải khớp thành phần liên thông và nhãn từng mẫu với phép duyệt mọi cặp của mục 2. Cột edges đếm mọi cạnh đạt ngưỡng, spanning_edges chỉ đếm các cạnh cần nối các thành phần. Bảng đầu cho biết trọng tâm dịch bao xa so với bán kính R và số bước bị đảo thứ tự PC1.
    """)
    return


@app.cell
def _(output_dir):
    from src import extension03
    sweep = extension03.run()
    sweep_dir = sweep.save(output_dir)
    sweep.tables["representatives"].round(4)
    return sweep, sweep_dir


@app.cell
def _(Image, sweep_dir):
    with Image.open(sweep_dir / "figures" / "scale_sweep.png") as _img:
        _img.thumbnail((1050, 1100))
        _plot = _img.copy()
    _plot
    return


@app.cell
def _(sweep):
    sweep.tables["peaks_posthoc"].pivot(index="dataset", columns="method", values=["scale", "ARI"]).round(4)
    return


@app.cell
def _(sweep):
    sweep.tables["outlier_policy"].round(4)
    return


@app.cell
def _(mo):
    mo.md(r"""
    Ở scale = 1,5, điểm mở cho ARI cao hơn trên cả 9 bộ. Khi so **đỉnh ARI hậu nghiệm** của mỗi đường, trọng tâm cao hơn trên Iris, Wine, Compound, Pathbased và Spiral. Hai bên hòa ở Jain. Đọc đỉnh cần nhãn thật, vì vậy không dùng những mức này để thay cấu hình gốc.

    Bảng cuối giữ scale = 1,5. So ARI_noise với ARI_reassign để phân biệt ảnh hưởng của xử lý nhiễu và ảnh hưởng của việc đổi đại diện. Coverage ở bảng này ứng với phương án giữ nhiễu. Các bảng và hình bổ sung ở thư mục con supplement. Ô W&B sau chỉ ghi thí nghiệm chính khi bật thủ công.
    """)
    return


@app.cell
def _(log_results, output_dir, result):
    _run_id = log_results(result, directory=output_dir)
    print("W&B", _run_id or "disabled")
    return


if __name__ == "__main__":
    app.run()
