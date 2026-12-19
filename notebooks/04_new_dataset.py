import marimo

__generated_with = "0.19.11"
app = marimo.App(width="medium", app_title="CLASSIX · WDBC")


@app.cell
def _():
    import marimo as mo
    return (mo,)


@app.cell
def _(mo):
    mo.md(r"""
    # 04 · Một phân hoạch tách xa có khớp với nhãn WDBC?

    **Mục tiêu B3.** So sánh DBSCAN, CLASSIX Distance và CLASSIX Density trên dữ liệu thực ngoài các bảng 1–5 của [CLASSIX](https://arxiv.org/pdf/2202.01456v2). 30 đặc trưng nhiều hơn 2–13 chiều của chín bộ ta đã chạy. Nhóm kiểm tra đồng thời chất lượng, số cụm, nhiễu và thời gian.

    [Wolberg, Mangasarian, Street và Street, UCI (1993)](https://doi.org/10.24432/C5DW2B) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Mỗi hàng mô tả nhân tế bào trên ảnh mẫu chọc hút. Mười đại lượng được tóm tắt theo trung bình, sai số chuẩn và trung bình ba giá trị lớn nhất. Nhóm đã bỏ ID, giữ nguyên thứ tự và tách chẩn đoán ra tệp riêng. Chỉ dùng nhãn sau khi khóa. Đây là thí nghiệm phân cụm, không dùng trong chẩn đoán.
    """)
    return


@app.cell
def _():
    import os
    import sys
    from pathlib import Path

    from PIL import Image
    from threadpoolctl import threadpool_limits

    for _folder in (Path.cwd(), Path.cwd().parent):
        if (_folder / "src" / "experiment04.py").is_file():
            sys.path.insert(0, str(_folder))
            break

    from src import sensitivity04, wdbc
    from src.config04 import RULE
    from src.experiment04 import OUTPUT, benchmark, describe, evaluate_locked
    from src.search04 import fit_locked, search
    from src.tracking import log_results
    return (Image, OUTPUT, Path, RULE, benchmark, describe, evaluate_locked, fit_locked, log_results, os, search, sensitivity04, threadpool_limits, wdbc,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 1. Kiểm tra đầu vào

    Đọc riêng X. Hàm nạp kiểm tra SHA-256, đúng tên cột và thứ tự 569 dòng của wdbc.data. Kiểm tra hàng trùng và ô trống trước khi tính khoảng cách. Không xóa dòng hay cột.
    """)
    return


@app.cell
def _(wdbc):
    frame = wdbc.features()
    print("Kích thước", frame.shape, "Ô thiếu", frame.isna().sum().sum(), "Hàng trùng", frame.duplicated().sum())
    print("Kiểu cột", frame.dtypes.astype(str).value_counts().to_dict())
    return (frame,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 2. Thang đo và hình học

    Ở thang gốc, bình phương sai khác của diện tích có thể lấn át sai khác của chiều fractal. Dùng $z=(x-\mu)/\sigma$ theo từng cột, chia phương sai cho n. Trung bình gần 0, độ lệch chuẩn bằng 1. Chuẩn hóa không xóa tương quan nên các đại lượng hình học tương tự vẫn được tính nhiều lần.

    Bảng dưới có thống kê gốc và kiểm tra Z-score. Dòng all của geometry dùng cả 30 cột. Ba khối còn lại chỉ để mô tả, không dùng làm đầu vào phân cụm.
    """)
    return


@app.cell
def _(describe, frame, threadpool_limits, wdbc):
    with threadpool_limits(limits=1):
        x = wdbc.zscore(frame)
        eda = describe(frame, x)
    eda["attributes"].round(6)
    return (eda, x,)


@app.cell
def _(eda):
    print("Tỷ lệ phương sai của các PC đầu")
    print(eda["variance"].head().round(4))
    eda["geometry"].round(6)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 3. Quy tắc khóa trước khi dùng nhãn

    Trên X chuẩn hóa đủ 30 chiều, đo Euclid. Với m trong 2, 3, 5, 10, 20, 30, khoảng cách đến láng giềng thứ m tính cả chính mẫu. DBSCAN quét 37 phân vị 5–95% bước 2,5 điểm phần trăm. CLASSIX lấy trung vị khoảng cách láng giềng thứ 5 nhân 0,5–2,5 bước 0,125 để đi từ vùng rất gần đến khoảng cách cặp điển hình. Chia R cho median_norm để lấy radius. Distance quét 5 scale. Density so mật độ giao với hợp theo (4), không dùng scale. Hai cách đều gán lại nhóm nhỏ.

    Chỉ xét độ phủ $c=h/n\geq 0.5$, $2\leq k<h$ và $k\leq\lfloor\sqrt h\rfloor$ với h là số mẫu có cụm. Loại toàn nhiễu, một cụm, phân mảnh quá mức và Silhouette không hữu hạn. Tính S trên h điểm, phạt mỗi mẫu nhiễu −1. Tối đa hóa $c(S+1)-1$. Nếu hòa sau làm tròn 12 số thập phân, chọn độ phủ lớn hơn rồi cấu hình sớm hơn. Dừng khi thiếu ứng viên. Không ép số cụm theo số lớp.
    """)
    return


@app.cell
def _(RULE):
    RULE
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 4. Quét lưới và khóa cấu hình

    Hàm search chỉ nhận X. Nhãn dự đoán từng cấu hình được giữ để kiểm tra khi fit lại. Bảng cho biết tại sao cấu hình bị loại. Chi phí tìm kiếm gồm fit và tính chỉ số nội tại. Ba phương pháp có số cấu hình khác nhau.
    """)
    return


@app.cell
def _(search, threadpool_limits, x):
    with threadpool_limits(limits=1):
        study = search(x)
    print("Giây theo phương pháp và phần chung", study.seconds)
    print(study.table.groupby(["method", "reason"]).size())
    study.table[study.table.selected]
    return (study,)


@app.cell
def _(study):
    study.locked()
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 5. Chạy lại và đo thời gian trước khi mở nhãn

    Fit mới phải khớp nhãn dự đoán ở từng dòng. Mỗi phương pháp làm nóng 3 lần rồi đo 20 lần, xoay thứ tự. Báo cáo trung vị, Q1, Q3, IQR theo ms. Đo riêng Z-score. PC1 nội bộ chỉ sắp xếp và chặn sớm ứng viên theo bất đẳng thức chiếu. Khoảng cách được tính ở 30 chiều. PCA 2D ở hình dưới chỉ phục vụ quan sát.
    """)
    return


@app.cell
def _(benchmark, fit_locked, frame, study, threadpool_limits, x):
    with threadpool_limits(limits=1):
        fitted = fit_locked(x, study)
        samples, runtime = benchmark(frame, x, study)
    runtime.round(5)
    return (fitted, runtime, samples,)


@app.cell
def _(mo):
    mo.md(r"""
    ## 5b. Khóa riêng các lựa chọn hậu nghiệm

    Nhóm đề xuất kiểm tra này **sau khi quan sát kết quả chính**. Phần bổ sung kiểm tra SHA-256 của data/reference04/parameter_search.csv trước khi dùng 834 hàng đã khóa. Phần chính ở trên vẫn tự quét lại lưới. Giữ toàn bộ điều kiện gốc, điểm J và quy tắc hòa, thêm duy nhất $n_{\min}/h \geq \tau$. Mẫu số h loại nhiễu. Có thể bật thêm đối chiếu lưới tính lại ở mục 11.

    Thử 0%, 2,5%, 5% và 10%. Khóa đồng thời cả 12 lựa chọn trước khi dùng nhãn. Nếu hết ứng viên, ghi N/A. Không dùng cột selected, ARI hay nhãn trong bước này.
    """)
    return


@app.cell
def _(sensitivity04):
    tau_grid = sensitivity04.read_grid(source="reference")
    print("Lưới cho phân tích hậu nghiệm", tau_grid.attrs)
    tau_plan = sensitivity04.settings(tau_grid, sensitivity04.choose(tau_grid))
    tau_plan[["tau", "method", "eligible", "status", "candidate", "smallest_grid",
              "covered_grid", "J_grid", "eps", "min_samples", "radius", "scale", "min_pts"]]
    return tau_grid, tau_plan


@app.cell
def _(mo):
    mo.md(r"""
    ## 5c. Khóa độc lập lưới 228 cấu hình của nhóm

    Lưới bổ sung dùng cùng 569 mẫu và 30 đặc trưng. Xét ít nhất hai cụm, Silhouette hữu hạn, cụm nhỏ nhất có ít nhất 29 mẫu và độ phủ từ 80%. Nếu không có ứng viên, thử 10 mẫu và 50%, sau cùng chỉ giữ điều kiện về số cụm và Silhouette. Ưu tiên Silhouette cao, sau đó độ phủ cao và thứ tự quét. Quy tắc nới này chỉ áp dụng cho lưới của nhóm. Mục 5b vẫn để N/A khi thiếu ứng viên.
    """)
    return


@app.cell
def _(threadpool_limits, x):
    from src import extension04
    with threadpool_limits(limits=1):
        team_plan = extension04.plan(x)
    print("Mã riêng trên lưới bổ sung và mức điều kiện", team_plan.selected)
    team_plan.grid.loc[[i for i, _rule in team_plan.selected.values() if i is not None]]
    return extension04, team_plan


@app.cell
def _(mo):
    mo.md(r"""
    ## 6. Chấm điểm sau khi khóa

    Bây giờ mới đọc nhãn M (0) và B (1). ACC Hungarian, NMI, ARI, AMI, FMI, VM tính trên tất cả mẫu với −1 là một nhãn. ACC_strict chỉ ghép các cụm hợp lệ, mẫu số vẫn là 569. Silhouette, Davies–Bouldin và Calinski–Harabasz bỏ nhiễu. Dùng thêm bảng chéo vì hai cụm có thể rất lệch. ARI của lưới chỉ nằm trong bảng hậu nghiệm.
    """)
    return


@app.cell
def _(eda, evaluate_locked, fitted, frame, runtime, samples, study, threadpool_limits, x):
    with threadpool_limits(limits=1):
        result = evaluate_locked(frame, x, study, fitted, eda, samples, runtime)
    print("Số mẫu M và B", result.config["dataset"]["counts"])
    result.scores.round(6)
    return (result,)


@app.cell
def _(result):
    result.tables["diagnostics"].round(4)
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 7. Xuất kết quả và đọc hình

    Lưu CSV, cấu hình và các hình PNG/PDF trước khi ghi W&B. Biểu đồ đầu ghép phân bố nhãn sau khóa với EDA ở bước 2. Hai thang đo trên mỗi histogram dùng cùng số mẫu. Hình PCA dùng cùng tọa độ cho cả bốn phân hoạch. Màu chỉ được căn theo lớp để dễ đọc.
    """)
    return


@app.cell
def _(Image, OUTPUT, Path, os, result):
    from src.outputs import result_dir
    output_dir = result_dir(OUTPUT, os.getenv("CLASSIX_OUTPUT") or OUTPUT / "notebook")
    result.save(output_dir, figures=True)

    def preview(name):
        with Image.open(output_dir / "figures" / (name + ".png")) as image:
            image.thumbnail((1150, 1450))
            return image.copy()

    preview("eda")
    return (output_dir, preview,)


@app.cell
def _(preview):
    preview("pca")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 8. Chất lượng và độ phủ

    Đọc đồng thời các bảng điểm và kích thước cụm. Silhouette, CH càng cao càng tốt, DB càng thấp càng tốt. DBSCAN chấm nội tại trên tập con nên phạm vi khác hai biến thể gán lại.
    """)
    return


@app.cell
def _(preview):
    preview("external")
    return


@app.cell
def _(preview):
    preview("internal")
    return


@app.cell
def _(preview):
    preview("coverage")
    return


@app.cell
def _(preview):
    preview("contingency")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 9. Độ nhạy và cơ chế ghép

    Giữ các tham số khác tại cấu hình chính khi thay đổi một tham số. Riêng min_samples giữ phân vị, vì vậy eps cũng thay đổi. Cột ARI được ghép bằng mã cấu hình sau khóa. Đọc thêm bảng ghép cặp để so sánh khi giữ đúng bán kính và min_pts.
    """)
    return


@app.cell
def _(preview):
    preview("sensitivity")
    return


@app.cell
def _(result):
    _pairs = result.tables["merging"]
    _ids = result.config["selected"]
    _pairs[(_pairs.candidate_dist == _ids["distance"]) | (_pairs.candidate_dens == _ids["density"])]
    return


@app.cell
def _(result):
    result.tables["outliers"].round(5)
    return


@app.cell
def _(preview):
    preview("runtime")
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 10. Diễn giải và giới hạn

    Trên bản WDBC này, Distance có Silhouette cao nhất nhưng cô lập hai mẫu. Density có ARI nhỉnh hơn DBSCAN, cả ba ARI đều gần 0. Cụm lớn chứa cả hai lớp. Gán lại nâng độ phủ của Density nhưng ARI giảm so với giữ nhiễu. DBSCAN fit nhanh nhất trong phép đo tham chiếu trên máy nhóm. Hãy dùng bảng runtime của phiên hiện tại khi so sánh máy khác.

    PC1 giải thích khoảng 44% phương sai, hai PC đầu khoảng 63%. Quan hệ trực quan 2D có thể khác khoảng cách 30D. Tỷ phần giao cầu giảm theo chiều ở cùng khoảng cách tương đối, nhưng tương quan và mật độ không đều cũng ảnh hưởng. Chưa cô lập tác động nhân quả của số chiều. Điểm chọn có thể ưu tiên nhóm ngoại lệ rất nhỏ. Kết quả chỉ mô tả lưới này trên một tập dữ liệu.

    ## 11. Hậu nghiệm riêng · Cụm nhỏ nhất thay đổi quyết định ra sao?

    Fit lại các ứng viên đã khóa ở bước 5b bằng X chuẩn hóa 30D. Tính chỉ số nội tại trên h mẫu, chỉ số ngoại tại trên cả 569 mẫu. Cột matches_grid kiểm tra J, số cụm, độ phủ và cỡ cụm nhỏ nhất khi fit lại. Bốn bảng và biểu đồ dưới đây nằm riêng với scores.csv và hình độ nhạy siêu tham số chính.
    """)
    return


@app.cell
def _(output_dir, result, sensitivity04, tau_grid, tau_plan, threadpool_limits, x):
    if len(tau_plan) != 12:
        raise ValueError("Thiếu quyết định hậu nghiệm.")
    with threadpool_limits(limits=1):
        tau_scores = sensitivity04.score_locked(x, tau_plan, result.predictions.truth.to_numpy())
        border = sensitivity04.boundaries(x, tau_grid)
    tau_report = sensitivity04.save(tau_plan, tau_scores, border, output_dir, grid=tau_grid)
    tau_report.round(6)
    return border, tau_report, tau_scores


@app.cell
def _(tau_scores):
    tau_scores.round(6)
    return


@app.cell
def _(preview, tau_report):
    preview("cluster_size_sensitivity") if not tau_report.empty else None
    return


@app.cell
def _(mo):
    mo.md(r"""
    **Đọc kết quả tham chiếu.** Silhouette đo khoảng cách bên trong và giữa cụm. Một cụm rất xa gồm 2 điểm có thể cho S cao dù cụm lớn trộn nhiều lớp. J chỉ phạt nhiễu, không phạt chênh lệch cỡ cụm. Ở 5%, Density chuyển từ 15/554 sang 170/399 mẫu, ARI tăng dù S giảm. DBSCAN chỉ phủ 306/569 mẫu. Ở 10% DBSCAN không có cấu hình hợp lệ. Điều kiện này cũng có thể loại cụm hiếm có thật. Chưa có căn cứ chọn 5% làm ngưỡng chung.

    **Sát biên DBSCAN.** Giữ nguyên eps và X, so cách tìm láng giềng mặc định với hai cấu trúc cây. Cột changed_pairs đếm cặp khác mặc định. Các cột decision mô phỏng việc chỉ thay ba hàng đang xét trong bản sao, đơn vị phần nghìn. Chúng không thay đổi lựa chọn ở bước 5b. Trên máy nhóm, mã 124 có thể vượt 123 ở 2,5% và 5%. Kết quả này chưa xác định được thư viện hay phiên bản gây sai khác trên máy khác.
    """)
    return


@app.cell
def _(border):
    border
    return


@app.cell
def _(mo):
    mo.md(r"""
    **Tùy chọn so hai nguồn.** Đặt compare_rerun = True ở ô sau để phân tích thêm parameter_search.csv vừa xuất ở mục 7. Lần tính này đọc số thực đúng như CSV, tự khóa 12 lựa chọn và ghi riêng trong tau_rerun. So cột candidate và matches_grid với bảng tham chiếu. Không làm tròn eps khi gặp sai khác.
    """)
    return


@app.cell
def _(output_dir, sensitivity04):
    compare_rerun = False
    sensitivity04.run(output_dir, source="rerun") if compare_rerun else None
    return


@app.cell
def _(mo):
    mo.md(r"""
    ## 12. Đối chiếu giao thức nhóm với kết quả đã khóa

    Dùng lựa chọn ở 5c, chạy lại để so nhãn từng mẫu, sau đó mới chấm điểm. Centroid giữ tham số Distance, chỉ đổi đại diện lúc ghép. K-Means++ biết trước k = 2 nên chỉ là mốc tham khảo. DBSCAN cần nới điều kiện và để 264 điểm là nhiễu. Đọc ACC_strict và độ phủ cùng ARI. Các bảng này ở thư mục supplement, tách khỏi scores.csv của mục 6.
    """)
    return


@app.cell
def _(extension04, frame, output_dir, result, team_plan, threadpool_limits, x):
    if len(team_plan.grid) != 228 or any(i is None for i, _rule in team_plan.selected.values()):
        raise ValueError("Chưa khóa đủ phương pháp trên lưới bổ sung.")
    with threadpool_limits(limits=1):
        team = extension04.finish(frame, x, team_plan, result.predictions.truth.to_numpy())
    team_dir = team.save(output_dir)
    team.tables["scores"].round(5)
    return team, team_dir


@app.cell
def _(Image, team_dir):
    with Image.open(team_dir / "figures" / "team_protocol.png") as _img:
        _img.thumbnail((1100, 900))
        _plot = _img.copy()
    _plot
    return


@app.cell
def _(team):
    team.tables["diagnostics"].merge(team.tables["overlap"], how="left", on="method").round(6)
    return


@app.cell
def _(team):
    team.tables["outlier_policy"].round(5)
    return


@app.cell
def _(mo):
    mo.md(r"""
    Tại radius = 0,45, hai luật Density cho cùng nhãn. Trong 30 chiều, phần giao tương đối rất nhỏ trên 220 cặp có mẫu chung. Một điểm chung có thể đã đủ vượt cả hai ngưỡng. Kiểm tra thêm ARI_default_sign khi đổi dấu PC1 và ảnh hưởng của việc gán lại 359 hoặc 362 điểm. Không chọn dấu theo ARI.

    **Thử trên dữ liệu giữ lại.** Nhãn chỉ dùng để chia phân tầng và chấm điểm. Chuẩn hóa và chọn lại tham số trên 455 mẫu. Dự đoán 114 mẫu bằng điểm mở gần nhất. Một lần chia với seed 2026 chưa đủ để kết luận phương pháp nào tổng quát tốt hơn hay dùng cho chẩn đoán.
    """)
    return


@app.cell
def _(team):
    team.tables["generalization"].round(5)
    return


@app.cell
def _(team):
    team.tables["unconstrained"][["method", "smallest", "coverage", "silhouette", "ARI"]].round(5)
    return


@app.cell
def _(team):
    team.tables["oracle"][["method", "param_primary", "param_secondary", "ARI"]].round(5)
    return


@app.cell
def _(mo):
    mo.md(r"""
    Hai bảng cuối là đối chứng hậu nghiệm. Khi chỉ tối đa hóa Silhouette, cụm nhỏ nhất của Distance còn 14 mẫu. Bảng oracle cho biết ARI cao nhất trên lưới có ít nhất hai cụm, cần nhãn thật nên không dùng để chọn cấu hình.

    ## 13. Độ ổn định qua 10 lần chia phân tầng

    **Câu hỏi.** Nếu thay đổi tập huấn luyện và chọn lại tham số, thứ hạng ở seed 2026 có lặp lại không? Dùng các seed liên tiếp 2026–2035. Với mỗi seed, chia cùng 455/114 mẫu cho hai phương pháp và dùng nhãn để phân tầng. Tính $z=(x-\mu_{train})/\sigma_{train}$ với ddof = 0 cho cả hai tập.

    Áp dụng đúng hai nhánh CLASSIX của mục 12, gồm 51 cấu hình Distance và 63 Density union. Chọn Silhouette hữu hạn cao nhất trên train, ít nhất hai cụm và mỗi cụm từ 23 mẫu. Nếu hòa giữ cấu hình gặp trước. Nếu không có ứng viên ghi no_valid_train. Fit lại trên train rồi gọi predict trên test. Chỉ dùng nhãn để chấm sau khi khóa. ACC ghép Hungarian riêng theo từng tập.
    """)
    return


@app.cell
def _(output_dir):
    from src import stability04
    repeated = stability04.run()
    repeated_dir = stability04.save(repeated, output_dir)
    split_detail, split_summary, _cfg = repeated
    print("Đã lưu", repeated_dir, "Seed", _cfg["seeds"])
    split_detail.query("split == 'test_20pct'").drop(columns=["train_sha256"]).round(5)
    return repeated_dir, split_detail, split_summary


@app.cell
def _(split_summary):
    split_summary.query("split == 'test_20pct'").round(6)
    return


@app.cell
def _(Image, repeated_dir):
    with Image.open(repeated_dir / "figures" / "stability.png") as _img:
        _img.thumbnail((1150, 850))
        _plot = _img.copy()
    _plot
    return


@app.cell
def _(split_detail):
    split_detail.query("seed in [2026, 2034, 2035]")[[
        "seed", "method", "split", "radius", "min_pts", "cluster_sizes", "train_silhouette", "ARI"
    ]].round(6)
    return


@app.cell
def _(mo):
    mo.md(r"""
    **Cách đọc.** Mỗi đoạn nối hai kết quả cùng seed. Hộp hiển thị tứ phân vị và trung vị. Độ lệch chuẩn mẫu dùng $s=\sqrt{\sum_i (x_i-\bar{x})^2/(n-1)}$ trên các lần hợp lệ. Cột wins và ties chỉ so ARI test khi cả hai phương pháp có kết quả.

    **Mốc đối chiếu trên máy nhóm.** Hai bên cùng thắng 5 lần. Density union có ARI test trung bình 0,6143 và độ lệch chuẩn 0,2196. Ở seed 2034, radius 0,60 và min_pts 5 cho Silhouette train 0,3583 nhưng cụm nhỏ chỉ có 27/455 mẫu train và 4/114 mẫu test. ARI test còn 0,0534. Distance có trung bình 0,6253 và độ lệch chuẩn 0,1550, thấp nhất ở seed 2035 dù cùng tham số với 2026. Mỗi lần chia có thể dùng lại mẫu của lần khác. Không chọn seed đẹp nhất và không suy rộng thứ hạng.

    **Theo dõi tùy chọn.** W&B mặc định tắt. Ô dưới chỉ áp dụng cho kết quả chính. Các phân tích bổ sung lưu tại máy.
    """)
    return


@app.cell
def _(log_results, output_dir, result):
    _run_id = log_results(result, directory=output_dir)
    print("W&B", _run_id or "disabled")
    return


if __name__ == "__main__":
    app.run()
