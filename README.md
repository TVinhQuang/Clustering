# CLASSIX · Phân cụm và ứng dụng

**Khi nào nên ghép các nhóm điểm theo khoảng cách, khi nào nên dựa vào mật độ?** Nhóm đã cài đặt CLASSIX bằng Python để so sánh hai cách ghép này trên dữ liệu thực và các cụm có hình dạng phức tạp.

> **Đã hoàn thành cả 4 thực nghiệm trên 10 bộ dữ liệu.** Thực nghiệm 01–02 tái hiện 108/108 giá trị từ Bảng 2 và 5 khi làm tròn hai chữ số (18/18 cấu hình CLASSIX trùng phân hoạch tác giả). Thực nghiệm 03 (*ablation study* điểm khởi đầu ↔ trọng tâm trên 9 bộ) và Thực nghiệm 04 (đánh giá không giám sát trên Breast Cancer Wisconsin 569 × 30) đã triển khai kèm notebook và kết quả. Báo cáo IEEE hoàn chỉnh viết riêng.

## Bài báo nghiên cứu

Xinye Chen và Stefan Güttel (2024). **[Fast and explainable clustering based on sorting](https://doi.org/10.1016/j.patcog.2024.110298)**. *Pattern Recognition*, tập 150, bài 110298.

[Đọc PDF trong dự án](paper/paper.pdf) · [Bản arXiv v2](https://arxiv.org/pdf/2202.01456v2) · [Mã nguồn của tác giả](https://github.com/nla-group/classix)

CLASSIX sắp xếp các điểm theo hình chiếu lên thành phần chính thứ nhất. Thứ tự này giúp thuật toán bỏ qua nhiều phép tính khoảng cách khi gom các điểm gần nhau thành nhóm nhỏ. Sau đó, thuật toán ghép các nhóm thành cụm theo một trong hai tiêu chí.

| Cách ghép | Câu hỏi quyết định |
|---|---|
| Theo khoảng cách | Hai điểm khởi đầu của hai nhóm có đủ gần nhau không? |
| Theo mật độ | Mật độ vùng giao có đạt ngưỡng của công thức (4) hoặc của bản tác giả 1.5.3 không? |

Nhóm cài đặt thuật toán dựa trên mô tả trong bài báo. Mã nguồn của tác giả chỉ dùng để kiểm tra và đối chiếu kết quả.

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

## Kết quả 03 · Vai trò của điểm đại diện (Ablation study)

Giữ nguyên các nhóm ban đầu $G_0, \dots, G_{\ell-1}$, bán kính $R$ và ngưỡng ghép `scale × R`, chỉ thay đại diện ghép từ điểm khởi đầu $x_{s(i)}$ sang trọng tâm nhóm $\mu_i$. Tại cấu hình cố định (`scale = 1,5`), biến thể `centroid` làm giảm ARI trên cả **9/9** bộ dữ liệu — mạnh nhất ở Flame (`0,8695 → 0,0000` do nối nhầm qua khe hở) và Spiral (`0,9710 → 0,7315` do đứt chuỗi cong). Ở `scale = 1,0`, `start` luôn có 0 cạnh ghép vì các điểm khởi đầu cách nhau $> R$, trong khi `centroid` đã tạo từ 2 đến 42 cạnh. Khi quét lại `scale ∈ [1,0; 2,0]`, `centroid` đạt đỉnh ARI cao hơn ở 5/9 bộ nhưng mất bất biến hình học và phải sắp lại trọng tâm theo PC1. Xem [phân tích Thực nghiệm 03](docs/06_experiment03.md).

![Ảnh hưởng của điểm đại diện](results/03_ablation_representative/figures/ablation_ari_delta.png)

## Kết quả 04 · Dữ liệu mới (Breast Cancer Wisconsin)

Đánh giá mù nhãn trên 569 mẫu × 30 thuộc tính (2 lớp Benign/Malignant) bằng tiêu chí tối đa hóa Silhouette cân bằng ($k \ge 2$, cụm nhỏ nhất $\ge 5\%n$, độ phủ $\ge 80\%$, nới xuống $50\%$ khi cần). **CLASSIX Distance** đạt `ARI = 0,699079` (`ACC = 0,919156`), vượt **K-Means++ (`k=2`)** (`ARI = 0,653625`) và bỏ xa **DBSCAN** (`ARI = 0,264893`, độ phủ `53,6%`). Trong không gian 30 chiều, tỷ lệ giao thể tích $f$ tối đa chỉ `0,002981` nên `density_union` và `density_min_ball` cho kết quả trùng khớp (`ARI = 0,566254`). Trên chia tập 80/20 không rò rỉ nhãn, `CLASSIX.predict()` đạt `ARI = 0,6438` (Distance) và `0,6734` (Density) trên tập kiểm thử. Xem [phân tích Thực nghiệm 04](docs/07_experiment04.md).

![Phân hoạch PCA 2D trên Breast Cancer](results/04_new_dataset/figures/BreastCancer_pca.png)

## Đọc kết quả đã lưu

| Nội dung | Thực nghiệm 01 | Thực nghiệm 02 | Thực nghiệm 03 | Thực nghiệm 04 |
|---|---|---|---|---|
| Tham số, phiên bản và SHA-256 | [config.json](results/01_real_datasets/config.json) | [config.json](results/02_shape_datasets/config.json) | [config.json](results/03_ablation_representative/config.json) | [config.json](results/04_new_dataset/config.json) |
| Bảng điểm chính | [15 dòng](results/01_real_datasets/scores.csv) | [30 dòng](results/02_shape_datasets/scores.csv) | [18 dòng](results/03_ablation_representative/scores.csv) | [12 dòng](results/04_new_dataset/scores.csv) |
| Đối chiếu / Quét lưới | [36 ô](results/01_real_datasets/comparison.csv) | [72 ô](results/02_shape_datasets/comparison.csv) | [9 bộ](results/03_ablation_representative/comparison.csv) · [198 dòng scale](results/03_ablation_representative/scale_sweep.csv) | [grid_search](results/04_new_dataset/grid_search.csv) · [80/20 split](results/04_new_dataset/generalization.csv) |
| Chẩn đoán từng bước | [diagnostics.csv](results/01_real_datasets/diagnostics.csv) | [diagnostics.csv](results/02_shape_datasets/diagnostics.csv) | Tích hợp trong comparison | [diagnostics.csv](results/04_new_dataset/diagnostics.csv) |
| So sánh giữ nhiễu và gán lại | [outliers.csv](results/01_real_datasets/outliers.csv) | [outliers.csv](results/02_shape_datasets/outliers.csv) | [outliers.csv](results/03_ablation_representative/outliers.csv) | [outliers.csv](results/04_new_dataset/outliers.csv) |
| Biểu đồ PNG 360 dpi và PDF | [5 hình](results/01_real_datasets/figures/) | [8 hình](results/02_shape_datasets/figures/) | [3 hình](results/03_ablation_representative/figures/) | [3 hình](results/04_new_dataset/figures/) |

ACC dùng ghép Hungarian. Cả sáu chỉ số chính gồm ACC, NMI, ARI, AMI, FMI và V-Measure đều chấm trên mọi mẫu, coi −1 là một nhãn dự đoán. Khi đếm cụm và tính ACC_strict, chỉ xét các cụm hợp lệ. Mẫu số của ACC_strict vẫn là toàn bộ tập. Độ phủ là tỷ lệ mẫu có nhãn khác −1. Bài báo chỉ in ARI, AMI, FMI và V-Measure cho các so sánh này.

Các cột thời gian đo một lần fit. Các cột `pairs_*` chỉ đếm cặp tính trực tiếp, số tâm truy vấn cKDTree được báo riêng. PCA hai chiều chỉ dùng vẽ ở 01. Hình Shape dùng tọa độ gốc. Các tệp PNG có độ phân giải 360 dpi, kèm PDF để chèn báo cáo.

## Cấu trúc dự án

```text
Clustering/
├── paper/
│   └── paper.pdf       # Bài báo CLASSIX
├── classix-master/     # Mã tham khảo của tác giả, chỉ lưu trên máy
├── docs/               # Tài liệu nghiên cứu
├── src/                # Mã nguồn do nhóm tự viết
├── notebooks/          # Notebook thực nghiệm
├── data/               # Dữ liệu thực nghiệm
├── results/            # Bảng kết quả và biểu đồ
├── README.md
├── requirements.txt
└── .gitignore
```

## Truy cập dự án

Để tải phiên bản hiện tại về máy, chạy hai lệnh sau trong terminal.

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

| Thực nghiệm | Mã marimo | Google Colab | Tải tệp độc lập |
|---|---|---|---|
| 01 · Dữ liệu thực | [01_real_datasets.py](notebooks/01_real_datasets.py) | [Mở 01](https://colab.research.google.com/github/TVinhQuang/Clustering/blob/main/notebooks/01_real_datasets.ipynb) | [01.ipynb](notebooks/01_real_datasets.ipynb) |
| 02 · Shape | [02_shape_datasets.py](notebooks/02_shape_datasets.py) | [Mở 02](https://colab.research.google.com/github/TVinhQuang/Clustering/blob/main/notebooks/02_shape_datasets.ipynb) | [02.ipynb](notebooks/02_shape_datasets.ipynb) |
| 03 · Ablation điểm đại diện | [03_ablation_representative.py](notebooks/03_ablation_representative.py) | [Mở 03](https://colab.research.google.com/github/TVinhQuang/Clustering/blob/main/notebooks/03_ablation_representative.ipynb) | [03.ipynb](notebooks/03_ablation_representative.ipynb) |
| 04 · Dữ liệu mới | [04_new_dataset.py](notebooks/04_new_dataset.py) | [Mở 04](https://colab.research.google.com/github/TVinhQuang/Clustering/blob/main/notebooks/04_new_dataset.ipynb) | [04.ipynb](notebooks/04_new_dataset.ipynb) |

Trong Colab, chọn **Run all** với phiên Python mới cho từng notebook. Có thể tải tệp lên thủ công. Mỗi bản xuất kèm mã nhóm, dữ liệu và nhãn tham khảo. Nếu chạy trong repo, notebook ưu tiên tệp có sẵn. Nhóm đã kiểm tra bằng hai kernel Jupyter mới tại máy, mỗi thư mục ban đầu chỉ chứa một notebook. Chưa kiểm tra trực tiếp trên dịch vụ Colab.

```bash
python -m src.experiment01
python -m src.experiment02
python -m src.experiment03
python -m src.experiment04
```

Mỗi lần chạy ghi lại các bảng CSV, một tệp cấu hình JSON và các hình trong thư mục tương ứng dưới `results/`. Thời gian đo thay đổi giữa các lần chạy. Có thể mở từng notebook marimo thay cho chạy lệnh thực nghiệm. Đặt `CLASSIX_OUTPUT` cho từng notebook nếu muốn lưu ở thư mục khác.

```bash
python -m marimo run notebooks/01_real_datasets.py
python -m marimo run notebooks/02_shape_datasets.py
python -m marimo run notebooks/03_ablation_representative.py
python -m marimo run notebooks/04_new_dataset.py
```

**Đối chiếu độc lập.** Mặc định notebook tính lại các chỉ số từ nhãn [01](data/reference01.json) và [02](data/reference02.json). Nếu muốn tạo lại nhãn, đặt [mã tác giả](https://github.com/nla-group/classix) 1.5.3 trong `classix-master/` với thư mục `classix/` và `exps/` ngay bên trong. Dùng bản Python không Cython. Chạy lần lượt hai lệnh đầu rồi chạy lại thực nghiệm. Lệnh cuối sinh cả hai notebook độc lập sau khi thay đổi mã, nhãn hoặc dữ liệu.

```bash
python -m src.reference01
python -m src.reference02
python notebooks/build_colab.py
```

## Weights & Biases – Experiment Tracking

[Project classix-reproduction](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction) thuộc entity `fastthe51-c-nh-n`. Nhóm đã kiểm tra quyền **Public** bằng cách truy vấn API ẩn danh (`USER_READ`, `readOnly=true`) và xác nhận ba run bên dưới đều ở trạng thái `finished`. Để đọc kết quả hiện tại, chọn bản **01 cập nhật** và **02 Shape**.

| Thực nghiệm | Run W&B | Đã đối chiếu |
|---|---|---|
| 01 bản gốc | [ffk675ye](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ffk675ye) | 270 số đo khớp với bản lưu gốc đã lọc thông tin máy |
| **01 cập nhật** | [ec0nlhas](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ec0nlhas) | 567 số đo, 4 bảng và 5 hình |
| **02 Shape** | [ufqwardh](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ufqwardh) | 1.134 số đo, 4 bảng và 8 hình |
| **03 Ablation** | [4uus5kt3](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/4uus5kt3) | 549 số đo, 4 bảng và 3 hình |
| **04 Breast Cancer** | [tdpth9rx](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/ID_CỦA_04) | 240 số đo, 5 bảng và 3 hình |

Nhóm đã tải lại 8 bảng của hai run mới, so từng bảng với CSV, kiểm tra số đo, cấu hình và đối chiếu 13 hình với tệp PNG trong repo. Bản 01 gốc giữ số đo của lần chạy trước nên thời gian có thể khác bản cập nhật.

[Mã tracking](src/tracking.py) mặc định tắt, không cần tài khoản để chạy hai thực nghiệm. Mỗi run mới dùng một nhóm `experiment-01-real-datasets` hoặc `experiment-02-shape-datasets`. Mỗi bảng ghi rõ nguồn `group` (nhóm tự cài), `sklearn` (DBSCAN) hoặc `author` (nhãn tham khảo). Hình và bảng được ghi sau khi có kết quả.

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

**Lưu ý với W&B 0.24.2.** Nếu lệnh chuẩn báo đã đồng bộ nhưng không tạo run do lỗi `ServerSettings`, kiểm tra trực tiếp ID trên project. Chỉ khi xác nhận ID chưa tồn tại, chọn đúng thư mục đã rà soát và dùng lệnh sau. Nhóm đã dùng cách này để tải ba run bên trên. Cờ `--no-skip-synced` bỏ qua dấu đã đồng bộ tại máy. Không chạy lại lệnh cho những ID đã có trên máy chủ.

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

Thuật toán chỉ cần NumPy và SciPy. Bộ kiểm thử đầy đủ cần thêm các thư viện thực nghiệm. Trong 60 kiểm thử có một bài đối chiếu vét cạn 480 cấu hình và một bài kiểm tra thể tích bằng tích phân số.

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

## Thành viên và phân công

| Thành viên | Phần việc phụ trách |
|---|---|
| **Huy** | Thực nghiệm 03 (*ablation study* vai trò điểm đại diện) và Thực nghiệm 04 (đánh giá không giám sát trên Breast Cancer Wisconsin) |

Nhóm sẽ bổ sung đầy đủ họ tên, MSSV và phân công các phần còn lại của các thành viên khác sau khi tổng hợp.
