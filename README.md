# CLASSIX · Phân cụm và ứng dụng

**Khi nào nên ghép các nhóm điểm theo khoảng cách, khi nào nên dựa vào mật độ?** Nhóm đã cài đặt CLASSIX bằng Python để so sánh hai cách ghép này trên dữ liệu thực và các cụm có hình dạng phức tạp.

**[Đọc báo cáo IEEE](Report.pdf)** · [Nguồn LaTeX và hướng dẫn biên dịch](docs/report/README.md) · [Biên bản kiểm tra](docs/09_verification.md)

> **Tái hiện trên 9 bộ dữ liệu.** 108/108 giá trị đã chọn ở Bảng 2 và 5 khớp khi làm tròn hai chữ số. Phân hoạch CLASSIX trùng với mã tác giả ở 18/18 cấu hình. Báo cáo trình bày [phân tích bài báo](docs/08_paper_analysis.md), [độ nhạy của đại diện ở TN03](docs/06_ablation_study.md#quet-scale) và [đối chiếu WDBC ở TN04](docs/07_experiment04.md#doi-chieu-nhom). Phụ lục cung cấp 108 phép đối chiếu, mười lần chia WDBC và liên kết tới từng nhật ký thực nghiệm.

## Thành viên và phân công

| Họ và tên | MSSV | Nhiệm vụ |
|---|---|---|
| Phạm Đặng Thiên Quốc | 24127524 | [Phần A · Phân tích bài báo](docs/08_paper_analysis.md). Trình bày bối cảnh, đóng góp và phương pháp CLASSIX. Phân tích điểm mạnh, hạn chế và hướng phát triển. |
| Phạm Nguyễn Trường Huy | 24127401 | Tự thiết kế [TN03 · Ablation study](docs/06_ablation_study.md) để so sánh điểm mở nhóm với trọng tâm. Thực hiện [TN04 · Đánh giá trên dữ liệu mới](docs/07_experiment04.md) và phân tích kết quả trên WDBC. |
| Trần Vinh Quang | 24127523 | [Cài đặt và kiểm thử CLASSIX](docs/03_classix_implementation.md). Tái hiện [TN01 · Dữ liệu thực](docs/04_experiment01.md) và [TN02 · Dữ liệu hình dạng](docs/05_experiment02.md), đối chiếu với bài báo và mã tác giả, phân tích sai lệch. Tích hợp mã nguồn, hoàn thiện notebook, theo dõi thực nghiệm trên W&B và tổng hợp báo cáo. |

## Bài báo nghiên cứu

Xinye Chen và Stefan Güttel (2024). **[Fast and explainable clustering based on sorting](https://doi.org/10.1016/j.patcog.2024.110298)**. *Pattern Recognition*, tập 150, bài 110298.

[Đọc PDF trong dự án](paper/paper.pdf) · [Bản arXiv v2](https://arxiv.org/pdf/2202.01456v2) · [Mã tác giả 1.5.3](https://github.com/nla-group/classix/tree/45150d36d092dd17ddfb972edb5e796118771d3f) · [Kiểm tra 18 phân hoạch](#mã-nguồn-tác-giả-và-phương-pháp-đối-chiếu)

CLASSIX sắp xếp các điểm theo hình chiếu lên thành phần chính thứ nhất. Thứ tự này giúp thuật toán bỏ qua nhiều phép tính khoảng cách khi gom các điểm gần nhau thành nhóm nhỏ. Sau đó, thuật toán ghép các nhóm thành cụm theo một trong hai tiêu chí.

| Cách ghép | Câu hỏi quyết định |
|---|---|
| Theo khoảng cách | Hai điểm khởi đầu của hai nhóm có đủ gần nhau không? |
| Theo mật độ | Mật độ vùng giao có đạt ngưỡng của công thức (4) hoặc của bản tác giả 1.5.3 không? |

Nhóm tự cài đặt [CLASSIX](src/classix.py) theo mô tả trong bài báo. Các cấu hình TN01–02 lấy từ mã thực nghiệm của tác giả. Nhóm chạy riêng bản Python của tác giả để đối chiếu kết quả.

## Phần A · Đọc và phản biện bài báo

[Phân tích 21 mục](docs/08_paper_analysis.md) · [PDF chi tiết](docs/CLASSIX_Paper_Analysis.pdf) · [Bản thảo IEEE 6 trang](docs/paper_analysis_ieee/CLASSIX_Paper_Analysis_IEEE.pdf) · [Nguồn LaTeX](docs/paper_analysis_ieee/README.md) · [Mã kiểm chứng](docs/paper_analysis_assets/verification.py)

Tài liệu đi từ ví dụ sáu điểm đến phép chiếu PC1, công thức thể tích giao, điều kiện dừng, cách đếm cạnh và các trường hợp ARI khác Silhouette. Chạy `python -m docs.paper_analysis_assets.verification` để kiểm tra các ví dụ. Phần A và các đối chứng bổ sung dựa trên [bản nhóm a0d3088](https://github.com/TVinhQuang/Clustering/tree/a0d30885fa3ca34136614eb2bb890927f087da8f). Hai PDF giữ nguyên nội dung của nhóm. Ví dụ WDBC trong đó thuộc lưới bổ sung 228 cấu hình.

## Kế hoạch thực nghiệm

Hai thí nghiệm đầu tái hiện một phần kết quả gốc. Số bảng và hình dưới đây theo [bản arXiv v2](https://arxiv.org/abs/2202.01456v2).

| Thí nghiệm | Dữ liệu và mục tiêu | Đối chiếu |
|---|---|---|
| **01 · Dữ liệu thực** | So sánh hai cách ghép của CLASSIX với DBSCAN trên [Iris](https://archive.ics.uci.edu/dataset/53/iris), [Wine](https://archive.ics.uci.edu/dataset/109/wine) và [Seeds](https://archive.ics.uci.edu/dataset/236/seeds). | [Bảng 2](https://arxiv.org/pdf/2202.01456#page=15) |
| **02 · Hình dạng cụm** | Vẽ và đánh giá các cụm trên sáu bộ dữ liệu [Shape](https://cs.uef.fi/sipu/datasets/) gồm Aggregation, Compound, Flame, Jain, Pathbased và Spiral. | [Hình 10](https://arxiv.org/pdf/2202.01456#page=17) và [Bảng 5](https://arxiv.org/pdf/2202.01456#page=19) |
| **03 · Vai trò của điểm đại diện** | Giữ nguyên các nhóm ban đầu và ngưỡng ghép. Thay điểm khởi đầu bằng trọng tâm khi ghép theo khoảng cách để đo ảnh hưởng của lựa chọn này. | Thí nghiệm loại bỏ hoặc thay thế thành phần (*ablation study*) do nhóm thiết kế |
| **04 · Dữ liệu mới** | Kiểm tra khả năng phân cụm trên [Breast Cancer Wisconsin (Diagnostic)](https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic) với 569 mẫu và 30 thuộc tính. | Đánh giá trên dữ liệu ngoài bài báo |

## Kết quả 01 · Dữ liệu thực

ARI dưới đây dùng nhãn thật để đánh giá, giá trị cao hơn tương ứng với mức đồng thuận cao hơn.

| Dữ liệu | DBSCAN | CLASSIX Distance | CLASSIX Density |
|---|---:|---:|---:|
| Iris | 0,551755 | 0,564204 | **0,833983** |
| Wine | 0,435853 | 0,468680 | **0,799222** |
| Seeds | 0,398823 | 0,695184 | **0,705889** |

Đối chiếu riêng hai bản cài đặt CLASSIX cho ARI bằng 1 trên cả sáu cấu hình. Sai lệch tương đối lớn nhất so với bảng in là 0,9425% ở ARI của DBSCAN trên Wine. Phần [giải thích và kiểm chứng](docs/04_experiment01.md) trình bày hướng PC1, công thức Beta, đường nối giữa các nhóm và giới hạn khi so sánh.

Trên Seeds Distance, 175/210 mẫu thuộc cụm nhỏ. Khi giữ nhãn nhiễu, độ phủ chỉ đạt 16,67%. Gán lại giúp ARI tăng từ 0,0181 lên 0,6952. [So sánh chính sách ngoại lai](docs/04_experiment01.md) giữ nguyên các bước gom và ghép. Trên Compound ở thực nghiệm 02, gán lại làm ARI giảm ở cả hai biến thể.

## Kết quả 02 · Hình dạng cụm

| Dữ liệu | DBSCAN | CLASSIX Distance | CLASSIX Density |
|---|---:|---:|---:|
| Aggregation | 0,901835 | 0,915976 | **0,964185** |
| Compound | **0,916403** | 0,820885 | 0,845842 |
| Flame | 0,836236 | 0,869513 | **0,966656** |
| Jain | 0,938058 | **1** | **1** |
| Pathbased | **0,745579** | 0,611814 | 0,680335 |
| Spiral | **1** | 0,970979 | **1** |

DBSCAN đạt ARI cao nhất trên Compound và Pathbased, đồng thời để lại 80 và 134 điểm nhiễu. Trên Pathbased, 109 trong 110 điểm của một lớp được gán −1. Nếu không cho nhãn nhiễu ghép với lớp thật, ACC của DBSCAN giảm từ 0,9133 xuống 0,5500. Density đạt 0,8733 và gán cụm cho đủ 300 điểm. [Phân tích Shape](docs/05_experiment02.md) giải thích tiền xử lý, khác biệt giữa công thức (4) và mã 1.5.3, cùng sai lệch lớn nhất 0,7108% của AMI trên Pathbased.

![So sánh phân hoạch trên Pathbased](results/02_shape_datasets/figures/Pathbased.png)

## Kết quả 03 · Vai trò của điểm đại diện

Nhóm giữ nguyên bước gom, ngưỡng ghép Distance và cách gán lại cụm nhỏ. Chỉ đại diện khi xét liên kết thay đổi từ điểm mở nhóm sang trọng tâm. Cả hai nhánh xét đủ 83.020 cặp trên chín bộ dữ liệu. Bản dùng điểm mở khớp với CLASSIX Distance của 01–02 trên cả chín bộ.

**ARI trung bình giảm từ 0,7686 xuống 0,6217** khi dùng trọng tâm. Trên Flame, hai cạnh mới nối hai vùng thành một cụm. Trên Spiral, ba cạnh mất đi khiến các nhánh xoắn bị tách, dù tổng số cạnh tăng. Đây là kết quả với cấu hình gốc cố định. Trên Iris, ARI giảm nhẹ trong khi NMI, AMI và FMI tăng.

[Phân tích và giới hạn](docs/06_ablation_study.md) · [So sánh 9 bộ](results/03_ablation_study/comparison.csv) · [Hình sáu độ đo](results/03_ablation_study/figures/metrics.png) · [Giải thích Flame](results/03_ablation_study/figures/Flame_bridge.png) · [Toàn bộ kết quả](results/03_ablation_study/)

[Benchmark riêng](results/03_ablation_study/runtime_summary.csv) luân phiên hai nhánh sau 3 lượt làm nóng, giữ 20 lượt mỗi biến thể trên mỗi bộ. Điểm mở có ARI cao hơn trên 9/9 bộ ở cấu hình gốc và trung vị thời gian sau gom thấp hơn trên 7/9 bộ. Cả chín cặp khoảng Q1–Q3 giao nhau. Giữ radius và scale giúp cô lập đại diện, chưa chứng minh cấu hình tối ưu cho trọng tâm.

### Đối chiếu 03 · Đổi ngưỡng ghép

[Quét 198 cấu hình](results/03_ablation_study/supplement/scale_sweep.csv) gồm 9 bộ × 2 đại diện × 11 ngưỡng. Tại scale = 1,5 điểm mở thắng 9/9. Nếu dùng nhãn thật để so **đỉnh ARI hậu nghiệm** của từng đường, trọng tâm thắng 5, hòa 1 và thua 3. Trên Spiral, tăng scale của trọng tâm từ 1,5 lên 1,6 đưa ARI từ 0,7315 lên 1. Trên Flame, giảm về 1,4 mới tách được hai cụm. [Xem đồ thị và phân tích](docs/06_ablation_study.md#quet-scale).

Tùy chọn `representative="centroid"` trong [CLASSIX](src/classix.py) chỉ đổi đại diện lúc [ghép Distance](src/merging.py). Mặc định vẫn là `start`. Cả 198 trường hợp chạy bằng cửa sổ PC1 đã đối chiếu với duyệt toàn bộ cặp. Benchmark gốc giữ nguyên.

## Kết quả 04 · WDBC ngoài bài báo

[UCI WDBC](https://doi.org/10.24432/C5DW2B) có 569 mẫu. Bỏ ID, tách nhãn, chuẩn hóa Z-score và fit đủ 30 đặc trưng. Thử 834 cấu hình. Với độ phủ c ít nhất 50%, tối đa hóa c(Silhouette + 1) − 1 trên các phân hoạch hợp lệ. Chỉ mở nhãn sau khi khóa lựa chọn và fit lại.

| Phương pháp | Cỡ cụm | ARI | ACC_strict | Silhouette | Độ phủ | Fit trung vị (IQR), ms |
|---|---|---:|---:|---:|---:|---:|
| DBSCAN | 524, 2 | 0,037650 | 0,595782 | 0,265667 | 92,44% | 3,989 (1,681) |
| CLASSIX Distance | 2, 567 | 0,004828 | 0,630931 | 0,660667 | 100% | 7,248 (1,829) |
| CLASSIX Density | 15, 554 | 0,038394 | 0,653779 | 0,421085 | 100% | 25,527 (6,926) |

**Silhouette cao nhất đi kèm ARI thấp nhất.** Distance tách riêng hai mẫu. Density gán lại 103 mẫu, tăng độ phủ nhưng giảm ARI. DBSCAN nhanh nhất và để lại 43 nhiễu. Cả ba phân hoạch đều lệch mạnh. Các số đo này không đánh giá năng lực chẩn đoán.

[Giao thức, kết quả và nghiệm thu](docs/07_experiment04.md) · [Bảng điểm](results/04_new_dataset/scores.csv) · [Lưới tham số](results/04_new_dataset/parameter_search.csv) · [Tám hình PNG và PDF](results/04_new_dataset/figures/) · [Toàn bộ kết quả](results/04_new_dataset/)

### Phân tích hậu nghiệm 04 · Cỡ cụm tối thiểu

Sau khi xem kết quả chính, nhóm thử yêu cầu cỡ cụm nhỏ nhất chiếm ít nhất 0%, 2,5%, 5% hoặc 10% số mẫu được phủ. Giữ J và mọi điều kiện gốc, chọn từ 834 cấu hình trước khi dùng nhãn. Ở 5%, ARI lần lượt là **0,2684 / 0,5444 / 0,6992** cho DBSCAN / Distance / Density. DBSCAN chỉ phủ 53,78% và không còn ứng viên ở 10%. Ngưỡng 5% chưa được xác nhận tối ưu. Kết quả chính ở trên giữ nguyên.

Ba cấu hình DBSCAN có cặp láng giềng nằm tại biên eps. Trên cùng máy, thay cách truy vấn có thể đổi lựa chọn hậu nghiệm từ mã 123 sang 124 ở 2,5% và 5%. [Phân tích và giới hạn](docs/07_experiment04.md#bổ-sung-hậu-nghiệm--độ-nhạy-theo-cỡ-cụm-tối-thiểu) · [Bảng theo ngưỡng](results/04_new_dataset/cluster_size_sensitivity.csv) · [Biểu đồ](results/04_new_dataset/figures/cluster_size_sensitivity.png) · [Đối chiếu DBSCAN](results/04_new_dataset/dbscan_boundaries.csv)

### Đối chiếu 04 · Cách chọn của nhóm

[Lưới bổ sung 228 cấu hình](docs/07_experiment04.md#doi-chieu-nhom) dùng Silhouette có điều kiện về độ phủ và kích thước cụm trên 569 mẫu. [Bảng riêng](results/04_new_dataset/supplement/scores.csv) cho ARI Distance **0,6991**, Distance dùng trọng tâm **0,7051**, cả hai luật Density **0,5663**. DBSCAN đạt **0,2649** và chỉ phủ **53,60%** sau khi nới điều kiện. K-Means++ biết trước k = 2 đạt **0,6536**. Các giá trị này không thay thế bảng chính hay phân tích τ.

Khi [chọn lại trên 455 mẫu và dự đoán 114 mẫu](results/04_new_dataset/supplement/generalization.csv), ARI test của Distance và Density lần lượt là 0,6438 và 0,6734. Đây là một lần chia phân tầng, chưa đủ để suy ra kết quả chẩn đoán hoặc ưu thế tổng quát.

### Độ ổn định 04 · Mười lần chia 80/20

Với seed 2026–2035, mỗi phương pháp có ARI test cao hơn ở **5/10 lần**. Distance đạt trung bình 0,6253 (độ lệch chuẩn mẫu 0,1550). Density union đạt 0,6143 (0,2196). Ở seed 2034, Density union tạo hai cụm 4 và 110 mẫu trên test, ARI còn 0,0534. Kết quả của một lần chia có thể khác đáng kể so với trung bình. Các tập test có thể chồng lấn, chưa thể suy rộng ưu thế của phương pháp nào.

[Phân tích 10 lần chia](docs/07_experiment04.md#on-dinh-10-seed) · [Bảng từng lần](results/04_new_dataset/stability/detail.csv) · [Thống kê sáu độ đo](results/04_new_dataset/stability/summary.csv) · [Biểu đồ](results/04_new_dataset/stability/figures/stability.png)

### Đối chiếu với bản thực nghiệm của Huy

Nhóm giữ nguyên [kết quả TN03](results/03_ablation_study/supplement/original/) và [kết quả TN04](results/04_new_dataset/supplement/original/) từ [bản c27abaa](https://github.com/TVinhQuang/Clustering/tree/c27abaaa752f5ed9070f819362d5430d078d1b34). Xem [mô tả TN03](https://github.com/TVinhQuang/Clustering/blob/c27abaaa752f5ed9070f819362d5430d078d1b34/docs/06_experiment03.md), [mô tả TN04](https://github.com/TVinhQuang/Clustering/blob/c27abaaa752f5ed9070f819362d5430d078d1b34/docs/07_experiment04.md) và [notebook gốc](https://github.com/TVinhQuang/Clustering/tree/c27abaaa752f5ed9070f819362d5430d078d1b34/notebooks) để đọc theo quy ước của hai run W&B. Bản tích hợp tái hiện 198 cấu hình TN03 và 228 cấu hình TN04 trong các thư mục `supplement/`.

## Đọc kết quả tái hiện 01 và 02

| Nội dung | Thực nghiệm 01 | Thực nghiệm 02 |
|---|---|---|
| Tham số, phiên bản và SHA-256 | [config.json](results/01_real_datasets/config.json) | [config.json](results/02_shape_datasets/config.json) |
| Điểm, số cụm, nhiễu, độ phủ và thời gian | [15 dòng](results/01_real_datasets/scores.csv) | [30 dòng](results/02_shape_datasets/scores.csv) |
| Sai lệch với số in và mã tham khảo | [36 ô](results/01_real_datasets/comparison.csv) | [72 ô](results/02_shape_datasets/comparison.csv) |
| Nhóm, cạnh, truy vấn và thời gian từng bước | [diagnostics.csv](results/01_real_datasets/diagnostics.csv) | [diagnostics.csv](results/02_shape_datasets/diagnostics.csv) |
| So sánh giữ nhiễu và gán lại | [outliers.csv](results/01_real_datasets/outliers.csv) | [outliers.csv](results/02_shape_datasets/outliers.csv) |
| Phân hoạch, chỉ số, sai lệch | [5 hình PNG và PDF](results/01_real_datasets/figures/) | [8 hình PNG và PDF](results/02_shape_datasets/figures/) |

ACC dùng ghép Hungarian. Cả sáu chỉ số chính gồm ACC, NMI, ARI, AMI, FMI và V-Measure đều chấm trên mọi mẫu, coi −1 là một nhãn dự đoán. Khi đếm cụm và tính ACC_strict, chỉ xét các cụm hợp lệ. Mẫu số của ACC_strict vẫn là toàn bộ tập. Độ phủ là tỷ lệ mẫu có nhãn khác −1. Bài báo chỉ in ARI, AMI, FMI và V-Measure cho các so sánh này.

Các cột thời gian đo một lần fit. Các cột `pairs_*` chỉ đếm cặp tính trực tiếp, số tâm truy vấn cKDTree được báo riêng. PCA hai chiều chỉ dùng vẽ ở 01. Hình Shape dùng tọa độ gốc. Các tệp PNG có độ phân giải 360 dpi, kèm PDF để chèn báo cáo.

## Cấu trúc dự án

```text
Clustering/
├── paper/
│   └── paper.pdf       # Bài báo CLASSIX
├── classix-master/     # Tùy chọn, do lệnh đối chiếu tạo trên máy
├── docs/               # Tài liệu nghiên cứu
├── src/                # Mã nguồn do nhóm tự viết
├── notebooks/          # Notebook thực nghiệm
├── data/               # Dữ liệu thực nghiệm
├── results/            # Bảng kết quả và biểu đồ
├── Report.pdf          # Báo cáo IEEE, nguồn trong docs/report/
├── README.md
├── requirements.txt
└── .gitignore
```

## Truy cập dự án

Hai lệnh sau tải bản đã công bố trên GitHub.

```bash
git clone https://github.com/TVinhQuang/Clustering.git
cd Clustering
```

Môi trường đã kiểm tra dùng CPython **3.12**. Để chạy trong PowerShell tại thư mục gốc, tạo môi trường ảo nếu chưa có rồi cài các phiên bản đã dùng cho thực nghiệm.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Các lệnh bên dưới dùng `python` của môi trường ảo. Trên Windows có thể thay bằng `.\.venv\Scripts\python.exe`.

## Chạy thực nghiệm và mở notebook

| Thực nghiệm | Mã marimo | Google Colab | Tải tệp độc lập | W&B |
|---|---|---|---|---|
| 01 · Dữ liệu thực | [01_real_datasets.py](notebooks/01_real_datasets.py) | [Mở 01](https://colab.research.google.com/github/TVinhQuang/Clustering/blob/main/notebooks/01_real_datasets.ipynb) | [01.ipynb](notebooks/01_real_datasets.ipynb) | [Bảng 2](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ec0nlhas) |
| 02 · Shape | [02_shape_datasets.py](notebooks/02_shape_datasets.py) | [Mở 02](https://colab.research.google.com/github/TVinhQuang/Clustering/blob/main/notebooks/02_shape_datasets.ipynb) | [02.ipynb](notebooks/02_shape_datasets.ipynb) | [Bảng 5](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ufqwardh) |
| 03 · Điểm đại diện | [03_ablation_study.py](notebooks/03_ablation_study.py) | [Mở 03](https://colab.research.google.com/github/TVinhQuang/Clustering/blob/main/notebooks/03_ablation_study.ipynb) | [03.ipynb](notebooks/03_ablation_study.ipynb) | [Cố định](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/0qeoj0lg) · [Ablation](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/4uus5kt3) · [Thời gian](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/jyc1jq48) |
| 04 · WDBC | [04_new_dataset.py](notebooks/04_new_dataset.py) | [Mở 04](https://colab.research.google.com/github/TVinhQuang/Clustering/blob/main/notebooks/04_new_dataset.ipynb) | [04.ipynb](notebooks/04_new_dataset.ipynb) | [834](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/umlozmfz) · [Hậu nghiệm τ](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/bznj0gvf) · [228](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/tdpth9rx) · [10 seed](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/qkuqhxar) |

Mở từng tệp độc lập trong một phiên mới và chọn **Run all**. Khi chạy trong dự án, notebook ưu tiên mã ở máy và ghi vào thư mục con `notebook/` của thực nghiệm. Khi chỉ có tệp ipynb, ô mã đầu tiên tạo bản sao mã nguồn và dữ liệu đi kèm. Kết quả nằm dưới `results/<tên thực nghiệm>/`. W&B mặc định tắt, không cần khóa API.

**Chạy trên Google Colab.** Nhóm đã chạy thành công cả bốn notebook trên Google Colab và Jupyter cục bộ. Chọn liên kết **Mở** trong bảng để dùng bản trên nhánh `main` của GitHub. Nếu đã tải tệp `.ipynb` về máy, chọn **File → Upload notebook** trên [Google Colab](https://colab.research.google.com/).

```bash
python -m src.experiment01
python -m src.experiment02
python -m src.experiment03
python -m src.runtime03
python -m src.experiment04
```

**Đường dẫn đầu ra.** Bốn lệnh thực nghiệm và các lệnh bổ sung mặc định ghi vào `results/<tên thực nghiệm>/rerun/`. Mỗi lần chạy lại có thể thay các tệp trong thư mục này. Để lưu nhiều lần, đặt `CLASSIX_OUTPUT` tới thư mục riêng cho từng thực nghiệm. Các bảng đã nghiệm thu ở thư mục cha và dữ liệu trong `data/` được giữ nguyên. Thời gian có thể khác giữa các lần chạy.

**Thực nghiệm bổ sung.** Chạy `python -m src.extension03` hoặc `python -m src.extension04` để tạo thư mục con `supplement/` trong lần chạy hiện tại. Thư mục này chứa cấu hình, CSV và hình PNG/PDF. So với mốc [TN03](results/03_ablation_study/supplement/) và [TN04](results/04_new_dataset/supplement/). Chạy `python -m src.stability04` để tính riêng 10 lần chia trong `stability/`.

| Nguồn cho phân tích τ | Lệnh chạy từ thư mục gốc | Đầu ra mặc định trong TN04 |
|---|---|---|
| [834 cấu hình đã khóa](data/reference04/parameter_search.csv) | `python -m src.sensitivity04` | `rerun/` |
| Lưới tính lại sau `python -m src.experiment04` | `python -m src.sensitivity04 --source rerun` | `rerun/tau_rerun/` |

Nguồn tham chiếu được kiểm tra SHA-256 trước khi đọc. Lệnh dừng khi sai mã kiểm tra. Chỉ định CSV khác bằng `--source rerun --grid <đường-dẫn-CSV>`. Xem nguồn và mã băm trong `tau_config.json`. Phân tích τ giữ nguyên quy tắc J của lưới 834. [Giao thức 228](docs/07_experiment04.md#doi-chieu-nhom) thay cả lưới lẫn quy tắc chọn nên không thể quy toàn bộ chênh lệch ARI cho một yếu tố.

```bash
python -m marimo run notebooks/01_real_datasets.py
python -m marimo run notebooks/02_shape_datasets.py
python -m marimo run notebooks/03_ablation_study.py
python -m marimo run notebooks/04_new_dataset.py
```

Để xuất cả bốn notebook độc lập, chạy `python notebooks/build_colab.py`. Thêm `--only 04_new_dataset` để chỉ xuất 04.

## Mã nguồn tác giả và phương pháp đối chiếu

**Kiểm tra nhanh.** Sau khi [cài môi trường](#truy-cập-dự-án), chạy lệnh sau từ thư mục gốc để tái hiện đối chiếu trên chín bộ dữ liệu. Bốn notebook Colab có thể chạy độc lập, không cần bước này.

```bash
python -m src.check_reference --compare
```

| Thành phần | Nguồn và vai trò |
|---|---|
| Nhóm tự cài đặt | [Tiền xử lý](src/preprocessing.py), [gom điểm](src/aggregation.py), [ghép nhóm](src/merging.py), [xử lý ngoại lai](src/outliers.py) và [lớp CLASSIX](src/classix.py). |
| Mã của Chen và Güttel | [CLASSIX 1.5.3 tại commit `45150d3`](https://github.com/nla-group/classix/tree/45150d36d092dd17ddfb972edb5e796118771d3f) · [Bản Python](https://github.com/nla-group/classix/blob/45150d36d092dd17ddfb972edb5e796118771d3f/classix/clustering.py) · [Giấy phép MIT](https://github.com/nla-group/classix/blob/45150d36d092dd17ddfb972edb5e796118771d3f/LICENSE). |
| Dữ liệu và tham số | TN01 dùng [ba bộ dữ liệu thực](docs/04_experiment01.md) và [tham số gốc](https://github.com/nla-group/classix/blob/45150d36d092dd17ddfb972edb5e796118771d3f/exps/run_real_world.py#L975-L1092). TN02 dùng [sáu bộ Shape](docs/05_experiment02.md) và [tham số gốc](https://github.com/nla-group/classix/blob/45150d36d092dd17ddfb972edb5e796118771d3f/exps/run_shape_bk.py#L98-L161). |
| Nhãn đối chiếu | Hai notebook đầu tính lại các chỉ số từ nhãn tác giả đã lưu cho [TN01](data/reference01.json) và [TN02](data/reference02.json). Lệnh trên tạo lại nhãn trong bộ nhớ và so với cả bản lưu lẫn kết quả vừa chạy của nhóm. |

**Cách đọc kết quả.** Với mỗi bộ dữ liệu, nhóm đối chiếu hai cách ghép Distance và Density. Kết quả đã kiểm tra là **TN01 khớp 6/6, TN02 khớp 12/12**. ARI bằng 1 giữa hai phân hoạch cho biết các mẫu được chia cụm giống nhau dù số hiệu cụm có thể khác. ARI so với nhãn lớp thật được báo cáo riêng.

**Cách lấy mã.** [Lệnh đối chiếu](src/check_reference.py) tải 20 tệp (khoảng 304 KiB) từ đúng commit trên vào `classix-master/` nếu thư mục này chưa có. Lệnh kiểm tra SHA-256 của tám tệp Python, hai chương trình thực nghiệm chứa tham số, chín tệp dữ liệu và giấy phép. Nếu thư mục đã có, lệnh kiểm tra tại chỗ, giữ nguyên tệp và dừng khi có tệp thiếu hoặc sai mã băm. Chỉ các tệp đã kiểm tra được dùng để chạy bản Python gốc, không cần biên dịch Cython. Thư mục này được [loại khỏi Git](.gitignore).

Để chỉ tải và kiểm tra tệp, chạy `python -m src.check_reference`. Nếu cần lưu nhãn mới ra đĩa, sau bước này chạy hai lệnh dưới đây. Mặc định, mỗi lệnh ghi vào `rerun/reference01.json` hoặc `rerun/reference02.json` của thực nghiệm tương ứng và giữ nguyên nhãn trong `data/`.

```bash
python -m src.reference01
python -m src.reference02
```

## Weights & Biases – Experiment Tracking

[Project classix-reproduction](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction) thuộc entity `fastthe51-c-nh-n`. Quyền đọc công khai đã được kiểm tra khi nghiệm thu các run ban đầu. Cả 10 run tại thời điểm kiểm tra đều ở trạng thái `finished`. Hai run 03 và 04 gốc có tag `independent-study` và `local-reference`. Hai run 04 cùng tên được phân biệt bằng ID. `umlozmfz` dùng lưới chính 834 cấu hình, `tdpth9rx` dùng lưới 228 của Huy.

| Thực nghiệm | Run W&B | Đã đối chiếu |
|---|---|---|
| 01 bản gốc | [ffk675ye](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ffk675ye) | 270 số đo khớp với bản lưu gốc đã lọc thông tin máy |
| **01 cập nhật** | [ec0nlhas](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ec0nlhas) | 567 số đo, 4 bảng và 5 hình |
| **02 Shape** | [ufqwardh](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ufqwardh) | 1.134 số đo, 4 bảng và 8 hình |
| **03 điểm đại diện** | [0qeoj0lg](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/0qeoj0lg) | 576 số đo, 4 bảng và 5 hình |
| **04 WDBC** | [umlozmfz](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/umlozmfz) | 178 số đo, 14 bảng và 8 hình |
| **03 Ablation** | [4uus5kt3](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/4uus5kt3) | 549 số đo, 4 bảng và 3 hình |
| **04 Breast Cancer** | [tdpth9rx](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/tdpth9rx) | 240 số đo, 5 bảng và 3 hình |
| 03 · Thời gian sau gom | [jyc1jq48](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/jyc1jq48) | 2 bảng, 360 lượt đo, 72 dòng tổng hợp và 1 hình |
| 04 · Độ nhạy theo τ | [bznj0gvf](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/bznj0gvf) | 4 bảng, 12 quyết định ở 4 ngưỡng, đối chiếu biên DBSCAN và 1 hình |
| 04 · Độ ổn định 10 seed | [qkuqhxar](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/qkuqhxar) | 76 số đo tổng hợp, 2 bảng và 1 hình |

Khi tích hợp, nhóm tải lại 9 bảng của hai run đối chiếu. Bảy bảng khớp dữ liệu GitHub ngoài thời gian đo. Hai bảng còn lại được so trực tiếp với các cột chung trong kết quả tính lại. Bản tích hợp giữ nguyên các run đó, không tạo bản trùng. Các kiểm tra bổ sung như số cạnh đầy đủ và nhãn khớp khi duyệt mọi cặp lưu tại máy.

Nhóm đã tải lại 26 bảng của 01 cập nhật, 02, 03 và 04, đối chiếu với CSV, kiểm tra số đo, cấu hình và so 26 hình với PNG trong dự án. Ba run bổ sung về thời gian, ngưỡng τ và 10 seed dùng riêng 8 bảng và 3 hình. Bảng dự đoán theo mẫu của 04 không gửi lên W&B. Bản 01 gốc giữ số đo của lần chạy trước nên thời gian có thể khác bản cập nhật.

[Mã tracking](src/tracking.py) mặc định tắt, không cần tài khoản để chạy thực nghiệm. Các nhóm run là `experiment-01-real-datasets`, `experiment-02-shape-datasets`, `experiment-03-ablation` và `experiment-04-new-dataset`. Cột nguồn trong bảng điểm ghi `group` (nhóm tự cài), `sklearn` (DBSCAN) hoặc `author` (nhãn tham khảo). Giữ chế độ `disabled` khi chạy lại để xem kết quả. Các lệnh `src.runtime03`, `src.sensitivity04`, `src.stability04` chỉ ghi cục bộ. Có thể kiểm tra gói bổ sung tại máy bằng `python -m src.tracking stability results/04_new_dataset/stability --mode offline`. Thay `stability` và thư mục bằng `tau results/04_new_dataset` hoặc `runtime03 results/03_ablation_study` cho hai phần còn lại. Các run ghi trong bảng đã đồng bộ, không gửi lại.

Để ghi **online**, cài thư viện bằng `pip install -r requirements.txt` và đăng nhập qua CLI. Trong PowerShell đã kích hoạt môi trường ảo, dùng tài khoản có quyền ghi tại entity bên dưới hoặc thay bằng entity của bạn. Mỗi lệnh thực nghiệm tạo một run mới.

```powershell
wandb login
$env:WANDB_ENTITY = "fastthe51-c-nh-n"
$env:WANDB_PROJECT = "classix-reproduction"
$env:WANDB_MODE = "online"
python -m src.experiment01
python -m src.experiment02
```

Để ghi **offline**, đặt `$env:WANDB_MODE = "offline"` rồi chạy thực nghiệm. Giữ nguyên thư mục run và các tệp bảng đang chờ đồng bộ. Để tắt, dùng `$env:WANDB_MODE = "disabled"`. Trước khi đồng bộ, kiểm tra ID trên project và danh sách tệp. Chỉ chọn đúng một thư mục `offline-run-…` và giữ bản gốc sau khi tải. Ví dụ đồng bộ một run chưa có trên máy chủ bằng PowerShell.

```powershell
$env:WANDB_MODE = "online"
$run = Read-Host "Đường dẫn thư mục offline-run đã kiểm tra"
wandb sync --entity $env:WANDB_ENTITY --project $env:WANDB_PROJECT --skip-console --no-sync-tensorboard "$run"
```

**Lưu ý với W&B 0.24.2.** Nếu lệnh chuẩn báo đã đồng bộ nhưng không tạo run do lỗi `ServerSettings`, kiểm tra trực tiếp ID trên project. Chỉ khi xác nhận ID chưa tồn tại, chọn đúng thư mục đã rà soát và dùng lệnh sau. Cờ `--no-skip-synced` bỏ qua dấu đã đồng bộ tại máy. Không chạy lại lệnh cho những ID đã có trên máy chủ.

```powershell
wandb beta sync --entity $env:WANDB_ENTITY --project $env:WANDB_PROJECT --no-skip-synced "$run"
```

Sau khi tải, kiểm tra trạng thái `finished`, config, bảng và hình trên W&B. Danh sách run và chỉ số tổng hợp có thể xuất hiện chậm hơn trang chi tiết từng run.

**Trên Google Colab**, để ghi online, thêm một ô trước ô chuẩn bị dữ liệu trong phiên riêng. Dùng lời nhắc đăng nhập của W&B. Không lưu thông tin đăng nhập trong notebook hoặc kết quả chia sẻ. Chọn `offline` và bỏ dòng đăng nhập nếu chỉ muốn ghi tại máy ảo. Tải thư mục kết quả về trước khi kết thúc phiên.

```python
%pip install -q wandb==0.24.2
import os
import wandb

os.environ["WANDB_ENTITY"] = "fastthe51-c-nh-n"
os.environ["WANDB_PROJECT"] = "classix-reproduction"
os.environ["WANDB_MODE"] = "online"
wandb.login()
```

Các run trong project được công khai để giảng viên xem. Trước khi ghi thêm run, hãy kiểm tra tệp đính kèm và thông tin máy. Git bỏ qua thư mục log W&B.

## Chạy thử CLASSIX

Thuật toán chỉ cần NumPy và SciPy. Bộ kiểm thử dùng thêm thư viện thực nghiệm. Ngoài 108 kiểm thử tại thời điểm viết báo cáo, nhóm có [bốn kiểm thử đối chiếu TN03–04](src/tests/test_new_data.py) và [kiểm thử quy trình lấy mã tác giả](src/tests/test_check_reference.py). Bốn notebook đã chạy độc lập và tái lập 48 CSV ngoài các cột thời gian. Khi xuất ipynb, chương trình so SHA-256 của từng tệp nhúng với mã và dữ liệu hiện tại. Xem [biên bản nghiệm thu](docs/09_verification.md) để tra kết quả từng notebook và giới hạn kiểm tra.

```bash
python -m unittest discover -s src/tests -v
```

Ví dụ sau dùng sáu điểm trong [bài tập tính tay](docs/02_classix_by_hand.md). Với riêng bộ điểm này, `mext = 0.7`. Để chọn bán kính thực R, ta truyền `radius = R / mext`.

```python
from src import CLASSIX

X = [[0, 0], [0.4, 0], [0.6, 2], [0.6, -2], [1.2, 0], [5, 0]]
for R in (1, 1.2):
    model = CLASSIX(radius=R / 0.7, method="distance").fit(X)
    print(R, model.group_labels_, model.labels_, model.n_clusters_)
```

Kết quả lần lượt có 5 và 4 nhóm ban đầu. Cả hai lần đều cho 4 cụm cuối. Đổi `method="density"` để thử ghép theo mật độ. Xem [cách đọc mã, hai cách tính bán kính và kiểm tra với bản tác giả](docs/03_classix_implementation.md).
