# Phần A · Bản thảo IEEE của nhóm

[Đọc bản 6 trang](CLASSIX_Paper_Analysis_IEEE.pdf) · [Phân tích đầy đủ](../08_paper_analysis.md) · [Bản chi tiết 21 trang](../CLASSIX_Paper_Analysis.pdf)

Hai PDF giữ nguyên từ [bản của nhóm](https://github.com/TVinhQuang/Clustering/tree/a0d30885fa3ca34136614eb2bb890927f087da8f). Tệp Markdown và nguồn LaTeX trong dự án đã chỉnh đường dẫn và chú thích phạm vi. Số liệu WDBC trong các PDF ứng với [giao thức 228 cấu hình](../07_experiment04.md#doi-chieu-nhom). Kết quả chính dùng [834 cấu hình](../07_experiment04.md). Phần A chỉ là bản thảo phục vụ ghép bài.

## Biên dịch bản xem trước

Cần XeLaTeX, BibTeX, lớp IEEEtran, các gói trong `preamble.tex` và bộ phông hỗ trợ tiếng Việt. Trên máy đã có đủ công cụ, chạy PowerShell từ thư mục gốc dự án. Lệnh tạo một thư mục mới dưới `.tmp` để tránh ghi đè PDF của nhóm.

```powershell
$work = New-Item -ItemType Directory -Path (Join-Path '.tmp' ('ieee-' + [guid]::NewGuid()))
Copy-Item -Path docs/paper_analysis_ieee/*.tex,docs/paper_analysis_ieee/*.bib -Destination $work.FullName
Copy-Item -LiteralPath docs/paper_analysis_ieee/figures -Destination $work.FullName -Recurse
Push-Location $work.FullName
try {
    xelatex -halt-on-error preamble.tex
    bibtex preamble
    xelatex -halt-on-error preamble.tex
    xelatex -halt-on-error preamble.tex
} finally {
    Pop-Location
}
```

Mở `preamble.pdf` trong thư mục vừa tạo. Máy tích hợp chưa có XeLaTeX và BibTeX. Đã kiểm tra các nhãn tham chiếu, khóa trích dẫn và đường dẫn hình trong mã nguồn, đồng thời mở PDF có sẵn.

## Khi ghép báo cáo

- Giữ một phần khai báo chung. Đưa nội dung `paper_analysis.tex` vào sau tóm tắt, dùng các hình tự vẽ trong `figures/` và nhập tài liệu từ `classix.bib`. Nếu đổi thư mục chứa tệp chính, cập nhật đường dẫn hình tương ứng.
- Nối phần thực nghiệm với [TN03](../06_ablation_study.md#quet-scale) và [TN04](../07_experiment04.md#doi-chieu-nhom). Phân biệt mốc đã khóa với các kết quả chọn sau khi biết nhãn.
- Rà lại số thứ tự hình, bảng, công thức và trích dẫn sau khi ghép. Giữ phần nội dung chính 10–15 trang theo đề. Đặt tài liệu tham khảo và phụ lục sau nội dung chính.
