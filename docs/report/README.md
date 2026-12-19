# Tái hiện và đánh giá CLASSIX trong phân cụm dữ liệu

[Đọc báo cáo](../../Report.pdf) · [Tệp chính](Report.tex) · [Tài liệu tham khảo](references.bib) · [Nghiệm thu](../09_verification.md)

Bản PDF dùng lớp `IEEEtran` ở chế độ hội nghị, khổ A4. Trang 1–13 trình bày nghiên cứu. Trang 14–15 gồm tài liệu tham khảo, bảng đối chiếu 108 giá trị, mười lần chia WDBC và danh sách nhật ký thực nghiệm.

| Phần cần sửa | Tệp nguồn |
|---|---|
| Tiêu đề, tác giả, tóm tắt và từ khóa | [Report.tex](Report.tex) |
| Bối cảnh, thuật toán, cơ sở lý thuyết và phản biện | [theory.tex](theory.tex) |
| Độ đo, tái hiện trên chín bộ và thay điểm đại diện | [experiments.tex](experiments.tex) |
| WDBC, độ nhạy, độ ổn định và thời gian | [wdbc.tex](wdbc.tex) |
| Kết luận và hướng phát triển | [conclusion.tex](conclusion.tex) |
| Các bảng chi tiết và đường dẫn W&B | [appendix.tex](appendix.tex) |

## Biên dịch

Giữ thư mục này trong dự án để LaTeX tìm được [hai hình của Phần A](../paper_analysis_ieee/figures/) và [hình mười lần chia](../../results/04_new_dataset/stability/figures/stability.pdf). Ba hình còn lại nằm trong [figures/](figures/). Các tệp hàng bảng và hình đều có sẵn. Không cần chạy lại thực nghiệm hay đăng nhập W&B.

Bản đã kiểm tra dùng Tectonic 0.17.0, Times New Roman, Arial và Consolas. Nếu thiếu phông, tệp chính chuyển sang nhóm phông Liberation tương ứng. Việc thay phông có thể làm thay đổi ngắt trang. Tectonic có thể cần tải gói TeX ở lần biên dịch đầu.

Từ thư mục gốc của dự án, chạy trong PowerShell với `tectonic` đã có trên PATH. Chỉ bước hoàn thiện PDF cần Python và [pypdf](https://pypi.org/project/pypdf/). Nếu môi trường chưa có gói này, chạy `python -m pip install pypdf==6.21.4`.

```powershell
$build = New-Item -ItemType Directory -Force -Path .tmp/report-build
tectonic --outdir $build.FullName docs/report/Report.tex
if ($LASTEXITCODE -ne 0) { throw "Biên dịch LaTeX không thành công." }
python docs/report/finish_pdf.py .tmp/report-build/Report.pdf .tmp/report-build/Report-ready.pdf
```

Tectonic tự chạy BibTeX và giải quyết tham chiếu qua nhiều lượt. [finish_pdf.py](finish_pdf.py) bổ sung ánh xạ Unicode cho các ký hiệu toán CMEX10 dùng trong báo cáo để sao chép đúng dấu tổng, tích phân, căn và ngoặc lớn. Chương trình cũng loại bỏ khai báo Helvetica không dùng trong các hình. Mở `.tmp/report-build/Report-ready.pdf` để kiểm tra bố cục trước khi thay `Report.pdf` ở thư mục gốc.

Khi thêm mục hoặc phụ lục, dùng `\VNsection{...}`. Dùng `\VNtablecaption{...}` cho tên bảng và `\caption{...}` cho chú thích hình. Viết tiêu đề ở dạng thông thường, đặt ký hiệu toán trong `$...$`. Các lệnh trong [Report.tex](Report.tex) tự chuyển tiêu đề mục và tên bảng sang chữ hoa có dấu, giữ nguyên biến toán học và tham chiếu phương trình.

## Tái tạo bảng và hình khi có thay đổi số liệu

Chạy từ thư mục gốc. Hai lệnh dưới đây ghi lại các tệp dẫn xuất trong `docs/report/`. Các bảng viết trực tiếp trong LaTeX cần được đối chiếu riêng nếu đổi kết quả.

```powershell
python -m docs.report.make_tables
python -m docs.report.make_figures
```

- [make_tables.py](make_tables.py) chỉ dùng thư viện chuẩn Python. Chương trình kiểm tra số liệu gốc, rồi ghi lại sáu tệp `*_body.tex` cho Bảng II, III, V, IX, X và XI.
- [make_figures.py](make_figures.py) dùng [môi trường của dự án](../../requirements.txt), thêm gói `reportlab` và phông Arial hoặc DejaVu Sans. Hình 3 dùng phân hoạch tính lại từ TN02. Hình 4 lấy 198 cấu hình TN03. Hình 5 ghép điểm chọn nội tại với ARI theo mã cấu hình và phương pháp, chỉ vẽ 190 cấu hình hợp lệ trong lưới 834.
- Phần lý thuyết biên tập từ [bản Phần A của nhóm](../paper_analysis_ieee/README.md). Tệp nguồn ở đây độc lập với nội dung văn bản của bản đó. Hai hình được dùng chung.
