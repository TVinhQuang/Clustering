# CLASSIX · Phân cụm và ứng dụng

**Khi nào nên ghép các nhóm điểm theo khoảng cách, khi nào nên dựa vào mật độ?** Nhóm sẽ tự cài đặt CLASSIX bằng Python và so sánh hai cách ghép này trên dữ liệu thực và các cụm có hình dạng phức tạp.

> **Trạng thái** — Nhóm đã chọn bài báo và phác thảo bốn thí nghiệm. Kho hiện có README khởi đầu. Mã nguồn, notebook và kết quả sẽ được bổ sung trong quá trình thực hiện.

## Bài báo nghiên cứu

Xinye Chen và Stefan Güttel (2024). **[Fast and explainable clustering based on sorting](https://doi.org/10.1016/j.patcog.2024.110298)**. *Pattern Recognition*, tập 150, bài 110298.

[Đọc toàn văn trên arXiv](https://arxiv.org/pdf/2202.01456) · [Mã nguồn của tác giả](https://github.com/nla-group/classix)

CLASSIX sắp xếp các điểm theo hình chiếu lên thành phần chính thứ nhất. Thứ tự này giúp thuật toán bỏ qua nhiều phép tính khoảng cách khi gom các điểm gần nhau thành nhóm nhỏ. Sau đó, thuật toán ghép các nhóm thành cụm theo một trong hai tiêu chí.

| Cách ghép | Câu hỏi quyết định |
|---|---|
| Theo khoảng cách | Hai điểm khởi đầu của hai nhóm có đủ gần nhau không? |
| Theo mật độ | Vùng giao giữa hai lân cận có mật độ điểm ít nhất bằng mật độ của vùng hợp không? |

Nhóm sẽ cài đặt thuật toán dựa trên mô tả trong bài báo. Mã nguồn của tác giả chỉ dùng để kiểm tra và đối chiếu kết quả.

## Kế hoạch thực nghiệm

Hai thí nghiệm đầu tái hiện một phần kết quả gốc. Số bảng và hình dưới đây theo [bản arXiv v2](https://arxiv.org/abs/2202.01456v2).

| Thí nghiệm | Dữ liệu và mục tiêu | Đối chiếu |
|---|---|---|
| **01 · Dữ liệu thực** | So sánh hai cách ghép của CLASSIX với DBSCAN trên [Iris](https://archive.ics.uci.edu/dataset/53/iris), [Wine](https://archive.ics.uci.edu/dataset/109/wine) và [Seeds](https://archive.ics.uci.edu/dataset/236/seeds). | [Bảng 2](https://arxiv.org/pdf/2202.01456#page=15) |
| **02 · Hình dạng cụm** | Vẽ và đánh giá các cụm trên sáu bộ dữ liệu [Shape](https://cs.uef.fi/sipu/datasets/) gồm Aggregation, Compound, Flame, Jain, Pathbased và Spiral. | [Hình 10](https://arxiv.org/pdf/2202.01456#page=17) và [Bảng 5](https://arxiv.org/pdf/2202.01456#page=19) |
| **03 · Vai trò của điểm đại diện** | Giữ nguyên các nhóm ban đầu và ngưỡng ghép. Thay điểm khởi đầu bằng trọng tâm khi ghép theo khoảng cách để đo ảnh hưởng của lựa chọn này. | Thí nghiệm loại bỏ hoặc thay thế thành phần (*ablation study*) do nhóm thiết kế |
| **04 · Dữ liệu mới** | Kiểm tra khả năng phân cụm trên [Breast Cancer Wisconsin (Diagnostic)](https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic) với 569 mẫu và 30 thuộc tính. | Đánh giá trên dữ liệu ngoài bài báo |

### Cách đánh giá

Nhóm sẽ báo cáo độ chính xác sau khi ghép nhãn bằng thuật toán Hungarian (**ACC**), thông tin tương hỗ chuẩn hóa (**NMI**) và chỉ số Rand hiệu chỉnh (**ARI**).

Khi đối chiếu với tác giả, nhóm sẽ tính thêm các chỉ số tương ứng trong bảng gốc, trình bày sai lệch tương đối và phân tích nguyên nhân. Riêng thí nghiệm 04, nhóm sẽ chọn cấu hình trước khi dùng nhãn thật để đánh giá.

## Truy cập dự án

Để tải phiên bản hiện tại về máy, chạy hai lệnh sau trong terminal.

```bash
git clone https://github.com/TVinhQuang/Clustering.git
cd Clustering
```

Nhóm dự kiến dùng Python từ 3.9 trở lên và [marimo](https://marimo.io/) cho các notebook. Hướng dẫn cài đặt thư viện và chạy từ môi trường sạch sẽ đi kèm phiên bản mã nguồn đầu tiên.

### Notebook và kết quả

Với mỗi thí nghiệm, nhóm sẽ giữ mã nguồn marimo (`.py`) trong `notebooks/` và chia sẻ bản `.ipynb` trên [Google Colab](https://colab.research.google.com/). Cột [Weights & Biases](https://wandb.ai/) (W&B) sẽ dẫn đến các lần chạy tương ứng. Dấu — cho biết tài nguyên chưa được công bố.

| Notebook marimo dự kiến | Google Colab (`.ipynb`) | W&B |
|---|:---:|:---:|
| `01_real_datasets.py` | — | — |
| `02_shape_datasets.py` | — | — |
| `03_ablation_study.py` | — | — |
| `04_new_dataset.py` | — | — |

Liên kết đến dự án W&B của nhóm, phiên bản dữ liệu và báo cáo `Report.pdf` sẽ được cập nhật khi có bản công bố.

## Thành viên và phân công

Nhóm sẽ bổ sung họ tên, MSSV và phần việc của từng thành viên sau khi thống nhất phân công.
