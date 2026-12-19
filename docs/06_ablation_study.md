# Thực nghiệm 03 · Điểm mở nhóm hay trọng tâm?

**Với cùng nhóm ban đầu và ngưỡng ghép của CLASSIX Distance, dùng trọng tâm làm ARI cuối giảm trên cả 9 bộ dữ liệu.** Mức giảm rất khác nhau. Trên Compound, ARI gần như giữ nguyên. Trên Flame, hai vùng dữ liệu nhập thành một cụm. Thí nghiệm giải thích sự khác biệt này bằng cách theo dõi từng liên kết giữa các nhóm.

[Xem hình tổng hợp](../results/03_ablation_study/figures/metrics.png) · [Notebook marimo](../notebooks/03_ablation_study.py) · [Notebook độc lập](../notebooks/03_ablation_study.ipynb) · [Kết quả](../results/03_ablation_study/)

## 1. Cách tách riêng ảnh hưởng của điểm đại diện

Đây là ablation do nhóm thiết kế dựa trên [bước ghép nhóm của CLASSIX](../paper/paper.pdf#page=5). Điểm mở là mẫu đầu tiên được chọn khi tạo nhóm. Trọng tâm là trung bình theo từng chiều của mọi mẫu trong nhóm, có thể nằm ngoài tập mẫu.

1. Đọc đúng chín tệp của [01](04_experiment01.md) và [02](05_experiment02.md), kiểm tra SHA-256 và thứ tự hàng. Ba bộ thực dùng Z-score tổng thể, bỏ Id của Iris. Sáu bộ Shape dùng hai tọa độ gốc.
2. Lấy nguyên tham số Distance từ [config01](../src/config01.py) và [config02](../src/config02.py). Trừ trung bình, định hướng PC1 theo mẫu đầu (`first_nonpositive`), dùng `median_norm` và gom một lần. Hai nhánh cùng dùng tập nhóm này. Không dùng nhãn thật để ghép.
3. Nhánh `start` dùng điểm mở $s_i$. Nhánh `centroid` dùng $c_i=|G_i|^{-1}\sum_{x\in G_i}x$. Với $r_i$ là đại diện của nhánh đang xét, cả hai nối nhóm $i$ và $j$ khi $\lVert r_i-r_j\rVert_2 \le 1{,}5R$.
4. Tìm các thành phần liên thông, rồi gán lại từng nhóm thuộc cụm dưới `min_pts` cho cụm đủ lớn có **điểm mở** gần nhất. Giữ quy tắc này ở cả hai nhánh để chỉ cách ghép thay đổi. Số mẫu phải gán lại vẫn có thể khác vì bước ghép đã thay đổi thành phần.
5. Chạy riêng bản CLASSIX Distance có tối ưu theo PC1 để kiểm tra nhánh `start`. So thứ tự nhóm, chỉ số điểm mở, phân hoạch trước và sau gán lại, và mặt nạ nhiễu. Nếu lệch, chương trình dừng. [Kiểm thử](../src/tests/test_ablation.py) còn đối chiếu số cụm, số nhóm và cả sáu độ đo với các bảng 01–02.

**Vì sao xét mọi cặp?** Với điểm mở một chiều 0 và 2, ngưỡng 1,5, cặp này bị loại nếu chỉ quét cửa sổ theo điểm mở. Nhưng nếu hai nhóm là {0, 1} và {2}, trọng tâm cách nhau đúng 1,5 và cần được nối. Vì thế, mỗi nhánh xét đủ $g(g-1)/2$ cặp trong mỗi bộ. Nhóm đếm mọi cặp đạt ngưỡng, kể cả cạnh tạo chu trình. Danh sách `merge_edges_` của mô hình thường chỉ lưu các cạnh nối hai thành phần chưa liên thông, nên không thể dùng trực tiếp để đếm thay đổi.

## 2. Kết quả chính

Cột ΔARI là ARI của trọng tâm trừ ARI của điểm mở, tính trước khi làm tròn. Cột cụm là số cụm cuối từ điểm mở sang trọng tâm. Cạnh thêm và mất đều lấy đồ thị điểm mở làm mốc.

| Dữ liệu | Nhóm | Cạnh thêm | Cạnh mất | Cụm | ARI điểm mở | ARI trọng tâm | ΔARI |
|---|---:|---:|---:|---:|---:|---:|---:|
| Iris | 74 | 25 | 8 | 4 → 3 | 0,564204 | 0,562087 | −0,002117 |
| Wine | 158 | 31 | 23 | 2 → 2 | 0,468680 | 0,461004 | −0,007676 |
| Seeds | 192 | 4 | 6 | 3 → 3 | 0,695184 | 0,684235 | −0,010949 |
| Aggregation | 209 | 67 | 26 | 6 → 5 | 0,915976 | 0,808943 | −0,107033 |
| Compound | 172 | 23 | 19 | 6 → 9 | 0,820885 | 0,820734 | −0,000152 |
| Flame | 87 | 21 | 18 | 2 → 1 | 0,869513 | 0,000000 | −0,869513 |
| Jain | 43 | 4 | 4 | 2 → 3 | 1,000000 | 0,944570 | −0,055430 |
| Pathbased | 112 | 21 | 14 | 5 → 5 | 0,611814 | 0,582305 | −0,029509 |
| Spiral | 68 | 4 | 3 | 3 → 6 | 0,970979 | 0,731540 | −0,239439 |

Mỗi nhánh xét 83.020 cặp trên chín bộ. Có 200 cạnh mới và 121 cạnh mất đi. ARI trung bình, với mỗi bộ có trọng số bằng nhau, giảm từ **0,768582** xuống **0,621713**. ΔARI trung bình là −0,146869, trung vị là −0,029509. Nếu tạm bỏ Flame để xem mức ảnh hưởng của bộ này, ΔARI trung bình của tám bộ còn lại là −0,056538. Kết luận chính vẫn tính đủ chín bộ.

![ARI và chênh lệch sáu chỉ số](../results/03_ablation_study/figures/metrics.png)

**Cách đọc.** ACC ghép Hungarian một-một. NMI dùng trung bình cộng, V-Measure dùng β = 1 nên hai cột bằng nhau. Mọi mẫu đều tham gia sáu chỉ số. Cách chấm xử lý −1 như ở 01–02. Cả 18 lượt đều có độ phủ 100% sau gán lại. `ARI_between` so nhãn giữa hai nhánh, còn `ARI_vs_original` so đối chứng điểm mở với CLASSIX Distance tối ưu và bằng 1 ở cả chín bộ.

## 3. Điều gì làm Flame nhập thành một cụm?

![Các liên kết 34–37 và 37–43 trên Flame](../results/03_ablation_study/figures/Flame_bridge.png)

Ngưỡng ghép là 1,372504. Điểm mở của nhóm 34 và 37 cách nhau 1,457738, hai trọng tâm cách nhau 1,231107. Cặp 37 và 43 cũng chuyển từ ngoài ngưỡng (1,450000) vào trong ngưỡng (1,078338). Hai cạnh mới tạo đường nối 34 → 37 → 43.

Ngay sau ghép, các thành phần của nhánh điểm mở có 157, 72, 8, 2 và 1 mẫu. Với `min_pts=9`, có hai cụm đủ lớn. Nhánh trọng tâm cho ba thành phần có 236, 2 và 2 mẫu. Chỉ còn một cụm đủ lớn nên cả bốn mẫu còn lại cùng được gán vào đó.

**Kiểm tra nguyên nhân.** Với mỗi cặp trong [321 cặp thay đổi](../results/03_ablation_study/edges.csv), lấy đồ thị trọng tâm đầy đủ, trả đúng một cạnh về trạng thái của điểm mở, rồi tìm lại các thành phần và gán lại. Mỗi lần đều bắt đầu lại từ đồ thị trọng tâm. Trên Flame, hai cạnh sau là những cạnh mới mà khi bỏ riêng từng cạnh làm thay đổi số cụm cuối.

| Đồ thị trên Flame | Số cụm cuối | ARI |
|---|---:|---:|
| Trọng tâm đầy đủ | 1 | 0,000000 |
| Bỏ riêng 34–37 | 2 | 0,869513 |
| Bỏ riêng 37–43 | 2 | 0,933736 |

Những hàng bỏ cạnh là phép kiểm tra sau khi thấy kết quả. ARI 0,933736 cho thấy vị trí chia hai vùng có ảnh hưởng lớn. Không dùng số này làm kết quả chính của trọng tâm hay làm quy tắc chọn cạnh cho dữ liệu mới.

## 4. Những trường hợp dễ kết luận nhầm

- **Spiral.** Tổng cạnh tăng từ 63 lên 64 nhưng số cụm tăng từ 3 lên 6. Ba cạnh mất đi là 10–12, 10–13 và 22–24. Thêm lại riêng từng cạnh đều làm số cụm giảm từ 6 xuống 5. Chỉ nhìn tổng số cạnh sẽ bỏ qua việc một nhánh xoắn bị đứt ở đâu.
- **Jain.** Cả hai đồ thị đều có 68 cạnh. Bốn cạnh mất và bốn cạnh mới làm thay đổi cách nối. Một thành phần 97 mẫu tách thành hai phần 26 và 71 mẫu.
- **Iris.** Trọng tâm cho ba cụm đúng bằng số lớp. ARI giảm 0,002117 trong khi NMI tăng 0,016352, AMI tăng 0,018855, FMI tăng 0,009545 và ACC giữ nguyên. Kết luận phụ thuộc độ đo.
- **Wine và Seeds.** Trước gán lại, ARI trên Wine tăng từ 0,3177 lên 0,3304 và trên Seeds từ 0,0495 lên 0,0521. Sau gán lại, thứ hạng đảo chiều. Hai nhánh dùng cùng hàm gán lại nhưng đầu vào của bước này khác nhau.
- **Compound.** Số cụm thay đổi từ 6 thành 9, trong khi ARI chỉ giảm khoảng 0,000152. Nên xem cả hình, số cụm và nhãn theo mẫu nếu cần biết các nhóm nhỏ đã tách thế nào.

[Ba bộ thực, chiếu PCA chỉ để vẽ](../results/03_ablation_study/figures/real.png) · [Aggregation, Compound, Flame](../results/03_ablation_study/figures/shape_a.png) · [Jain, Pathbased, Spiral](../results/03_ablation_study/figures/shape_b.png)

## 5. Giới hạn và cách kiểm tra lại

Tham số từ thực nghiệm gốc dùng điểm mở, có thể thuận lợi hơn cho cách đó. Câu hỏi ở đây là tác động của việc **thay trực tiếp** một thành phần dưới cấu hình cố định. Chưa kiểm tra từng biến thể với tham số tối ưu riêng. Chín bộ đã chọn không đại diện cho mọi phân bố dữ liệu. Đây là so sánh mô tả, không suy ra ý nghĩa thống kê.

Mỗi nhánh xét mọi cặp, cần bộ nhớ bậc hai theo số nhóm. Các cột thời gian tính bằng giây cho một lượt. `shared_s` tính chuẩn bị và gom chung. `branch_s` cộng các bước tính đại diện, ghép và xử lý ngoại lai của riêng nhánh đó. `fit_s` bằng tổng hai phần. Không cộng hai giá trị fit để suy ra thời gian thực vì sẽ đếm phần chung hai lần. Việc nạp tệp, Z-score bên ngoài, đối chứng, chấm điểm, đảo từng cạnh, xuất hình và tracking không nằm trong số đo. Nhánh điểm mở chạy trước. Một lần đo ngắn chưa đủ để xếp hạng tốc độ.

| Tệp | Nội dung |
|---|---|
| [scores.csv](../results/03_ablation_study/scores.csv) | 18 cấu hình, sáu độ đo, ARI trước gán lại, độ phủ, số cụm, nhóm và thời gian |
| [comparison.csv](../results/03_ablation_study/comparison.csv) | 9 so sánh theo cặp, R, ngưỡng, số cạnh và chênh lệch từng chỉ số |
| [edges.csv](../results/03_ablation_study/edges.csv) | 321 cạnh thay đổi, hai khoảng cách và kết quả đảo riêng mỗi cạnh |
| [assignments.csv](../results/03_ablation_study/assignments.csv) | 2.950 mẫu, nhãn thật, ID nhóm, hàng mở nhóm, thành phần trước và nhãn sau gán lại |
| [config.json](../results/03_ablation_study/config.json) | Tham số, quy ước chấm, phiên bản, SHA-256 |
| [figures](../results/03_ablation_study/figures/) | 5 hình ở cả PNG 360 dpi và PDF |

Các ID nhóm và hàng mẫu tính từ 0 trong từng bộ. Muốn tra nhóm 37 trên Flame, lọc `assignments.csv` theo `dataset=Flame` và `group=37`. Dùng `start_sample` để truy lại hàng mở nhóm. Để xem các liên kết thay đổi liên quan, lọc `edges.csv` theo Flame và `i=37` hoặc `j=37`.

## 6. Chạy trên máy

Tại thư mục gốc, chọn một trong hai cách chạy sau. Dòng lệnh mặc định ghi bảng và hình dưới `results/03_ablation_study/rerun/`, notebook dùng `results/03_ablation_study/notebook/`. Lệnh cuối chỉ cần khi muốn xuất lại notebook độc lập sau khi sửa mã.

```powershell
$env:WANDB_MODE = "disabled"
.\.venv\Scripts\python.exe -m src.experiment03
.\.venv\Scripts\python.exe -m marimo run notebooks/03_ablation_study.py
.\.venv\Scripts\python.exe notebooks/build_colab.py --only 03_ablation_study
```

Bản [ipynb](../notebooks/03_ablation_study.ipynb) đi kèm mã và dữ liệu để chạy trong phiên mới. Chọn `WANDB_MODE=offline` nếu cần lưu thêm run trên máy. [Run 03 trên W&B](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/0qeoj0lg) đã hoàn tất. Nhóm đã kiểm tra 576 số đo, tải lại cả bốn bảng để so với CSV và đối chiếu năm hình với bản gốc. Người xem có thể đọc kết quả mà không cần đăng nhập.

## 7. Benchmark bổ sung sau khi khóa kết quả

[Thời gian từng lượt](../results/03_ablation_study/runtime_samples.csv) · [Các phân vị và IQR từng bước](../results/03_ablation_study/runtime_summary.csv) · [Môi trường và tham số](../results/03_ablation_study/runtime_config.json) · [Biểu đồ PDF](../results/03_ablation_study/figures/runtime.pdf)

Chạy riêng `python -m src.runtime03` để cập nhật thời gian mà giữ bốn bảng chất lượng ban đầu. Notebook 03 dùng cùng hàm đo sau khi có assignments. Mỗi bộ gom một lần. Một cặp chạy lần lượt điểm mở và trọng tâm rồi đổi thứ tự ở cặp kế tiếp. Bỏ 3 cặp làm nóng, giữ 20 cặp, mỗi biến thể đứng trước 10 lần. Đã so nhãn từng lượt với bảng assignments sau khi dừng đồng hồ. Tổng cộng có 360 quan sát chính thức.

Đồng hồ perf_counter_ns đo tính đại diện, ghép Distance mọi cặp (kể cả dựng thành phần liên thông), xử lý cụm nhỏ và ánh xạ nhãn về mẫu. Tổng nhánh tính trực tiếp theo từng lượt. Q1, Q3 dùng nội suy tuyến tính, IQR = Q3 − Q1. Không đo tải dữ liệu, Z-score, PC1, gom, kiểm tra nhãn, đảo cạnh, chấm điểm, xuất hình, tệp hay W&B. Windows 11, Intel Family 6 Model 186, 16 CPU logic, CPython 3.12.14, NumPy 2.5.5, SciPy 1.18.1. Không khóa xung nhịp hay tác vụ nền.

| Bộ | Điểm mở, trung vị [Q1–Q3] ms | IQR | Trọng tâm, trung vị [Q1–Q3] ms | IQR |
|---|---:|---:|---:|---:|
| Iris | 0,2578 [0,2438–0,2799] | 0,0361 | 0,2820 [0,2752–0,2929] | 0,0178 |
| Wine | 0,5182 [0,5030–0,5714] | 0,0684 | 0,5414 [0,5234–0,5574] | 0,0340 |
| Seeds | 0,7087 [0,6859–0,7691] | 0,0832 | 0,7221 [0,6918–0,7637] | 0,0719 |
| Aggregation | 0,3881 [0,3722–0,4181] | 0,0459 | 0,4224 [0,4122–0,4597] | 0,0474 |
| Compound | 0,4298 [0,4208–0,4773] | 0,0565 | 0,4432 [0,4304–0,4503] | 0,0200 |
| Flame | 0,2773 [0,2599–0,3559] | 0,0960 | 0,2762 [0,2663–0,2942] | 0,0279 |
| Jain | 0,1955 [0,1878–0,2084] | 0,0206 | 0,2089 [0,2029–0,2192] | 0,0164 |
| Pathbased | 0,3209 [0,3059–0,4233] | 0,1174 | 0,3548 [0,3279–0,4145] | 0,0866 |
| Spiral | 0,2272 [0,2174–0,2336] | 0,0162 | 0,2186 [0,2098–0,2238] | 0,0141 |

Riêng bước lấy điểm mở có trung vị 0,00245–0,00465 ms, nhỏ hơn tính trọng tâm 0,01355–0,02735 ms trên cả chín bộ. Trên toàn nhánh sau gom, điểm mở nhanh hơn theo trung vị ở 7/9 bộ. Flame và Spiral đảo chiều. Cả chín cặp khoảng Q1–Q3 đều giao nhau. Chưa đủ căn cứ suy rộng về tốc độ.

**Kết luận chất lượng.** Điểm mở có ARI cuối cao hơn trọng tâm trên chín bộ đã khảo sát khi giữ tham số gốc. Dùng chung radius và scale cô lập việc đổi đại diện, chưa xác định ngưỡng tối ưu riêng của trọng tâm. Hai tag `independent-study` và `local-reference` đã được thêm ngay trên run cũ. Hai bảng benchmark và hình thời gian sau gom đã được đối chiếu với [run riêng jyc1jq48](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/jyc1jq48). Lịch sử một lượt vẫn ở run gốc.

<a id="quet-scale"></a>

## 8. Mở rộng từ bản nhóm · Trọng tâm có cần ngưỡng ghép khác?

**Hai phép so sánh trả lời hai câu hỏi.** Mục 2 thay đúng một thành phần ở scale = 1,5. Mục này cho mỗi cách đại diện thử 11 ngưỡng từ 1,0 đến 2,0, bước 0,1. Giữ nguyên dữ liệu, thứ tự gom, bán kính R, min_pts và cách gán lại. Đỉnh của mỗi đường được xác định bằng ARI sau khi biết nhãn. Nếu nhiều mức cùng đạt đỉnh, bảng hiển thị mức nhỏ nhất. Không dùng các đỉnh này làm tham số mặc định.

![ARI theo scale, cùng thang đo trên chín bộ](../results/03_ablation_study/supplement/figures/scale_sweep.png)

| Bộ | Scale điểm mở | ARI cao nhất | Scale trọng tâm | ARI cao nhất |
|---|---:|---:|---:|---:|
| Iris | 1,7 | 0,5681 | 1,3 | 0,6091 |
| Wine | 1,1 | 0,4972 | 1,0 | 0,6286 |
| Seeds | 1,5 | 0,6952 | 1,5 | 0,6842 |
| Aggregation | 1,5 | 0,9160 | 1,4 | 0,8694 |
| Compound | 1,5 | 0,8209 | 1,4 | 0,8499 |
| Flame | 1,4 | 0,8695 | 1,4 | 0,8073 |
| Jain | 1,4 | 1,0000 | 1,7 | 1,0000 |
| Pathbased | 1,5 | 0,6118 | 1,8 | 0,6392 |
| Spiral | 1,3 | 0,9710 | 1,6 | 1,0000 |

Ở ngưỡng gốc, điểm mở thắng 9/9. Khi so [đỉnh hậu nghiệm](../results/03_ablation_study/supplement/peaks_posthoc.csv), trọng tâm thắng 5, hòa 1 và thua 3. Trên **Flame**, giảm scale từ 1,5 về 1,4 đưa ARI trọng tâm từ 0 lên 0,8073. Trên **Spiral**, cần tăng từ 1,5 lên 1,6 để ARI từ 0,7315 lên 1. Hai chiều thay đổi ngược nhau cho thấy chưa có cơ sở đề xuất một ngưỡng mới dùng chung.

### Vì sao cùng ngưỡng lại tạo đồ thị khác?

- Khi gom, một điểm chỉ mở nhóm nếu ở xa các điểm mở trước hơn R. Vì vậy ở scale = 1, không có cạnh giữa các điểm mở. Các trọng tâm có thể tiến lại gần nhau trong phạm vi R. Với 9 bộ đã thử, nhánh trọng tâm có từ 2 đến 42 cạnh ở ngưỡng này.
- Trọng tâm nằm trong quả cầu gom do tính lồi. Tuy vậy, việc thay điểm mở bằng trọng tâm làm hình chiếu PC1 giảm ở 5–54 cặp nhóm liên tiếp tùy bộ. [Bảng độ dịch chuyển](../results/03_ablation_study/supplement/representatives.csv) đo độ dời theo đơn vị R và đếm các lần đảo chiều. Nếu giữ thứ tự cũ để dừng tìm kiếm sớm, có thể bỏ sót cặp hợp lệ.
- `CLASSIX(method="distance", representative="centroid")` sắp xếp lại trọng tâm theo PC1 rồi ánh xạ các liên kết về ID nhóm ban đầu. Mặc định vẫn là `start`. Gán lại và dự đoán vẫn dùng điểm mở. Density dựa vào quả cầu gom ban đầu nên không nhận tùy chọn này.
- [Bảng 198 cấu hình](../results/03_ablation_study/supplement/scale_sweep.csv) đếm mọi cạnh thỏa ngưỡng ở `edges`, còn `spanning_edges` là số cạnh thực sự nối hai thành phần khác nhau. Trên Compound tại scale = 1 với trọng tâm, hai số là 30 và 29. Mỗi lần chạy đều kiểm tra thành phần, liên kết lưu lại và nhãn từng mẫu với đối chứng duyệt đủ cặp. `ARI_all_pairs = 1` đo sự khớp giữa hai cách tính, độc lập với ARI so với nhãn thật.
- [Phần A, mục 18](08_paper_analysis.md) đếm **4** cạnh mới trên Flame nối hai thành phần vốn tách rời. Mục 3 ở trên tìm **2** cạnh mà bỏ riêng từng cạnh khỏi đồ thị trọng tâm làm đổi số cụm cuối. Có thể có đường nối thay thế hoặc thành phần nhỏ bị gán lại, nên hai số đếm có ý nghĩa khác nhau.

### Tách ảnh hưởng của nhiễu và hướng PC1

[Bảng đối chứng 18 hàng](../results/03_ablation_study/supplement/outlier_policy.csv) giữ scale = 1,5. Với điểm mở trên Seeds, gán lại 175 mẫu làm ARI tăng từ 0,0181 lên 0,6952. Trên Compound, gán lại 48 mẫu làm ARI giảm từ 0,9261 còn 0,8209. Đọc `coverage` và `ACC_strict` theo trường hợp giữ nhiễu. Cột `ARI_largest_loading` đổi riêng quy ước dấu PC1 và giữ gán lại. Đây là đối chứng về thứ tự gom, không chọn dấu bằng ARI.

Chạy `python -m src.extension03` để xuất bốn bảng, [cấu hình](../results/03_ablation_study/supplement/config.json) và hình [PDF](../results/03_ablation_study/supplement/figures/scale_sweep.pdf) trong `rerun/supplement/`. Notebook mục 7 chạy lại cả phần này và dùng thư mục `notebook/` nếu chạy ngay trong repo. [Run của nhóm 4uus5kt3](https://wandb.ai/fastthe51-c-nh-n/classix-reproduction/runs/4uus5kt3) có 549 số đo, 4 bảng và 3 hình. Xem [biên bản nghiệm thu](09_verification.md). Bản tích hợp tính thêm số cạnh đầy đủ và đối chứng duyệt mọi cặp tại máy. Thời gian ở mục 7 đo hai nhánh cùng duyệt mọi cặp, không dùng để suy ra tốc độ của cửa sổ PC1.
