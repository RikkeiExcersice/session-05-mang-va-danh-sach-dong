# Phân tích lỗi: chèn điểm dừng vào lộ trình

## 1. Chạy tay chèn "Chợ Lớn" (mã hiện tại)

Trạng thái trước khi gọi `route.insert(1, "Chợ Lớn")`:
- `_size = 3`, `_capacity = 4`
- `_data = ['Đón khách', 'Bến Thành', 'Sân bay', None]`

Vòng lặp hiện tại: `for j in range(1, 3): self._data[j + 1] = self._data[j]`

| Vòng (j) | Lệnh gán | `_data` sau vòng |
|---|---|---|
| `j = 1` | `_data[2] = _data[1]` | `['Đón khách', 'Bến Thành', 'Bến Thành', None]` |
| `j = 2` | `_data[3] = _data[2]` | `['Đón khách', 'Bến Thành', 'Bến Thành', 'Bến Thành']` |

Sau vòng lặp, gán `_data[1] = 'Chợ Lớn'` và tăng `_size = 4`:
`_data = ['Đón khách', 'Chợ Lớn', 'Bến Thành', 'Bến Thành']` (mất `'Sân bay'`, lặp `'Bến Thành'`).

**Vòng làm mất "Sân bay":** Vòng `j = 1`, vì `_data[2] = _data[1]` ghi đè `'Bến Thành'` lên vị trí `2` (nơi đang lưu `'Sân bay'`) trước khi `'Sân bay'` kịp được dịch sang vị trí `3`.

## 2. Vòng dịch đúng chiều; chạy tay lại

Vòng dịch đúng chiều phải đi **từ cuối về** (`j` giảm từ `self._size` xuống `index + 1`):

```python
for j in range(self._size, index, -1):
    self._data[j] = self._data[j - 1]
    self.moves += 1
```

Chạy tay lại `route.insert(1, "Chợ Lớn")` với `_size = 3`, `_data = ['Đón khách', 'Bến Thành', 'Sân bay', None]`:

| Vòng (j) | Lệnh gán | `_data` sau vòng | `moves` |
|---|---|---|---|
| `j = 3` | `_data[3] = _data[2]` | `['Đón khách', 'Bến Thành', 'Sân bay', 'Sân bay']` | 1 |
| `j = 2` | `_data[2] = _data[1]` | `['Đón khách', 'Bến Thành', 'Bến Thành', 'Sân bay']` | 2 |

Sau vòng lặp, gán `_data[1] = 'Chợ Lớn'` và `_size = 4`:
`_data = ['Đón khách', 'Chợ Lớn', 'Bến Thành', 'Sân bay']`.

- **Số lần dịch:** 2 tham chiếu ($n - i = 3 - 1 = 2$).

## 3. Vì sao lần chèn thứ hai báo IndexError

Quá trình thay đổi `_size` và `_capacity`:
1. Khởi tạo: `_capacity = 1`, `_size = 0`.
2. `append("Đón khách")`: `_capacity = 1`, `_size = 1`.
3. `append("Bến Thành")`: mảng đầy $\rightarrow$ `_resize(2)` $\rightarrow$ `_capacity = 2`, `_size = 2`.
4. `append("Sân bay")`: mảng đầy $\rightarrow$ `_resize(4)` $\rightarrow$ `_capacity = 4`, `_size = 3`.
5. `insert(1, "Chợ Lớn")`: `_capacity = 4`, `_size = 4` (mảng vừa đầy).

Tại thời điểm gọi lần chèn thứ hai `route.insert(-1, "Quận 3")`:
- **`_capacity = 4`**, **`_size = 4`** (các chỉ số hợp lệ của `_data` là `0, 1, 2, 3`).
- Hàm `insert` hiện tại **không kiểm tra `self._size == self._capacity` để gọi `self._resize(2 * self._capacity)`** trước khi dịch phần tử. Khi vòng lặp chạy tới `j = 3`, lệnh `self._data[j + 1] = self._data[j]` truy cập `self._data[4]`, vượt ngoài kích thước mảng nên ném ra `IndexError: list assignment index out of range`.

## 4. Chỉ số âm

- **Mã hiện tại xử lý `index = -1`:** Mã hiện tại không xử lý chỉ số âm (chỉ có `if index > self._size: index = self._size`). Do `-1 <= 4`, `index` vẫn giữ nguyên là `-1`, khiến `range(-1, 4)` bắt đầu từ `j = -1` (gán `_data[0] = _data[-1]`), gây ghi đè sai phần tử đầu bằng phần tử cuối rồi gặp `IndexError` ở `j = 3`.
- **Theo đặc tả với `index = -1`:** Với `index < 0`, quy đổi bằng `index += self._size`. Khi lộ trình có 4 điểm (`_size = 4`), `index = -1` phải thành **`3`** (chèn ngay trước điểm cuối ở chỉ số 3).
- **Theo đặc tả với `index = -99`:** Sau khi cộng `_size` (`4 + (-99) = -95 < 0`, tức nhỏ hơn `-len`), phải kẹp về **`0`** (chèn vào đầu lộ trình).

## 5. Số tham chiếu phải dịch; Big-O

Với lộ trình gồm $n = 6$ điểm, số tham chiếu phải dịch khi chèn vào chỉ số $i$ là $n - i$:

| Chèn vào | Số tham chiếu dịch |
|---|---|
| 0 | 6 |
| 2 | 4 |
| len (6) | 0 |

- **Trường hợp xấu nhất:** `O(n)` — khi chèn vào đầu danh sách (`index = 0`, phải dịch toàn bộ $n$ tham chiếu sang phải) hoặc khi mảng đầy cần mở rộng `_resize` (chép $n$ tham chiếu sang mảng mới).
- **Trường hợp tốt nhất:** `O(1)` — khi chèn vào cuối danh sách (`index >= len`, dịch 0 tham chiếu) và mảng còn chỗ trống (không cần `_resize`).

## 6. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| **Lộ trình rỗng:** `Route()`, gọi `insert(0, "A")` | `stops() == ['A']`, `len == 1`, `moves == 0` | Đạt |
| **Chèn khi đầy:** `['A', 'B']` (`_size = _capacity = 2`), gọi `insert(0, 'X')`, `insert(0, 'Y')` | `stops() == ['Y', 'X', 'A', 'B']`, `len == 4`, tự động `_resize` không báo `IndexError` | Đạt |
| **Chỉ số âm:** `['A', 'B', 'C']`, gọi `insert(-1, 'X')` rồi `insert(-99, 'Y')` | Sau `insert(-1, 'X')`: `['A', 'B', 'X', 'C']`; sau `insert(-99, 'Y')`: `['Y', 'A', 'B', 'X', 'C']` | Đạt |
| **Chỉ số vượt:** `['A', 'B', 'C']`, gọi `insert(99, 'Z')` | `stops() == ['A', 'B', 'C', 'Z']`, `moves == 0` | Đạt |
