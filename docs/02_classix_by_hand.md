# Buổi 2 · Chạy CLASSIX bằng tay

**Mục tiêu trong 10 phút** · Giải thích được khi nào CLASSIX bỏ qua một điểm, khi nào dừng xét một nhóm và vì sao hai điểm có thể vào cùng cụm dù ban đầu thuộc hai nhóm khác nhau.

## 1. Đọc hình trước

Mở [Hình 1, trang 5](../paper/paper.pdf#page=5). Mỗi vòng tròn nét đứt ứng với một **nhóm** tạo ở bước gom điểm (*aggregation*). Mỗi màu biểu thị một **cụm** sau khi ghép nhóm (*merging*). Thử ghi số thứ tự các nhóm cùng màu.

<details>
<summary>Đối chiếu với Hình 1</summary>

Ba cụm lần lượt chứa các nhóm {1, 2, 3}, {4} và {5, 6}. Con số bên mỗi vòng tròn đánh dấu điểm khởi đầu của nhóm đó. Mũi tên cho biết hướng sắp xếp.

</details>

## 2. Đổi một chi tiết trong ví dụ cũ

Dùng lại sáu **điểm** trong [buổi 1](01_paper_overview.md). Đây là bộ điểm tự luyện của nhóm, tách biệt với Hình 1.

| Điểm | A | B | C | D | E | F |
|---|---:|---:|---:|---:|---:|---:|
| x | 0 | 0,4 | 0,6 | 0,6 | 1,2 | 5 |
| y | 0 | 0 | 2 | −2 | 0 | 0 |

Ở [mục 3.1](../paper/paper.pdf#page=3), tác giả trừ trung bình từng cột, chiếu các điểm lên trục chính thứ nhất rồi sắp theo giá trị chiếu α. Ở đây trục đó nằm ngang. Chọn chiều từ trái sang phải, xét C trước D khi bằng nhau. Vì việc trừ trung bình giữ nguyên độ chênh, ta có thể lấy luôn hiệu hoành độ để tính độ lệch hình chiếu.

Lần này chọn **R = 1,2**. Đây là bán kính thực tế sau khi tính `R = radius × mext`. Bắt đầu từ A và áp dụng [mục 3.2, công thức (2)](../paper/paper.pdf#page=4).

1. Nếu độ lệch hình chiếu **lớn hơn** R, dừng xét nhóm A. Mọi điểm phía sau đều có độ lệch ít nhất bằng điểm vừa xét. Khoảng cách thật luôn lớn hơn hoặc bằng độ lệch ấy.
2. Nếu chưa dừng, đo khoảng cách thẳng đến A. Điểm chưa được gán có khoảng cách **nhỏ hơn hoặc bằng** R thì vào nhóm A. Nếu xa hơn, để điểm đó cho lượt sau và xét tiếp.

**Đến lượt bạn.** Với B, C, D, E, F, lần lượt chọn “vào nhóm”, “bỏ qua” hoặc “dừng”. Sau khi kết thúc lượt A, điểm chưa được gán đầu tiên là điểm nào?

<details>
<summary>Mở đáp án sau khi thử</summary>

| Điểm | Độ lệch hình chiếu so với A | Khoảng cách đến A | Quyết định |
|---|---:|---:|---|
| B | 0,4 | 0,4 | Vào nhóm A |
| C | 0,6 | √(0,6² + 2²) ≈ 2,09 | Bỏ qua C, xét tiếp |
| D | 0,6 | ≈ 2,09 | Bỏ qua D, xét tiếp |
| E | 1,2 | 1,2 | Vào nhóm A vì nằm đúng trên đường tròn |
| F | 5 | Có thể bỏ phép tính này | Dừng lượt A |

Điểm mở nhóm kế tiếp là **C**. Quay lại điểm chưa được gán đầu tiên theo thứ tự, kể cả khi đã đi qua nó trong lượt A.

Nếu dừng ngay tại C chỉ vì khoảng cách thật vượt R, ta sẽ bỏ sót E. Đây là một ví dụ cho thấy vì sao phải phân biệt hai phép kiểm tra.

</details>

## 3. Từ nhóm đến cụm

Áp dụng [mục 3.3.1, công thức (3)](../paper/paper.pdf#page=5) với `scale = 1,5`. Nối hai nhóm khi khoảng cách giữa **hai điểm khởi đầu** của chúng không vượt quá `scale × R`. Các nhóm nối với nhau trực tiếp hoặc qua nhóm trung gian tạo thành một cụm. Tạm bỏ qua bước xử lý cụm nhỏ.

**Thử dự đoán.** Khi tăng R từ 1 lên 1,2, số nhóm và số cụm có cùng thay đổi không?

<details>
<summary>So sánh hai lần chạy</summary>

| R | Nhóm sau khi gom điểm | Ngưỡng ghép | Liên kết giữa các nhóm | Số cụm |
|---:|---|---:|---|---:|
| 1 | {A, B}, {C}, {D}, {E}, {F} | 1,5 | A nối với E | 4 |
| 1,2 | {A, B, E}, {C}, {D}, {F} | 1,8 | Không có | 4 |

Cả hai lần đều cho {A, B, E}, {C}, {D}, {F}. Với R = 1, E vào cùng cụm với A ở bước ghép nhóm. Với R = 1,2, E đã vào nhóm A ngay khi gom điểm. Vì vậy khi kiểm tra code, nên đối chiếu cả nhóm trung gian lẫn cụm cuối.

</details>

**Bước kế tiếp** · Tự viết mã giả cho [Thuật toán 1](../paper/paper.pdf#page=5). Gạch dưới hai dòng quyết định khi nào xét điểm tiếp theo và khi nào chọn điểm khởi đầu mới.
