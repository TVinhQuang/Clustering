# 04 · CLASSIX trên WDBC ngoài bài báo (B3)

## Giao thức khóa trước khi phân cụm

- Nguồn [UCI, Wolberg, Mangasarian, Street và Street (1993)](https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic), [DOI](https://doi.org/10.24432/C5DW2B), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Dữ liệu mô tả nhân tế bào từ ảnh mẫu chọc hút. Bài báo [CLASSIX](../paper/paper.pdf) có 24 trang. Bảng 1 và 2 trang 13, 15 gồm Banknote, Dermatology, Ecoli, Glass, Iris, Phoneme, Seeds, Wine. Bảng 3 dùng dữ liệu tổng hợp, bảng 4 và 5 dùng Shape. Đối chiếu toàn văn cũng không tìm thấy WDBC, Wisconsin hay Breast Cancer trong thực nghiệm. 30 chiều cao hơn 2–13 chiều của **chín bộ nhóm đã chạy**, không cao hơn mọi bộ trong bài.
- Giữ đúng thứ tự wdbc.data, loại trường 1 (ID), tách trường 2 (M/B). Chỉ đọc 30 cột số để chuẩn hóa theo từng cột (ddof=0) và chọn tham số. Không cắt ngoại lệ, bỏ hàng hay giảm chiều. Trước khi chạy chỉ dùng khoảng cách của X để đặt lưới. Hai trục PCA chỉ dùng vẽ hình.
- Khoảng cách Euclid trong 30 chiều sau Z-score. Tính d_k đến láng giềng thứ k kể **cả chính nó**. Thử m = 2, 3, 5, 10, 20, 30 để đi từ liên kết cặp nhỏ tới lân cận cỡ số chiều. Ý nghĩa khác nhau giữa min_samples (hình thành điểm lõi) và min_pts (cỡ cụm sau ghép).
- DBSCAN thử eps bằng các phân vị 0,05 đến 0,95 bước 0,025 của d_m. Cách này quét từ vùng lõi dày đến thưa, thích nghi với từng m. Tổng 222 cấu hình.
- CLASSIX đặt R bằng trung vị d_5 (2,5525) nhân 0,5 đến 2,5 bước 0,125. Dải này đi từ dưới phân vị 5% của d_5 tới xấp xỉ trung vị khoảng cách cặp (6,3821). radius = R / median_norm, PC1 first_nonpositive. Distance thử scale 1,1 / 1,25 / 1,5 / 1,75 / 2, từ ngay ngoài R (điểm mở đã cách nhau hơn R) đến tiếp xúc hai cầu. Density dùng union theo (4), ngưỡng hình học 2R, không quét scale vì không có tác dụng. Tổng 510 và 102 cấu hình. Cả hai gán lại cụm nhỏ như 01, kiểm tra riêng trước xử lý và nếu giữ nhiễu sau khi khóa.
- Với n mẫu, h mẫu khác −1, c = h/n, k cụm khác −1, chỉ xét c ≥ 0,5 và 2 ≤ k < h, k ≤ floor(√h). Trần căn bậc hai là quy ước hạn chế phân mảnh, không phải ước lượng số lớp. Yêu cầu Silhouette S hữu hạn, chỉ trên h điểm. Tối đa hóa **c(S+1) − 1** tương ứng cho điểm −1 mỗi mẫu nhiễu. Đây là hình phạt do nhóm đặt. Không thưởng riêng cho hai cụm hay cân bằng cỡ cụm. Báo cáo cỡ cụm để nhận biết nghiệm có cụm rất nhỏ.
- Nếu hòa khi làm tròn 12 chữ số thập phân, ưu tiên c cao hơn rồi thứ tự lưới tăng dần (m, phân vị hoặc hệ số R, scale). Toàn nhiễu, một cụm, quá nhiều cụm, thiếu độ phủ hoặc S không xác định đều bị loại. Nếu một phương pháp không có ứng viên, ghi nhận thất bại và dừng trước khi mở nhãn, không tự nới điều kiện.
- Khóa ba lựa chọn, fit lại kiểm tra đúng nhãn dự đoán rồi mới mở nhãn thật. ARI toàn lưới chỉ dùng phân tích hậu nghiệm. Không chọn theo điểm ngoại tại. Đo thời gian riêng 3 lượt làm nóng, 20 lượt chính, luân phiên thứ tự. Đây là khảo sát mô tả trên một bộ dữ liệu, không phải đánh giá chẩn đoán.

## Nguồn và kiểm tra trước khi chọn

[Tải ZIP chính thức](https://archive.ics.uci.edu/static/public/17/breast+cancer+wisconsin+diagnostic.zip) và đối chiếu wdbc.names. SHA-256 của thành viên wdbc.data là `d606af411f3e5be8a317a5a8b652b425aaf0ff38ca683d5327ffff94c3695f4a`. Để khôi phục bản trong dự án, tách mỗi dòng ở hai dấu phẩy đầu tiên. Ghi phần sau dấu phẩy thứ hai theo đúng chữ số gốc, giữ thứ tự dòng, thêm tiêu đề COLUMNS trong [wdbc.py](../src/wdbc.py). Ghi trường thứ hai vào tệp có tiêu đề diagnosis. Cả hai dùng UTF-8, xuống dòng LF và có dòng kết thúc. Không giữ ID.

| Tệp | SHA-256 |
|---|---|
| [X](../data/real/WDBC.csv) | `ae64e5b7766be9401e88c4d2e35945964704ef24276119bf78546ec9847361b2` |
| [Nhãn](../data/real/WDBC_labels.csv) | `876367de31bb18b36015d31e87fd83f020b10547be713312ee3a2b0c259e8629` |

Kiểm tra nguồn độc lập với lựa chọn tham số bằng cách đối chiếu scikit-learn load_breast_cancer. Cả 17.070 ô số và thứ tự nhãn khớp. Mã hàng sample bắt đầu từ 0. M = 0 có 212 mẫu, B = 1 có 357 mẫu. Tỷ lệ lần lượt là 37,26% và 62,74%. Phân bố lệch cho phép kiểm tra nguy cơ điểm ACC tương đối cao dù gần như toàn bộ mẫu bị ghép chung. Trong luồng chạy chính, việc mở tệp nhãn và vẽ phân bố lớp diễn ra sau bước fit lại.

**EDA.** Có 569 hàng, 30 cột float64, không thiếu, không trùng hàng đặc trưng. Mỗi khối gồm bán kính, kết cấu, chu vi, diện tích, độ trơn, độ đặc, độ lõm, số điểm lõm, độ đối xứng và chiều fractal. Ba khối là trung bình, sai số chuẩn và trung bình ba giá trị lớn nhất. Độ lệch chuẩn mẫu của worst_area khoảng 569,357 còn fractal_dimension_error là 0,002646. Khoảng cách Euclid bình phương cộng các bình phương sai khác, nên đơn vị đo có thể quyết định thứ hạng lân cận. Bảng mô tả dùng độ lệch chuẩn mẫu, phép Z-score dùng độ lệch chuẩn tổng thể. Sau chuẩn hóa, trị tuyệt đối trung bình lớn nhất dưới 10⁻¹⁴, mọi cột có độ lệch chuẩn xấp xỉ 1, không NaN hay vô cực.

[Hình 1 · Phân bố và tương quan](../results/04_new_dataset/figures/eda.pdf) · [30 dòng thống kê](../results/04_new_dataset/attributes.csv) · [Ma trận tương quan](../results/04_new_dataset/correlation.csv)

## Kết quả khóa và chi phí

Hàm [search](../src/search04.py) nhận X, tự tạo các cấu hình theo [config04.py](../src/config04.py) và lưu mã ứng viên toàn cục từ 0. Chỉ sau khi kiểm tra nhãn dự đoán từng dòng giữa tìm kiếm và fit lại, [evaluate_locked](../src/experiment04.py) mới đọc y. Các bảng parameter_search và posthoc tách riêng. Ghép chúng bằng candidate và method để kiểm tra hậu nghiệm.

| Phương pháp | Thử | Hợp lệ | Giây tìm | Mã | Tham số chính | Điểm chọn |
|---|---:|---:|---:|---:|---|---:|
| DBSCAN | 222 | 35 | 0,6943 | 35 | min_samples 2, eps 3,910966 (phân vị 92,5%) | 0,170019 |
| Distance | 510 | 127 | 6,8443 | 271 | radius 0,951461, R 4,147810, scale 2, min_pts 2 | 0,660667 |
| Density | 102 | 28 | 2,5320 | 772 | radius 0,731893, R 3,190623, min_pts 5 | 0,421085 |

Thêm 0,0085 giây chung để tạo lưới và ma trận khoảng cách phục vụ chấm điểm. Tổng khoảng 10,08 giây gồm fit, chấm nội tại, chọn và lưu kết quả trong bộ nhớ. Không gồm chấm hậu nghiệm, benchmark, vẽ hay ghi tệp. Không so trực tiếp tổng chi phí như thời gian một lần fit vì số cấu hình khác nhau. Dải eps thực tế 1,2782–7,0052. Dải radius 0,29276–1,46379 với median_norm 4,35941. Thứ tự và tham số chính xác ở [config](../results/04_new_dataset/config.json).

## Các chỉ số có đồng thuận không?

| Phương pháp | ACC | ACC_strict | NMI | ARI | AMI | FMI | VM |
|---|---:|---:|---:|---:|---:|---:|---:|
| DBSCAN | 0,643234 | 0,595782 | 0,026220 | 0,037650 | 0,021956 | 0,686984 | 0,026220 |
| Distance | 0,630931 | 0,630931 | 0,010182 | 0,004828 | 0,006745 | **0,728136** | 0,010182 |
| Density | **0,653779** | **0,653779** | **0,068097** | **0,038394** | **0,065910** | 0,722894 | **0,068097** |

| Phương pháp | Cụm | Cỡ cụm | Nhiễu | Tỷ lệ nhiễu | Độ phủ | n nội tại | Silhouette ↑ | DB ↓ | CH ↑ |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| DBSCAN | 2 | 524, 2 | 43 | 7,56% | 92,44% | 526 | 0,265667 | 0,888115 | 4,5071 |
| Distance | 2 | 2, 567 | 0 | 0% | 100% | 569 | **0,660667** | **0,449709** | 27,8727 |
| Density | 2 | 15, 554 | 0 | 0% | 100% | 569 | 0,421085 | 0,918462 | **58,7065** |

**Điểm quan trọng nhất** là cả ba phương pháp đều có một cụm chiếm trên 92% toàn tập, dù đều cho ra hai cụm. Với Distance, một cặp xa phần còn lại làm hai cụm cách nhau rõ theo Silhouette và Davies–Bouldin. Cụm 567 mẫu vẫn trộn 210 M với 357 B. FMI đếm cặp cùng cụm và không hiệu chỉnh ngẫu nhiên như ARI. Điểm FMI cao ở đây đi cùng ARI gần 0. Density tách được một nhóm 15 M, nhưng 197 M còn ở chung với cả 357 B. ACC cao nhất chỉ vượt tỷ lệ lớp đa số khoảng 2,64 điểm phần trăm. Khoảng cách ARI giữa Density và DBSCAN chỉ khoảng 0,00074. Không có kiểm định để khẳng định khác biệt đáng tin cậy.

Để tương thích 01–03, các chỉ số ngoại tại chấm trên 569 hàng, kể cả −1 là một nhãn. Hungarian ghép một-một, cụm dư không được tính đúng. DBSCAN có 27 M và 16 B trong nhiễu. ACC ghép nhãn nhiễu với M nên được (339 + 27)/569. ACC_strict bỏ −1 khỏi ghép và vẫn chia 569, được 339/569. NMI với trung bình số học và VM với beta 1 bằng nhau theo định nghĩa. Ba chỉ số nội tại chỉ xét mẫu có cụm. DBSCAN được chấm trên tập con khác hai phương pháp còn lại.

[Hình 2 · PCA](../results/04_new_dataset/figures/pca.pdf) · [Hình 3 · Ngoại tại](../results/04_new_dataset/figures/external.pdf) · [Hình 4 · Nội tại](../results/04_new_dataset/figures/internal.pdf) · [Hình 6 · Độ phủ](../results/04_new_dataset/figures/coverage.pdf) · [Hình 7 · Bảng chéo](../results/04_new_dataset/figures/contingency.pdf)

## Độ nhạy và khác biệt giữa hai cách ghép

[Hình 5 · Lát cắt quanh lựa chọn](../results/04_new_dataset/figures/sensitivity.pdf) · [834 cấu hình](../results/04_new_dataset/parameter_search.csv) · [ARI sau khóa](../results/04_new_dataset/posthoc.csv)

- **DBSCAN** với min_samples 2, eps ở đầu lưới 1,2782 để lại 540 nhiễu và 12 cụm, cuối lưới 4,4272 chỉ còn 1 cụm và 29 nhiễu. Hai eps kề 3,911 đều cho một cụm. Khi giữ phân vị 92,5% và tăng min_samples lên 3 thì cũng chỉ còn một cụm. Đây là thay đổi đồng thời eps theo phân vị. Ở mã 66, độ phủ giảm còn 81,72%, Silhouette tăng tới 0,4261, nhưng điểm bị phạt còn 0,1654 nên thua mã 35.
- **Distance** với min_pts 2 và scale 2, bán kính nhỏ nhất tạo 10 cụm, lớn nhất chỉ một. Có 16 cấu hình cùng đạt điểm chọn cao nhất nên phải dùng thứ tự lưới. Vùng đồng điểm không đồng nghĩa với bền vững theo tất cả các trục. Giảm scale của cấu hình chính từ 2 xuống 1,75 hoặc tăng min_pts từ 2 lên 3 đều chỉ còn một cụm. Với scale 1,1 ở cùng radius và min_pts có 13 cụm.
- **Density** với min_pts 5, hai radius kề 0,7319 đều cho một cụm. Tại chính radius này, min_pts 2 cho 9 cụm, tăng lên 10 chỉ còn 1. Đặc biệt, radius 0,4391 tạo 3 cụm với điểm chọn 0,0905 nhưng ARI hậu nghiệm 0,5018. Không thay lựa chọn đã khóa bằng cấu hình này. Đây là minh họa sự bất đồng, không phải kết quả chính hay tối ưu theo nhãn.
- Tỷ lệ cấu hình hợp lệ của DBSCAN, Distance và Density lần lượt là 15,8%, 24,9%, 27,5%. Số cụm lớn nhất tương ứng 25, 56, 26. Có 135, 368, 69 trường hợp chỉ một cụm. DBSCAN có ít cấu hình hợp lệ nhất trên lưới riêng. Với ngưỡng cách đỉnh không quá 0,01, lần lượt có 2, 16, 1 cấu hình. Tương quan hạng Spearman giữa điểm chọn và ARI trong phần hợp lệ là −0,610, −0,178, −0,258. Độ phân giải lưới khác nhau, các hàng phụ thuộc nhau và có nhiều phân hoạch lặp. Đây chỉ là thống kê mô tả.
- Trong [510 cặp](../results/04_new_dataset/merging.csv) cùng radius, min_pts và nhóm ban đầu, Distance tạo ít thành phần trước xử lý hơn Density ở cả 408 cặp có scale từ 1,25 trở lên. Ở scale 1,1, Distance tạo nhiều hơn trong 90/102 cặp. Tại radius của Distance đã chọn, 106 nhóm thành 4 thành phần với scale 2 so với 40 cho Density. Tại radius của Density đã chọn, 191 nhóm thành 95 thành phần so với 29 của Distance scale 1,5. Cùng bán kính mới giúp tách tác động của quy tắc ghép. ARI_between có thể bằng 1 khi hai phân hoạch đều tầm thường, cần đọc cùng số cụm và số điểm nhỏ.
- Đường kính lớn nhất giữa các điểm mở trong cùng thành phần của Distance là 20,93, vượt ngưỡng nối trực tiếp 8,30. Density cũng có 14,32 so với giới hạn 6,38. Đây là bằng chứng nối bắc cầu. Nó không chứng minh một cạnh cụ thể gây ra ARI thấp. Density còn phân mảnh đáng kể trước khi gán lại.

### Xử lý cụm nhỏ

| Phương pháp | Nhóm → thành phần → cụm | Mẫu gán lại | ARI trước | ARI giữ −1 | ARI gán lại | Độ phủ nếu giữ −1 |
|---|---|---:|---:|---:|---:|---:|
| Distance | 106 → 4 → 2 | 2 | 0,005781 | 0,005767 | 0,004828 | 99,65% |
| Density | 191 → 95 → 2 | 103 | 0,108576 | 0,107972 | 0,038394 | 81,90% |

Giữ nguyên phép gom và ghép, thay chính sách sau ghép theo [bảng outliers](../results/04_new_dataset/outliers.csv). Gán lại nâng độ phủ lên 100% cho cả hai, đổi lại ARI giảm. Với Density, ACC_strict tăng từ 0,5694 lên 0,6538. So sánh với DBSCAN cần lưu ý chỉ CLASSIX dùng gán lại. Khi không còn cụm đủ lớn, CLASSIX vẫn trả toàn nhiễu và bị loại. Mỗi cách ghép có 3 trường hợp như vậy.

## 30 chiều ảnh hưởng ra sao?

1. Trong 435 cặp đặc trưng, 21 cặp có |r| ≥ 0,9. Bán kính trung bình và chu vi trung bình có r ≈ 0,9979. Các đại lượng gần đồng biến làm tăng trọng số ngầm của kích thước dù đã chuẩn hóa.
2. Trên 161.596 cặp mẫu, khoảng cách trung bình 7,017, độ lệch chuẩn 3,297, phân vị 5% và 95% là 3,005 và 13,094. Hệ số biến thiên 0,470 nhỏ hơn ba khối 10 cột riêng (0,488, 0,666, 0,491). Khoảng cách có mức phân tán tương đối thấp hơn nhưng vẫn trải rộng. Đây không phải thí nghiệm kiểm soát số chiều vì các khối khác nội dung và tương quan.
3. PC1 giải thích 44,27%, hai PC đầu 63,24%. Cần 7, 10, 17 PC mới đạt 90%, 95%, 99%. Chỉ dùng phổ phương sai để mô tả, không chạy phân cụm giảm chiều. Chênh lệch PC1 là cận dưới khoảng cách Euclid. Giữ thứ tự và nhóm cố định, nếu không ngắt sớm thì một lượt gom phải xét mọi mẫu chưa gán trừ chính điểm mở. Từ tổng các cỡ nhóm còn lại tính được mốc 37.699 và 67.257 cặp. PC1 giúp bỏ qua 69,71% và 71,59% khi gom, nhưng chỉ 18,78% và 28,85% khi xét cặp đại diện để ghép. Đây là tỷ lệ giảm số cặp, không phải mức tăng tốc.
4. Thể tích cầu đơn vị $V_d=\pi^{d/2}/\Gamma(1+d/2)$ giảm từ 2,5502 ở 10D xuống khoảng 0,00002192 ở 30D. Với tâm cách R, tỷ phần giao trên một cầu từ 8,19% xuống 0,305%. Với 1,5R ở 30D chỉ còn khoảng 5,05 × 10⁻⁷. Tỷ lệ nhỏ làm ít mẫu chung cũng có thể đạt điều kiện mật độ, nhưng thuật toán cần ít nhất một mẫu nằm trong giao. Dữ liệu có tương quan và không đều. Hình học thể tích đơn thuần không giải thích hết số cạnh. Xem [geometry](../results/04_new_dataset/geometry.csv) và [variance](../results/04_new_dataset/variance.csv).

## Hiệu năng

Máy Windows 11, Intel Family 6 Model 186, CPython 3.12.14, giới hạn các thư viện tính toán một luồng bằng threadpoolctl. 3 lượt khởi động, 20 lượt đo mỗi cấu hình, thứ tự ba thuật toán xoay vòng. Vì 20 không chia hết cho 3 nên mỗi vị trí xuất hiện 6 hoặc 7 lần. Kiểm tra nhãn ngoài đồng hồ. Các giá trị dưới đây theo ms. Fit dùng đồng hồ ngoài quanh lời gọi fit, không tính dựng đối tượng, Z-score hay đánh giá. CH, DB và Silhouette không nằm trong thời gian fit.

| Phương pháp | Q1 fit | Trung vị fit | Q3 fit | IQR | Chuẩn bị | Gom | Ghép | Cụm nhỏ | Hoàn tất |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| DBSCAN | 3,642 | 3,989 | 5,323 | 1,681 | — | — | — | — | — |
| Distance | 6,612 | 7,248 | 8,441 | 1,829 | 0,773 | 2,701 | 3,422 | 0,088 | 0,016 |
| Density | 22,792 | 25,527 | 29,718 | 6,926 | 0,634 | 4,685 | 18,261 | 0,548 | 0,031 |

Z-score riêng có trung vị 0,335 ms, IQR 0,162 ms. Các cột theo bước là trung vị riêng, không cộng thành trung vị tổng. DBSCAN scikit-learn nhanh nhất ở đây. Density mất nhiều thời gian ghép hơn, đồng thời có nhiều nhóm hơn. Khác biệt triển khai Python, số nhóm và bộ tham số khiến kết quả này không phải so sánh độ phức tạp tiệm cận.

Distance tính tường minh 11.418 + 4.520 + 208 = 16.146 khoảng cách khi gom, ghép và gán lại. Density tương ứng 19.110 + 12.910 + 9.120 = 41.140 và 191 truy vấn tâm qua cKDTree. Không đếm phép tính bên trong cây, không quy đổi một truy vấn thành một khoảng cách. DBSCAN không công bố bộ đếm tương đương nên để trống.

[Hình 8 · Chi phí](../results/04_new_dataset/figures/runtime.pdf) · [Từng lượt](../results/04_new_dataset/runtime_samples.csv) · [Các phân vị](../results/04_new_dataset/runtime.csv) · [Chi phí tìm kiếm](../results/04_new_dataset/search_cost.csv)

## Kết luận và tái lập

Quy tắc nội tại đã chọn được các phân hoạch hợp lệ mà không dùng nhãn, nhưng không bảo đảm chúng khớp lớp. Một cụm nhỏ rất xa có thể làm S cao. Không điều chỉnh sau khi thấy y. Kết quả mô tả một tập, một lưới và một thứ tự mẫu. Chưa đánh giá độ ổn định khi lấy mẫu lại, đảo thứ tự hay thay phép chuẩn hóa. Không dùng các số đo này như bằng chứng về độ chính xác chẩn đoán.

Chạy `python -m src.experiment04` với WANDB_MODE=disabled để tạo lại bảng và hình, hoặc mở [marimo](../notebooks/04_new_dataset.py) hay [ipynb độc lập](../notebooks/04_new_dataset.ipynb). Dòng lệnh mặc định ghi vào `rerun/`, notebook trong dự án ghi vào `notebook/`. Đặt `CLASSIX_OUTPUT` nếu cần một thư mục mới cho mỗi lần chạy. Bảng [scores](../results/04_new_dataset/scores.csv), [diagnostics](../results/04_new_dataset/diagnostics.csv), [contingency](../results/04_new_dataset/contingency.csv) và [predictions](../results/04_new_dataset/predictions.csv) cho phép đối chiếu điểm, bộ đếm, cỡ cụm và nhãn theo từng hàng.

[W&B 04](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/umlozmfz) đã hoàn tất. Kiểm tra 178 số đo, cấu hình, hai tag, tải lại 14 bảng và so 8 PNG với tệp trên máy. W&B không nhận bảng dự đoán từng mẫu, ID hoặc ma trận X. Các hình PCA dùng tọa độ chiếu từ dữ liệu công khai. Thời gian của lần chạy mới có thể khác bản tham chiếu.

## Biên bản nghiệm thu 03–04 trước khi tích hợp bản nhóm

Các số đếm kiểm thử, ô notebook và mô tả mã lõi ở biên bản này ghi nhận thời điểm khóa thực nghiệm chính. [Kết quả kiểm tra bản tích hợp](#doi-chieu-nhom) ở cuối tài liệu.

| Phần | Tệp tạo hoặc cập nhật trong lượt này |
|---|---|
| Thời gian | [timing.py](../src/timing.py), [runtime03.py](../src/runtime03.py) và [năm tệp bổ sung 03](06_ablation_study.md#7-benchmark-bổ-sung-sau-khi-khóa-kết-quả) |
| Đầu vào và chọn tham số | [WDBC.csv](../data/real/WDBC.csv), [WDBC_labels.csv](../data/real/WDBC_labels.csv), [wdbc.py](../src/wdbc.py), [config04.py](../src/config04.py), [search04.py](../src/search04.py) |
| Phân tích | [experiment04.py](../src/experiment04.py), [plots04.py](../src/plots04.py), [15 CSV, JSON và tám cặp PNG/PDF](../results/04_new_dataset/) |
| Kiểm thử và công cụ | [test_study04.py](../src/tests/test_study04.py), [tracking.py](../src/tracking.py), [requirements.txt](../requirements.txt), [build_colab.py](../notebooks/build_colab.py) |
| Notebook | [03 marimo](../notebooks/03_ablation_study.py), [03 ipynb](../notebooks/03_ablation_study.ipynb), [04 marimo](../notebooks/04_new_dataset.py), [04 ipynb](../notebooks/04_new_dataset.ipynb) |
| Tài liệu | [README](../README.md), [06](06_ablation_study.md), trang 07 này và CODEX_PROGRESS.md nội bộ |

- **Kiểm thử** bằng `python -m unittest discover -s src/tests` đạt 80/80, gồm 66 bài cũ và 14 bài mới. Bài vét cạn kiểm tra 480 phân hoạch nhỏ. Kiểm tra checksum, loại ID, Z-score, các ca suy biến, điểm nội tại, ACC_strict, hòa điểm, tính lặp lại, thứ tự đo và đối chiếu CSV. Khi chặn hàm đọc nhãn, tìm kiếm vẫn hoàn thành. Đảo nhãn thay đổi ARI hậu nghiệm, giữ nguyên lựa chọn. `python -m pip check` không phát hiện xung đột.
- **Hồi quy** chạy lại bốn hàm run_experiment vào thư mục tạm. 12 bảng cũ và 15 bảng 04 khớp khi bỏ cột thời gian (sai số tương đối 10⁻¹⁰, tuyệt đối 10⁻¹²). 25 PNG không biểu diễn thời gian trùng từng byte. 03 vẫn có 321 cạnh đổi và 2.950 hàng gán. Năm module lõi không khác mốc ec66cc6. Hai bảng benchmark riêng của 03 kiểm tra theo lịch đo và phân vị, không yêu cầu thời gian bằng nhau.
- **Notebook** kiểm tra marimo check --strict và chạy xuất HTML cả hai bản. Jupyter cục bộ khởi động kernel mới trong thư mục ban đầu chỉ có tệp ipynb, dùng thư viện đã cài của dự án, tắt W&B. 03 hoàn thành 16 ô mã, 6 hình. 04 hoàn thành 22 ô mã, 8 hình. CSV khớp ngoài thời gian, PNG và PDF không biểu diễn thời gian trùng từng byte. Chưa thử cài lại toàn bộ thư viện từ đầu hay chạy trên dịch vụ Google Colab.
- **Tracking** cập nhật tag trên [run 03](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/0qeoj0lg) mà vẫn giữ 576 số đo. Đồng bộ đúng một run 04 và xác minh quyền đọc ẩn danh. Cả hai mang tag independent-study và local-reference. Đây là mốc trước khi tích hợp kết quả của nhóm vào [báo cáo IEEE](../Report.pdf).

## Bổ sung hậu nghiệm · Độ nhạy theo cỡ cụm tối thiểu

**Thời điểm thiết kế.** Nhóm đặt câu hỏi này sau khi quan sát một cụm rất nhỏ ở cả ba kết quả chính. Quy tắc mới có thể chịu ảnh hưởng của việc đã thấy kết quả. Ngưỡng 0% tái lập mốc chính. Các ngưỡng khác chỉ để khảo sát độ nhạy. Không dùng chúng thay [scores.csv](../results/04_new_dataset/scores.csv), không chọn ngưỡng bằng ARI và không sửa [run W&B chính](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/umlozmfz).

### Cách kiểm tra

1. Đọc [834 cấu hình gốc](../data/reference04/parameter_search.csv) với SHA-256 `f268a783f5841ef601282577a70e4b96a3d7cfd04fdf4f2db0b8ac53667c744b`. Đọc lại số thực từ chuỗi CSV để giữ đúng eps, radius và điểm. Không đọc cột selected, bảng posthoc hay nhãn để chọn.
2. Giữ các điều kiện gốc về số cụm, Silhouette hữu hạn và độ phủ tối thiểu 50%. Gọi h là số mẫu khác −1 và s là cỡ cụm hợp lệ nhỏ nhất. Chỉ thêm $s/h \ge \tau$. So sánh bằng nhân chéo số nguyên để không loại nhầm trường hợp bằng ngưỡng. Ví dụ, 17/306 đạt 5% dù 17/569 không đạt. Đây là bộ lọc sau phân cụm, tách biệt với min_pts trong thuật toán.
3. Tối đa hóa cùng $J=c(S+1)-1$, với c = h/569. Hòa ở 12 chữ số thập phân thì ưu tiên c lớn rồi mã sớm. Hết ứng viên thì ghi N/A, không hạ ngưỡng. Khóa đủ 12 quyết định của 3 phương pháp trước khi đọc y. Mỗi mã duy nhất được fit lại một lần ở 30D. Kiểm tra J, số cụm, số mẫu có cụm và cỡ cụm nhỏ nhất. Sau đó mới dùng y để chấm điểm. Các độ đo ngoại tại vẫn tính trên 569 mẫu, kể cả −1 theo quy ước gốc.
4. Ở notebook, lưới tham chiếu đi kèm được giữ riêng với kết quả đang chạy. Nếu matches_grid là False, cần xem sự khác nhau của lần fit trên môi trường hiện tại trước khi diễn giải. Không chọn lại bằng điểm ngoại tại.

### Kết quả từ lưới tham chiếu

| Phương pháp | τ | Còn hợp lệ | Mã | Cỡ cụm | Độ phủ | J | Silhouette | ARI | NMI |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| DBSCAN | 0% | 35 | 35 | 524 + 2 | 92,44% | 0,1700 | 0,2657 | 0,0377 | 0,0262 |
| DBSCAN | 2,5% | 2 | 123 | 289 + 17 | 53,78% | −0,3042 | 0,2939 | 0,2684 | 0,2348 |
| DBSCAN | 5% | 2 | 123 | 289 + 17 | 53,78% | −0,3042 | 0,2939 | 0,2684 | 0,2348 |
| DBSCAN | 10% | 0 | N/A | — | — | — | — | — | — |
| Distance | 0% | 127 | 271 | 567 + 2 | 100% | 0,6607 | 0,6607 | 0,0048 | 0,0102 |
| Distance | 2,5% | 30 | 319 | 553 + 16 | 100% | 0,4442 | 0,4442 | 0,0411 | 0,0722 |
| Distance | 5% | 22 | 394 | 430 + 139 | 100% | 0,3374 | 0,3374 | 0,5444 | 0,5197 |
| Distance | 10% | 18 | 394 | 430 + 139 | 100% | 0,3374 | 0,3374 | 0,5444 | 0,5197 |
| Density | 0% | 28 | 772 | 554 + 15 | 100% | 0,4211 | 0,4211 | 0,0384 | 0,0681 |
| Density | 2,5% | 8 | 772 | 554 + 15 | 100% | 0,4211 | 0,4211 | 0,0384 | 0,0681 |
| Density | 5% | 4 | 803 | 399 + 170 | 100% | 0,3290 | 0,3290 | 0,6992 | 0,6264 |
| Density | 10% | 2 | 803 | 399 + 170 | 100% | 0,3290 | 0,3290 | 0,6992 | 0,6264 |

![ARI, NMI, Silhouette và độ phủ theo ngưỡng](../results/04_new_dataset/figures/cluster_size_sensitivity.png)

**Vì sao Silhouette và ARI khác nhau?** Với mỗi mẫu, Silhouette so khoảng cách trung bình trong cụm với khoảng cách trung bình tới cụm khác gần nhất. Khi hai điểm nằm rất xa phần còn lại, nhiều mẫu trong cụm lớn có thể gần nhau hơn nhiều so với khoảng cách đến cặp đó. Điểm trung bình cao dù cụm lớn vẫn chứa cả hai lớp. ARI xét sự đồng thuận theo từng cặp với nhãn thật và hiệu chỉnh theo ngẫu nhiên. J phạt nhiễu, không có thành phần phạt mất cân đối. Khi phủ đủ mẫu, J chính là Silhouette. Ngưỡng mới loại bớt các cấu hình có nhóm nhỏ, không thay đổi thứ tự J giữa các cấu hình còn lại. Vì tập lựa chọn thu hẹp, J tốt nhất không thể tăng.

**DBSCAN.** Mã 123 dùng eps 2,518095 và min_samples 10. Mặc dù ARI tăng, có đến 263 điểm nhiễu. Trong đó 162 M và 101 B cùng mang nhãn −1. ACC là 0,7346 nhưng ACC_strict chỉ 0,4798. Khác biệt này cho thấy ảnh hưởng của quy ước chấm nhiễu. Silhouette cũng chỉ đo trên 306 điểm còn lại. So sánh ARI mà bỏ qua độ phủ có thể làm người đọc đánh giá quá cao mức hữu ích của phân hoạch.

**Distance và Density.** Ở 5%, mã 394 dùng radius 0,292757, scale 1,5 và min_pts 5. Mã 803 dùng radius 0,512325, min_pts 20. Ngưỡng 2,5% giữ được cụm 15/569 của Density, còn 5% loại được cấu hình này. Mã 803 tạo cụm 170 mẫu có 168 M và 2 B, cụm 399 mẫu có 44 M và 355 B. Mức trộn lớp giảm so với cụm lớn 197 M và 357 B ban đầu. ARI tăng dù Silhouette giảm. Bộ lọc làm thay đổi đồng thời bán kính, ngưỡng cụm nhỏ và cách phân bổ lại mẫu. Density gán lại 306 mẫu ở mã 803 so với 103 ở mã 772. Không thể quy toàn bộ thay đổi cho riêng bước ghép.

**Giới hạn.** 5% và 10% cùng chọn một mã cho từng biến thể CLASSIX. Điều này không xác định một ngưỡng tối ưu chung. Nếu dữ liệu có một nhóm hiếm hữu ích, điều kiện s/h có thể loại cả phân hoạch thể hiện đúng nhóm đó. Khi tăng ngưỡng, số cụm cũng bị giới hạn gián tiếp vì tổng tỷ lệ bằng 1. Đây là quan sát trên một tập và một lưới sau khi xem kết quả chính.

### DBSCAN ở biên eps và khả năng tái lập

Với cùng X, cùng thứ tự dòng và eps **giữ nguyên**, so chế độ mặc định auto (trên máy này dùng brute) với kd_tree và ball_tree. Đếm cặp láng giềng khác nhau trên toàn ma trận. Mỗi cấu hình có đúng một cặp đổi trạng thái. Khoảng cách Euclid tính bằng SciPy pdist của cặp này bằng eps ở độ chính xác float64. Số dòng dưới đây đếm từ 0.

| Mã | Cặp mẫu | eps | min_samples | Mẫu có cụm auto | kd_tree | ball_tree |
|---|---|---:|---:|---:|---:|---:|
| 2 | 81 và 215 | 1,391447881566406 | 2 | 56 | 58 | 58 |
| 17 | 487 và 499 | 2,034003775638787 | 2 | 269 | 271 | 271 |
| 124 | 431 và 547 | 2,5690589625355233 | 10 | 322 | 317 | 317 |

- Ở 2 và 17, hai điểm từ chỉ có chính mình thành có đủ hai láng giềng tính cả chính mình. Cả hai cấu hình vẫn bị loại.
- Ở 124, hai cấu trúc cây không nhận cặp 431–547. Mẫu 431 từ 10 xuống 9 láng giềng, mất vai trò điểm lõi. Số điểm lõi từ 214 còn 213. Năm mẫu đổi trạng thái nhiễu. Cụm nhỏ nhất chuyển từ 5/322 sang 22/317, số cụm từ 3 còn 2.
- **Ảnh hưởng đến quyết định.** Nếu chỉ thay đúng ba hàng bằng kết quả dùng cây trong bản sao, mã 124 có J ≈ −0,2850, vượt −0,3042 của mã 123 ở cả 2,5% và 5%. Mốc chính 0% vẫn là 35 và 10% vẫn N/A. Đây là kiểm tra có điều kiện trên ba hàng, không phải kết quả chạy lại cả lưới bằng cây.
- **Mức độ xác minh.** Đã tái hiện được các số đếm khác nhau ngay trên cùng môi trường NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.7.2 bằng thay đổi cách truy vấn. Tại biên, thứ tự cộng số thực hoặc so sánh khoảng cách bình phương có thể làm thay đổi việc nhận một láng giềng. Chưa có môi trường đối chiếu đầy đủ để xác nhận phiên bản, phần cứng hoặc phép toán cụ thể nào gây ra sai khác được báo. Không thay đổi eps, làm tròn để khớp hay vá dữ liệu gốc.

### Tệp và nghiệm thu riêng của phân tích cỡ cụm trước khi tích hợp

Chạy riêng `python -m src.sensitivity04` từ thư mục dự án để tạo lại bốn bảng và biểu đồ. Lệnh này dùng bản khóa, không cần tìm lại và không tự gửi W&B. [Notebook 04](../notebooks/04_new_dataset.py) cũng thực hiện đủ quy trình, gồm phân tích ở mục 5b và 11. Khi chạy từ repo, notebook mặc định ghi vào thư mục con notebook để bảo toàn bản tham chiếu. Bản [ipynb](../notebooks/04_new_dataset.ipynb) có nhúng lưới và các module mới.

**Chọn lưới một cách tường minh.** Nguồn mặc định `reference` dùng đúng các byte đã kiểm tra SHA-256, độc lập với thư mục kết quả. Nếu thiếu tệp hoặc sai mã băm, lệnh dừng. Xem [thông tin nguồn](../results/04_new_dataset/tau_config.json) và [run độ nhạy theo τ](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/bznj0gvf). Muốn kiểm tra môi trường mới, chạy lần lượt

```bash
python -m src.experiment04
python -m src.sensitivity04 --source rerun
```

Lệnh sau đọc `rerun/parameter_search.csv` và ghi dưới `rerun/tau_rerun/`. Để dùng CSV vừa xuất từ nơi khác, thêm `--grid <tệp>` cùng `--source rerun`. Trong notebook, đặt `compare_rerun = True` ở mục 11 để tính thêm trên lưới mới. So mã cấu hình và cột `matches_grid`. Khi mã này sai, bảng giữ nguyên điểm tính lại, không ép số đo về giá trị gốc.

| Tệp | Nội dung |
|---|---|
| [cluster_size_sensitivity.csv](../results/04_new_dataset/cluster_size_sensitivity.csv) | 12 quyết định, số ứng viên, J, cỡ cụm và các thước đo chính |
| [cluster_size_selection.csv](../results/04_new_dataset/cluster_size_selection.csv) | Cấu hình khóa trước khi dùng nhãn |
| [cluster_size_metrics.csv](../results/04_new_dataset/cluster_size_metrics.csv) | Độ đo nội tại, ngoại tại, nhiễu và kiểm tra khớp lưới |
| [dbscan_boundaries.csv](../results/04_new_dataset/dbscan_boundaries.csv) | 9 truy vấn đối chiếu và các cột decision theo phần nghìn, 50 tương ứng 5% |
| [Biểu đồ PDF](../results/04_new_dataset/figures/cluster_size_sensitivity.pdf) | Cùng nội dung PNG 360 dpi |
| [Mã phân tích](../src/sensitivity04.py), [mã vẽ](../src/plots_tau04.py), [kiểm thử](../src/tests/test_sensitivity04.py) | Tách chọn, fit, chấm, đối chiếu biên và xuất tệp |

Đạt 87/87 kiểm thử, gồm 80 bài trước và 7 bài mới. Tái dựng độc lập 12 quyết định từ số đếm và Silhouette, không đọc cột kết luận. 11 trường hợp có ứng viên khớp lưới, một trường hợp N/A. Marimo và Jupyter cục bộ trong thư mục trống đều tái lập 19 bảng ngoài thời gian. Jupyter hoàn thành 27 ô mã và hiển thị 9 hình. Chưa chạy Colab trực tiếp. Kiểm tra SHA-256 trước và sau trên 29 CSV, 5 JSON, 54 tệp hình gốc 01–04 và 5 module lõi đều khớp. Đây là kết quả nghiệm thu ở phiên bản trước khi tích hợp.

<a id="doi-chieu-nhom"></a>

## Đối chiếu bổ sung · Lưới 228 cấu hình của nhóm

Đây là phép đối chiếu thực hiện sau khi đã có kết quả chính. [Bảng chính](../results/04_new_dataset/scores.csv) vẫn dùng J trên 834 cấu hình. [Phân tích cỡ cụm](../results/04_new_dataset/cluster_size_sensitivity.csv) vẫn giữ nguyên điều kiện và trả N/A khi không có ứng viên. Các số liệu WDBC trong [phần A](08_paper_analysis.md) và [run của nhóm tdpth9rx](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/tdpth9rx) dùng lưới riêng dưới đây.

### Quy tắc và phạm vi so sánh

Dùng lại 569 mẫu WDBC, loại ID và nhãn, chuẩn hóa Z-score tổng thể trên 30 đặc trưng. Phân cụm theo Euclid trong đủ 30 chiều. CLASSIX dùng `median_norm`, `first_nonpositive`, `reassign` và scale = 1,5 cho Distance. Mỗi phương pháp thử ba giá trị ngưỡng số mẫu 5, 10 và 15.

| Phương pháp | Phạm vi | Số cấu hình |
|---|---|---:|
| DBSCAN | eps từ 1,5 tới 5,5, bước 0,25 | 51 |
| Distance | radius từ 0,20 tới 0,60, bước 0,025 | 51 |
| Density, mỗi luật union và min_ball | radius từ 0,30 tới 0,80, bước 0,025 | 63 × 2 |

1. [Lưới nội tại](../results/04_new_dataset/supplement/grid_internal.csv) và hàm `plan(X)` chỉ sử dụng đặc trưng. Yêu cầu ít nhất hai cụm, Silhouette hữu hạn, cụm nhỏ nhất từ 29 mẫu và độ phủ từ 80%. Mốc 29 được tính từ 5% **toàn bộ 569 mẫu**, khác với tỷ lệ trên số mẫu được phủ của phân tích τ.
2. Nếu thiếu ứng viên cho một phương pháp, giao thức nhóm thử lại với 10 mẫu và độ phủ từ 50%, rồi mới bỏ hai ràng buộc này. Chỉ DBSCAN phải dùng mức thứ hai. Lấy Silhouette cao nhất, hòa thì ưu tiên độ phủ cao và thứ tự quét. Mã cấu hình chỉ có nghĩa bên trong từng lưới.
3. Khóa lựa chọn trước khi mở nhãn. Chạy lại, kiểm tra nhãn dự đoán trên từng mẫu, rồi tính [các độ đo](../results/04_new_dataset/supplement/scores.csv). Centroid chỉ đổi đại diện trên cấu hình Distance đã chọn. K-Means++ biết trước k = 2, chạy 10 khởi tạo với seed 2026. Cả hai là đối chứng riêng.

| Phương pháp | Tham số | Cỡ cụm | Độ phủ | Silhouette | ARI | ACC_strict |
|---|---|---|---:|---:|---:|---:|
| DBSCAN | 2,50 và 10 | 17 / 288 | 53,60% | 0,2941 | 0,2649 | 0,4780 |
| Distance | 0,30 và 5 | 168 / 401 | 100% | 0,3341 | 0,6991 | 0,9192 |
| Density, union | 0,45 và 5 | 143 / 426 | 100% | 0,3359 | 0,5663 | 0,8787 |
| Density, min_ball | 0,45 và 5 | 143 / 426 | 100% | 0,3359 | 0,5663 | 0,8787 |
| Distance, trọng tâm | 0,30 và 5 | 169 / 400 | 100% | 0,3335 | 0,7051 | 0,9209 |
| K-Means++ | k = 2 | 194 / 375 | 100% | 0,3434 | 0,6536 | 0,9051 |

![Đối chiếu độ phủ và ARI, tách riêng tập giữ lại](../results/04_new_dataset/supplement/figures/team_protocol.png)

### Điều gì làm kết quả thay đổi?

**Ràng buộc kích thước.** Trên cùng lưới nhóm, [chỉ tối đa hóa Silhouette](../results/04_new_dataset/supplement/unconstrained.csv) cho Distance hai cụm 14 và 555, Silhouette 0,4517 và ARI 0,0357. Khi áp dụng ràng buộc, Silhouette giảm nhưng ARI tăng. Kết quả này phù hợp với hiện tượng ở phần τ. So trực tiếp lưới 228 và 834 không cô lập tác động của một điều kiện vì cả miền tham số lẫn điểm chọn đều thay đổi.

**Noise và đại diện.** DBSCAN để 264/569 mẫu ngoài cụm. ACC tính cả nhãn −1 đạt 0,7329, còn ACC_strict đạt 0,4780. Với CLASSIX, [giữ nguyên nhiễu](../results/04_new_dataset/supplement/outlier_policy.csv) chỉ phủ 210 mẫu cho Distance và 207 cho Density. Gán lại chi phối kết quả cuối. Trọng tâm tăng ARI của Distance khoảng 0,0060 ở cấu hình này. Chênh lệch nhỏ trên một bộ dữ liệu chưa đủ để thay đại diện mặc định.

**Luật mật độ và hướng PC1.** Hai luật cho nhãn giống hệt nhau tại cấu hình đã chọn. Trên [220 cặp có mẫu chung và thể tích giao dương](../results/04_new_dataset/supplement/overlap.csv), tỷ lệ thể tích giao so với một quả cầu trung bình khoảng 0,000426, tối đa 0,002981. Một mẫu chung có thể đủ để thỏa cả hai luật. Điều này chưa chứng minh các luật tương đương trên dữ liệu khác. [Đổi riêng quy ước dấu PC1](../results/04_new_dataset/supplement/diagnostics.csv) đưa ARI Density lên 0,7356 do thứ tự gom thay đổi. Vẫn giữ quy ước ban đầu khi báo cáo.

**Đọc kết quả hậu nghiệm.** [Lưới đã chấm](../results/04_new_dataset/supplement/grid_posthoc.csv) và [đỉnh ARI](../results/04_new_dataset/supplement/oracle.csv) chỉ dùng để giải thích. Ví dụ Density đạt 0,6636 tại radius = 0,50 và min_pts = 10 khi dùng nhãn để tìm đỉnh trong các cấu hình có ít nhất hai cụm. Đây không phải lựa chọn không giám sát. Cấu hình đổi dấu PC1 ở trên nằm ngoài lưới.

### Dự đoán trên 114 mẫu chưa dùng để học

Chia phân tầng một lần với seed 2026, quy ước B = 0, M = 1 khi chia để khớp thứ tự của nhóm. Tính trung bình và độ lệch chuẩn **chỉ trên 455 mẫu train**, dùng chúng để biến đổi cả hai tập. Chọn lại trên train bằng Silhouette với ít nhất 2 cụm và cỡ cụm tối thiểu 23, cả hai cách ghép đều phủ 100%. Dùng `predict` gán mỗi mẫu test theo điểm mở gần nhất. Nhãn thật chỉ phục vụ phân tầng và đánh giá.

| Phương pháp | Radius / min_pts trên train | ARI train | ARI test |
|---|---|---:|---:|
| Distance | 0,325 / 10 | 0,6238 | 0,6438 |
| Density union | 0,500 / 10 | 0,5538 | 0,6734 |

[Thứ hạng đảo trên tập giữ lại](../results/04_new_dataset/supplement/generalization.csv). Đây chỉ là một lần chia. Không suy ra ưu thế ổn định hay khả năng chẩn đoán y khoa.

### Tái lập phần bổ sung

Chạy `python -m src.extension04` hoặc xem mục 5c và 12 trong notebook. Chín CSV, [cấu hình](../results/04_new_dataset/supplement/config.json) và hình [PDF](../results/04_new_dataset/supplement/figures/team_protocol.pdf) nằm trong `supplement/`. Đã đối chiếu 228 hàng ở 14 cột chung với bản nhóm, sáu phương pháp ở 15 cột và bốn dòng train/test. Trên W&B, bảng scores của nhóm gộp thêm ba dòng bỏ ràng buộc và ba dòng oracle. Bản tích hợp tách hai bảng này và tính thêm min_ball ở mỗi bảng.

**Mốc tích hợp trước khi thêm 10 seed.** 98/98 kiểm thử đạt. Hai notebook 03 và 04 chạy qua marimo và qua Jupyter trong hai thư mục độc lập, lần lượt 20 ô mã với 7 hình và 35 ô mã với 10 hình. Cả hai cách chạy tái lập 10 và 28 bảng ngoài cột thời gian. Hai tệp lõi được mở rộng cho tùy chọn trọng tâm là `classix.py` và `merging.py`. Mặc định giữ điểm mở. Chưa chạy trực tiếp trên Google Colab.

<a id="on-dinh-10-seed"></a>

## Độ ổn định khi chọn lại tham số qua mười lần chia 80/20

**Phạm vi.** Đây là kiểm tra bổ sung cho mục 12 của notebook, tiếp nối lần chia seed 2026. Lưới chính 834 cấu hình và phân tích hậu nghiệm τ giữ nguyên. Phần này dùng hai nhánh CLASSIX của lưới 228, với 51 bộ tham số Distance và 63 bộ Density union. Không dùng DBSCAN, K-Means hay hai biến thể còn lại để chọn tham số.

**Quy trình.** Với mỗi seed từ 2026 đến 2035, chia phân tầng theo quy ước B = 0, M = 1. Hai phương pháp dùng cùng 455 mẫu train và 114 mẫu test. Giữ thứ tự hàng của từng lần chia vì thứ tự có thể ảnh hưởng hướng PC1. Dấu băm train trong bảng chi tiết được tính từ dãy chỉ số hàng int64 little-endian.

1. Dùng nhãn để phân tầng. Tính trung bình và độ lệch chuẩn tổng thể trên train. Dùng các thống kê ấy để chuẩn hóa cả hai tập, giữ đủ 30 đặc trưng.
2. Trên train, chọn Silhouette hữu hạn cao nhất với ít nhất hai cụm và cụm nhỏ nhất từ 23 mẫu (làm tròn lên 5% của 455). Nếu bằng nhau, giữ cấu hình đầu tiên theo thứ tự quét. Không nới điều kiện. Nếu thiếu ứng viên, vẫn giữ hai hàng train/test với trạng thái `no_valid_train` và điểm trống.
3. Sau khi khóa tham số, fit lại trên train và gọi `CLASSIX.predict()` trên test theo điểm mở gần nhất. Tính ACC (Hungarian), NMI, ARI, AMI, FMI và VM riêng cho từng tập. Phép ghép Hungarian trên test chỉ phục vụ đo độ khớp của phân hoạch.
4. Tổng hợp các lần hợp lệ. Độ lệch chuẩn mẫu dùng mẫu số $n-1$. Chỉ so thắng, hòa, thua theo ARI test trên các seed đủ cả hai kết quả. Hòa khi ARI bằng nhau trước làm tròn. Các tập kiểm tra có thể chồng lấn.

### ARI test của từng lần chia

| Seed | Distance | Density union | ARI cao hơn |
|---:|---:|---:|---|
| 2026 | 0,643822 | 0,673378 | Density union |
| 2027 | 0,797204 | 0,797513 | Density union |
| 2028 | 0,862509 | 0,765403 | Distance |
| 2029 | 0,614823 | 0,531150 | Distance |
| 2030 | 0,673378 | 0,734166 | Density union |
| 2031 | 0,703492 | 0,558488 | Distance |
| 2032 | 0,427294 | 0,797204 | Density union |
| 2033 | 0,644504 | 0,588026 | Distance |
| 2034 | 0,531150 | 0,053378 | Distance |
| 2035 | 0,355149 | 0,644504 | Density union |

| Phương pháp | Hợp lệ | Trung bình | Độ lệch chuẩn mẫu | Trung vị | Nhỏ nhất | Lớn nhất | Thắng / hòa |
|---|---:|---:|---:|---:|---:|---:|---:|
| Distance | 10/10 | 0,625332 | 0,154962 | 0,644163 | 0,355149 | 0,862509 | 5 / 0 |
| Density union | 10/10 | 0,614321 | 0,219590 | 0,658941 | 0,053378 | 0,797513 | 5 / 0 |

### Sáu độ đo trên tập kiểm tra

Mỗi ô ghi trung bình ± độ lệch chuẩn mẫu của 10 lần chia. [Bảng tổng hợp](../results/04_new_dataset/stability/summary.csv) có thêm trung vị và hai cực trị của từng độ đo trên cả train và test.

| Độ đo | Distance | Density union |
|---|---:|---:|
| ACC | 0,895614 ± 0,048303 | 0,887719 ± 0,082785 |
| NMI | 0,586850 ± 0,130385 | 0,563524 ± 0,189064 |
| ARI | 0,625332 ± 0,154962 | 0,614321 ± 0,219590 |
| AMI | 0,583775 ± 0,131503 | 0,559811 ± 0,192036 |
| FMI | 0,842992 ± 0,056091 | 0,845320 ± 0,058201 |
| V-measure (VM) | 0,586850 ± 0,130385 | 0,563524 ± 0,189064 |

[Hàm chấm điểm](../src/metrics.py) chuẩn hóa NMI bằng trung bình cộng và đặt $\beta=1$ cho V-measure. Với quy ước này, cả hai đều bằng $2I(Y;C)/(H(Y)+H(C))$ trên các lần chia ở đây. $Y$ là nhãn thật, $C$ là nhãn cụm, $I$ là thông tin tương hỗ và $H$ là entropy. Hai hàng trùng nhau sau làm tròn nên chỉ cung cấp một bằng chứng về mức đồng thuận.

![ARI theo từng lần chia và phân phối trên mười tập kiểm tra](../results/04_new_dataset/stability/figures/stability.png)

**Vì sao seed 2034 thấp?** Trong 11 ứng viên Density union hợp lệ, radius 0,60 và min_pts 5 cho Silhouette train cao nhất (0,3583). Cấu hình này tách 27 và 428 mẫu, vừa vượt điều kiện tối thiểu 23. ARI trên train chỉ đạt 0,0925. Trên test, hai cụm có 4 và 110 mẫu, ARI 0,0534. Trên cùng lần chia, Distance tạo hai cụm 27 và 87 mẫu test, ARI 0,5311. Sự mất cân đối đã xuất hiện ngay khi học. Điều kiện 5% áp dụng cho train, không bảo đảm tỷ lệ ấy trên mẫu mới.

**Ảnh hưởng của việc chia dữ liệu.** Ở seed 2026 và 2035, Distance cùng chọn radius 0,325 và min_pts 10. ARI test vẫn giảm từ 0,6438 xuống 0,3551, cỡ cụm nhỏ từ 31 xuống 20. Việc thay tập train, thứ tự mẫu, thống kê chuẩn hóa và tập đánh giá đều có thể góp phần. Phép so này không tách riêng tác động của từng yếu tố. Tại seed 2032, Distance còn 0,4273 trong khi Density đạt 0,7972. Giữ đủ cả mười lần chia giúp thấy sự đảo thứ hạng.

**Diễn giải.** Distance có trung bình cao hơn khoảng 0,0110, còn Density union có trung vị cao hơn và độ phân tán lớn hơn. Hai phương pháp cùng thắng năm lần. Không có căn cứ khẳng định ưu thế chung hay hiệu quả chẩn đoán. Không dùng các kết quả test để chọn lại seed, ngưỡng hay tham số.

Chạy `python -m src.stability04` từ thư mục gốc hoặc xem mục 13 của [notebook](../notebooks/04_new_dataset.ipynb). Xem [40 dòng chi tiết](../results/04_new_dataset/stability/detail.csv), [24 dòng tổng hợp](../results/04_new_dataset/stability/summary.csv), [cấu hình](../results/04_new_dataset/stability/config.json), [hình vector](../results/04_new_dataset/stability/figures/stability.pdf) và [run 10 seed](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/qkuqhxar). Seed 2026 khớp bốn hàng trong [bản một lần chia](../results/04_new_dataset/supplement/generalization.csv). Xem [biên bản kiểm tra](09_verification.md).
