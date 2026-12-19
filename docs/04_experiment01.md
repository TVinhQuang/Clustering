# Thực nghiệm 01 · Đọc kết quả và kiểm tra lại

Chạy `python -m src.experiment01` để xuất bảng và hình vào `results/01_real_datasets/rerun/`. Notebook trong dự án mặc định dùng thư mục con `notebook/`. Lệnh `python -m src.reference01` xuất bản so sánh riêng trong `rerun/`. Bản nhãn đi kèm và kết quả gốc giữ nguyên. Xem [nghiệm thu](09_verification.md).

## 1. Phạm vi và nguồn

Tái hiện **3 trong 8 bộ dữ liệu và 3 phương pháp** ở [Bảng 2, trang 15](../paper/paper.pdf#page=15). Bảng này trình bày kết quả theo cấu hình đã chọn trên các bộ dữ liệu có nhãn. Dùng lại các tham số đó giúp kiểm tra khả năng tái hiện. Kết quả chưa cho biết hiệu quả khi chọn tham số cho dữ liệu chưa biết nhãn.

- [Cấu hình nhóm](../src/config01.py) lấy giá trị từ hàm `compare_best_params` trong [exps/run_real_world.py](https://github.com/nla-group/classix/blob/45150d36d092dd17ddfb972edb5e796118771d3f/exps/run_real_world.py#L975-L1092) của CLASSIX 1.5.3. Dùng các bộ tham số cố định ở dòng 975, 1056 và 1084 của bản lưu, không chọn lại theo ARI. [Lệnh đối chiếu](../README.md#mã-nguồn-tác-giả-và-phương-pháp-đối-chiếu) kiểm tra SHA-256 của tệp này là `9768b9d5bb271040fc7ce94b8deef22d1515f5924810767fbb0b97d5b544dccf`.
- [Dữ liệu](../data/real/) là ba CSV tại `exps/data/Real_data/` của cùng bản. Thứ tự hàng và nội dung được kiểm tra theo [SHA-256](../results/01_real_datasets/config.json). Cột cuối là nhãn. Iris bỏ thêm Id. Chuẩn hóa Z-score theo từng cột với độ lệch chuẩn tổng thể, giữ nguyên hàng, không dùng nhãn trong fit.
- [Mốc so sánh](../data/table2.csv) chép từ bảng in, tách hẳn khỏi bước fit. [Nhãn đối chiếu](../data/reference01.json) do [lệnh đối chiếu](../src/reference01.py) chạy độc lập trên mã tác giả. Tệp này lưu nhãn, cấu hình và dấu kiểm tra mã nguồn. Notebook tính lại các chỉ số từ nhãn. Bản Python của tác giả chạy không bật Cython.
- [Kết quả](../results/01_real_datasets/scores.csv) có 9 dòng do nhóm chạy và 6 dòng chấm lại nhãn tham khảo. DBSCAN dùng scikit-learn cho cả hai phía nên cột nhãn tác giả riêng cho DBSCAN được để trống ở bảng sai lệch.

| Dữ liệu | Số mẫu × số cột X | DBSCAN ε | Distance (radius, min_pts) | Density (radius, min_pts) |
|---|---:|---:|---:|---:|
| Iris | 150 × 4 | 0,8 | 0,225 và 4 | 0,275 và 7 |
| Wine | 178 × 13 | 2,425 | 0,425 và 4 | 0,58 và 7 |
| Seeds | 210 × 7 | 0,875 | 0,15 và 9 | 0,25 và 7 |

Khoảng cách Euclid. DBSCAN dùng `min_samples=5`, `n_jobs=1`. CLASSIX dùng SVD, `pc1_sign="first_nonpositive"`, `extent="median_norm"`, `outliers="reassign"`. Khi ghép Distance, ngưỡng là `scale × R` với `scale=1.5`. Khi ghép Density, chỉ xét phần giao thể tích dương và kiểm tra mật độ, `scale` không tác động. Ở bản tác giả, các lựa chọn tương ứng gồm `sorting="pca"`, `post_alloc=True` và `mergeTinyGroups=True`. Seed 2026 dùng khi tạo nhãn tham khảo. Các hàm chính của nhóm xác định theo dữ liệu và thứ tự hàng, không khởi tạo ngẫu nhiên.

## 2. Dấu PC1 thay đổi điều gì?

Nếu $v$ là hướng chính thì $-v$ cũng hợp lệ. Đổi dấu bảo toàn khoảng cách nhưng đảo thứ tự duyệt của các điểm có hình chiếu khác nhau. Điểm được chọn trước sẽ giữ các mẫu chưa gán ở trong bán kính của nó. Vì thế hai thứ tự có thể làm thay đổi điểm khởi đầu nhóm, liên kết và nhãn cuối.

Mặc định `largest_loading` chọn hướng sao cho hệ số có trị tuyệt đối lớn nhất dương. Với `first_nonpositive`, nếu hình chiếu mẫu đầu tiên dương, ta đổi dấu cả trục lẫn các hình chiếu. Nếu bằng 0, giữ quy ước mặc định để trục không bị triệt tiêu. Khi bằng điểm chiếu, thứ tự hàng ban đầu được giữ nguyên. Quy ước này phụ thuộc vào hàng đầu tiên, nên tránh xáo trộn dữ liệu khi đối chiếu.

| Dữ liệu | Distance mặc định → tái hiện | Density mặc định → tái hiện |
|---|---:|---:|
| Iris | 0,56420 → 0,56420 | 0,83398 → 0,83398 |
| Wine | 0,43345 → 0,46868 | 0,62350 → 0,79922 |
| Seeds | 0,45474 → 0,69518 | 0,56847 → 0,70589 |

Các cột trên là **ARI so với nhãn thật**, chỉ thay quy ước hướng. Trên Iris, mẫu đầu đã có hình chiếu âm. Trên Wine và Seeds, quy ước mới đảo hướng. Cột `ARI_vs_author` trong [bảng chẩn đoán](../results/01_real_datasets/diagnostics.csv) dùng nhãn của tác giả làm mốc. Giá trị 1 ở cả sáu dòng nghĩa là hai bản chia cụm giống nhau dù ID cụm có thể khác.

`R = radius × mext`. Với `projection`, mext là nửa độ rộng nhỏ nhất của khoảng đối xứng quanh 0 chứa ít nhất nửa số hình chiếu. Với `median_norm`, mext là trung vị khoảng cách của các mẫu đến tâm trên đủ các chiều. [Ví dụ sáu điểm](03_classix_implementation.md) cho thấy cùng radius có thể dẫn tới hai bán kính khác nhau.

## 3. Vì sao dùng tham số Beta $(d+1)/2$?

[Mục 3.3.2 trang 6](../paper/paper.pdf#page=6) in tham số đầu của hàm Beta không đầy đủ chính quy là $d/2+1$. Với hai quả cầu bán kính $R>0$ có tâm cách nhau $s$, đặt $u=s/(2R)$. Khi $0\le u<1$, phần giao gồm hai chỏm bằng nhau. Lát cắt tại tọa độ chuẩn hóa $t$ có bán kính tỷ lệ với $\sqrt{1-t^2}$ và có $d-1$ chiều. Vì vậy tỷ lệ giao trên một quả cầu là

$$
f = \frac{\int_u^1 (1-t^2)^{(d-1)/2}\,dt}
         {\int_0^1 (1-t^2)^{(d-1)/2}\,dt}
  = I_{1-u^2}\left(\frac{d+1}{2},\frac12\right).
$$

Đặt $z=1-t^2$, tích phân có dạng $z^{(d-1)/2}(1-z)^{-1/2}/2$. Theo định nghĩa Beta, số mũ của $z$ bằng $a-1$, do đó $a=(d+1)/2$. Hệ số $\Gamma(d/2+1)$ trong thể tích một quả cầu vẫn đúng. Hai vị trí này có vai trò khác nhau. Khi $d=1$ và $s=R$, hai đoạn độ dài $2R$ giao nhau trên đoạn dài $R$. Công thức trong mã cho $f=0,5$, còn tham số in ở trang 6 cho xấp xỉ $0,391$. Vì vậy nhóm giữ công thức suy ra từ lát cắt và ghi nhận khác biệt với bản PDF này.

Thể tích hợp theo cùng đơn vị bằng $2-f$. Gọi $n_I$ và $n_U$ là số mẫu trong phần giao và hợp. Nhóm ghép khi $n_I(2-f)\ge n_U f$, với dung sai làm tròn số thực rất nhỏ. Hai quả cầu tiếp xúc ngoài hoặc cách xa hơn có thể tích giao bằng 0, nên bỏ qua. [Kiểm thử tích phân](../src/tests/test_explain.py) đối chiếu với tích phân số trên các chiều 1, 2, 3, 4, 7, 13. [Kiểm thử vét cạn](../src/tests/test_exhaustive.py) dùng seed 1984 và công thức hình học trực tiếp 1–3 chiều, 240 bộ dữ liệu × 2 cách ghép.

## 4. Đọc đường ghép và thống kê

- `group_labels_[i]` trả ID nhóm của mẫu i theo thứ tự gốc. `group_sizes_[g]` là kích thước nhóm g. `start_indices_[g]` là hàng mở nhóm.
- `merge_edges_` chỉ lưu cặp thực sự đã nối hai thành phần khác nhau. Các cạnh là một rừng cây với số cạnh bằng số nhóm trừ số thành phần trước xử lý nhiễu. `group_path(g,h)` trả đường đi trong rừng này hoặc danh sách trống nếu chưa liên thông. Đây là đường chứng minh sự liên thông, không bảo đảm ngắn nhất trong đồ thị đủ.
- Trên Iris Density, đường `[0, 3, 1]` đi qua ba nhóm có điểm mở tại hàng 22, 47 và 13, đánh số từ 0. Nhóm 2 được gán lại cho nhóm 4 ở giai đoạn sau. `reassignment_edges_` lưu riêng các cặp như vậy. Cùng nhãn cuối chưa đủ để kết luận hai nhóm đã nối nhau khi ghép.
- `noise` gán nhãn −1 cho các cụm dưới `min_pts`. `reassign` gán từng nhóm của cụm nhỏ cho cụm lớn có điểm mở gần nhất. Nếu không có cụm đủ lớn, tất cả vẫn là nhiễu. `n_small_points_` đếm điểm trong các cụm nhỏ trước xử lý, `n_noise_` đếm điểm còn nhãn −1 sau xử lý. Trên Seeds Distance, 175/210 mẫu thuộc cụm nhỏ trước gán lại. Cần chú ý mức phụ thuộc này khi diễn giải ARI.
- `distance_count_` giữ nghĩa cũ là số cặp đo khi gom. `distance_counts_` tách số cặp đo trực tiếp khi gom, khi xét hai điểm đầu và khi gán lại bằng bình phương khoảng cách. `n_ball_queries_` đếm số tâm truy vấn bằng cKDTree. Cây không công bố số cặp đã đo nội bộ, vì vậy tổng ba bộ đếm không bao gồm công việc đó, SVD, thao tác tính mext hoặc predict.
- `timings_` ghi giây theo đồng hồ đơn điệu cho chuẩn bị (gồm kiểm tra tham số), gom, ghép, xử lý nhiễu và hoàn tất nhãn. `fit_time_` đo từ đầu fit đến khi hoàn tất trạng thái mô hình. Không tính tải CSV, Z-score, đánh giá, W&B, chạy mã tác giả hay lượt chẩn đoán đổi dấu. Mỗi thời gian là một quan sát trên máy chạy, không phải phép so sánh tốc độ.

## 5. Đánh giá và sai lệch

Tính trên toàn bộ mẫu, tính −1 như một nhãn dự đoán trong cả sáu độ đo. Chỉ loại −1 khi đếm số cụm. DBSCAN có 4, 33, 39 điểm nhiễu lần lượt trên Iris, Wine, Seeds. ACC ghép một-một bằng Hungarian trên bảng chéo, mẫu không ghép được vẫn nằm trong mẫu số. NMI dùng trung bình cộng và VM dùng β = 1 nên hai cột bằng nhau theo định nghĩa.

[Bảng sai lệch](../results/01_real_datasets/comparison.csv) ghi $100|x-p|/|p|$ với $x$ là điểm chưa làm tròn và $p$ là giá trị báo cáo. Nếu $p=0$, để trống. ACC và NMI không có giá trị ở Bảng 2. Cả 36 ô ARI, AMI, FMI, VM đều khớp sau khi làm tròn đến hai chữ số. Sai lệch tương đối lớn nhất là 0,9425% ở DBSCAN trên Wine (ARI 0,435853 so với 0,44). Mức chênh này nằm trong độ chính xác in của bảng.

Density đạt ARI cao nhất trong ba phương pháp trên cả ba bộ. Trên Seeds, ARI chỉ cao hơn Distance khoảng 0,0107, trong khi AMI thấp hơn khoảng 0,0048. Cần phân biệt xếp hạng theo từng chỉ số và tránh suy rộng sang dữ liệu khác. Hai biến thể còn khác cả radius và min_pts nên đây chưa phải thử nghiệm tách riêng tác động của cách ghép.

## 6. Khi nào gán lại cụm nhỏ ảnh hưởng mạnh?

[Chạy phụ](../results/01_real_datasets/outliers.csv) dùng cùng dữ liệu và tham số, kiểm tra nhãn sau khi gom và ghép trùng nhau rồi mới so hai chính sách ngoại lai. Cột độ phủ dưới đây tính khi giữ nhiễu. Sau khi gán lại, cả sáu cấu hình đều phủ 100% mẫu.

| Cấu hình | Điểm thuộc cụm nhỏ | Độ phủ khi giữ nhiễu | ARI noise | ARI reassign |
|---|---:|---:|---:|---:|
| Iris Distance | 11/150 | 92,67% | 0,5290 | 0,5642 |
| Iris Density | 33/150 | 78,00% | 0,5922 | 0,8340 |
| Wine Distance | 53/178 | 70,22% | 0,3460 | 0,4687 |
| Wine Density | 98/178 | 44,94% | 0,3033 | 0,7992 |
| Seeds Distance | 175/210 | 16,67% | 0,0181 | 0,6952 |
| Seeds Density | 136/210 | 35,24% | 0,0985 | 0,7059 |

**Seeds Distance** chỉ còn 35 mẫu có cụm hợp lệ nếu giữ nhiễu. Khi cùng 175 mẫu mang nhãn −1, ARI coi chúng là một tập cùng nhãn, kể cả các cặp thuộc hai lớp khác nhau. Gán lại theo từng nhóm mở rộng các cụm đủ lớn và làm ARI tăng 0,6771. Có tới 83,33% mẫu phụ thuộc vào bước này. Đó là lý do cần báo cáo cả độ phủ và số mẫu cụm nhỏ bên cạnh điểm cuối. [Compound ở thực nghiệm 02](05_experiment02.md) minh họa trường hợp ngược lại. Kiểm tra phụ này tách riêng chính sách ngoại lai. Thực nghiệm 03 về điểm đại diện vẫn chưa triển khai.

Trong [scores.csv](../results/01_real_datasets/scores.csv), `noise_ratio` bằng số mẫu −1 chia tổng số mẫu. `coverage` bằng 1 trừ tỷ lệ đó. Chỉ số phụ `ACC_strict` dùng Hungarian trên các cụm hợp lệ và chia số ghép đúng cho toàn bộ số mẫu. Cách tính giống nhau ở mọi phương pháp. Trên Seeds Distance khi giữ nhiễu, ACC là 0,4048 nhưng ACC_strict chỉ 0,1619.

## 7. Hình cho báo cáo

Các hình [Iris](../results/01_real_datasets/figures/Iris.png), [Wine](../results/01_real_datasets/figures/Wine.png) và [Seeds](../results/01_real_datasets/figures/Seeds.png) dùng PCA hai chiều **sau khi phân cụm**. Mỗi bộ chỉ chiếu một lần để dùng chung tọa độ cho bốn khung. Các mô hình nhận lần lượt 4, 13 và 7 đặc trưng. Với Wine, hai thành phần đầu chỉ giữ khoảng 55,4% phương sai, nên không thể suy ra toàn bộ khoảng cách từ hình. Màu căn theo lớp thật để so sánh sau khi fit. Dấu × chỉ nhiễu.

![So sánh trên Seeds](../results/01_real_datasets/figures/Seeds.png)

[Điểm của sáu chỉ số](../results/01_real_datasets/figures/metrics.png) · [Sai lệch tương đối](../results/01_real_datasets/figures/relative_error.png) · [Thư mục hình PNG 360 dpi và PDF](../results/01_real_datasets/figures/)
