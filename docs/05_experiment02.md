# Thực nghiệm 02 · Sáu bộ Shape

Chạy `python -m src.experiment02` để xuất bảng và hình vào `results/02_shape_datasets/rerun/`. Notebook trong dự án ghi dưới `notebook/`. Lệnh `python -m src.reference02` tạo bản so sánh mới trong `rerun/`, giữ nguyên tệp nhãn tham khảo trong `data/`. Xem [nghiệm thu](09_verification.md).

## 1. Câu hỏi và cách đọc

DBSCAN có tách được hình dạng phức tạp tốt hơn CLASSIX khi được phép để lại điểm nhiễu? Xem cùng lúc **ARI so với nhãn thật**, **độ phủ** và **ACC_strict**. Với Pathbased, DBSCAN dẫn đầu theo ARI nhưng chỉ gán cụm hợp lệ cho 166/300 điểm.

[Notebook marimo](../notebooks/02_shape_datasets.py) · [Notebook Colab](../notebooks/02_shape_datasets.ipynb) · [Kết quả đầy đủ](../results/02_shape_datasets/) · [Mục 5.4 và Hình 10](../paper/paper.pdf#page=17) · [Bảng 4](../paper/paper.pdf#page=18) · [Bảng 5](../paper/paper.pdf#page=19)

## 2. Dữ liệu và tham số

Nhóm lấy sáu tệp từ [exps/data/Shape sets/](https://github.com/nla-group/classix/tree/45150d36d092dd17ddfb972edb5e796118771d3f/exps/data/Shape%20sets) trong CLASSIX 1.5.3 tại commit `45150d3`. [Bản sao](../data/shape/) giữ nguyên từng byte. [Bộ nạp](../src/shape.py) kiểm tra SHA-256 trước khi đọc. Hai cột đầu là tọa độ, cột thứ ba là nhãn. Không xáo trộn hàng. Hình 10 còn có D31 và R15, nằm ngoài phạm vi nhóm chọn.

[Tham số](../src/config02.py) lấy theo vị trí bộ dữ liệu trong hàm `rn_cluster_shape`, tệp [exps/run_shape_bk.py](https://github.com/nla-group/classix/blob/45150d36d092dd17ddfb972edb5e796118771d3f/exps/run_shape_bk.py#L98-L161) dòng 98–105 và 118–161. [Lệnh đối chiếu](../README.md#mã-nguồn-tác-giả-và-phương-pháp-đối-chiếu) kiểm tra SHA-256 của tệp này là `858bc63229efa6067cdccff89169759ebdc6d97977507fc16718e427ed68dedf`. Bảng dưới dùng dấu chấm thập phân như Python. Bấm vào tên để xem hình tương ứng.

| Dữ liệu | Mẫu | Lớp | DBSCAN (eps, min_samples) | Distance (radius, min_pts) | Density (radius, min_pts) |
|---|---:|---:|---:|---:|---:|
| [Aggregation](../results/02_shape_datasets/figures/Aggregation.png) | 788 | 7 | 0.125, 5 | 0.1, 0 | 0.25, 6 |
| [Compound](../results/02_shape_datasets/figures/Compound.png) | 399 | 6 | 0.2, 6 | 0.1, 2 | 0.125, 6 |
| [Flame](../results/02_shape_datasets/figures/Flame.png) | 240 | 2 | 0.275, 5 | 0.2, 9 | 0.2, 3 |
| [Jain](../results/02_shape_datasets/figures/Jain.png) | 373 | 2 | 0.3, 4 | 0.3, 0 | 0.425, 0 |
| [Pathbased](../results/02_shape_datasets/figures/Pathbased.png) | 300 | 3 | 0.225, 8 | 0.15, 10 | 0.25, 9 |
| [Spiral](../results/02_shape_datasets/figures/Spiral.png) | 312 | 3 | 0.325, 5 | 0.25, 5 | 0.325, 0 |

**Tiền xử lý phụ thuộc phương pháp.** Mục 5.4 nhắc đến chuẩn hóa Z-score. Để tái hiện, nhóm theo đầu vào thực tế trong mã chạy. CLASSIX nhận tọa độ gốc, trừ trung bình, sắp theo PC1 với `first_nonpositive` và tính R bằng radius nhân trung vị khoảng cách tới tâm (`median_norm`). Với DBSCAN, từng cột được trừ trung bình và chia cho độ lệch chuẩn mẫu (`ddof=1`, theo pandas). Chuẩn hóa riêng từng trục có thể đổi tương quan khoảng cách Euclid. Tất cả các hình dùng tọa độ gốc và hai trục cùng tỷ lệ để so sánh hình dạng.

**Cấu hình chung.** Khoảng cách Euclid. DBSCAN dùng một luồng công việc. CLASSIX gán lại cụm nhỏ (`reassign`), min_pts bằng 0 thì giữ mọi cụm. Distance dùng scale = 1,5. Density không dùng scale. Tệp [config.json](../results/02_shape_datasets/config.json) ghi tham số, kích thước, SHA-256 và phiên bản. Nhóm không chọn lại tham số theo nhãn.

## 3. Hai cách kiểm tra mật độ

Gọi A và B là hai quả cầu cùng thể tích V, I là vùng giao, U là vùng hợp. Ký hiệu n là số điểm trong mỗi vùng và f là thể tích giao chia cho V. [Cách tính f](04_experiment01.md) dựa trên tích phân lát cắt. Khi hai quả cầu có phần giao với thể tích dương, có hai cách so mật độ.

- **union** theo công thức (4) so với mật độ của vùng hợp. Sau khi nhân chéo, điều kiện là $n_I(2-f) \geq f n_U$.
- **min_ball** theo bản Python 1.5.3 trong `classix/merge_ed.py` so với mật độ thấp hơn của hai quả cầu. Vì chúng cùng thể tích, điều kiện là $n_I \geq f \min(n_A,n_B)$.

Do $n_U=n_A+n_B-n_I$, quy tắc đầu tương đương so $n_I$ với $f(n_A+n_B)/2$. Khi hai lân cận có số mẫu khác nhau, quy tắc thứ hai có thể thêm cạnh. Một cạnh mới có thể nối hai thành phần, làm thay đổi cả bước gán lại.

[Phần ghép của nhóm](../src/merging.py) giữ mặc định union. Thực nghiệm 01 giữ mặc định đó. Thực nghiệm 02 dùng min_ball nhất quán cho cả sáu bộ theo mã tác giả. Cột `ARI_union` trong [diagnostics.csv](../results/02_shape_datasets/diagnostics.csv) ghi kết quả kiểm tra chỉ thay tiêu chí này. Các nhóm ban đầu giữ nguyên.

| Bộ có thay đổi | ARI với union | ARI với min_ball | ARI của bản tác giả |
|---|---:|---:|---:|
| Flame | 0,707171 | 0,966656 | 0,966656 |
| Pathbased | 0,711932 | 0,680335 | 0,680335 |

Trên Pathbased, min_ball cho ARI thấp hơn union. Nhóm giữ kết quả đó để phản ánh đúng cách chạy tham khảo.

## 4. Đối chiếu và diễn giải

[Toàn bộ 30 dòng điểm](../results/02_shape_datasets/scores.csv) gồm ba phương pháp chạy trực tiếp và hai phân hoạch tham khảo cho mỗi bộ. [Script đối chiếu](../src/reference02.py) tạo lại [nhãn của bản tác giả](../data/reference02.json) với seed 0, chạy Python không Cython. Notebook nạp nhãn và tính lại các điểm. Với CLASSIX, ARI giữa hai bản bằng **1 ở 12/12** cấu hình. Điều này xác nhận phân hoạch trùng nhau, dù ID cụm có thể khác nhau.

| Bộ dữ liệu | ARI trong Bảng 5 (DBSCAN / Distance / Density) | DBSCAN | Distance nhóm = tác giả | Density nhóm = tác giả |
|---|---|---:|---:|---:|
| Aggregation | 0,90 / 0,92 / 0,96 | 0,901835 | 0,915976 | **0,964185** |
| Compound | 0,92 / 0,82 / 0,85 | **0,916403** | 0,820885 | 0,845842 |
| Flame | 0,84 / 0,87 / 0,97 | 0,836236 | 0,869513 | **0,966656** |
| Jain | 0,94 / 1,00 / 1,00 | 0,938058 | **1** | **1** |
| Pathbased | 0,75 / 0,61 / 0,68 | **0,745579** | 0,611814 | 0,680335 |
| Spiral | 1,00 / 0,97 / 1,00 | **1** | 0,970979 | **1** |

[72 so sánh](../results/02_shape_datasets/comparison.csv) với [số in trong bài](../data/table5.csv) đều khớp ở hai chữ số. Chênh lệch lớn nhất theo tỷ lệ là AMI của Distance trên Pathbased, 0,69502449 so với 0,70, tức khoảng 0,710787%. Các chênh lệch đều nằm trong sai số làm tròn của bảng. ACC và NMI chỉ được báo cáo bổ sung. DBSCAN dùng scikit-learn, không có cột đối chiếu với một phiên bản DBSCAN do tác giả tự cài.

So giữa hai bản CLASSIX trên 48 ô có đối chiếu, chênh lệch tuyệt đối lớn nhất là khoảng $2{,}22 \times 10^{-16}$ ở AMI của Compound Density. Hai bản chia cụm trùng nhau. Độ lệch ở mức chính xác số thực có thể xuất hiện khi thay thứ tự ID cụm làm đổi thứ tự cộng.

![Phân hoạch Pathbased](../results/02_shape_datasets/figures/Pathbased.png)

**Pathbased.** Trong 134 điểm nhiễu của DBSCAN có 109/110 điểm thuộc lớp thứ nhất. Nhãn −1 gần như đại diện cho cả một lớp khi ghép Hungarian. ACC đạt 0,9133 nhưng ACC_strict chỉ 0,5500 và độ phủ 55,33%. Density tách được ba cụm, phủ hết mẫu và đạt ACC_strict 0,8733. Tuy nhiên nó chia lớp thứ nhất thành hai phần 76 và 34 điểm. Distance tạo năm cụm thay vì ba. ARI cao của DBSCAN và độ phủ cao của Density phản ánh hai tiêu chí khác nhau.

**Compound.** DBSCAN để 80/399 điểm ở nhãn −1, gồm cả 50 điểm của lớp thứ nhất. ACC giảm từ 0,9248 xuống 0,7995 khi bỏ quyền ghép của nhiễu. Density có năm cụm hợp lệ cho sáu lớp và xếp 47/50 điểm của lớp thứ nhất chung với 92 điểm lớp thứ hai. Theo [so sánh chính sách ngoại lai](../results/02_shape_datasets/outliers.csv), gán lại 48 mẫu ở Distance làm ARI giảm từ 0,9261 xuống 0,8209. Với Density, 74 mẫu được gán lại và ARI giảm từ 0,9312 xuống 0,8458. Tăng độ phủ không bảo đảm tăng ARI.

**Phạm vi đo.** Thời gian là giây cho một lần fit, loại bước đọc, Z-score bên ngoài, đánh giá và vẽ. Script tham khảo lặp mười lần để đo tốc độ, đặt seed 0–9 và giới hạn luồng BLAS. Ở đây thời gian chỉ để theo dõi lần chạy, chưa tái hiện benchmark tốc độ. Các cột `pairs_*` đếm cặp tính trực tiếp ở bước gom, ghép và gán lại của nhóm. `ball_queries` đếm số tâm truy vấn cKDTree. Chi phí bên trong cây, DBSCAN và mã tham khảo không được suy đoán.

[So sánh sáu chỉ số](../results/02_shape_datasets/figures/metrics.png) · [Sai lệch tương đối](../results/02_shape_datasets/figures/relative_error.png) · [Các bản PDF để chèn báo cáo](../results/02_shape_datasets/figures/)
