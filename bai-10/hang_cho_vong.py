"""Hàng chờ đơn GrabFood tại bếp trung tâm, cố định số chỗ."""


class KitchenQueue:
    """Hàng chờ đơn có tối đa capacity đơn; đơn vào trước được nấu trước."""

    def __init__(self, capacity):
        if type(capacity) is not int or capacity < 1:
            raise ValueError("Sức chứa phải là số nguyên dương")
        self._data = [None] * capacity        # vùng lưu trữ cố định, không thêm bớt ô
        self._capacity = capacity
        self._front = 0                       # chỉ số đơn đứng đầu hàng
        self._size = 0                        # số đơn hiện đang chờ

    def size(self):
        """Số đơn đang chờ."""
        return self._size

    def is_full(self):
        """True nếu đã đủ capacity đơn."""
        return self._size == self._capacity

    def enqueue(self, code):
        """Thêm đơn vào cuối hàng; trả True, hoặc False nếu hàng đã đầy."""
        if self._size == self._capacity:
            return False
        # Tính chỉ số ô cuối vòng quanh mảng để ghi trong O(1), không dồn phần tử.
        tail_index = (self._front + self._size) % self._capacity
        self._data[tail_index] = code
        self._size += 1
        return True

    def dequeue(self):
        """Lấy và xóa đơn đứng đầu; hàng rỗng trả None. O(1), không dịch phần tử."""
        if self._size == 0:
            return None
        code = self._data[self._front]
        self._data[self._front] = None        # giải phóng tham chiếu thừa
        # Tịnh tiến chỉ số đầu hàng vòng quanh mảng trong O(1), không dồn các đơn còn lại.
        self._front = (self._front + 1) % self._capacity
        self._size -= 1
        return code

    def peek(self):
        """Đơn đứng đầu mà không xóa; rỗng trả None."""
        if self._size == 0:
            return None
        return self._data[self._front]

    def to_list(self):
        """List các đơn từ đầu hàng tới cuối hàng."""
        return [
            self._data[(self._front + offset) % self._capacity]
            for offset in range(self._size)
        ]


if __name__ == "__main__":
    q = KitchenQueue(3)
    print("Thêm 4 đơn:", [q.enqueue(c) for c in ("GF1", "GF2", "GF3", "GF4")])
    print("Nấu:", q.dequeue(), "| đầu hàng:", q.peek(), "| hàng:", q.to_list())
    print("Thêm GF5:", q.enqueue("GF5"), "| hàng:", q.to_list(), "| đầy:", q.is_full())
    print("Nấu hết:", [q.dequeue() for _ in range(4)], "| còn:", q.size())
    big = KitchenQueue(50)
    served = 0
    for k in range(200000):
        big.enqueue(f"GF{k}")
        if big.size() > 40:
            big.dequeue()
            served += 1
    print("200.000 đơn, đã nấu:", served, "| đang chờ:", big.size(), "| đầu hàng:", big.peek())
