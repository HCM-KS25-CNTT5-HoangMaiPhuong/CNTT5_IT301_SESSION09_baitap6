"""Nghiệp vụ lệnh chuyển tiền chờ xử lý tại Agribank.

Lệnh là tuple (mã lệnh, số tài khoản nhận, số tiền). Lệnh được xử lý theo thứ tự nhập: lấy ở head, nhập ở tail.
Danh sách lệnh là danh sách liên kết đơn có head, tail, size. Không dùng list Python để lưu danh sách lệnh.
"""
import sys
import timeit

MIN_AMOUNT = 10_000
MAX_AMOUNT = 500_000_000
ACCOUNT_LENGTH = 13


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class OrderLine:
    """Danh sách liên kết đơn có head, tail, size; issued là số lệnh đã cấp mã."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.issued = 0

    def add_last(self, value):
        """Thêm value sau tail, tăng size."""
        new_node = Node(value)
        if self.tail is None:
            # Danh sách đang rỗng: head và tail cùng trỏ vào node mới
            self.head = new_node
            self.tail = new_node
        else:
            # Nối trực tiếp sau tail trong O(1)
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def remove_first(self):
        """Lấy và trả về giá trị ở head, giảm size; rỗng báo IndexError("danh sách rỗng, không có phần tử để lấy")."""
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")
        first_value = self.head.value
        self.head = self.head.next
        if self.head is None:
            # Vừa lấy node cuối cùng: đưa tail về None
            self.tail = None
        self.size -= 1
        return first_value


def money(value):
    """Có sẵn. 2500000 -> "2.500.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def submit(line, account_text, amount_text):
    """Nhập lệnh: tài khoản đủ 13 chữ số, số tiền là số nguyên 10.000 đến 500.000.000. Mã lệnh "LC" + số lệnh đã cấp (4 chữ số).
    Lỗi: "Số tài khoản phải gồm 13 chữ số", "Số tiền phải là số nguyên từ 10.000 đến 500.000.000". Trả về lệnh vừa nhập."""
    account = account_text.strip()
    if len(account) != ACCOUNT_LENGTH or not (account.isascii() and account.isdigit()):
        raise ValueError("Số tài khoản phải gồm 13 chữ số")

    amount_clean = amount_text.strip()
    if not (amount_clean.isascii() and amount_clean.isdigit()):
        raise ValueError("Số tiền phải là số nguyên từ 10.000 đến 500.000.000")

    amount = int(amount_clean)
    if not (MIN_AMOUNT <= amount <= MAX_AMOUNT):
        raise ValueError("Số tiền phải là số nguyên từ 10.000 đến 500.000.000")

    # Chỉ tăng số thứ tự đã cấp khi dữ liệu hợp lệ để không làm nhảy mã lệnh
    line.issued += 1
    order_code = f"LC{line.issued:04d}"
    order = (order_code, account, amount)
    line.add_last(order)
    return order


def make_line():
    """Có sẵn. Danh sách mẫu 4 lệnh."""
    line = OrderLine()
    for account, amount in [("1500201234567", "2500000"), ("3100205551234", "15000000"),
                            ("1500209876543", "750000"), ("5400201112223", "120000000")]:
        submit(line, account, amount)
    return line


def pending_total(line):
    """Tổng số tiền các lệnh đang chờ, duyệt từ head."""
    total_amount = 0
    current_node = line.head
    while current_node is not None:
        total_amount += current_node.value[2]
        current_node = current_node.next
    return total_amount


def process(line, k_text):
    """Xử lý tối đa k lệnh (k nguyên dương) theo thứ tự, trả về list lệnh đã xử lý.
    Lỗi: "Số lệnh phải là số nguyên dương"; không còn lệnh: "Không có lệnh chờ xử lý"."""
    k_clean = k_text.strip()
    if not (k_clean.isascii() and k_clean.isdigit()):
        raise ValueError("Số lệnh phải là số nguyên dương")

    k = int(k_clean)
    if k <= 0:
        raise ValueError("Số lệnh phải là số nguyên dương")

    if line.size == 0:
        raise ValueError("Không có lệnh chờ xử lý")

    # Nếu k lớn hơn số lệnh đang chờ thì xử lý toàn bộ danh sách
    process_count = min(k, line.size)
    processed_orders = []
    for _ in range(process_count):
        processed_orders.append(line.remove_first())
    return processed_orders


def bench_drain(sizes, number=1):
    """Với từng n: dựng sẵn list và OrderLine n phần tử (không tính giờ), đo (ms) lấy hết từ đầu bằng pop(0) và bằng remove_first.
    Trả về list bộ (n, ms list, ms danh sách liên kết)."""
    results = []
    for n in sizes:
        # Đo thời gian lấy hết n phần tử khỏi Python list bằng pop(0)
        list_total_sec = 0.0
        for _ in range(number):
            sample_list = list(range(n))
            start_time = timeit.default_timer()
            while sample_list:
                sample_list.pop(0)
            list_total_sec += timeit.default_timer() - start_time
        list_ms = (list_total_sec / number) * 1000.0

        # Đo thời gian lấy hết n phần tử khỏi OrderLine bằng remove_first()
        linked_total_sec = 0.0
        for _ in range(number):
            sample_line = OrderLine()
            for item in range(n):
                sample_line.add_last(item)
            start_time = timeit.default_timer()
            while sample_line.size > 0:
                sample_line.remove_first()
            linked_total_sec += timeit.default_timer() - start_time
        linked_ms = (linked_total_sec / number) * 1000.0

        results.append((n, list_ms, linked_ms))
    return results


def memory_per_item():
    """Byte cho mỗi phần tử: list = (getsizeof([0] * 1000) - getsizeof([])) / 1000; node = getsizeof(Node(0)) + getsizeof(Node(0).__dict__).
    Không tính bộ nhớ của chính giá trị. Trả về (byte mỗi ô list, byte mỗi node)."""
    list_slot_bytes = (sys.getsizeof([0] * 1000) - sys.getsizeof([])) / 1000
    sample_node = Node(0)
    node_bytes = sys.getsizeof(sample_node) + sys.getsizeof(sample_node.__dict__)
    return list_slot_bytes, node_bytes
