# Thực nghiệm 03 · Vai trò của điểm đại diện (Ablation Study)

## 1. Câu hỏi thiết kế và biến thí nghiệm

Trong pha ghép theo khoảng cách của CLASSIX ([Mục 3.3.1, trang 5](../paper/paper.pdf#page=5)), mỗi nhóm ban đầu $G_i$ được đại diện bởi **điểm khởi đầu** $x_{s(i)}$ — điểm chưa được gán đầu tiên khi duyệt theo thứ tự hình chiếu PC1 tăng dần. Về mặt hình học, $x_{s(i)}$ nằm ở biên trái (theo hướng $v_1$) của quả cầu bán kính $R$, chứ không phải tâm khối của nhóm.

Thí nghiệm này kiểm tra giả thuyết: *nếu giữ nguyên toàn bộ tiền xử lý, tập nhóm ban đầu $G_0, \dots, G_{\ell-1}$, bán kính $R$, ngưỡng ghép $\text{scale} \cdot R$, `min_pts` và chính sách xử lý ngoại lai, chỉ thay đại diện của $G_i$ trong pha ghép từ $x_{s(i)}$ sang **trọng tâm nhóm** $\mu_i = \frac{1}{|G_i|}\sum_{x \in G_i} x$, chất lượng phân cụm và cấu trúc đồ thị ghép thay đổi ra sao?*

[Notebook marimo](../notebooks/03_ablation_representative.py) · [Notebook Colab](../notebooks/03_ablation_representative.ipynb) · [Mã thực nghiệm](../src/experiment03.py) · [Kết quả đầy đủ](../results/03_ablation_representative/)

## 2. Cơ chế cài đặt và tính đúng đắn hình học

Một chi tiết thuật toán quan trọng khi chuyển sang trọng tâm là **thứ tự hình chiếu PC1**:

- Với `start`, các điểm khởi đầu giữ nguyên thứ tự hình chiếu $\alpha_{s(0)} \le \dots \le \alpha_{s(\ell-1)}$ nên bộ lọc `window_end` có thể duyệt trực tiếp.
- Với `centroid`, trong không gian từ 2 chiều trở lên, hình chiếu trọng tâm $\bar{\alpha}_i = \mu_i^T v_1$ **không còn bảo toàn thứ tự đơn điệu** theo chỉ số nhóm $i$ (nhóm $G_0$ mở trước tại $\alpha_{s(0)}$ có thể kéo trọng tâm sang phải vượt qua điểm khởi đầu của nhóm $G_1$ nằm lệch theo trục vuông góc với $v_1$).
- Do bất đẳng thức Cauchy–Schwarz $|\bar{\alpha}_i - \bar{\alpha}_j| = |v_1^T(\mu_i - \mu_j)| \le \|\mu_i - \mu_j\|$ vẫn đúng cho trọng tâm, [hàm ghép nhóm](../src/merging.py) sắp lại các trọng tâm theo $\bar{\alpha}$ trước khi áp dụng cửa sổ trượt và ánh xạ cạnh về ID nhóm gốc. [Kiểm thử vét cạn](../src/tests/test_ablation.py) xác nhận kết quả khớp tuyệt đối với duyệt mọi cặp trên 240 thử nghiệm ngẫu nhiên 1D–3D và trường hợp 2D đảo thứ tự hình chiếu.

Trong [thực nghiệm](../src/experiment03.py), hai biến thể `start` và `centroid` được kiểm tra bắt buộc phải sinh cùng `group_labels_` và `start_indices_` trên cả 9 bộ dữ liệu.

## 3. Kết quả tại cấu hình cố định (`scale = 1,5`)

Bảng dưới tóm tắt số liệu từ [comparison.csv](../results/03_ablation_representative/comparison.csv), đo độ dịch chuyển trung bình $\|x_{s(i)} - \mu_i\| / R$, số cạnh đồ thị ngưỡng chuẩn hóa (không phụ thuộc thứ tự duyệt cây khung), số cụm và ARI.

| Dữ liệu | Nhóm | Dịch chuyển TB / R | Cạnh đồ thị (`start` → `centroid`) | Cụm (`start` → `centroid`) | ARI `start` | ARI `centroid` | ΔARI |
|---|---:|---:|---:|---:|---:|---:|---:|
| Iris | 74 | 0,186 | 102 → 119 | 4 → 3 | 0,564204 | 0,562087 | −0,002117 |
| Wine | 158 | 0,055 | 243 → 251 | 2 → 2 | 0,468680 | 0,461004 | −0,007676 |
| Seeds | 192 | 0,037 | 74 → 72 | 3 → 3 | 0,695184 | 0,684235 | −0,010949 |
| Aggregation | 209 | 0,376 | 327 → 368 | 6 → 5 | 0,915976 | 0,808943 | −0,107033 |
| Compound | 172 | 0,196 | 180 → 184 | 6 → 9 | 0,820885 | 0,820734 | −0,000152 |
| Flame | 87 | 0,339 | 126 → 129 | 2 → 1 | 0,869513 | 0,000000 | **−0,869513** |
| Jain | 43 | 0,413 | 68 → 68 | 2 → 3 | 1,000000 | 0,944570 | −0,055430 |
| Pathbased | 112 | 0,282 | 113 → 120 | 5 → 5 | 0,611814 | 0,582305 | −0,029509 |
| Spiral | 68 | 0,390 | 63 → 64 | 3 → 6 | 0,970979 | 0,731540 | −0,239439 |

![Chênh lệch ARI khi thay điểm đại diện](../results/03_ablation_representative/figures/ablation_ari_delta.png)

### Ba phát hiện chính tại `scale = 1,5`

1. **Giảm ARI trên toàn bộ 9/9 bộ dữ liệu khi giữ nguyên tham số cố định.** Trên các bộ có khe hở hẹp hoặc dải cong (Shape), mức dịch chuyển trọng tâm lớn (0,28–0,41 lần bán kính $R$), làm thay đổi tập cạnh của đồ thị ghép.
2. **Hiệu ứng bắc cầu trên Flame (`0,8695 → 0,0000`) và Aggregation (`0,9160 → 0,8089`).** Số cạnh ngưỡng tăng thêm không quyết định kết quả. Điều quyết định là các cạnh nối hai thành phần khác nhau: 4 cạnh trên Flame và 1 cạnh trên Aggregation. Trên Spiral, cả 3 cạnh chỉ có ở điểm khởi đầu đều bị mất, làm đứt chuỗi.
3. **Hiệu ứng đứt chuỗi trên Spiral (`0,9710 → 0,7315`) và Jain (`1,0000 → 0,9446`).** Dọc theo nhánh xoắn cong của Spiral, trọng tâm bị kéo lệch vào phía tâm cung tròn hoặc về phía vùng đặc hơn của nhóm, làm đứt liên kết dọc đường cong và tách 3 vòng xoắn thành 6 đoạn (dù tổng số cạnh ngưỡng tăng từ 63 lên 64 nhờ thêm cạnh ở vùng khác).

![Ba bộ dữ liệu biến động mạnh nhất](../results/03_ablation_representative/figures/representative_cases.png)

## 4. Phá vỡ bất biến tại `scale = 1,0` và độ nhạy khi quét `scale ∈ [1,0; 2,0]`

Trong CLASSIX nguyên bản, bởi vì mọi điểm khởi đầu khác nhau $x_{s(i)} \ne x_{s(j)}$ đều không bị gom vào nhóm mở trước, ta luôn có bất biến $\|x_{s(i)} - x_{s(j)}\| > R$. Hệ quả là tại `scale = 1,0`, biến thể `start` **luôn có 0 cạnh ghép trên cả 9 bộ dữ liệu**. Ngược lại, trọng tâm $\mu_i$ có thể tiến sát về phía nhóm kế cận nên khoảng cách $\|\mu_i - \mu_j\|$ có thể nhỏ hơn $R$: tại `scale = 1,0`, `centroid` đã tạo từ 2 cạnh (Seeds) đến 42 cạnh (Aggregation).

Tuy nhiên, khi cho phép quét lại hệ số `scale` trong $[1,0; 2,0]$ ([scale_sweep.csv](../results/03_ablation_representative/scale_sweep.csv)), `centroid` không hẳn kém hơn về mặt biểu diễn hình học — vấn đề nằm ở **độ lệch thang đo hiệu dụng**:

- Trên **5/9 bộ dữ liệu** (*Iris*: 0,609 tại `scale=1,3` so với 0,568; *Wine*: 0,629 tại `1,0` so với 0,497; *Compound*: 0,850 tại `1,4` so với 0,821; *Pathbased*: 0,639 tại `1,8` so với 0,612; *Spiral*: 1,000 tại `1,6` so với 0,971), `centroid` đạt đỉnh ARI cao hơn `start` nếu điều chỉnh `scale`.
- Trên **Flame** và **Aggregation**, đỉnh của `centroid` vẫn thấp hơn `start` (0,807 so với 0,870 và 0,869 so với 0,916).

![Độ nhạy theo hệ số scale](../results/03_ablation_representative/figures/scale_sweep.png)

## 5. Kết luận cho thiết kế thuật toán

Điểm khởi đầu $x_{s(i)}$ trong CLASSIX không chỉ là mẹo tiết kiệm bộ nhớ mà còn mang lại hai lợi ích cấu trúc: (i) giữ thứ tự hình chiếu PC1 sẵn có mà không cần tính lại hay sắp lại đại diện nhóm, và (ii) bảo đảm chặn dưới $\|x_{s(i)} - x_{s(j)}\| > R$ giúp `scale ∈ [1, 2]` có ý nghĩa nhất quán là hệ số chồng lấn giữa hai quả cầu $R$-ball. Khi thay bằng trọng tâm, thuật toán vừa mất chi phí tính/sắp lại trọng tâm, vừa đánh mất sự ổn định của ngưỡng `scale = 1,5` mặc định.
