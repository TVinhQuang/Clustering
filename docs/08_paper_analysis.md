# CLASSIX · Từ cách gom điểm đến kết quả phân cụm

*Phần A · Phân cụm và ứng dụng*

> **Cách đọc các số liệu.** Các ví dụ WDBC trong phần A, kể cả hai PDF do nhóm soạn, dùng [giao thức bổ sung của nhóm](07_experiment04.md#doi-chieu-nhom), lưới 228 cấu hình. Mốc chính của TN04 vẫn là [lưới 834 cấu hình](../results/04_new_dataset/scores.csv). Các nhận xét về thay đổi scale dùng [quét 198 cấu hình của TN03](06_ablation_study.md#quet-scale). Ký hiệu τ trong phần thuật toán chỉ min_pts. Trong phân tích hậu nghiệm TN04, τ là tỷ lệ cụm nhỏ nhất. Không quy đổi hai đại lượng này.

[Bản PDF chi tiết](CLASSIX_Paper_Analysis.pdf) · [Bản IEEE](paper_analysis_ieee/CLASSIX_Paper_Analysis_IEEE.pdf) · [Cách ghép vào báo cáo](paper_analysis_ieee/README.md) · [Mã kiểm chứng](paper_analysis_assets/verification.py) · [Bài báo](../paper/paper.pdf)

Từ thư mục gốc, chạy `python -m docs.paper_analysis_assets.verification` để kiểm tra các ví dụ tính tay, hình trên Flame và các bảng đối chiếu. Hai PDF giữ nguyên bản nhóm tại [a0d3088](https://github.com/TVinhQuang/Clustering/tree/a0d30885fa3ca34136614eb2bb890927f087da8f). Hướng dẫn trong bản Markdown áp dụng cho cấu trúc thư mục hiện tại.

| Yêu cầu | Trang trong bản PDF chi tiết |
|---|---|
| A1. Bài toán đón xe, K-Means, DBSCAN và đóng góp của CLASSIX | 1–2 |
| A2. Bài toán, sơ đồ, ký hiệu, các bước và ví dụ | 3–10 |
| A2. Cận khoảng cách, xác suất có điều kiện và độ phức tạp | 11–14 |
| A3. Điểm mạnh, hạn chế, giả định, hướng phát triển | 15–20 |
| Kết luận, cách kiểm chứng và tài liệu tham khảo | 21 |

## A1 · 01    /    BỐI CẢNH NGHIÊN CỨU · Chia khu vực đón xe như thế nào?

Hai hành khách đứng ở hai đầu một con đường ven sông có thể cách nhau khá xa. Nếu suốt dọc đường đều có người đón xe, liệu có hợp lý khi xếp cả con đường vào cùng một khu vực?

### Bài toán đặt ra từ bản đồ đón xe

Giả sử một hãng xe muốn biết nên bố trí tài xế ở đâu vào giờ cao điểm. Trên bản đồ, mỗi chấm là một lượt đón khách, với hai tọa độ tính bằng mét. Quanh bến xe, các chấm nằm sát nhau. Dọc bờ sông, chúng trải dài theo con đường uốn cong. Hãng có tọa độ của từng lượt đón, nhưng chưa biết nên chia bản đồ thành bao nhiêu khu vực.

Khó khăn đầu tiên là chọn khoảng cách để nối các điểm. Nếu chỉ nối những điểm rất gần nhau, ta có thể chia con đường ven sông thành nhiều đoạn. Nếu nới khoảng cách, vài lượt đón nằm giữa hai bến lại có thể khiến cả hai bến nhập thành một khu. Lúc này, người điều xe sẽ muốn biết những điểm nào đã nối hai bến với nhau.

### K-Means và DBSCAN sẽ chia bản đồ này như thế nào?

**K-Means.** Trước hết, hãng phải chọn số khu vực $k$. Với $n$ điểm trong không gian $d$ chiều, gọi $p_i$ là điểm thứ $i$, $b_j$ là tâm thứ $j$ và $a_i$ là chỉ số tâm mà điểm $i$ thuộc về. K-Means tìm cách chia các điểm thành $k$ cụm khác rỗng sao cho tổng bình phương khoảng cách từ mỗi điểm đến tâm cụm của nó nhỏ nhất [1, mục 2], [2].

$$
\min_{a_i\in\{1,\ldots,k\},\ b_j\in\mathbb{R}^{d}}\ \sum_{i=1}^{n}\lVert p_i-b_{a_i}\rVert_2^2.
\tag{A1}
$$

Thuật toán Lloyd lần lượt gán điểm cho tâm gần nhất rồi tính lại tâm bằng trung bình các điểm trong cụm. Mỗi bước đều làm giá trị ở (A1) giảm hoặc giữ nguyên, nhưng kết quả còn tùy vào cách chọn tâm ban đầu. Trên bản đồ, hai đoạn của cùng một con đường có thể gần hai tâm khác nhau. Tăng $k$ giúp mỗi cụm bám sát từng đoạn hơn, trong khi hãng lại muốn quản lý cả tuyến như một khu vực.

**DBSCAN.** Xét một đĩa bán kính $\varepsilon$ quanh mỗi điểm. Nếu số điểm trong đĩa, kể cả chính điểm đang xét, đạt ngưỡng quy định thì điểm đó là điểm lõi. DBSCAN nối các điểm lõi gần nhau, thêm điểm biên và đánh dấu các điểm còn lại là nhiễu [1, mục 2], [3]. Nhờ vậy, cụm có thể men theo bờ sông. Tuy nhiên, cùng một ngưỡng có thể quá cao với ngoại ô nhưng quá thấp với trung tâm. Việc tìm láng giềng cho từng điểm cũng tốn thời gian nếu phải xét nhiều cặp.

> Chen và Güttel [1] đề xuất CLASSIX để giải quyết hai việc trong ví dụ này. Ta có thể bỏ qua những điểm chắc chắn ở xa ngay từ lúc gom nhóm và lần theo các nhóm đã nối với nhau để giải thích kết quả cuối cùng.

Nhóm phát triển ví dụ đón xe từ ghi chú 01 để minh họa bài báo *Fast and explainable clustering based on sorting* [1]. Các số (A1), (A2), … là số công thức trong bản phân tích này.

## A1 · 02    /    ĐÓNG GÓP · Vì sao phải sắp xếp trước khi gom nhóm?

Nếu sắp các điểm đón xe từ tây sang đông, khi đi đủ xa về phía đông, ta biết chắc những điểm còn lại đều nằm ngoài phạm vi đang xét. CLASSIX cũng dựa vào ý tưởng này, nhưng chọn hướng sắp xếp từ chính dữ liệu.

### Ba đóng góp chính của bài báo

**Về lý thuyết.** Hai điểm có thể ở gần nhau theo hướng đông–tây nhưng lại cách xa nhau theo hướng bắc–nam. Để ước lượng phần chênh lệch mà phép chiếu bỏ qua, hai tác giả dùng giá trị kỳ dị lớn thứ hai của ma trận dữ liệu. Với dữ liệu có phân phối Gaussian, họ còn tính xác suất một điểm thực sự nằm trong bán kính gom khi đã qua bước lọc [1, mục 4].

**Về kỹ thuật.** CLASSIX sắp các điểm theo thành phần chính thứ nhất (PC1). Mỗi nhóm bắt đầu từ một điểm có sẵn trong dữ liệu. Thuật toán dùng chính điểm đó làm đại diện khi ghép các nhóm theo khoảng cách hoặc mật độ. Nhờ lưu lại những lần ghép, ta có thể giải thích vì sao hai điểm ở xa vẫn cùng cụm. Các điểm đại diện cũng giúp gán nhãn cho mẫu mới [1, mục 3].

**Về thực nghiệm.** Hai tác giả đếm số lần tính khoảng cách, đo thời gian chạy và đối chiếu kết quả phân cụm với nhãn có sẵn. Bảng 1 cho biết nhóm đã kiểm tra lại những nội dung nào và đã thử thêm điều gì trong bốn thực nghiệm (TN01–TN04).

**Bảng 1.** Các thực nghiệm trong bài báo và phần nhóm thực hiện.

| Nội dung | Chen và Güttel [1, mục 5] | Nhóm thực hiện |
|---|---|---|
| Thời gian chạy | Thay đổi số mẫu, số chiều và bán kính trên dữ liệu Gaussian. | Đếm số phép tính theo từng bước. Nhóm chưa lặp lại toàn bộ phép đo thời gian. |
| Dữ liệu có nhãn | Thử nhiều bộ tham số trên tám bộ dữ liệu ở Bảng 2. | TN01 so sánh ba phương pháp trên ba bộ dữ liệu với tham số cố định. |
| Cụm có hình dạng phức tạp | So sánh tám bộ Shape ở Hình 10 và Bảng 5. | TN02 dùng sáu bộ Shape, so sánh ba phương pháp và xem xét cách xử lý nhiễu. |
| Thử nghiệm khác | Thử trên dữ liệu của scikit-learn, ảnh khuôn mặt và bài toán phân đoạn ảnh. | TN03 thay điểm đại diện khi ghép. TN04 thử trên một bộ dữ liệu mới có 30 đặc trưng. |

### Cùng là ngưỡng số điểm, vì sao kết quả lại khác?

DBSCAN đếm số điểm **quanh từng mẫu** để xác định điểm lõi. CLASSIX chỉ xét `min_pts` **sau khi đã ghép nhóm**. Ví dụ, nếu năm nhóm một điểm đã nối thành một cụm, cụm đó vẫn đạt ngưỡng năm mẫu. Vì vậy, tăng `min_pts` chưa chắc tách được hai bến nếu giữa chúng đã có một chuỗi nhóm nối liền.

Nhóm sử dụng các tham số trong `src/config01.py` đến `src/config04.py` cùng `src/extension04.py`. Phần xử lý cụm nhỏ nằm trong `src/outliers.py`.

## A2 · 03    /    MÔ HÌNH · Từ tọa độ ban đầu đến nhãn của từng điểm

Với bản đồ đón xe, mỗi hàng dữ liệu là một lượt đón và mỗi cột là một tọa độ. Tổng quát hơn, CLASSIX nhận $n$ mẫu, mỗi mẫu có $d$ đặc trưng số hữu hạn. Sau khi chạy, mỗi mẫu thuộc đúng một cụm hoặc được đánh dấu là nhiễu.

Gọi $I=\{1,\ldots,n\}$ là tập chỉ số của tất cả các mẫu. Sau khi xử lý các cụm nhỏ, còn $k$ cụm hợp lệ. Tập $C_j$ chứa chỉ số các mẫu trong cụm thứ $j$, còn $N$ chứa chỉ số các mẫu nhiễu. Dấu $\dot\cup$ cho biết các tập này không có phần tử chung.

$$
I=C_1\,\dot\cup\,\cdots\,\dot\cup\, C_k\,\dot\cup\,N,\qquad \widehat y_i\in\{-1,1,\ldots,k\}.
\tag{A2}
$$

Ký hiệu $\widehat y_i$ là nhãn mà thuật toán gán cho mẫu $i$. Nếu $k=0$, tất cả các mẫu đều mang nhãn $-1$. Trong công thức, nhóm đánh số từ 1. Khi dẫn kết quả từ Python, nhóm giữ cách đếm từ 0 để tiện tra lại từng hàng dữ liệu.

### CLASSIX có tối ưu một hàm mục tiêu như K-Means không?

Ở (A1), ta có thể so sánh hai cách chia cụm bằng tổng bình phương sai số. Với CLASSIX, bài báo mô tả cách lần lượt chọn điểm, gom nhóm và ghép nhóm, chứ không đưa ra một hàm mục tiêu chung cho cả quá trình. Bước tìm PC1 có bài toán tối ưu riêng. Kết quả của bước này cho ta hướng sắp xếp dữ liệu.

Trong Hình 1, hai nhánh ở giữa là hai lựa chọn. Sau khi gom điểm, ta chọn ghép theo khoảng cách (Distance) hoặc theo mật độ (Density). Nhóm chỉ dùng nhãn thật để đánh giá sau khi đã có kết quả phân cụm.

![Hình 1. Các bước trong `CLASSIX.fit` theo mục 3 của [1]. Nhóm vẽ lại sơ đồ và bổ sung cách dùng các điểm đại diện để giải thích kết quả và dự đoán nhãn cho mẫu mới.](paper_analysis_assets/01_pipeline.png)

**Hình 1.** Các bước trong `CLASSIX.fit` theo mục 3 của [1]. Nhóm vẽ lại sơ đồ và bổ sung cách dùng các điểm đại diện để giải thích kết quả và dự đoán nhãn cho mẫu mới.

Có thể theo dõi từng bước từ `src/classix.py` qua `preprocessing.py`, `aggregation.py`, `merging.py` và `outliers.py`. Các hàm tính điểm đánh giá nằm trong `src/metrics.py`.

## A2 · 04    /    KÝ HIỆU · Phân biệt điểm, nhóm và cụm

Trong phần này, “nhóm” gồm các điểm được gom quanh một điểm đại diện ở bước đầu. Một “cụm” có thể gồm nhiều nhóm nối với nhau. Hai điểm khác nhóm vì thế vẫn có thể nhận cùng nhãn cuối.

Để tiện đối chiếu với mục 3 và 4 của bài báo, Bảng 2 đặt các ký hiệu cạnh tên biến tương ứng. Nhóm dùng $i,j$ để chỉ mẫu, $a,b$ để chỉ nhóm và $h$ để chỉ thành phần liên thông. Các ký hiệu dùng riêng cho phần độ phức tạp và đánh giá sẽ được giải thích khi xuất hiện.

**Bảng 2.** Các ký hiệu thường dùng và cách tra trong mã nguồn.

| Ký hiệu | Ý nghĩa | Đối chiếu với mã nguồn |
|---|---|---|
| $p_i,x_i,\mu\in\mathbb R^d$ | Mẫu ban đầu, mẫu sau khi trừ trung bình và vectơ trung bình. Mỗi mẫu là một vectơ cột. | Dữ liệu đầu vào, `points` và `mean`. |
| $X\in\mathbb R^{n\times d}$ | Hàng thứ $i$ là $x_i^T$. Bài báo chủ yếu xét trường hợp $n\gg d$. | Ma trận đã trừ trung bình, trước khi sắp xếp. |
| $U,\Sigma,V,\sigma_j$ | Ba ma trận trong phép phân rã và giá trị kỳ dị lớn thứ $j$. | Hàm SVD rút gọn của NumPy. |
| $u_j,v_j,u_{ij},e_i$ | Cột thứ $j$ của $U$ và $V$, phần tử hàng $i$ cột $j$ của $U$ và vectơ đơn vị thứ $i$ trong cơ sở chuẩn. | Hướng $v_1$ được lưu ở `pc1_`. |
| $\alpha_i,\rho$ | Tọa độ chiếu có dấu và phép đổi từ vị trí đã sắp về hàng ban đầu. | `scores` và `order`. |
| $m,r,R,\lambda,\tau$ | Kích thước đặc trưng của dữ liệu, hệ số bán kính, bán kính thực, hệ số ghép và số mẫu tối thiểu. | `mext_`, `radius`, `radius_`, `scale` và `min_pts`. |
| $G_a,s(a),z_a,\ell$ | Chỉ số các mẫu trong nhóm $a$, vị trí điểm đầu sau sắp xếp, tọa độ điểm đầu và tổng số nhóm. | `group_labels_`, `start_indices_` và `n_groups_`. Chỉ số trong `start_indices_` đã quy về hàng gốc. |
| $D_{ab},B_a,S_a$ | Khoảng cách giữa hai tâm, quả cầu quanh tâm $a$ và chỉ số các mẫu nằm trong quả cầu đó. | Tính khoảng cách Euclid và tìm láng giềng bằng `cKDTree`. |
| $E,H_h,k_0$ | Các cạnh thỏa điều kiện ghép, thành phần liên thông thứ $h$ và số thành phần trước khi lọc. | `merge_edges_` lưu các cạnh đã nối hai thành phần. `merged_labels_` lưu nhãn sau ghép. |
| $C_j,k,N,\widehat y_i$ | Cụm thứ $j$, số cụm còn lại, tập nhiễu và nhãn của mẫu $i$. | `n_clusters_`, `n_noise_` và `labels_`. |
| $c,s,d,R,P_1,P_2,P$ | Tọa độ tâm, độ lệch chuẩn trên các trục phụ, số chiều, bán kính và ba xác suất. | Mô hình Gaussian ở mục 4.2 của [1]. |

### Vì sao phải trả nhãn về đúng thứ tự ban đầu?

Giả sử điểm đầu tiên sau khi sắp xếp vốn nằm ở hàng 22. Nếu gán nhãn vừa tìm được cho hàng 0, ta sẽ đánh giá nhầm mẫu. Tổng quát, điểm ở vị trí $t$ là $x_{(t)}=x_{\rho(t)}$. Khi điểm này thuộc nhóm $a$, chương trình ghi `original_groups[order[t]] = a` rồi tra nhãn cuối của nhóm đó.

## A2 · 05    /    CHUẨN BỊ DỮ LIỆU · Chọn trục chiếu và bán kính gom nhóm

### Đưa gốc tọa độ về giữa dữ liệu

Gọi $p_i$ là mẫu thứ $i$ sau các bước tiền xử lý của từng thực nghiệm. CLASSIX tính trung bình $\mu$ theo từng cột rồi trừ $\mu$ khỏi mỗi mẫu. Trên bản đồ, thao tác này giống như dời gốc tọa độ. Khoảng cách giữa hai điểm bất kỳ vẫn giữ nguyên.

$$
\mu=\frac{1}{n}\sum_{i=1}^{n}p_i,\quad x_i=p_i-\mu,\quad \lVert x_i-x_j\rVert_2=\lVert p_i-p_j\rVert_2.
\tag{A3}
$$

Nếu chuẩn hóa Z-score, ta còn chia mỗi cột cho độ lệch chuẩn của chính cột đó. Khi ấy, hai trục có thể thay đổi theo hai tỷ lệ khác nhau. TN01 và TN04 dùng Z-score với `ddof=0`. Trong TN02, nhóm giữ tọa độ gốc cho CLASSIX và dùng Z-score với `ddof=1` cho DBSCAN. Phần A3 sẽ cho thấy lựa chọn này ảnh hưởng thế nào đến kết quả.

### Tìm hướng mà các điểm trải rộng nhất

Nếu nhìn theo một hướng mà các điểm gần như chồng lên nhau, ta khó bỏ qua được điểm nào. Vì vậy, CLASSIX chọn hướng đơn vị $v_1$ sao cho phương sai của các tọa độ chiếu lớn nhất [1, mục 3.1], [4]. Với $n\ge d$, phép phân rã giá trị kỳ dị (SVD) rút gọn cho hai ma trận $U,V$ kích thước $n\times d$ và $d\times d$ có các cột trực chuẩn. Ma trận $\Sigma$ chứa các giá trị kỳ dị trên đường chéo.

$$
X=U\Sigma V^T,\quad \sigma_1\ge\cdots\ge\sigma_d\ge0,\qquad v_1\in\arg\max_{\lVert v\rVert_2=1}\frac{\lVert Xv\rVert_2^2}{n}.
\tag{A4}
$$

Khi biểu diễn vectơ đơn vị $v$ theo các cột của $V$, ta thấy $\lVert Xv\rVert_2^2$ là trung bình có trọng số của các $\sigma_j^2$. Mỗi trọng số bằng bình phương hệ số tương ứng của $v$ và tổng các trọng số bằng 1. Giá trị lớn nhất đạt được khi chọn cột đầu tiên $v_1$. Tọa độ chiếu của mỗi điểm lên hướng này là $\alpha_i$.

$$
\alpha_i=x_i^Tv_1=\sigma_1 u_{i1},\qquad \alpha_{\rho(1)}\le\cdots\le\alpha_{\rho(n)}.
\tag{A5}
$$

Trong `prepare_data`, nhóm lấy hàng đầu của $V^T$ bằng `vt[0]` rồi tính các hình chiếu. Nếu hai điểm có cùng hình chiếu, điểm đứng trước trong dữ liệu ban đầu vẫn đứng trước. Thuật toán chỉ dùng hình chiếu để sắp xếp và lọc, còn khoảng cách được tính trên đủ $d$ chiều.

### Bán kính thực được tính như thế nào?

Cùng một giá trị `radius` có thể ứng với hai bán kính khác nhau trên hai bộ dữ liệu. Bài báo đưa ra hai cách ước lượng kích thước $m$ của dữ liệu. Đặt $q=\lceil n/2\rceil$ và gọi $a_{[q]}$ là giá trị nhỏ thứ $q$ trong dãy $a$.

$$
m_{\mathrm{proj}}=(|\alpha_i|)_{[q]},\qquad m_{\mathrm{norm}}=\operatorname{median}_i\lVert x_i\rVert_2,\qquad R=r\,m.
\tag{A6}
$$

Người dùng chọn $r>0$. Chương trình lấy $r$ nhân với $m$ để có $R$. Mặc định, `projection` dùng độ lớn hình chiếu. Các lần tái hiện dùng `median_norm`, tức trung vị khoảng cách đến tâm. Khi $n$ chẵn, cách đầu lấy số nhỏ hơn trong hai số ở giữa, còn cách sau lấy trung bình của chúng. Nếu $m=0$, thuật toán chỉ gom các điểm trùng nhau và dừng trước bước ghép.

> Chẳng hạn, đổi cả hai trục từ mét sang kilômét làm khoảng cách và $R$ cùng giảm 1.000 lần. Nếu chỉ đổi đơn vị của một trục, các điểm từng ở gần nhau có thể không còn nằm trong cùng bán kính.

## A2 · 06    /    GOM ĐIỂM · Đến điểm nào thì có thể dừng tìm?

Sau khi sắp xếp, thuật toán chọn điểm đầu tiên chưa thuộc nhóm nào làm điểm khởi đầu của nhóm $G_a$. Gọi $s(a)$ là vị trí của điểm này và $z_a=x_{(s(a))}$ là tọa độ của nó. Các điểm chưa được gán ở phía sau sẽ vào $G_a$ nếu cách $z_a$ không quá $R$. Khi một điểm đã vào nhóm, bước gom không chuyển nó sang nhóm khác, kể cả khi gặp một tâm gần hơn.

### Bỏ qua một điểm hay bỏ qua cả đoạn còn lại?

Khoảng cách giữa hai hình chiếu không thể lớn hơn khoảng cách giữa hai điểm ban đầu. Điều này suy ra từ bất đẳng thức Cauchy–Schwarz vì $\lVert v_1\rVert_2=1$ [1, công thức (2)].

$$
|\alpha_i-\alpha_j|=|v_1^T(x_i-x_j)|\le\lVert v_1\rVert_2\,\lVert x_i-x_j\rVert_2=\lVert x_i-x_j\rVert_2.
\tag{A7}
$$

Nếu khoảng cách **trên trục chiếu** đã vượt $R$, mọi điểm phía sau cũng nằm ngoài bán kính vì các hình chiếu đã được sắp tăng dần. Ta có thể dừng ở đây. Nếu chỉ có khoảng cách **trong không gian gốc** vượt $R$, ta bỏ qua điểm đó và xét tiếp. Khi chênh lệch hình chiếu đúng bằng $R$, ta vẫn phải kiểm tra.

### Thử với sáu điểm A, B, C, D, E và F

Trong Hình 2, nhóm dùng A(0 | 0), B(0,4 | 0), C(0,6 | 2), D(0,6 | −2), E(1,2 | 0) và F(5 | 0). Dấu gạch đứng ngăn cách hai tọa độ. PC1 nằm ngang và hướng sang phải. Hoành độ trung bình là 1,3. Sau khi trừ trung bình, độ lớn các hình chiếu theo thứ tự tăng dần là 0,1 · 0,7 · 0,7 · 0,9 · 1,3 · 3,7. Giá trị thứ ba cho $m_{\mathrm{proj}}=0{,}7$.

![Hình 2. Nhóm của A khi thay đổi bán kính. Dải màu nhạt cho biết những điểm cần xét ở bên phải A. Đường tròn giới hạn vùng A có thể nhận. Nhóm giữ tọa độ ban đầu để tiện tính tay.](paper_analysis_assets/02_six_point_example.png)

**Hình 2.** Nhóm của A khi thay đổi bán kính. Dải màu nhạt cho biết những điểm cần xét ở bên phải A. Đường tròn giới hạn vùng A có thể nhận. Nhóm giữ tọa độ ban đầu để tiện tính tay.

Với $R=1$, B vào nhóm A. C và D chỉ lệch A 0,6 theo chiều ngang nhưng cách A khoảng 2,09 nên đều bị loại. Đến E, chênh lệch theo chiều ngang là 1,2 và ta có thể dừng. Nếu tăng $R$ lên 1,2 thì E nằm đúng trên đường tròn. Dừng ngay khi gặp C sẽ khiến ta bỏ sót E trong lần chạy thứ hai.

> `window_end` tìm vị trí dừng bằng tìm kiếm nhị phân và chừa một khoảng nhỏ cho sai số làm tròn. Với sáu điểm trên, `aggregate` tính khoảng cách 6 lần khi $R=1$ và 5 lần khi $R=1{,}2$.

Nguồn trong dự án · Ghi chú 02–03, `src/preprocessing.py`, `src/aggregation.py` và `src/tests/test_grouping.py`.

## A2 · 07    /    GHÉP THEO KHOẢNG CÁCH · Các nhóm nhỏ ghép thành cụm như thế nào?

Trong ví dụ vừa rồi, E có thể tự tạo nhóm hoặc vào nhóm của A ngay từ đầu. Điều thú vị là ở cả hai lần chạy, A và E vẫn thuộc cùng một cụm sau khi ghép.

### Khoảng cách giữa hai điểm khởi đầu

Mỗi điểm trong $G_a$ cách tâm $z_a$ nhiều nhất $R$. Theo bất đẳng thức tam giác, hai điểm trong cùng nhóm có thể cách nhau đến $2R$. Hai điểm khởi đầu của hai nhóm khác nhau lại luôn cách nhau hơn $R$ nếu tính toán chính xác.

$$
D_{ab}=\lVert z_a-z_b\rVert_2>R\quad(a\ne b),\qquad \max_{i,j\in G_a}\lVert x_i-x_j\rVert_2\le 2R.
\tag{A8}
$$

Giả sử nhóm $a$ hình thành trước nhóm $b$. Khi xét $z_a$, điểm $z_b$ vẫn chưa thuộc nhóm nào. Nếu $z_b$ cách $z_a$ không quá $R$ thì theo (A7), nó cũng nằm trong phạm vi cần xét trên trục chiếu. Khi đó $z_b$ đã vào nhóm $a$ và không thể trở thành điểm khởi đầu của nhóm $b$ sau này.

### Nối các nhóm gần nhau

Ở nhánh Distance, ta xem mỗi nhóm là một đỉnh của đồ thị. Hai đỉnh có cạnh nối nếu khoảng cách giữa hai điểm khởi đầu không vượt $\lambda R$, với $1\le\lambda\le2$. Ký hiệu $E_D$ là tập các cạnh này. Điều kiện $a<b$ giúp mỗi cặp chỉ xuất hiện một lần [1, mục 3.3.1].

$$
E_D=\{(a,b)\mid 1\le a<b\le\ell,\ D_{ab}\le\lambda R\}.
\tag{A9}
$$

Khi $\lambda=1$, theo (A8) không có cặp nào ghép được. Khi $\lambda=2$, hai quả cầu vừa chạm nhau cũng có thể ghép. Nhóm thường dùng $\lambda=1{,}5$. Chẳng hạn, với $R=1$ và ba tâm ở 0, 1,5 và 3 trên một trục, hai tâm ngoài cùng cách nhau tới 3 nhưng vẫn nối được qua tâm ở giữa. Ta cũng có thể áp dụng (A7) với ngưỡng $\lambda R$ để bỏ qua các cặp ở quá xa.

Tất cả các nhóm nối được với nhau, trực tiếp hoặc qua nhóm khác, tạo thành một thành phần liên thông. Nhóm dùng cấu trúc tập hợp rời (Union-Find) có nén đường đi. Ban đầu, mỗi nhóm đứng riêng. Chương trình chỉ lưu cạnh khi cạnh đó nối hai thành phần đang tách biệt. Vì mỗi lần nối làm giảm một thành phần, từ $\ell$ nhóm còn $k_0$ thành phần thì rừng cạnh lưu được có đúng $\ell-k_0$ cạnh.

### Quay lại hai điểm A và E

Với $R=1$, A và E thuộc hai nhóm khác nhau nhưng cách nhau 1,2, nhỏ hơn ngưỡng ghép 1,5. Với $R=1{,}2$, E đã thuộc nhóm A và các tâm còn lại đều cách nhau hơn 1,8. Kết quả trước khi xử lý ngoại lai ở cả hai lần đều là bốn cụm.

> Nếu giữ nguyên các nhóm và tăng $\lambda$, ta chỉ có thể thêm cạnh, nên số thành phần không tăng. Khi tăng $r$, chính các nhóm ban đầu cũng có thể thay đổi. Vì vậy, lập luận trên không còn áp dụng được.

Đối chiếu · `src/merging.py` (hàm `merge_groups`), `src/tests/test_clusters.py` và `src/tests/test_explain.py`.

## A2 · 08    /    GHÉP THEO MẬT ĐỘ · Hai vùng gần nhau có đủ điểm ở giữa để ghép?

### Vì sao phải đếm lại các điểm quanh mỗi tâm?

Hai bến xe có thể ở gần nhau nhưng đoạn đường giữa hai bến lại vắng khách. Ở nhánh Density, CLASSIX đo mật độ tại phần giao của hai vùng quanh hai tâm. Gọi $B_a$ là quả cầu đóng bán kính $R$ quanh $z_a$ và $S_a$ là tập chỉ số của tất cả các mẫu nằm trong quả cầu này.

$$
B_a=\{x\in\mathbb R^d\mid\lVert x-z_a\rVert_2\le R\},\qquad S_a=\{i\mid x_i\in B_a\},\qquad G_a\subseteq S_a.
\tag{A10}
$$

Giả sử một điểm nằm trong cả hai quả cầu. Ở bước gom, nó chỉ thuộc nhóm xét đến nó trước. Nếu lấy giao hai tập chỉ số nhóm $G_a$ và $G_b$, ta luôn được tập rỗng. Đó là lý do chương trình dùng cây tìm kiếm `cKDTree` để tìm lại **tất cả** các điểm quanh mỗi tâm, kể cả những điểm đã thuộc nhóm khác.

### Tính thể tích phần giao bằng cách cắt lát

Xét $R>0$ và $D_{ab}<2R$. Đặt $u=D_{ab}/(2R)$, gọi $V_d$ là thể tích một quả cầu và $f$ là phần thể tích mà hai quả cầu có chung, tính theo $V_d$. Khi cộng thể tích hai quả cầu, phần giao được tính hai lần nên thể tích hợp bằng $(2-f)V_d$. Ký hiệu $\Gamma$ là hàm Gamma.

$$
V_d=\frac{\pi^{d/2}R^d}{\Gamma(d/2+1)},\qquad f=\frac{\operatorname{vol}(B_a\cap B_b)}{V_d}.
\tag{A11}
$$

Tưởng tượng ta cắt vuông góc với đường nối hai tâm. Hai nửa phần giao là hai chỏm cầu đối xứng. Ở vị trí cách tâm một đoạn $tR$, lát cắt có bán kính $R\sqrt{1-t^2}$. Trong $d-1$ chiều, thể tích lát cắt tỉ lệ với bán kính lũy thừa $d-1$. Lấy thể tích một chỏm chia cho thể tích nửa quả cầu, các hệ số chung triệt tiêu [1, mục 3.3.2], [5].

$$
f=\frac{\int_u^1 (1-t^2)^{(d-1)/2}\,dt}{\int_0^1 (1-t^2)^{(d-1)/2}\,dt}=I_{1-u^2}\left(\frac{d+1}{2},\frac{1}{2}\right).
\tag{A12}
$$

Để kiểm tra các tham số trong (A12), nhóm dùng định nghĩa hàm Beta không đầy đủ chính quy hóa $I_z(a,b)$. Ở đây $a,b>0$, $0\le z\le1$ và $w$ là biến tích phân.

$$
I_z(a,b)=\frac{\int_0^z w^{a-1}(1-w)^{b-1}\,dw}{\int_0^1 w^{a-1}(1-w)^{b-1}\,dw}.
\tag{A13}
$$

Đổi biến $w=1-t^2$ trong (A12), ta được số mũ của $w$ là $(d-1)/2$. So với $a-1$ trong (A13), suy ra $a=(d+1)/2$. Trang 6 của bản arXiv v2 ghi $d/2+1$ tại vị trí này. Riêng đối số của hàm Gamma trong (A11) vẫn là $d/2+1$.

> **Thử ngay trên một trục số.** Hai đoạn thẳng dài $2R$ có tâm cách nhau $R$ sẽ chồng lên nhau đúng một nửa. Với $d=1$, (A12) cho 0,5, còn biểu thức Beta in trong bài cho khoảng 0,391. Nhóm dùng (A12) và kiểm tra thêm bằng tích phân số ở các chiều 1, 2, 3, 4, 7 và 13.

Đối chiếu · `src/merging.py`, hàm `intersection_fraction` và kiểm thử `test_volume_by_independent_cross_sections` trong `src/tests/test_explain.py`.

## A2 · 09    /    KIỂM CHỨNG TRÊN FLAME · Một điểm chung đã đủ để ghép hai nhóm?

Gọi $n_a,n_b$ là số điểm trong hai quả cầu và $n_I$ là số điểm chung. Khi đó, vùng hợp có $n_U=n_a+n_b-n_I$ điểm. Theo công thức (4) của bài báo, hai nhóm được ghép nếu mật độ vùng giao ít nhất bằng mật độ vùng hợp. Với $f>0$, nhân chéo rồi thay $n_U$ vào, ta được điều kiện `union`.

$$
\frac{n_I}{fV_d}\ge\frac{n_U}{(2-f)V_d}\quad\Longleftrightarrow\quad n_I(2-f)\ge f n_U\quad\Longleftrightarrow\quad n_I\ge f\frac{n_a+n_b}{2}.
\tag{A14}
$$

Phiên bản 1.5.3 của tác giả lại so sánh với mật độ của quả cầu thưa hơn. Vì hai quả cầu có cùng thể tích, với quy tắc `min_ball`, ta chỉ cần lấy số điểm ít hơn trong hai quả cầu nhân với $f$.

$$
n_I\ge f\min(n_a,n_b).
\tag{A15}
$$

Vì giá trị nhỏ nhất không vượt quá trung bình, cặp nào thỏa (A14) cũng thỏa (A15) trong số học chính xác. Ta chỉ xét các tâm phía trước trong khoảng $2R$ trên PC1 rồi bỏ các cặp có $D_{ab}\ge2R$ hoặc không có mẫu chung.

### Trường hợp nhóm 4 và nhóm 9 trên Flame

Hình 3 minh họa một cặp nhóm trong TN02. Với $r=0{,}2$ và $\tau=3$, ta có $R\approx0{,}9150$. Hai điểm khởi đầu nằm ở hàng 201 và 211, có tọa độ (8,35 | 27,35) và (9,05 | 26,60). Hai tâm cách nhau khoảng 1,0259.

![Hình 3. Mỗi điểm mang số thứ tự hàng trong Flame, tính từ 0. Hai đĩa chỉ có chung điểm 202.](paper_analysis_assets/03_flame_density_merging.png)

**Hình 3.** Mỗi điểm mang số thứ tự hàng trong Flame, tính từ 0. Hai đĩa chỉ có chung điểm 202.

Đĩa thứ nhất có 2 điểm, đĩa thứ hai có 5 điểm và $f\approx0{,}325598$. Với `min_ball`, một điểm chung đã vượt ngưỡng 0,6512 nên chương trình lưu cạnh (4, 9). Với `union`, ngưỡng là 1,1396, tức cần ít nhất hai điểm chung. Trong lần chạy này, hai nhóm cũng không nối được với nhau qua nhóm trung gian.

Trên Flame, đổi từ `union` sang `min_ball` làm số cụm giảm từ 4 xuống 2. Chỉ số Rand hiệu chỉnh (ARI) tăng từ 0,7072 lên 0,9667. ARI đo mức đồng thuận giữa hai cách chia cụm sau khi hiệu chỉnh yếu tố ngẫu nhiên. Kết quả chung còn phụ thuộc các cạnh khác và bước gán lại.

Nhóm dùng `data/shape/Flame.txt`, `src/config02.py`, `src/merging.py` và `results/02_shape_datasets/diagnostics.csv`.

## A2 · 10    /    ĐẦU RA VÀ GIẢI THÍCH · Vì sao hai điểm lại nhận cùng một nhãn?

### Xét kích thước cụm sau khi ghép

Sau khi ghép, ta cộng số mẫu của các nhóm trong từng thành phần liên thông. Gọi $H_h$ là tập chỉ số nhóm thuộc thành phần $h$, $M_h$ là số mẫu của thành phần đó và $h(a)$ là thành phần chứa nhóm $a$. Với ngưỡng $\tau$ (`min_pts`), ta lập tập $L$ gồm các nhóm thuộc những thành phần đủ lớn.

$$
M_h=\sum_{a\in H_h}|G_a|,\qquad L=\{a\mid M_{h(a)}\ge\tau\}.
\tag{A16}
$$

Chẳng hạn, ba nhóm có 2, 1 và 2 mẫu đã nối với nhau thì cả cụm có 5 mẫu, vừa đủ khi $\tau=5$. Mỗi điểm chỉ thuộc một nhóm nên tổng này không đếm trùng. Với những cụm nhỏ hơn ngưỡng, có hai cách xử lý.

**Giữ nhãn nhiễu.** Khi chọn `outliers="noise"`, tất cả các mẫu của cụm nhỏ nhận nhãn $-1$. Cách này cho phép xem riêng những điểm chưa thuộc cụm nào đủ lớn.

**Gán lại.** Khi chọn `outliers="reassign"` và $L$ khác rỗng, ta tìm điểm khởi đầu gần $z_a$ nhất trong số các nhóm thuộc $L$. Cả nhóm $a$ được chuyển về cụm của điểm tìm thấy. Gọi $b^*(a)$ là chỉ số nhóm đích và $q_b$ là nhãn cụm của nhóm $b$ sau khi đánh số lại.

$$
b^*(a)\in\arg\min_{b\in L}\lVert z_a-z_b\rVert_2^2,\qquad \widehat y_i=q_{b^*(a)}\quad(i\in G_a,\ a\notin L).
\tag{A17}
$$

Hai nhóm từng ở chung một cụm nhỏ có thể được chuyển đến hai cụm khác nhau. Nếu có nhiều đích cách đều, chương trình chọn đích có chỉ số nhỏ nhất. Nếu $L$ rỗng, mọi mẫu vẫn là nhiễu. Nếu có nhóm đủ lớn, thuật toán vẫn gán lại dù nhóm đó ở rất xa.

### Lần theo hai cặp nhóm trên Iris

Trong TN01, với cách ghép Density, `group_path(0, 1)` trả về đường đi 0 → 3 → 1. Ba nhóm có lần lượt 3, 12 và 5 mẫu, với điểm khởi đầu ở các hàng 22, 47 và 13. Đường đi này cho thấy nhóm 3 nối hai nhóm còn lại. Vì chương trình chỉ lưu một phần các cạnh, đây có thể chưa phải đường đi ngắn nhất.

Cũng trong lần chạy đó, nhóm 2 và nhóm 4 có cùng nhãn cuối, nhưng `group_path(2, 4)` lại trả về danh sách rỗng. Khi kiểm tra `reassignment_edges_`, nhóm tìm thấy cặp (2, 4). Hai nhóm chỉ có cùng nhãn sau bước gán lại.

### Khi có thêm một mẫu mới

Với mẫu mới $p$, trước hết ta áp dụng cùng cách tiền xử lý rồi trừ đi trung bình của tập huấn luyện. Tiếp theo, ta tìm điểm khởi đầu gần nhất trong **tất cả các nhóm**. Ký hiệu $q_a^*$ là nhãn cuối của nhóm $a$, kể cả trường hợp nhãn này bằng $-1$.

$$
a^*(p)\in\arg\min_{1\le a\le\ell}\lVert (p-\mu)-z_a\rVert_2^2,\qquad \widehat y(p)=q^*_{a^*(p)}.
\tag{A18}
$$

Hàm `predict` không tạo nhóm mới. Lúc gom, điểm thuộc nhóm đầu tiên có thể nhận nó. Lúc dự đoán, điểm lấy nhãn của tâm gần nhất. Vì thế, ngay cả khi đưa lại tập huấn luyện vào `predict`, kết quả vẫn có thể khác `labels_`.

Nguồn · [1, mục 3.4–3.5], `src/outliers.py`, `src/classix.py`, notebook 01 và `docs/04_experiment01.md`.

## A2 · 11    /    CƠ SỞ LÝ THUYẾT · Phép chiếu làm mất bao nhiêu thông tin?

Trong ví dụ sáu điểm, C và D có cùng hoành độ nhưng lại cách nhau 4 đơn vị. Nếu chỉ nhìn PC1, ta không thấy khoảng cách này. Mục 4.1 của bài báo giúp ước lượng phần chênh lệch bị bỏ qua.

### Tách khoảng cách theo từng trục

Giả sử $n\ge d\ge2$ và dữ liệu đã được trừ trung bình. Với hai vectơ đơn vị chuẩn khác nhau $e_i,e_j$ trong $\mathbb R^n$, đặt $w=e_i-e_j$. Phép nhân $X^Tw$ cho hiệu của hai mẫu $x_i-x_j$, còn $\lVert w\rVert_2^2=2$. Khi biểu diễn hiệu này theo các cột trực chuẩn của $V$ trong (A4), ta có thể cộng bình phương các thành phần theo từng trục.

$$
\lVert x_i-x_j\rVert_2^2=|\alpha_i-\alpha_j|^2+\sum_{t=2}^{d}\sigma_t^2(u_{it}-u_{jt})^2.
\tag{A19}
$$

Số hạng đầu là bình phương khoảng cách trên PC1. Phần tổng còn lại cho biết các điểm cách nhau bao nhiêu theo những hướng vuông góc với PC1, tính theo bình phương. Vì $\sigma_t\le\sigma_2$ với mọi $t\ge2$, ta có thể thay từng $\sigma_t$ trong tổng bằng $\sigma_2$ để tìm cận trên. Các cột của $U$ trực chuẩn nên $\lVert U^Tw\rVert_2$ không vượt quá $\lVert w\rVert_2$.

$$
\sum_{t=2}^{d}\sigma_t^2(u_{it}-u_{jt})^2\le\sigma_2^2\lVert U^Tw\rVert_2^2\le 2\sigma_2^2.
\tag{A20}
$$

Đặt $\Delta_{ij}=|\alpha_i-\alpha_j|$. Thay (A20) vào (A19) và lưu ý rằng tổng các số hạng bình phương luôn không âm, ta thu được công thức (5) trong bài báo [1].

$$
\Delta_{ij}^2\le\lVert x_i-x_j\rVert_2^2\le\Delta_{ij}^2+2\sigma_2^2.
\tag{A21}
$$

### Khi nào cận này hữu ích?

**Các điểm nằm trên cùng một đường thẳng.** Khi $\sigma_2=0$, hai cận trùng nhau. Với $R=1$ và ba hình chiếu lần lượt là 0, 0,4 và 1,2, ta biết ngay điểm thứ hai thuộc nhóm của điểm đầu, còn điểm cuối nằm ngoài bán kính.

**Hai điểm trùng hình chiếu.** Với C và D ở Hình 2, vế trái của (A21) bằng 0 còn bình phương khoảng cách thật là 16. Ví dụ này giải thích vì sao chương trình vẫn phải đo khoảng cách trên đủ các chiều cho các điểm còn lại sau bước lọc.

**Dữ liệu phân tán theo nhiều hướng.** Nếu $2\sigma_2^2>R^2$, ngay cả khi $\Delta_{ij}=0$, cận trên cũng không đủ để khẳng định hai điểm cách nhau không quá $R$. Tuy vậy, bước lọc vẫn có thể loại được nhiều điểm ở xa nhờ cận dưới.

> Điều kiện dừng sớm đúng với mọi hướng đơn vị. PC1 được chọn vì nó làm các hình chiếu trải rộng nhất theo tiêu chí phương sai. Từ đó chưa thể kết luận rằng PC1 luôn giúp đo ít cặp nhất hoặc cho kết quả phân cụm tốt nhất.

Xem [1, mục 4.1, tr. 8 và mục 6, tr. 19–20]. Với dữ liệu một chiều, ta chỉ còn số hạng đầu trong (A19).

## A2 · 12    /    MÔ HÌNH GAUSSIAN · Bao nhiêu điểm qua bước lọc sẽ vào nhóm?

Theo mục 4.2 của [1], xét một điểm ngẫu nhiên $Z$ có $d\ge2$ tọa độ độc lập. Tọa độ $Z_1$ có phân phối chuẩn tắc. Các tọa độ còn lại có phân phối chuẩn với trung bình 0 và độ lệch chuẩn $0<s<1$. Dữ liệu trải rộng nhất theo trục thứ nhất nên khi số mẫu đủ lớn, hướng PC1 gần trùng với trục này nhưng có thể ngược chiều. Ta chọn tâm cố định $z=(c,0,\ldots,0)^T$ và bán kính $R>0$.

### Từ khoảng cách trên một trục đến khoảng cách thật

Trước hết, điểm cần có tọa độ $Z_1$ nằm trong đoạn từ $c-R$ đến $c+R$. Gọi $P_1$ là xác suất thỏa điều kiện này, $\phi$ là hàm mật độ chuẩn tắc và $t$ là giá trị của $Z_1$.

$$
P_1=\Pr(|Z_1-c|\le R)=\int_{c-R}^{c+R}\phi(t)\,dt,\qquad \phi(t)=\frac{e^{-t^2/2}}{\sqrt{2\pi}}.
\tag{A22}
$$

Khi $Z_1=t$, riêng trục đầu đã đóng góp $(t-c)^2$ vào bình phương khoảng cách. Để điểm nằm trong quả cầu, tổng bình phương trên các trục còn lại phải không vượt quá $R^2-(t-c)^2$. Chia mỗi tọa độ còn lại cho $s$ rồi cộng bình phương, ta được biến có phân phối chi bình phương với $d-1$ bậc tự do. Gọi $F_{d-1}$ là hàm phân phối tích lũy của biến đó và $P_2$ là xác suất điểm nằm trong quả cầu.

$$
P_2=\Pr(\lVert Z-z\rVert_2\le R)=\int_{c-R}^{c+R}\phi(t)\,F_{d-1}\left(\frac{R^2-(t-c)^2}{s^2}\right)dt.
\tag{A23}
$$

Mọi điểm trong quả cầu đều qua được bước lọc. Vì vậy, nếu chỉ xét những điểm đã qua bước này, xác suất một điểm nằm trong quả cầu bằng tỷ số sau.

$$
P=\Pr(\lVert Z-z\rVert_2\le R\mid |Z_1-c|\le R)=\frac{P_2}{P_1}.
\tag{A24}
$$

### Vì sao số chiều lại quan trọng?

Với $c,R$ cố định, tăng $s$ làm đối số của $F_{d-1}$ giảm. Tăng $d$ cũng khiến điều kiện khó thỏa hơn vì tổng bình phương có thêm các số hạng không âm. Trong cả hai trường hợp, $P_1$ giữ nguyên còn $P_2$ không tăng. Bảng 3 cho thấy ở $R=0{,}5$, tỷ lệ này giảm từ 78,22% xuống còn 1,20% khi tăng từ 2 lên 10 chiều.

**Bảng 3.** Xác suất một điểm nằm trong quả cầu khi đã qua bước lọc, tính từ (A22)–(A24) với $c=0{,}6$ và $s=0{,}3$.

| Bán kính | 2 chiều | 5 chiều | 10 chiều |
|---|---|---|---|
| 0,5 | 78,22% | 24,86% | 1,20% |
| 1,0 | 95,85% | 80,27% | 44,94% |

### Điều gì xảy ra khi tăng bán kính?

Nếu giữ $c,s,d$ cố định và cho $R$ tăng đến vô hạn, cả dải chiếu và quả cầu đều mở rộng dần đến toàn bộ không gian. Theo tính liên tục từ dưới của xác suất, $P_1$ và $P_2$ đều tiến tới 1 nên tỷ số của chúng cũng tiến tới 1. Tuy nhiên, bán kính quá lớn còn có thể đưa các điểm khác lớp vào chung một nhóm.

> Mô hình đặt tâm sẵn trên trục và xét cả hai phía. Khi chạy thật, CLASSIX chọn điểm chưa được gán đầu tiên và chỉ tìm về phía trước. Vì vậy, các tỷ lệ trong Bảng 3 không cho biết chương trình chạy nhanh hơn bao nhiêu.

## A2 · 13    /    ĐỘ PHỨC TẠP · CLASSIX tốn thời gian và bộ nhớ ở đâu?

Hai lần chạy có thể đo gần như cùng số cặp điểm mà vẫn mất thời gian khác nhau. Chẳng hạn, khi ghép theo mật độ, chương trình còn phải tìm các điểm quanh từng tâm và xác định những điểm chung.

### Chi phí của từng bước trong chương trình

Khi gom, gọi $W$ là tổng số vị trí chương trình quét để xem điểm nào đã có nhóm, còn $A$ là số cặp thực sự cần tính khoảng cách. Khi ghép, $M$ là số cặp tâm được đo, $B=\sum_a|S_a|$ là tổng số phần tử trong các danh sách láng giềng và $Q$ là số cặp cần xét giao hai tập. Khi gán lại, $g$ nhóm cần chuyển có thể chọn trong $l$ nhóm đích. Bảng 4 xét trường hợp $n\ge d$.

**Bảng 4.** Thời gian và bộ nhớ cho từng bước trong bản cài đặt của nhóm.

| Bước | Thời gian | Bộ nhớ |
|---|---|---|
| Chuẩn bị | Trừ trung bình và chiếu mất $O(nd)$, SVD rút gọn mất $O(nd^2)$ và sắp xếp mất $O(n\log n)$. | Các ma trận và bản sao của dữ liệu chiếm $O(nd+d^2)$. |
| Gom điểm | Tìm vị trí dừng, quét nhãn và đo khoảng cách mất $O(n+\ell\log n+W+dA)$. | Lưu nhãn và thứ tự mất $O(n)$. Mảng tạm khi xét nhiều điểm có thể cần $O(nd)$. |
| Ghép theo khoảng cách | Lọc và đo khoảng cách mất $O(\ell\log\ell+dM)$. Sau đó còn chi phí nối các thành phần. | Lưu tọa độ tâm cần $O(\ell d)$. Mảng cha và các cạnh đã nối cần $O(\ell)$. |
| Ghép theo mật độ | Lọc với ngưỡng $2R$, dựng cây, tìm láng giềng, lấy giao hai tập và tính hàm Beta. | Ngoài cây tìm kiếm, các danh sách láng giềng cần $O(B)$, với $B\le n\ell$. |
| Xử lý cụm nhỏ | Đếm và đánh số lại mất tối đa $O(\ell\log\ell)$. Gán lại mất $O(dgl)$ và trả nhãn mất $O(n)$. | Mỗi lần chuyển một nhóm, ta chỉ cần lưu $l$ khoảng cách tới các nhóm đích. |
| Dự đoán | Tìm tâm gần nhất cho $m_{\mathrm{new}}$ mẫu mới mất $O(m_{\mathrm{new}}\ell d)$. | Dùng lại các tâm đã có và lưu $\ell$ khoảng cách cho từng mẫu. |

### Vì sao bước ghép theo mật độ có thể tốn nhiều thời gian?

Nếu cây tìm kiếm không loại được điểm nào, việc tìm láng giềng cho $\ell$ tâm có thể mất $O(n\ell d)$. Để tìm phần giao của hai tập, chương trình duyệt tập nhỏ hơn rồi tra từng phần tử trong tập kia. Với bảng băm, mỗi lần tra trung bình mất thời gian hằng số. Do mỗi tập có tối đa $n$ phần tử, ta có cận trên khá rộng là $O(Qn)$ cho tổng chi phí trung bình của các phép giao, chưa kể phần tính hàm Beta.

Nếu đã có sẵn đồ thị, ta tìm các thành phần liên thông trong $O(\ell+|E|)$. Trong mã của nhóm, Union-Find xử lý từng cạnh ngay khi gặp và nén đường đi khi tìm gốc. Vì chương trình nối theo chỉ số gốc, ta không thể áp dụng ngay cận của phiên bản có thêm quy tắc nối theo hạng hoặc kích thước.

Nguồn · [1, mục 3–4], `src/preprocessing.py`, `src/aggregation.py`, `src/merging.py` và `src/outliers.py`. Chi phí chưa gồm đọc dữ liệu, tính điểm, vẽ và ghi nhật ký.

## A2 · 14    /    SO SÁNH THUẬT TOÁN · Khi nào sắp xếp trước giúp tiết kiệm thời gian?

### So sánh với K-Means và DBSCAN

Bảng 5 tính cả phần bộ nhớ dành cho dữ liệu đầu vào. Với K-Means, $T$ là số vòng lặp Lloyd và $k$ là số tâm cho trước. Với DBSCAN, $B_\varepsilon$ là tổng số phần tử trong các danh sách láng giềng ứng với bán kính $\varepsilon$. Một điểm có thể xuất hiện trong nhiều danh sách.

**Bảng 5.** Chi phí của ba phương pháp và những yếu tố ảnh hưởng đến thời gian chạy [1–3], [6].

| Phương pháp | Thời gian | Bộ nhớ và điều kiện sử dụng |
|---|---|---|
| K-Means với thuật toán Lloyd | Mỗi lần chạy mất $O(Tnkd)$ để gán điểm và cập nhật tâm, chưa tính các lần khởi tạo khác. | Cần $O(nd+kd+n)$ khi gán lần lượt. Phù hợp nếu biết trước $k$, số cụm ít và thuật toán hội tụ nhanh. |
| DBSCAN | Xét mọi cặp có thể mất $O(n^2d)$. Cây tìm kiếm giúp giảm số cặp cần xét khi dữ liệu ít chiều và mỗi điểm có ít láng giềng. | Truy vấn lần lượt với chỉ mục kích thước tuyến tính cần $O(nd+n)$. Lưu sẵn mọi lân cận cần thêm $O(B_\varepsilon)$, có thể đến $O(n^2)$. |
| CLASSIX Distance | Ngoài SVD và sắp xếp, thời gian còn phụ thuộc các bước ở Bảng 4. Số cặp cần xét có thể tăng theo bình phương số mẫu. | Cần $O(nd+d^2)$ khi xét từng nhóm và chỉ lưu các cạnh đã nối hai thành phần. |
| CLASSIX Density | Phải tìm láng giềng và đếm số điểm chung. Số chiều và mức độ chồng lấn của các vùng đều ảnh hưởng đến chi phí. | Cần thêm $O(B)$ để lưu các lân cận. Khi nhiều vùng chồng lên nhau, chi phí này có thể lớn. |

### Đếm số lần tính khoảng cách có đủ không?

Nếu mọi điểm nằm dọc theo PC1, chỉ cần hình chiếu nằm trong phạm vi đang xét là điểm được nhận. Nếu tất cả cùng vào nhóm đầu, ta chỉ đo $n-1$ cặp. Ngược lại, một điểm gần nhiều tâm trên PC1 nhưng cách xa chúng trong không gian gốc có thể bị xét lại nhiều lần. Giới hạn là $n(n-1)/2$ cặp khi gom và $\ell(\ell-1)/2$ cặp khi ghép.

Trên Iris, Distance tính khoảng cách 957 lần để gom, 775 lần để ghép và 528 lần để gán lại. Trên Breast Cancer, sau khi gom 569 mẫu vẫn còn 555 nhóm. Như vậy, việc dùng điểm đại diện chỉ giảm được 14 điểm cần xét ở bước ghép. Riêng bước ghép đã cần 53.735 phép đo, còn bước gán lại cần đến 70.364.

### Có thể kết luận CLASSIX chạy nhanh hơn không?

Hai tác giả đo mười lần liên tiếp trên một luồng và ghi nhận thời gian tăng gần tuyến tính ở một số cấu hình [1, mục 5.1]. Nhóm lưu thời gian của một lần huấn luyện và đếm riêng số truy vấn cây. Muốn so sánh tốc độ giữa các thư viện, nhóm cần chạy lặp lại trên cùng máy, dùng cùng số luồng và thống nhất những bước được tính giờ [6].

> Trong TN03, nhóm dùng `merge_all_pairs` để đếm đầy đủ các cạnh. Mảng hiệu có kích thước $\ell\times\ell\times d$ nên cần $O(\ell^2d)$ bộ nhớ. Chỉ phép so sánh bổ sung này mới tạo mảng đó. Hàm `CLASSIX.fit` xử lý lần lượt từng nhóm.

## A3 · 15    /    ĐIỂM MẠNH · Ba điểm mạnh qua kết quả nhóm thu được

### 1. Giảm số lần tính khoảng cách mà vẫn gom đúng các điểm

Để biết việc dừng sớm giúp tiết kiệm bao nhiêu, nhóm thử giữ nguyên bán kính và thứ tự trên PC1 rồi cho chương trình xét hết các điểm chưa được gán. Gọi $A_{\mathrm{full}}$ là số lần tính khoảng cách khi duyệt hết, $A$ là số lần tính khi có lọc và $\eta$ là phần trăm giảm được khi $A_{\mathrm{full}}>0$.

$$
A_{\mathrm{full}}=\sum_{a=1}^{\ell}\left(n-1-\sum_{b<a}|G_b|\right),\qquad \eta=100\left(1-\frac{A}{A_{\mathrm{full}}}\right)\%.
\tag{A25}
$$

Ở lượt thứ $a$, từ $n$ điểm ta trừ đi chính điểm khởi đầu và tất cả các điểm thuộc những nhóm trước. Đó là số cặp cần đo nếu duyệt hết ở lượt này. Nhóm kiểm tra trên cả chín bộ dữ liệu với cấu hình Distance. Hai cách cho cùng nhãn nhóm ở từng mẫu. Mức giảm trong Bảng 6 chỉ tính riêng bước gom.

**Bảng 6.** Số lần tính khoảng cách trước và sau khi áp dụng điều kiện dừng sớm.

| Bộ dữ liệu | Duyệt hết | Có lọc PC1 | Mức giảm |
|---|---|---|---|
| Iris | 4.829 | 957 | 80,18% |
| Wine | 13.673 | 4.823 | 64,73% |
| Seeds | 20.154 | 2.017 | 89,99% |
| Aggregation | 79.679 | 4.825 | 93,94% |
| Compound | 35.591 | 1.773 | 95,02% |
| Flame | 10.381 | 1.040 | 89,98% |
| Jain | 9.463 | 874 | 90,76% |
| Pathbased | 16.188 | 1.251 | 92,27% |
| Spiral | 10.388 | 1.306 | 87,43% |

### 2. Nhận ra các cụm cong mà không cần biết trước số cụm

Trên Spiral, các đoạn ngắn nối tiếp nhau tạo thành cả một nhánh xoắn ốc. Density đạt ARI bằng 1 và Distance đạt 0,9710. Trên Jain, cả hai đều đạt 1. DBSCAN cũng đạt 1 trên Spiral, nên từ kết quả này nhóm chỉ có thể nói rằng CLASSIX nhận ra được dạng cụm cong ở các cấu hình đã thử.

### 3. Giải thích được vì sao hai điểm cùng cụm

Trên Iris, nhóm 0 và 1 nối qua nhóm 3, còn nhóm 2 được gán lại vào cụm của nhóm 4. Chỉ nhìn nhãn cuối sẽ khó thấy sự khác biệt này. Nếu quay lại bài toán đón xe, người điều phối có thể kiểm tra chính đoạn đường nối hai bến hoặc tìm xem những lượt đón nào đã bị chuyển sang một khu khác.

Nguồn · `diagnostics.csv` và `scores.csv` của TN01–02, `group_sizes_` khi chạy lại và `src/tests/test_exhaustive.py`. Bảng 6 là đối chiếu bổ sung của Phần A theo (A25).

## A3 · 16    /    PHẢN BIỆN · Đảo chiều PC1 có làm thay đổi kết quả không?

Ở mục 3.1, hai tác giả cho rằng chiều sắp xếp không quan trọng. Quả thật, đổi dấu PC1 vẫn giữ nguyên khoảng cách giữa hai hình chiếu. Tuy nhiên, nhóm nhận thấy điểm được xét trước có thể quyết định một điểm khác sẽ thuộc về nhóm nào.

### Ví dụ với ba điểm trên một đường thẳng

Đặt A ở 0, B ở 1 và C ở 2. Sau khi trừ trung bình, tọa độ lần lượt là −1, 0, 1. Cả hai cách tính $m$ đều cho 1. Chọn $r=1$, $\lambda=1{,}5$ và $\tau=1$. Hình 4 cho thấy điều gì xảy ra nếu ta đổi chiều duyệt.

![Hình 4. B cách A và C đúng một đơn vị nên có thể vào cả hai nhóm. Hai tâm A và C cách nhau 2, vượt ngưỡng ghép 1,5.](paper_analysis_assets/04_pc1_direction_reversal.png)

**Hình 4.** B cách A và C đúng một đơn vị nên có thể vào cả hai nhóm. Hai tâm A và C cách nhau 2, vượt ngưỡng ghép 1,5.

Xét A trước thì A và B cùng nhóm. Xét C trước thì B lại thuộc nhóm của C. Không cụm nào bị loại. Việc đổi tên cụm cũng không thể làm hai kết quả trùng nhau, vì quan hệ giữa A và B đã thay đổi. ARI giữa hai cách chia bằng −0,5 [7].

### Khi thử trên dữ liệu của nhóm

Với `largest_loading`, chương trình chọn dấu sao cho hệ số có trị tuyệt đối lớn nhất là số dương. Với `first_nonpositive`, chương trình đảo chiều thêm một lần nếu hình chiếu của mẫu đầu tiên dương. Bảng 7 giữ nguyên các tham số còn lại và so sánh ARI với nhãn thật.

**Bảng 7.** ARI theo hai quy ước chọn dấu PC1. Các thực nghiệm dùng quy ước ở cột cuối.

| Dữ liệu và cách ghép | Dấu theo hệ số | Dấu theo mẫu đầu |
|---|---|---|
| Iris · Density | 0,8340 | 0,8340 |
| Seeds · Distance | 0,4547 | 0,6952 |
| Flame · Density | 0,0000 | 0,9667 |
| Breast Cancer · Density, union | 0,7356 | 0,5663 |

Trên Flame, ARI tăng từ 0 lên 0,9667, trong khi trên Breast Cancer, ARI lại giảm. Với Iris, hai giá trị bằng nhau. Cách chọn theo mẫu đầu còn phụ thuộc thứ tự hàng. Nếu hai giá trị kỳ dị lớn nhất bằng nhau, ta thậm chí có thể chọn các trục khác nhau trong cùng một không gian con.

> Nhóm đề xuất ghi rõ cách chọn dấu và cách xử lý các hình chiếu bằng nhau trước khi xem nhãn thật. Chọn chiều có ARI cao hơn sau khi xem nhãn sẽ khiến kết quả đánh giá không còn phản ánh đúng bài toán phân cụm không giám sát.

Nguồn · Cột `ARI_default_sign` và `ARI` của TN01, TN02, TN04. Phản ví dụ dùng dữ liệu đầu vào theo thứ tự C, B, A để hai quy ước trong mã tạo đúng hai hướng.

## A3 · 17    /    PHẢN BIỆN · Kết quả khớp với bài báo đến mức nào?

### Những gì nhóm kiểm tra được

Trong TN01 và TN02, nhóm đối chiếu ba phương pháp trên chín bộ dữ liệu. Mỗi phương pháp có bốn chỉ số gồm ARI, thông tin tương hỗ hiệu chỉnh (AMI), chỉ số Fowlkes–Mallows (FMI) và V-Measure (VM). Cả 108 giá trị đều khớp khi làm tròn đến hai chữ số thập phân, gồm 72 giá trị của CLASSIX và 36 của DBSCAN. Khi so trực tiếp với nhãn lưu từ bản của tác giả, cả 18 cấu hình CLASSIX đều có ARI bằng 1.

Ở đây, ARI bằng 1 nghĩa là **hai chương trình chia cụm giống nhau**. Các cụm ấy vẫn có thể khác nhãn thật. Nhóm chỉ kiểm tra một phần Bảng 2 và Bảng 5 của [1], với tham số lấy từ cấu hình tham khảo trong `config01.py` và `config02.py`. Hai tệp JSON chứa nhãn để đối chiếu sau khi chạy. Kết quả này chưa cho biết nhóm sẽ chọn tham số tốt đến đâu khi không có nhãn.

### Nếu làm đúng theo mô tả chuẩn hóa trong bài thì sao?

Mục 5.4 của [1] mô tả việc chuẩn hóa từng cột. Trong khi đó, bản chạy tham khảo mà nhóm đối chiếu lại dùng tọa độ gốc cho CLASSIX. Hai cách ghép theo mật độ ở (A14) và (A15) cũng khác nhau. Để tách hai ảnh hưởng này, nhóm chạy mỗi bộ Shape theo bốn cách ở Bảng 8. Hai cột cuối dùng độ lệch chuẩn mẫu như hàm `features` của DBSCAN.

**Bảng 8.** ARI khi thay đổi cách chuẩn hóa và quy tắc ghép. Cả bốn cột dùng công thức thể tích (A12).

| Bộ dữ liệu | Gốc, min_ball | Gốc, union | Z-score, min_ball | Z-score, union |
|---|---|---|---|---|
| Aggregation | 0,9642 | 0,9642 | 0,9118 | 0,9956 |
| Compound | 0,8458 | 0,8458 | 0,6726 | 0,5013 |
| Flame | 0,9667 | 0,7072 | 0,0000 | −0,0088 |
| Jain | 1,0000 | 1,0000 | 0,0000 | 0,5819 |
| Pathbased | 0,6803 | 0,7119 | 0,5749 | 0,6307 |
| Spiral | 1,0000 | 1,0000 | 0,8938 | 0,8938 |

Trên Flame, chỉ đổi từ `min_ball` sang `union` đã làm ARI giảm khoảng 0,2595. Trên Pathbased, cũng thay đổi như vậy thì ARI tăng khoảng 0,0316. Riêng trên Jain, giữ `min_ball` nhưng chuẩn hóa hai trục làm ARI giảm từ 1 xuống 0.

### Vì sao chưa thể kết luận nên bỏ chuẩn hóa?

Nhóm giữ nguyên hệ số $r$, nhưng $m$ được tính lại nên bán kính thực $R$ có thể đổi. Chuẩn hóa còn có thể làm đổi hướng PC1 và các điểm khởi đầu. Muốn biết cách nào cho kết quả tốt hơn sau khi điều chỉnh tham số, cần thử cùng số cấu hình và dùng cùng tiêu chí lựa chọn cho cả hai cách.

Nguồn · `src/shape.py`, `src/config02.py`, `src/benchmark.py`, `data/reference01.json`, `data/reference02.json` và ghi chú 05. Hai cột Z-score là phép tính thêm của Phần A, tách khỏi số liệu gốc TN02.

## A3 · 18    /    PHẢN BIỆN · Vì sao thêm cạnh mà số cụm vẫn tăng?

### Thay điểm khởi đầu bằng trọng tâm

Trong TN03, nhóm giữ nguyên cách gom điểm, các tham số $R,\lambda,\tau$ và cách xử lý nhiễu. Ở bước ghép theo khoảng cách, nhóm thử dùng trọng tâm $\mu_a$ thay cho điểm khởi đầu $z_a$. Vì trọng tâm có thể lệch khỏi $z_a$, ta phải tính lại hình chiếu $\beta_a$ rồi sắp xếp lại các trọng tâm trước khi áp dụng điều kiện dừng sớm.

$$
\mu_a=\frac{1}{|G_a|}\sum_{i\in G_a}x_i,\qquad \beta_a=v_1^T\mu_a,\qquad \lVert\mu_a-z_a\rVert_2\le R.
\tag{A26}
$$

Điểm khởi đầu là **tâm của quả cầu** dùng để gom nhóm. Theo chiều duyệt, nó có hình chiếu nhỏ nhất trong nhóm, có thể bằng hình chiếu của điểm khác. Quả cầu là tập lồi nên trọng tâm vẫn nằm trong quả cầu đó. Tuy nhiên, hai trọng tâm có thể gần nhau hơn $R$, dù hai điểm khởi đầu thỏa (A8).

Ở $\lambda=1{,}5$, dùng trọng tâm làm ARI giảm trên cả chín bộ. Trên Flame, số cạnh tăng từ 126 lên 129 và hai cụm nhập thành một. Trên Spiral, số cạnh tăng từ 63 lên 64 nhưng số cụm lại tăng từ 3 lên 6. Đối chiếu từng cạnh, nhóm thấy 4 trong 21 cạnh mới trên Flame nối các thành phần trước đó tách rời. Trên Spiral, sau khi bỏ 3 cạnh cũ và thêm 4 cạnh mới, hai đầu của mỗi cạnh bị mất vẫn nằm ở hai thành phần riêng. Vì vậy, số cạnh tăng nhưng các đoạn xoắn ốc vẫn bị tách ra.

Khi thử 11 mức $\lambda$ từ 1 đến 2, nhóm so sánh mức ARI cao nhất của hai cách chọn đại diện. Dùng trọng tâm cho kết quả tốt hơn trên năm bộ, ngang nhau trên một bộ và kém hơn trên ba bộ. Riêng Spiral, chỉ cần tăng $\lambda$ từ 1,5 lên 1,6 thì ARI đạt 1. Nhóm chỉ xác định được mức tốt nhất sau khi xem nhãn thật.

### Khi nào việc gán lại làm giảm chất lượng cụm?

Trong Bảng 9, hai lần chạy có cùng kết quả gom và ghép. Nhóm chỉ thay cách xử lý cụm nhỏ. Khi tính ARI ở cột giữ nhiễu, mọi điểm mang nhãn −1 được tính chung thành một nhóm.

**Bảng 9.** ARI trước và sau khi gán lại các mẫu thuộc cụm nhỏ.

| Dữ liệu và phương pháp | Số mẫu gán lại | Giữ nhiễu | Gán lại |
|---|---|---|---|
| Seeds · Distance | 175/210 | 0,0181 | 0,6952 |
| Compound · Distance | 48/399 | 0,9261 | 0,8209 |
| Compound · Density | 74/399 | 0,9312 | 0,8458 |
| Breast Cancer · Distance | 359/569 | 0,1333 | 0,6991 |

**Trường hợp Compound.** Ban đầu, nhóm nghi ngờ một chuỗi nhóm nhỏ đã nối nhầm hai lớp (ghi chú 01). Với Density, mỗi điểm trong số 50 điểm lớp 1 lại nằm riêng một mình. Với $\tau=6$, cả 50 điểm đều bị đánh dấu nhiễu. Phải đến bước gán lại, 47 điểm mới vào cùng cụm với 92 điểm lớp 2. Hai lớp bị trộn khi gán lại. ARI lúc giữ nhiễu cao một phần vì cả lớp 1 cùng mang nhãn −1.

> Trên Breast Cancer, Distance gán lại 359/569 mẫu, tương đương 63,1%. Nếu chỉ nhìn ARI cuối, ta rất dễ bỏ qua việc phần lớn mẫu nhận nhãn ở bước này.

Nguồn · [TN03 và cách đếm cạnh trên Flame](06_ablation_study.md#quet-scale). Bảng 9 dùng [TN01](../results/01_real_datasets/outliers.csv), [TN02](../results/02_shape_datasets/outliers.csv) và [đối chứng xử lý nhiễu trên lưới nhóm của TN04](../results/04_new_dataset/supplement/outlier_policy.csv).

## A3 · 19    /    KHẢ NĂNG KHÁI QUÁT · Cách đánh giá ảnh hưởng đến kết luận ra sao?

### Có nên tính các điểm nhiễu như một lớp?

Trên Pathbased, DBSCAN đánh dấu 134 trong 300 điểm là nhiễu. Riêng một lớp có tới 109 trong số 110 điểm bị gán nhãn −1. Khi tính độ chính xác phân cụm (ACC), thuật toán Hungarian ghép từng nhãn dự đoán với tối đa một lớp thật và ngược lại, sao cho số điểm đúng lớn nhất. Nếu cho phép ghép cả nhãn −1, gần như toàn bộ lớp này có thể được tính đúng.

Gọi $n_{ij}$ là số mẫu thuộc lớp thật $i$ có nhãn dự đoán $j$, $J$ là tập nhãn được xét và $\mathcal M(J)$ là các cách ghép một-một có thể có. Khi số lớp và số cụm khác nhau, một số nhãn sẽ không được ghép. Với $n_{-1}$ mẫu nhiễu, độ phủ là tỷ lệ mẫu được gán vào một cụm hợp lệ.

$$
\operatorname{ACC}(J)=\frac{1}{n}\max_{M\in\mathcal M(J)}\sum_{(i,j)\in M} n_{ij},\qquad \operatorname{Coverage}=1-\frac{n_{-1}}{n}.
\tag{A27}
$$

Nếu loại −1 khỏi $J$ và vẫn chia cho toàn bộ $n$, ta được `ACC_strict`. Với DBSCAN, ACC giảm từ 0,9133 xuống 0,5500 và độ phủ chỉ đạt 55,33%. CLASSIX Density đạt 0,8733 theo cả hai cách và phủ 100% số mẫu. Xét riêng ARI, DBSCAN lại cao hơn (0,7456 so với 0,6803). Vì vậy, cần xác định trước liệu ứng dụng có chấp nhận để một phần dữ liệu chưa được phân cụm hay không.

### Một điểm chung có đủ thuyết phục ở 30 chiều?

Trên Breast Cancer, với $r=0{,}45$ và $\tau=5$, nhóm đếm được 220 cặp tâm có phần giao với thể tích dương và ít nhất một mẫu chung. Giá trị $f$ lớn nhất chỉ là 0,002981. Với tỷ lệ nhỏ như vậy, một mẫu chung có thể đã đủ vượt cả hai ngưỡng (A14) và (A15). Hai quy tắc cho cùng kết quả với ARI bằng 0,5663. Điều này phù hợp với lưu ý ở mục 3.3.2 của [1], nhưng chỉ một bộ dữ liệu chưa đủ để tách ảnh hưởng của số chiều khỏi bán kính và phân bố mẫu.

### Vì sao Silhouette cao hơn mà ARI lại thấp hơn?

Silhouette so sánh khoảng cách trung bình trong cụm với khoảng cách trung bình đến cụm khác gần nhất. Giao thức bổ sung TN04 chọn cấu hình có Silhouette cao nhất trên các điểm hợp lệ, với ít nhất hai cụm, mỗi cụm có từ 29 mẫu và độ phủ từ 80%. Nếu không có cấu hình phù hợp, nhóm hạ hai ngưỡng sau xuống 10 mẫu và 50%, sau đó mới thử chỉ giữ điều kiện có ít nhất hai cụm. Với DBSCAN, nhóm phải nới ngưỡng để chọn được cấu hình có cụm nhỏ nhất 17 mẫu và độ phủ 53,6%. K-Means++ dùng $k=2$ cho trước.

Với Distance, nếu bỏ các ràng buộc về kích thước và độ phủ, một cụm chỉ có 14 mẫu nằm xa các mẫu còn lại. Silhouette đạt 0,452 nhưng ARI chỉ bằng 0,036. Khi áp dụng ràng buộc, Silhouette giảm còn 0,334 trong khi ARI tăng lên 0,699.

> Nhóm dùng nhãn để chia phân tầng 80/20 và đánh giá, còn việc chuẩn hóa và chọn tham số chỉ dựa vào tập huấn luyện. Trên 114 mẫu kiểm tra, ARI của Distance là 0,6438 và của Density là 0,6734. Thứ hạng đã đảo so với khi dùng toàn bộ dữ liệu. Nhóm chưa thể kết luận phương pháp nào ổn định hơn chỉ từ một lần chia.

Nguồn · `src/metrics.py`, `src/extension04.py`, TN02 và các bảng `scores.csv`, `overlap.csv`, `generalization.csv` trong `results/04_new_dataset/supplement/`. Oracle là mức ARI cao nhất trong lưới sau khi nhìn nhãn.

## A3 · 20    /    GIẢ ĐỊNH VÀ HƯỚNG MỞ · Giả định và hướng nghiên cứu tiếp theo

### Trở lại bài toán đón xe

Hai bến ở hai bờ sông có thể rất gần nhau trên bản đồ, trong khi tài xế phải đi thêm nhiều kilômét mới đến được cầu. Trong trường hợp này, bất đẳng thức (A7) vẫn đúng. Điều cần xem lại là cách dùng khoảng cách Euclid để quyết định hai bến có nên ở cùng một khu vực hay không. Bảng 10 tóm tắt những giả định tương tự.

**Bảng 10.** Những giả định cần xem xét khi áp dụng CLASSIX cho dữ liệu đón xe.

| Giả định | Khi nào hợp lý? | Trường hợp cần xem lại |
|---|---|---|
| Khoảng cách thẳng phản ánh quãng đường đi. | Đường đi khá thẳng và cả hai trục cùng đơn vị. | Nếu hai bến cách nhau một con sông, nên đối chiếu với quãng đường thực tế. |
| Một hướng chiếu giúp loại nhiều điểm ở xa. | Các điểm tập trung dọc một trục đường dài. | Nếu có nhiều tuyến giao nhau, thử đổi hướng và đếm xem phải đo bao nhiêu cặp. |
| Một bán kính phù hợp với cả khu vực. | Mật độ các điểm đón ở các tuyến tương đối giống nhau. | Ở trung tâm dễ ghép nhầm hai bến, còn ở ngoại ô dễ chia một tuyến thành nhiều đoạn. |
| Có thể bỏ qua hoặc gán lại cụm nhỏ. | Điểm lẻ chủ yếu do sai số định vị. | Một bến vừa mở cũng có ít khách. Cần xem những điểm này bị chuyển tới đâu. |
| Mẫu mới vẫn theo các cụm cũ. | Nhu cầu đi lại và mạng lưới tuyến ít thay đổi. | Điểm đón trên một tuyến mới có thể cách rất xa cả tâm gần nhất. |

### Hướng 1. Tìm những điểm dễ đổi nhóm khi đảo chiều duyệt

Điểm B ở Hình 4 có thể vào nhóm của A hoặc C. Từ ví dụ này, nhóm muốn kiểm tra xem những điểm nằm trong nhiều quả cầu có thường xuyên đổi cụm hơn không. Trước hết, nhóm dự kiến giữ nguyên $r,\lambda,\tau$ và thứ tự hàng, chỉ đổi dấu PC1. Sau đó, nhóm sẽ cố định hướng trục, xáo trộn thứ tự hàng với các giá trị khởi tạo ngẫu nhiên đã định trước rồi đưa nhãn về đúng thứ tự cũ. Cách này giúp kiểm tra riêng ảnh hưởng của các hình chiếu bằng nhau.

Nhóm sẽ so sánh ARI giữa các lần chạy, tỷ lệ cặp điểm đổi từ cùng cụm sang khác cụm hoặc ngược lại và thời gian tính toán. Nếu các điểm nằm trong nhiều quả cầu cũng ổn định như những điểm còn lại, nhóm sẽ kiểm tra xem cạnh nào khiến các cụm nhập lại hay tách ra.

### Hướng 2. Giữ nhãn nhiễu nếu cụm gần nhất vẫn quá xa

Kết quả trên Compound gợi ý rằng việc gán lại bằng mọi giá có thể làm mất các nhóm ít gặp. Với $R>0$, nhóm đề xuất lấy khoảng cách từ tâm nhóm nhỏ đến tâm đích chia cho $R$. Chỉ khi tỷ số này không vượt ngưỡng đặt trước thì mới áp dụng (A17). Nhóm sẽ thay đổi ngưỡng trên Seeds, Compound và Breast Cancer, giữ nguyên kết quả ghép và so sánh với hai cách cũ là giữ toàn bộ nhiễu hoặc gán lại tất cả.

Với từng ngưỡng, nhóm sẽ theo dõi độ phủ, ACC nghiêm ngặt, ARI và tỷ lệ giữ được các nhóm hiếm. Khi thiếu nhãn thật, có thể lấy mẫu lại để kiểm tra độ ổn định và xem phân bố khoảng cách gán. Một ngưỡng chỉ đáng dùng nếu vẫn giữ được độ phủ cần thiết trên nhiều bộ dữ liệu.

## A3 · 21    /    KẾT LUẬN VÀ NGUỒN · Kết luận và cách kiểm tra lại kết quả

Qua các thực nghiệm, nhóm thấy cần tách hai câu hỏi. Việc dừng sớm có làm bỏ sót điểm nào không? Việc chọn điểm nào trước có ảnh hưởng đến cách chia cụm không?

Khi giữ nguyên thứ tự, nhóm thu được cùng nhãn trên cả chín bộ dữ liệu dù có dừng sớm hay duyệt hết. Nhưng chỉ cần đổi hướng duyệt, ngay cả ví dụ ba điểm cũng cho hai cách chia khác nhau. Với bài toán đón xe, nếu hai bến bị gộp, nhóm sẽ xem chúng đã nối với nhau qua những điểm nào. Nếu không có đường nối, cần kiểm tra xem các điểm ở một bến có bị chuyển sang bến kia khi xử lý cụm nhỏ hay không.

### Bốn phép tính có thể kiểm tra lại từ mã nguồn

**Hình 3.** Dùng `load_shape` để đọc Flame và lấy tham số Density từ `config02.parameters`. Sau khi chạy, `start_indices_[[4, 9]]` cho hai hàng 201 và 211. Lọc các điểm cách từng tâm không quá `radius_`, ta được {201, 202} và {202, 203, 210, 211, 212}. Thay số vào (A12)–(A15) để kiểm tra xem hai nhóm có được ghép hay không.

**Bảng 3.** Lấy hiệu hai giá trị của hàm phân phối chuẩn tại $c+R$ và $c-R$ để tính $P_1$. Với $P_2$, nhóm dùng `scipy.integrate.quad` và `scipy.special.gammainc`. Hai đối số của `gammainc` là $(d-1)/2$ và một nửa đối số của $F_{d-1}$ trong (A23). Chia $P_2$ cho $P_1$ trước khi làm tròn.

**Bảng 6.** Hàm `load_ablation_case` trong `config03` trả về đúng dữ liệu dùng cho Distance. Dựa vào số mẫu của từng nhóm theo thứ tự tạo, ta tính (A25) rồi so với `distance_counts_["aggregation"]`. Khi bỏ bộ lọc, vẫn cần bỏ qua những điểm đã thuộc nhóm trước.

**Bảng 8.** Giữ nguyên thứ tự hàng khi đọc dữ liệu bằng `load_shape`. Với tọa độ gốc và tọa độ đã chuẩn hóa bằng `features(X, "dbscan")`, lần lượt thử cả hai giá trị của `density_rule`. Giữ các tham số khác như trong `config02` rồi tính ARI trên toàn bộ mẫu.

### Tài liệu tham khảo

[1] X. Chen và S. Güttel, “Fast and explainable clustering based on sorting,” *Pattern Recognition*, tập 150, bài 110298, 2024. DOI 10.1016/j.patcog.2024.110298. Mục, công thức và trang dẫn trong bài theo `paper/paper.pdf`, arXiv:2202.01456v2, 15/02/2024.

[2] S. P. Lloyd, “Least squares quantization in PCM,” *IEEE Transactions on Information Theory*, tập 28, tr. 129–137, 1982.

[3] M. Ester, H.-P. Kriegel, J. Sander và X. Xu, “A density-based algorithm for discovering clusters in large spatial databases with noise,” *KDD*, tr. 226–231, 1996.

[4] H. Hotelling, “Analysis of a complex of statistical variables into principal components,” *Journal of Educational Psychology*, tập 24, tr. 498–520, 1933.

[5] S. Li, “Concise formulas for the area and volume of a hyperspherical cap,” *Asian Journal of Mathematics & Statistics*, tập 4, tr. 66–70, 2011.

[6] H.-P. Kriegel, E. Schubert và A. Zimek, “The (black) art of runtime evaluation: Are we comparing algorithms or implementations?” *Knowledge and Information Systems*, tập 52, tr. 341–378, 2017.

[7] L. Hubert và P. Arabie, “Comparing partitions,” *Journal of Classification*, tập 2, tr. 193–218, 1985.
