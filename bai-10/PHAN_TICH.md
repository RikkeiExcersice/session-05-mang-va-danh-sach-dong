# Phân tích và thiết kế: hàng chờ đơn ở bếp trung tâm

## 1. Input / Output

| Thao tác | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `KitchenQueue(capacity)` | `capacity: int` ($> 0$) | Khởi tạo đối tượng `KitchenQueue` rỗng với mảng cố định `_data` gồm `capacity` ô `None` | `capacity` không phải `int` (như `2.5`, `"3"`, `bool`) hoặc $\le 0$ (`0`, `-3`) $\rightarrow$ báo `ValueError("Sức chứa phải là số nguyên dương")` |
| `enqueue(code)` | `code: Any` (mã đơn, thường là `str` hoặc `int`) | Thêm `code` vào cuối hàng, trả về `True` (kể cả khi vòng quay về đầu mảng ở bẫy 2 và hàng 1 chỗ ở bẫy 3) | Hàng đã đầy (`_size == _capacity`, bẫy 1 & bẫy 3) $\rightarrow$ không thay đổi hàng, trả về `False` |
| `dequeue()` | Không có | Lấy, xóa tham chiếu tại `_data[_front]` thành `None` (bẫy 4) và trả về mã đơn đầu hàng | Hàng rỗng (`_size == 0`, bẫy 1) $\rightarrow$ trả về `None` |
| `peek()` | Không có | Trả về mã đơn đứng đầu hàng mà không xóa | Hàng rỗng $\rightarrow$ trả về `None` |
| `size()` | Không có | Trả về `int` là số đơn đang chờ ($0 \le \text{size} \le \text{capacity}$) | Hàng rỗng $\rightarrow$ `0`; hàng đầy $\rightarrow$ `capacity` |
| `is_full()` | Không có | Trả về `bool`: `True` nếu `_size == _capacity`, ngược lại `False` | Hàng 1 chỗ có 1 đơn $\rightarrow$ `True`; sau khi `dequeue()` $\rightarrow$ `False` |
| `to_list()` | Không có | Trả về `list` các đơn theo đúng thứ tự từ đầu hàng tới cuối hàng (kể cả khi dữ liệu vòng quanh đầu mảng ở bẫy 2) | Hàng rỗng $\rightarrow$ `[]` |

## 2. Thông tin cần lưu thêm; vùng lưu trữ qua từng bước của bẫy 2

Để không phải dồn phần tử khi thêm/lấy mà vẫn biết chính xác vị trí đầu và cuối hàng, ta lưu thêm 3 thuộc tính:
- `_capacity`: sức chứa tối đa của mảng cố định (`int`).
- `_front`: chỉ số ô chứa đơn đứng đầu hàng hiện tại (khởi tạo `0`).
- `_size`: số đơn đang chờ trong hàng (khởi tạo `0`), vừa dùng để kiểm tra rỗng/đầy trong $O(1)$ vừa giúp tính ô ghi đơn mới mà không cần phân biệt hai trạng thái `_front == _rear` (rỗng hay đầy).

Diễn biến vùng lưu trữ 3 ô (`capacity = 3`) qua từng bước của **bẫy 2**:

| Bước | `_data` | Đầu hàng (`_front`) | Số đơn (`_size`) |
|---|---|---|---|
| Khởi tạo `KitchenQueue(3)` | `[None, None, None]` | 0 | 0 |
| `enqueue("A")` (ghi ô 0) | `['A', None, None]` | 0 | 1 |
| `enqueue("B")` (ghi ô 1) | `['A', 'B', None]` | 0 | 2 |
| `enqueue("C")` (ghi ô 2) | `['A', 'B', 'C']` | 0 | 3 |
| `dequeue()` $\rightarrow$ `'A'` (xóa ô 0) | `[None, 'B', 'C']` | 1 | 2 |
| `dequeue()` $\rightarrow$ `'B'` (xóa ô 1) | `[None, None, 'C']` | 2 | 1 |
| `enqueue("D")` (ghi ô `(2 + 1) % 3 = 0`) | `['D', None, 'C']` | 2 | 2 |
| `enqueue("E")` (ghi ô `(2 + 2) % 3 = 1`) | `['D', 'E', 'C']` | 2 | 3 |

Khi đọc từ `_front = 2` qua `_size = 3` phần tử, thứ tự đơn là `['C', 'D', 'E']` — đơn cũ `'C'` vẫn đứng trước hai đơn mới `'D'`, `'E'`.

## 3. Công thức ô ghi và ô đầu hàng

- **Ô ghi đơn mới (`enqueue`):**
  $$\text{tail\_index} = (\text{\_front} + \text{\_size}) \bmod \text{\_capacity}$$
- **Ô của đơn đầu hàng sau khi lấy (`dequeue`):**
  $$\text{\_front} = (\text{\_front} + 1) \bmod \text{\_capacity}$$
- **Cách "quay về đầu vùng" khi chạm ô cuối:**
  Các chỉ số hợp lệ của mảng cố định là $0, 1, \dots, \text{\_capacity} - 1$. Khi chỉ số tăng vượt quá ô cuối và chạm đúng giá trị $\text{\_capacity}$ (hoặc lớn hơn), phép chia lấy dư `% _capacity` đưa chỉ số quay vòng về lại `0` (ví dụ với `capacity = 3`: `(2 + 1) % 3 = 0`, `(2 + 2) % 3 = 1`). Nhờ vậy, hàng tận dụng ngay các ô trống ở đầu mảng mà không cần dịch phần tử.

## 4. So với list và pop(0)

- **Số tham chiếu phải dịch khi lấy 200.000 đơn từ hàng 50 chỗ:**
  - Bản cũ dùng `list` + `pop(0)`: mỗi lần lấy đầu hàng khi hàng có $k$ phần tử phải dịch $k - 1$ tham chiếu sang trái.
    - Nếu hàng luôn đầy 50 đơn: $200.000 \times 49 = 9.800.000$ lượt dịch tham chiếu.
    - Trong kịch bản chạy thử (duy trì 41 đơn trước mỗi lần `dequeue`, tổng 199.960 lần lấy): $199.960 \times 40 = 7.998.400$ lượt dịch tham chiếu.
  - Bản hàng chờ vòng (`KitchenQueue`): **0 lượt dịch tham chiếu**, mọi thao tác `enqueue` và `dequeue` đều chạy trong $O(1)$, không bị chậm dần khi hàng dài.

- **Mở rộng khi đầy (nếu sau này bếp được cấp thêm bộ nhớ như mảng động):**
  - Khi `_front != 0`, các đơn đang bị tách làm hai đoạn vật lý: từ `_front` đến `_capacity - 1` và từ `0` đến `_front - 1`. Không thể chép thẳng theo chỉ số `0.._capacity - 1` vì sẽ làm xáo trộn thứ tự hoặc tạo khoảng trống ở giữa.
  - Cần "trải phẳng" theo đúng thứ tự logic sang mảng mới `new_data` kích thước `new_capacity` (thường `2 * _capacity`) bắt đầu từ chỉ số `0`:
    ```python
    new_data = [None] * new_capacity
    for offset in range(self._size):
        new_data[offset] = self._data[(self._front + offset) % self._capacity]
    self._data = new_data
    self._front = 0
    self._capacity = new_capacity
    ```
  - Sau khi chép, đơn đầu hàng nằm lại tại ô `0`, các đơn nối tiếp nhau từ `0` tới `_size - 1`, toàn bộ phần mở rộng trống ở phía sau.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| **Bẫy 1 (Đầy và rỗng):** `KitchenQueue(2)`, thêm `"A"`, `"B"`, `"C"`; sau đó `dequeue()` 3 lần và `peek()` | `enqueue` trả `[True, True, False]`, `is_full() == True`, `to_list() == ['A', 'B']`; `dequeue` trả `'A'`, `'B'`, `None`; `peek() is None` | Đạt (`test_day_va_rong` passed) |
| **Bẫy 2 (Vòng quanh đầu vùng):** `KitchenQueue(3)`, thêm `"A"`, `"B"`, `"C"`, lấy 2 đơn, thêm `"D"`, `"E"`, rồi lấy hết | `to_list() == ['C', 'D', 'E']`, `is_full() == True`; 3 lần `dequeue()` trả `['C', 'D', 'E']` | Đạt (`test_vong_quanh` passed) |
| **Bẫy 3 (Hàng 1 chỗ):** `KitchenQueue(1)`, lặp 5 lần: `enqueue(k)`, `enqueue(99)`, `dequeue()` | Mỗi vòng: `enqueue(k) == True`, `enqueue(99) == False`, `dequeue() == k` | Đạt (`test_mot_cho` passed) |
| **Bẫy 4 (Không giữ tham chiếu thừa):** `KitchenQueue(3)`, `enqueue("A")`, `dequeue()` | Mọi ô trong `q._data` đều là `None` (`[None, None, None]`) | Đạt (`test_khong_giu_tham_chieu_thua` passed) |
| **Bẫy 5 (Cố định mảng & hiệu năng 200.000 lượt):** `KitchenQueue(50)`, thêm 200.000 đơn, giữ tối đa 40 đơn | Hoàn thành $< 1$ giây, không dùng `pop`/`insert`/`append`/`remove`/`del` trên `_data`, kết quả cuối là `[199960..199999]` | Đạt (`test_vung_luu_tru_co_dinh`, `test_200000_thao_tac` passed trong ~0.19s) |
| **Kiểm tra sức chứa sai:** `KitchenQueue(x)` với `x` thuộc `(0, -3, 2.5, "3")` | Đều ném `ValueError("Sức chứa phải là số nguyên dương")` | Đạt (`test_suc_chua_sai` passed) |

## 6. Độ phức tạp

Gọi $C = \text{capacity}$ và $k = \text{size}$ ($k \le C$). Cấu trúc dữ liệu `KitchenQueue` dùng cố định $O(C)$ bộ nhớ cho mảng `_data` và $O(1)$ cho các biến chỉ số.

| Thao tác | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `enqueue(code)` | $O(1)$ | $O(1)$ |
| `dequeue()` | $O(1)$ | $O(1)$ |
| `peek()` | $O(1)$ | $O(1)$ |
| `size()` | $O(1)$ | $O(1)$ |
| `is_full()` | $O(1)$ | $O(1)$ |
| `to_list()` | $O(k) \le O(C)$ | $O(k) \le O(C)$ (cho list kết quả) |
