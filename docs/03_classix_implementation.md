# Buổi 3 · Từ một hàng dữ liệu đến nhãn cụm

Đọc [ví dụ sáu điểm](02_classix_by_hand.md) rồi chạy [đoạn Python trong README](../README.md#chạy-thử-classix). Mở [fit](../src/classix.py) để xem các hàm được gọi theo thứ tự nào.

| Bước | Đọc mã | Câu hỏi để kiểm tra |
|---|---|---|
| Chuẩn bị | [prepare_data](../src/preprocessing.py) | Vì sao cần cả hình chiếu một chiều và tọa độ đủ các chiều? |
| Gom điểm | [aggregate](../src/aggregation.py) | Điều gì xảy ra với C và E khi tăng R từ 1 lên 1,2? |
| Ghép nhóm | [merge_groups](../src/merging.py) | Khi hai nhóm không nối trực tiếp mà cùng nối với nhóm thứ ba, chúng thuộc mấy cụm? |
| Xử lý nhiễu | [handle_outliers](../src/outliers.py) | Khi `min_pts=2`, mỗi cụm đơn lẻ được xử lý thế nào với `noise` và `reassign`? |
| Trả kết quả | [CLASSIX.fit](../src/classix.py) | Sau khi sắp xếp, làm sao đưa nhãn về đúng hàng của mẫu ban đầu? |

## Kết quả tính tay để kiểm tra code

Giữ `method="distance"`, `scale=1.5`, `min_pts=1` và `extent="projection"`. Sáu mẫu theo thứ tự A, B, C, D, E, F. Mỗi số trong dãy nhãn cho biết mẫu tương ứng thuộc nhóm hay cụm nào.

| R | Nhãn nhóm | Phép đo khi gom điểm | Nhãn cụm |
|---|---|---:|---|
| 1 | 0 0 1 2 3 4 | 6 | 0 0 1 2 0 3 |
| 1,2 | 0 0 1 2 0 3 | 5 | 0 0 1 2 0 3 |

Thuộc tính `distance_count_` chỉ đếm số cặp được đo ở bước gom điểm. Khi R = 1, A cần đo tới B, C và D. C cần đo tới D và E. D cần đo tới E. Tổng cộng có 6 phép đo.

## Vì sao cùng radius mà số cụm khác nhau?

Trong [mục 3.1–3.2, trang 4](../paper/paper.pdf#page=4), bán kính thực là **R = radius × mext**. Bài báo nêu hai cách ước lượng mext. Với sáu điểm và cùng tham số `radius=1/0.7`, ta thu được các giá trị sau.

| Cách tính | mext | R | Số cụm khi ghép theo khoảng cách |
|---|---:|---:|---:|
| `projection` · Khoảng đối xứng nhỏ nhất quanh 0 chứa ít nhất một nửa số hình chiếu, lấy nửa độ dài | 0,7 | 1 | 4 |
| `median_norm` · Trung vị khoảng cách Euclid từ từng điểm đến trung bình của cả bộ dữ liệu | 1,70948 | 2,44212 | 2 |

Trên ví dụ này, thuộc tính `dataScale_` của bản tác giả 1.5.3 khớp với dòng thứ hai. Khi dùng cùng R = 1, cả hai cách đều cho 4 cụm. Với dữ liệu khác, hãy tính lại mext. Nếu mext bằng 0, bản của nhóm đặt R bằng 0 và chỉ gom các điểm trùng nhau.

## Đối chiếu độc lập với bản của tác giả

Để [đối chiếu 18 cấu hình TN01 và TN02](../README.md#mã-nguồn-tác-giả-và-phương-pháp-đối-chiếu), chạy `python -m src.check_reference --compare` từ thư mục gốc sau khi cài [các thư viện](../requirements.txt). Để chỉ chuẩn bị bản tác giả 1.5.3 trong `classix-master/` cho ví dụ dưới đây, chạy `python -m src.check_reference`.

Ví dụ này so sánh từng cặp mẫu có cùng cụm hay không vì hai chương trình có thể đánh số nhãn khác nhau. Bản CLASSIX do nhóm viết hoạt động độc lập với mã tác giả.

```python
import sys
from pathlib import Path

import numpy as np
from src import CLASSIX

reference = Path("classix-master").resolve()
assert (reference / "classix" / "__init__.py").is_file()
sys.path.insert(0, str(reference))
from classix import CLASSIX as ReferenceCLASSIX

six = np.array([[0., 0], [0.4, 0], [0.6, 2], [0.6, -2], [1.2, 0], [5, 0]])
rng = np.random.default_rng(2026)
clouds = np.vstack([rng.normal(center, 0.12, size=(12, 2))
                    for center in [(-3, 0), (3, 0)]])

for X, radius in [(clouds, 0.12), (six, 1 / 0.7), (six, 1.2 / 0.7)]:
    for method in ("distance", "density"):
        ours = CLASSIX(method=method, radius=radius, extent="median_norm").fit(X)
        ref = ReferenceCLASSIX(sorting="pca", group_merging=method,
                               radius=radius, minPts=1, verbose=0).fit(X.copy())
        a, b = ours.labels_, np.asarray(ref.labels_)
        np.testing.assert_allclose(ours.mext_, ref.dataScale_)
        np.testing.assert_array_equal(a[:, None] == a, b[:, None] == b)
        print(len(X), method, radius, "OK")
```

Cả sáu cấu hình trên cho cùng cách chia cụm trong lần kiểm tra với Python 3.12, NumPy 2.5.5 và SciPy 1.18.1. Bản tác giả chạy bằng Python, chưa bật Cython. Đây là kiểm tra chức năng trên dữ liệu nhỏ. Việc tái hiện các bảng trong bài báo và so sánh thời gian sẽ thực hiện riêng.
