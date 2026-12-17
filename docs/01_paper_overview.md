# 01 · Vì sao CLASSIX sắp xếp dữ liệu trước khi phân cụm?

**Ghi chú học tập cho Phần A1 — Bối cảnh, động lực và đóng góp (10%).** Mục tiêu của buổi đầu là mỗi thành viên có thể giải thích ý tưởng của CLASSIX bằng lời của mình và tự tính được một ví dụ nhỏ.

**Bài đọc** · Xinye Chen và Stefan Güttel (2024), [*Fast and explainable clustering based on sorting*](https://doi.org/10.1016/j.patcog.2024.110298), *Pattern Recognition*, 150, 110298. Số trang trong ghi chú theo [bản arXiv v2 của nhóm](../paper/paper.pdf).

## 1. Bài toán thực tế

Giả sử một đơn vị vận tải muốn tìm những khu vực hành khách thường đón xe. Mỗi điểm trên bản đồ là một lượt đón, với tọa độ tính bằng mét. Gần bến xe, điểm đón tập trung thành một vùng nhỏ. Dọc bờ sông, chúng tạo thành một dải cong. Đơn vị vận tải chưa biết có bao nhiêu khu vực như vậy.

Khi có thêm dữ liệu mỗi ngày, nhóm phân tích muốn trả lời ba câu hỏi.

- Có thể tìm được cả vùng nhỏ lẫn dải cong mà không cần ấn định số cụm từ trước không?
- Có thể bỏ qua những cặp điểm chắc chắn quá xa nhau để giảm thời gian tính toán không?
- Nếu hai điểm ở hai đầu dải cong cùng cụm, có thể chỉ ra chuỗi liên kết nào nối chúng không?

Đây là ví dụ minh họa cho động lực nghiên cứu ở [mục 1, trang 1–2](../paper/paper.pdf#page=1). Các thí nghiệm của nhóm sẽ dùng dữ liệu trong kế hoạch thực nghiệm.

## 2. Hai phương pháp tiền nhiệm

| Phương pháp | Ý tưởng cốt lõi | Vướng mắc trong ví dụ đón xe | Cách CLASSIX xử lý |
|---|---|---|---|
| K-Means | Chọn số cụm *k*, luân phiên gán từng điểm cho tâm gần nhất và cập nhật tâm bằng trung bình các điểm trong cụm. | Khó biết trước *k*. Dải cong có thể bị chia thành nhiều đoạn vì mỗi tâm chỉ đại diện tốt cho một phần của dải. | Gom các điểm gần nhau thành nhóm nhỏ rồi nối các nhóm đủ điều kiện. Số cụm hình thành từ các thành phần liên thông. |
| DBSCAN | Tìm vùng lân cận trong bán kính ε. Điểm có đủ láng giềng là điểm lõi, các cụm mở rộng qua những điểm lõi nối tiếp nhau. | DBSCAN xử lý được dải cong. Chi phí tìm láng giềng cho nhiều điểm có thể lớn khi dữ liệu tăng hoặc khi chỉ mục tìm kiếm kém hiệu quả. | Sắp xếp các điểm một lần và dừng xét một nhóm khi các điểm còn lại chắc chắn nằm ngoài bán kính. Sau đó xét liên kết giữa các nhóm. |

**Dễ nhầm khi vấn đáp** · Trong DBSCAN, `minPts` đặt ngưỡng số điểm trong lân cận để xác định điểm lõi. Trong CLASSIX, `minPts` đặt ngưỡng kích thước cụm khi xử lý cụm nhỏ sau bước ghép. Xem [mục 2](../paper/paper.pdf#page=2) và [mục 3.4](../paper/paper.pdf#page=6).

## 3. Tính tay với sáu điểm

Ví dụ này do nhóm tự luyện. Trục ngang là hướng có phương sai lớn nhất của bộ điểm dưới đây. Các điểm đã được sắp theo hoành độ. Lấy bán kính gom nhóm thực tế **R = 1** và bắt đầu từ A. Trong bài báo, R bằng tham số `radius` nhân với hệ số kích thước dữ liệu `mext`.

| Điểm | A | B | C | D | E | F |
|---|---:|---:|---:|---:|---:|---:|
| Hoành độ | 0 | 0,4 | 0,6 | 0,6 | 1,2 | 5 |
| Tung độ | 0 | 0 | 2 | −2 | 0 | 0 |

**Tự thử trước khi xem đáp án.** Điểm nào được gom với A? Có thể dừng ngay khi gặp C không? Vì sao?

<details>
<summary>Xem lời giải và bước ghép nhóm</summary>

1. B cách A đúng 0,4 nên vào nhóm của A.
2. C và D chỉ lệch A 0,6 theo phương ngang, nhưng mỗi điểm cách A khoảng 2,09 trong mặt phẳng. Cả hai đều nằm ngoài nhóm của A. Vẫn phải xét tiếp vì chênh lệch theo phương ngang chưa vượt 1.
3. Đến E, chênh lệch theo phương ngang là 1,2. Khoảng cách thực ít nhất là 1,2. Vì các điểm đã sắp thứ tự, ta có thể kết thúc nhóm của A và bỏ qua F trong lượt này.
4. Tiếp tục với các điểm chưa được gán, ta có năm nhóm ban đầu gồm {A, B}, {C}, {D}, {E} và {F}.
5. Nếu ghép theo khoảng cách với `scale = 1,5`, ngưỡng ghép là 1,5 × R. Hai điểm khởi đầu A và E cách nhau 1,2 nên hai nhóm của chúng ghép thành {A, B, E}. Trước khi xử lý cụm nhỏ, còn bốn cụm.

</details>

**Ý cần nhớ** · Nếu hai hình chiếu cách nhau hơn R thì hai điểm chắc chắn cách nhau hơn R. Nếu hai hình chiếu gần nhau, ta vẫn cần kiểm tra khoảng cách thực. Đây là lý do CLASSIX vừa có thể dừng sớm vừa giữ thông tin của các chiều còn lại. Xem [công thức (2), trang 4](../paper/paper.pdf#page=4) và [Thuật toán 1, Hình 1, công thức (3), trang 5](../paper/paper.pdf#page=5).

## 4. Bài báo đóng góp gì?

| Loại đóng góp | Điều cần giải thích |
|---|---|
| Lý thuyết | Tác giả phân tích khi nào thứ tự hình chiếu giúp giảm số phép tính khoảng cách, kể cả trên mô hình Gaussian đơn giản. Với *n* điểm, bước gom nhóm vẫn có thể cần số phép tính khoảng cách bậc *n²* trong trường hợp xấu nhất. [Mục 4, trang 8–9](../paper/paper.pdf#page=8) |
| Kỹ thuật | CLASSIX dùng thành phần chính thứ nhất để sắp xếp, gom điểm theo thứ tự rồi ghép nhóm theo khoảng cách hoặc mật độ. Các điểm khởi đầu cùng chuỗi liên kết giữa các nhóm giúp giải thích kết quả. [Mục 3, trang 3–7](../paper/paper.pdf#page=3) |
| Thực nghiệm | Tác giả đo chất lượng phân cụm, thời gian chạy và số phép tính khoảng cách trên nhiều loại dữ liệu. Nhóm sẽ kiểm tra lại một phần so sánh trên dữ liệu thực và dữ liệu có hình dạng phức tạp. [Mục 5, từ trang 9](../paper/paper.pdf#page=9) |

## 5. Một kết quả đáng kiểm chứng

Các số dưới đây là **kết quả của tác giả**. Chỉ số Rand hiệu chỉnh (ARI) đo mức đồng thuận giữa cách chia cụm và nhãn tham chiếu sau khi hiệu chỉnh yếu tố ngẫu nhiên. Giá trị cao hơn thể hiện mức đồng thuận cao hơn.

| Dữ liệu | DBSCAN | CLASSIX ghép theo khoảng cách | CLASSIX ghép theo mật độ |
|---|---:|---:|---:|
| [Iris · Bảng 2, trang 15](../paper/paper.pdf#page=15) | 0,55 | 0,56 | **0,83** |
| [Compound · Bảng 5, trang 19](../paper/paper.pdf#page=19) | **0,92** | 0,82 | 0,85 |

So với DBSCAN, CLASSIX ghép theo mật độ cao hơn 0,28 điểm ARI trên Iris và thấp hơn 0,07 điểm trên Compound. Hai dòng này cho thấy thứ hạng thay đổi theo dữ liệu. Chúng chưa cho biết nguyên nhân.

**Giả thuyết để nhóm thử** · Một số nhóm nhỏ nằm giữa hai cụm có thể tạo thành chuỗi liên kết khiến hai cụm bị ghép nhầm. Tác giả cũng nêu rủi ro này ở [mục 6, trang 19](../paper/paper.pdf#page=19). Khi tái hiện Compound, hãy vẽ các liên kết giữa nhóm, thay đổi bán kính và xem cụm nào nhập lại ở thời điểm ARI giảm.

## 6. Chuẩn bị cho buổi tiếp theo

Mỗi thành viên thử giải thích trong một phút tại sao C bị loại mà vẫn phải xét tiếp, còn đến E thì có thể dừng. Sau đó đọc mục 3.1–3.3 và thử vẽ lại cách sáu nhóm trong Hình 1 tạo thành ba cụm. Đây là bước đầu để tự viết mã giả cho phần phương pháp.
