# Thực nghiệm 04 · Đánh giá trên dữ liệu mới: Breast Cancer Wisconsin (Diagnostic)

## 1. Dữ liệu và bài toán

Thực nghiệm đánh giá khả năng phân cụm của CLASSIX trên một bộ dữ liệu ngoài bài báo là **Breast Cancer Wisconsin (Diagnostic)** ([UCI ID 17](https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic)): $n = 569$ mẫu, $d = 30$ thuộc tính số thực mô tả nhân tế bào, gồm 2 lớp (`benign`: 357 mẫu, `malignant`: 212 mẫu).

- Tệp dữ liệu lưu tại [BreastCancer.csv](../data/real/BreastCancer.csv) và được kiểm tra SHA-256 trước khi nạp qua [load_breast_cancer](../src/data.py).
- Tất cả 30 đặc trưng có thang đo chênh lệch nhiều bậc độ lớn (ví dụ độ nhẵn trung bình ~0,09 so với diện tích xấu nhất ~880) nên được chuẩn hóa Z-score (`ddof=0`) từng cột, giữ nguyên thứ tự hàng và không dùng nhãn thật khi chuẩn hóa hay chọn tham số.

[Notebook marimo](../notebooks/04_new_dataset.py) · [Notebook Colab](../notebooks/04_new_dataset.ipynb) · [Mã thực nghiệm](../src/experiment04.py) · [Kết quả đầy đủ](../results/04_new_dataset/)

## 2. Giao thức chọn siêu tham số không giám sát

Khác với Thực nghiệm 01 và 02 (dùng bộ tham số cố định đã công bố trong bài báo), một dữ liệu mới chưa có tham số sẵn đòi hỏi quy trình chọn **mù nhãn thật $y$**. Lưới tìm kiếm ([config04.py](../src/config04.py)) quét:

- **DBSCAN**: `eps` ∈ `[1,50; 5,50]` (bước 0,25) × `min_samples` ∈ `{5, 10, 15}`.
- **CLASSIX Distance**: `radius` ∈ `[0,200; 0,600]` (bước 0,025) × `min_pts` ∈ `{5, 10, 15}`, `scale = 1,5`, `extent = "median_norm"`, `outliers = "reassign"`.
- **CLASSIX Density (`union` và `min_ball`)**: `radius` ∈ `[0,300; 0,800]` (bước 0,025) × `min_pts` ∈ `{5, 10, 15}`.
- **K-Means++ (`k=2`)**: mốc tham khảo biết trước số lớp $k = 2$.

**Tiêu chí chọn (`unsupervised_balanced`).** Tối đa hóa chỉ số **Silhouette nội bộ** (tính trên các mẫu hợp lệ khác nhiễu) trong số các cấu hình có ít nhất 2 cụm, kích thước cụm nhỏ nhất đạt $\ge \lceil 0{,}05 n \rceil = 29$ mẫu và độ phủ $\ge 80\%$ (nếu phương pháp không có cấu hình nào đạt độ phủ $80\%$ khi tách $\ge 2$ cụm, nới ngưỡng sang kích thước cụm $\ge 10$ và độ phủ $\ge 50\%$). Giao thức cũng ghi lại phương án Silhouette không ràng buộc để chỉ ra **bẫy phân mảnh ngoại lai**, và phương án **Oracle hậu nghiệm** (chọn theo ARI lớn nhất trên lưới) để đo khoảng cách với cận trên lý thuyết.

## 3. Kết quả tổng hợp

Số liệu trích từ [scores.csv](../results/04_new_dataset/scores.csv):

| Phương pháp | Chế độ chọn | Tham số | Cụm | Cụm nhỏ nhất | Độ phủ | Silhouette | ACC | ARI | AMI |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| K-Means++ | `fixed_k2` | `n_clusters=2` | 2 | 194 | 1,000 | 0,343 | 0,905 | 0,653625 | 0,531774 |
| DBSCAN | `unsupervised_relaxed_cov50` | `eps=2.5, min_samples=10` | 2 | 17 | 0,536 | 0,294 | 0,733 | 0,264893 | 0,230862 |
| **CLASSIX Distance** | `unsupervised_balanced` | `radius=0.3, min_pts=5` | 2 | 168 | **1,000** | 0,334 | **0,919** | **0,699079** | **0,634167** |
| CLASSIX Density (`union`) | `unsupervised_balanced` | `radius=0.45, min_pts=5` | 2 | 143 | 1,000 | 0,336 | 0,879 | 0,566254 | 0,536392 |
| CLASSIX Density (`min_ball`) | `unsupervised_balanced` | `radius=0.45, min_pts=5` | 2 | 143 | 1,000 | 0,336 | 0,879 | 0,566254 | 0,536392 |
| CLASSIX Centroid (ablation) | `ablation_on_selected` | `radius=0.3, min_pts=5` | 2 | 169 | 1,000 | 0,333 | **0,921** | **0,705112** | **0,639485** |
| CLASSIX Distance (Oracle) | `oracle_posthoc` | `radius=0.3, min_pts=5` | 2 | 168 | 1,000 | 0,334 | 0,919 | 0,699079 | 0,634167 |
| CLASSIX Density (Oracle) | `oracle_posthoc` | `radius=0.5, min_pts=10` | 2 | 166 | 1,000 | 0,328 | 0,909 | 0,663606 | 0,587740 |

![Phân hoạch PCA 2D trên Breast Cancer](../results/04_new_dataset/figures/BreastCancer_pca.png)

![So sánh các chỉ số trên Breast Cancer](../results/04_new_dataset/figures/metrics_comparison.png)

## 4. Phân tích chuyên sâu trên không gian 30 chiều

1. **CLASSIX Distance vượt K-Means++ và bỏ xa DBSCAN mà không cần biết trước $k = 2$.** Chọn hoàn toàn không giám sát (`radius = 0,3, min_pts = 5`) cho đúng cấu hình đạt đỉnh Oracle (`ARI = 0,6991`, `ACC = 0,9192`), cao hơn K-Means++ với $k=2$ cho trước (`ARI = 0,6536`, `ACC = 0,9051`). Trong khi đó, DBSCAN gặp khó khăn nghiêm trọng vì lớp Malignant có phương sai lớn hơn hẳn lớp Benign trong 30 chiều: ở `eps <= 2,50`, DBSCAN đánh dấu gần nửa tập dữ liệu thành nhiễu (264/569 mẫu, độ phủ 53,6%, `ARI = 0,2649`), còn khi tăng `eps >= 2,75`, toàn bộ các điểm chính nhập làm 1 cụm lớn.
2. **Kiểm chứng thực nghiệm nhận xét Mục 3.3.2 (lời nguyền số chiều cho ghép theo mật độ).** Ở $d = 30$, thể tích phần giao hai quả cầu $R$-ball giảm cực nhanh theo khoảng cách tâm: trong [diagnostics.csv](../results/04_new_dataset/diagnostics.csv), trên 220 cặp có giao khác rỗng ở `radius = 0,45`, tỷ lệ thể tích giao $f$ có trung bình chỉ `0,000426`, trung vị `0,000103` và cực đại `0,002981` (trung bình chỉ có 1,34 điểm nằm trong vùng giao). Vì $f \ll 1$, bất cứ cặp quả cầu nào có tối thiểu 1 điểm giao đều dễ dàng thỏa mãn cả hai quy tắc `union` lẫn `min_ball` — giải thích vì sao `density_union` và `density_min_ball` cho kết quả **trùng khớp 100%** trên dữ liệu này, và vì sao Density cần `radius` lớn hơn (0,45–0,50) mới ghép được cụm thay vì sụp về 1 cụm ở `radius = 0,30`.
3. **Bẫy Silhouette không ràng buộc.** Nếu tối đa hóa Silhouette mà không đặt ngưỡng kích thước cụm tối thiểu 5%, cả Distance (`radius = 0,475`: `Sil = 0,452`, `ARI = 0,036`) lẫn Density (`radius = 0,70`: `Sil = 0,440`, `ARI = 0,041`) đều tách ra một cụm tí hon gồm 14–16 mẫu ngoại lai xa tâm khỏi phần còn lại 553–555 mẫu, làm Silhouette tăng giả tạo trong khi phân hoạch mất hoàn toàn ý nghĩa phân tách hai lớp bệnh lý.
4. **Vai trò quyết định của bước gán lại cụm nhỏ (`outliers="reassign"`).** Theo [outliers.csv](../results/04_new_dataset/outliers.csv), trong không gian 30 chiều có tới 359/569 mẫu (63,1%) ở Distance và 362/569 mẫu (63,6%) ở Density ban đầu nằm trong các cụm nhỏ dưới `min_pts`. Nhờ gán lại về điểm khởi đầu cụm lớn gần nhất, ARI tăng từ 0,1333 lên 0,6991 ở Distance (+0,5658) và từ 0,1305 lên 0,5663 ở Density (+0,4358).
5. **Tổng quát hóa ngoài mẫu (`predict` trên chia 80/20).** Theo [generalization.csv](../results/04_new_dataset/generalization.csv), khi chuẩn hóa và chọn tham số mù nhãn chỉ trên tập train 80% (455 mẫu) rồi suy luận bằng `CLASSIX.predict()` trên 20% tập test (114 mẫu), CLASSIX Distance (`radius = 0,325, min_pts = 10`) đạt `ARI = 0,6238` (train) và `0,6438` (test); CLASSIX Density (`radius = 0,50, min_pts = 10`) đạt `ARI = 0,5538` (train) và `0,6734` (test).

![Độ nhạy theo bán kính trên Breast Cancer](../results/04_new_dataset/figures/sensitivity_curves.png)
