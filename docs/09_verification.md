# Nghiệm thu CLASSIX và báo cáo thực nghiệm

**Kết luận.** [Báo cáo IEEE](../Report.pdf) sử dụng các số liệu đã kiểm tra và trình bày riêng kết quả đã khóa, phân tích hậu nghiệm và giao thức bổ sung. Bốn notebook đã chạy cục bộ với Jupyter. Nhóm chưa kiểm tra trực tiếp trên Google Colab.

## Bằng chứng từ bốn thực nghiệm

Đã chạy bằng [các phiên bản của dự án](../requirements.txt) trên Python 3.12.14. Dòng lệnh, marimo xuất HTML và Jupyter dùng các thư mục đích riêng. Mỗi kernel Jupyter khởi động trong thư mục chỉ chứa đúng một ipynb, không đặt PYTHONPATH, không dùng API key, W&B tắt.

Sau lần chạy với môi trường của dự án, nhóm tạo môi trường ảo trống, cài 81 gói từ các tệp wheel theo `requirements.txt` và chạy lại cả bốn ipynb. Ba phụ thuộc gián tiếp thay đổi so với môi trường cũ gồm docutils 0.23.1 → 0.23.2, platformdirs 4.15.1 → 4.16.0 và starlette 1.10.0 → 1.11.0. Kết quả đối chiếu dưới đây giữ nguyên. Lượt cài mới cũng vượt qua `pip check`, `marimo check --strict` và 108 kiểm thử.

Một môi trường riêng chỉ có Python và pip được dùng để thử nhánh tự cài thư viện. Bốn notebook có cùng đoạn kiểm tra gói. Khi chạy ô chuẩn bị của 04, chương trình nhận ra đủ bảy thư viện còn thiếu và cài từ các wheel đã tải về. Sau đó nhập được các module TN04, đọc đủ 834 dòng có kiểm tra SHA-256 và chạy `pip check` thành công.

| Notebook | Tệp nhúng khớp SHA-256 | Ô mã chạy hết | Ô Markdown | Hình hiển thị | CSV so với mốc |
|---|---:|---:|---:|---:|---:|
| [01 · Dữ liệu thực](../notebooks/01_real_datasets.ipynb) | 20 | 18 | 11 | 5 | 4 |
| [02 · Shape](../notebooks/02_shape_datasets.ipynb) | 26 | 20 | 11 | 8 | 4 |
| [03 · Ablation](../notebooks/03_ablation_study.ipynb) | 31 | 20 | 12 | 7 | 10 |
| [04 · WDBC](../notebooks/04_new_dataset.ipynb) | 26 | 40 | 20 | 11 | 30 |
| **Tổng** | **103** | **98** | **54** | **31** | **48** |

- **Kiểm thử.** 108/108 bài đạt, giữ nguyên 98 bài cũ. Mười bài mới kiểm tra nguồn tham chiếu, dữ liệu lỗi, đường dẫn, tracking cục bộ, cách chia, cách ly train/test, thiếu ứng viên, độ lệch chuẩn và so sánh theo cặp. Các bài cũ có 480 ca vét cạn và 240 ca trọng tâm. `pip check`, `marimo check --strict`, xuất HTML và xuất ipynb đều thành công.
- **Đối chiếu.** Mỗi cách chạy khớp 48 CSV (46 cũ và 2 bảng mới) sau khi loại các cột thời gian. So số thực với sai số tương đối 10⁻¹⁰ và tuyệt đối 10⁻¹². Cả 58 tệp PNG/PDF tĩnh trùng byte. Hai cặp hình thời gian được kiểm tra định dạng, không đòi thời gian lặp lại giống nhau.
- **JSON và môi trường.** Các cấu hình cũ khớp ngoại trừ `platform` trong runtime_config.json của 03 và environment.platform trong config.json của 04. Bản khóa ghi Windows build 26200, máy kiểm tra ghi 26300. Hai bản nhãn tác giả 1.5.3 tạo lại khớp ngoài fit_s. Tất cả 114 tệp kết quả và 16 tệp dữ liệu có trước đợt kiểm tra giữ nguyên SHA-256.
- **TN01 và TN02.** So phần đã chọn của Bảng 2 và 5. Cả 36 + 72 giá trị khớp khi làm tròn hai chữ số. Cả 6 + 12 phân hoạch khớp mã tác giả với ARI giữa hai bản bằng 1. Điều này không có nghĩa ARI so với lớp thật bằng 1.
- **TN03.** 198 cấu hình khớp đối chứng duyệt mọi cặp, 18 cấu hình ở scale = 1,5 khớp phép so cố định. Các đỉnh ARI dùng nhãn sau khi chạy. Benchmark so chi phí hai nhánh sau gom trên cùng thuật toán duyệt mọi cặp.
- **TN04.** Lưới 834 tính lại có cùng SHA-256 với [bản khóa](../data/reference04/parameter_search.csv). Bốn bảng hậu nghiệm giữa hai nguồn trùng byte trên máy này. Ba ứng viên 2, 17, 124 vẫn có thể khác ở biên eps khi thay phương pháp tìm láng giềng. Không điều chỉnh eps. Giao thức 228 đổi cả lưới lẫn điều kiện chọn nên không cô lập tác động của từng thay đổi. Xem [kết quả mười lần chia](07_experiment04.md#on-dinh-10-seed).
- **Tài liệu.** Đã đối chiếu 544 ô số của các bảng thực nghiệm trong README và tài liệu 04–07 với CSV theo độ chính xác hiển thị. Riêng bảng sáu độ đo mới bổ sung ở TN04, kiểm tra cả 12 cặp trung bình và độ lệch chuẩn từ [chi tiết từng lần chia](../results/04_new_dataset/stability/detail.csv). Chạy [mã kiểm chứng phần A](paper_analysis_assets/verification.py). Kiểm tra tĩnh liên kết nội bộ, hình, tham chiếu LaTeX và khóa BibTeX. Chưa kiểm tra lại độc lập mọi phát biểu trong bài báo hoặc các liên kết ngoài.
- **Dấu xuống dòng.** Git có thể chuyển LF và CRLF khi lấy mã nguồn, làm đổi mã băm. [Quy ước của dự án](../.gitattributes) giữ byte của dữ liệu tham chiếu và cách xuống dòng của tệp nhúng. Kiểm tra bộ lọc Git với `core.autocrlf=true` và `false` trên hai module giữ nguyên, hai bảng bài báo và hai JSON nhãn đối chiếu đều cho cùng nội dung với bản nhúng.

## Theo dõi W&B

Trong [project của nhóm](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction), các run chính là [01](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ec0nlhas), [02](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ufqwardh), [03](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/0qeoj0lg) và [04](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/umlozmfz). Hai run của Huy được giữ lại. Đếm số đo dạng số từ history và summary, loại các trường nội bộ.

| Run | Đối chiếu |
|---|---|
| [03 Ablation · 4uus5kt3](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/4uus5kt3) | 549 số đo, 4 bảng, 3 hình |
| [04 Breast Cancer · tdpth9rx](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/tdpth9rx) | 240 số đo, 5 bảng, 3 hình |
| [03 Thời gian · jyc1jq48](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/jyc1jq48) | Hai bảng 360 và 72 dòng cùng hình thời gian gốc |
| [04 Ngưỡng τ · bznj0gvf](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/bznj0gvf) | Ba bảng 12 dòng, một bảng 9 dòng và một hình. DBSCAN ở 10% vẫn N/A |
| [04 Mười seed · qkuqhxar](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/qkuqhxar) | 76 số đo test, hai bảng 40 và 24 dòng cùng một hình |

Ba run bổ sung đã hoàn tất. Tải lại 8 bảng, kiểm tra từng cột và vị trí ô thiếu. So mã SHA-256 của 3 hình, cấu hình đã gửi và 76 số đo với tệp tại máy. Mỗi run bổ sung liên kết tới run gốc qua parent_run. Không gửi ma trận đặc trưng hay nhãn từng mẫu. Các số đo benchmark 03 trên W&B lấy từ lần đo đã công bố trong tài liệu.

## Phạm vi thay đổi trong đợt kiểm tra

Các đường dẫn sau tính từ thư mục gốc. Danh sách chỉ tính đợt nghiệm thu này. Các log nội bộ W&B và tệp tạm không thuộc mã nộp.

**Tạo mới**

- `data/reference04/parameter_search.csv`, `src/outputs.py`, `src/stability04.py`, `src/plots_stability04.py`, `src/tests/test_freeze04.py`.
- Trong `results/04_new_dataset/` có `tau_config.json`, `stability/detail.csv`, `stability/summary.csv`, `stability/config.json`, `stability/figures/stability.png` và `stability/figures/stability.pdf`.
- `docs/09_verification.md`.

**Cập nhật**

- `.gitattributes`, `.gitignore`, `README.md`, `CODEX_PROGRESS.md` nội bộ, `docs/04_experiment01.md`, `docs/05_experiment02.md`, `docs/06_ablation_study.md`, `docs/07_experiment04.md`.
- Trong `notebooks/`, cập nhật `build_colab.py` và cả .py lẫn .ipynb cho `01_real_datasets`, `02_shape_datasets`, `03_ablation_study`, `04_new_dataset`.
- Trong `src/`, thay đổi cách lưu và kiểm tra dữ liệu ở `benchmark.py`, `experiment03.py`, `experiment04.py`, `reference01.py`, `reference02.py`, `runtime03.py`, `supplement.py`, `sensitivity04.py`, `search04.py`, `wdbc.py`, `extension04.py` và `tracking.py`.
- Bổ sung giải thích trong `src/ablation.py`, `src/classix.py`, `src/merging.py`, `src/plots03.py`, `src/plots04.py`, `src/plots_tau04.py`, `src/timing.py`. Giữ nguyên cách gom điểm và ghép nhóm.

## Báo cáo chính thức

Đã biên dịch [nguồn LaTeX](report/README.md) bằng Tectonic 0.17.0 với lớp IEEEtran ở chế độ hội nghị. PDF gồm 13 trang chính, tiếp theo là 11 tài liệu tham khảo và ba phụ lục trên hai trang cuối. Cả 6 hình và 12 bảng đều có chú thích và tham chiếu trong bài. Bảng X ghi 108 phép đối chiếu, Bảng XI ghi mười lần chia WDBC và Bảng XII liên kết chín nhật ký dùng trong báo cáo. Giữ nguyên hai bản PDF riêng của Phần A.

## Đối chiếu khi tích hợp lên GitHub

Nhóm giữ nguyên 23 tệp kết quả [TN03](../results/03_ablation_study/supplement/original/) và [TN04](../results/04_new_dataset/supplement/original/) cùng [bảng BreastCancer.csv](../data/real/BreastCancer.csv) tại [c27abaa](https://github.com/TVinhQuang/Clustering/tree/c27abaaa752f5ed9070f819362d5430d078d1b34). So với [72c4e88](https://github.com/TVinhQuang/Clustering/tree/72c4e88c5ab4a13a6ab61555ee98dfe1d40a18c4), sáu CSV thay đổi ở các cột thời gian. Khi chọn cấu hình, mã hiện tại chỉ đọc đặc trưng từ WDBC.csv. Hai bản dữ liệu cùng thứ tự mẫu. Cần đối chiếu theo tên lớp vì thứ tự mã hóa 0 và 1 khác nhau.

Sau mốc 108 bài kiểm thử trong báo cáo, nhóm điều chỉnh [bốn bài kiểm thử từ phiên bản của Huy](../src/tests/test_new_data.py) theo cấu trúc tách nhãn và tách lưới. Các bài này kiểm tra dữ liệu, mã băm và những cột chung của 198 cấu hình TN03, 228 cấu hình TN04 và lần chia 2026. Các phép so loại cột thời gian.

## Giới hạn trước khi nộp

- Chưa chạy trực tiếp trên Google Colab hoặc thử các phiên bản khác trong khoảng cho phép của ô cài đặt. Jupyter trên Windows cảnh báo về cơ chế vòng lặp sự kiện và kênh TCP của kernel cục bộ. Marimo cảnh báo không đọc được cấu hình người dùng trong một lần kiểm tra. Cả bốn notebook vẫn hoàn tất.
- Theo hướng dẫn mới của giảng viên, nhóm dùng Google Colab để chia sẻ bốn notebook. [Bảng trong README](../README.md#chạy-thực-nghiệm-và-mở-notebook) dẫn tới bốn tệp trên nhánh `main`. Kết quả kiểm tra Jupyter chỉ áp dụng cho môi trường cục bộ đã mô tả ở trên.
