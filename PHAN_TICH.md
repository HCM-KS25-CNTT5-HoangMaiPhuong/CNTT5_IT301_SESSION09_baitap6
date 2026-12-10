# Phân tích và thiết kế: lệnh chờ Agribank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **Menu chính** | Lựa chọn `choice` (`str`, bỏ khoảng trắng đầu/cuối, hợp lệ `"1"`..`"5"`) | Chuyển sang chức năng tương ứng | Nhập ngoài `"1"`..`"5"` (ví dụ `"x"`, `"0"`, `""`): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` (không dừng chương trình) |
| **1. Xem lệnh chờ** | Không có | In lần lượt từng lệnh từ `head` đến `tail` theo định dạng `LCxxxx \| <tài khoản> \| <tiền>đ`, dòng cuối in `Tổng: <n> lệnh, <tổng tiền>đ` | Khi danh sách rỗng (sau khi đã xử lý hết — Bẫy 1): không in dòng lệnh nào, in `Tổng: 0 lệnh, 0đ` |
| **2. Nhập lệnh** | `account_text` (`str`: đúng 13 chữ số ASCII sau khi `strip`); `amount_text` (`str`: chuỗi số nguyên từ `10.000` đến `500.000.000` sau khi `strip`) | Thêm vào cuối (`tail`), tăng `issued` và cấp mã `LCxxxx` không lặp lại; in `Đã nhập <mã>: <số tiền>đ. Còn <size> lệnh chờ.` (kể cả khi nhập tiếp sau lúc danh sách vừa rỗng — Bẫy 1, mã lệnh vẫn tăng tiếp) | Tài khoản không đủ 13 chữ số, thừa chữ số, rỗng hoặc chứa chữ cái (Bẫy 4): `Lỗi: Số tài khoản phải gồm 13 chữ số`. Số tiền nhỏ hơn 10.000, lớn hơn 500.000.000, số thập phân, số âm hoặc rỗng (Bẫy 4): `Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000` (không tăng `issued`, không thêm node) |
| **3. Xử lý lệnh** | `k_text` (`str`: số nguyên dương sau khi `strip`) | Lấy tối đa `min(k, size)` lệnh từ đầu (`head`) theo thứ tự FIFO; in từng dòng `Đã xử lý <mã>: <số tiền>đ` rồi in `Còn <size> lệnh chờ.` Nếu `k > size` thì xử lý hết và đưa `head = tail = None`, `size = 0` (Bẫy 1) | `k` không phải số nguyên dương (`"0"`, `"-1"`, `"x"`, `""`, `"1.5"` — Bẫy 4): `Lỗi: Số lệnh phải là số nguyên dương` (kiểm tra trước khi kiểm tra danh sách rỗng). Danh sách không còn lệnh (`size == 0` — Bẫy 4): `Lỗi: Không có lệnh chờ xử lý` |
| **4. Đo so sánh với list** | Không có (dùng sẵn `SIZES = (10000, 20000, 40000)`) | In bảng `n \| pop(0) (ms) \| remove_first (ms)` cho 3 kích thước và dòng `Bộ nhớ mỗi phần tử: list <x> byte, node <y> byte` | Bẫy 2: bước tạo `list` và `OrderLine` kích thước `n` nằm hoàn toàn ngoài đoạn tính giờ; chỉ đo thời gian rút hết phần tử. Bẫy 3: số byte đo trực tiếp bằng `sys.getsizeof` trên máy đang chạy, không gán cứng |
| **5. Thoát** | Không có | In `Agribank cảm ơn quý khách!` và thoát vòng lặp | Không có |

---

## 2. Luồng chương trình

### Kiến trúc phân tách

- **`lenh_cho.py` (tầng nghiệp vụ)**: Chứa cấu trúc dữ liệu `Node`, `OrderLine` (`head`, `tail`, `size`, `issued`) và các hàm `money`, `submit`, `make_line`, `pending_total`, `process`, `bench_drain`, `memory_per_item`. Không gọi `input()` hay `print()`; báo lỗi bằng `ValueError` hoặc `IndexError`.
- **`main.py` (tầng giao diện CLI)**: Khởi tạo hàng đợi mẫu bằng `make_line()`, chạy vòng lặp menu, gọi hàm nghiệp vụ và bắt `ValueError` để in `Lỗi: <thông báo>` mà không bao giờ làm dừng chương trình.

### Mã giả luồng chính (`main.py`)

```text
order_line <- make_line()   # 4 lệnh mẫu LC0001..LC0004, issued = 4

LẶP VÔ HẠN:
    In menu 1..5
    Đọc choice (nếu EOF thì thoát vòng lặp)
    choice <- choice.strip()

    NẾU choice == "1":
        Duyệt từ order_line.head tới None, in từng lệnh
        In "Tổng: {order_line.size} lệnh, {money(pending_total(order_line))}"
    NGƯỢC LẠI NẾU choice == "2":
        Đọc account_text, amount_text
        THỬ:
            order <- submit(order_line, account_text, amount_text)
            In "Đã nhập {order[0]}: {money(order[2])}. Còn {order_line.size} lệnh chờ."
        BẮT ValueError AS err:
            In "Lỗi: {err}"
    NGƯỢC LẠI NẾU choice == "3":
        Đọc k_text
        THỬ:
            processed <- process(order_line, k_text)
            Với mỗi lệnh trong processed:
                In "Đã xử lý {mã}: {money(số_tiền)}"
            In "Còn {order_line.size} lệnh chờ."
        BẮT ValueError AS err:
            In "Lỗi: {err}"
    NGƯỢC LẠI NẾU choice == "4":
        In tiêu đề "n | pop(0) (ms) | remove_first (ms)"
        Với mỗi (n, list_ms, linked_ms) trong bench_drain((10000, 20000, 40000)):
            In "{n} | {list_ms:.1f} | {linked_ms:.1f}"
        slot_bytes, node_bytes <- memory_per_item()
        In "Bộ nhớ mỗi phần tử: list {slot_bytes:g} byte, node {node_bytes:g} byte"
    NGƯỢC LẠI NẾU choice == "5":
        In "Agribank cảm ơn quý khách!"
        THOÁT VÒNG LẶP
    NGƯỢC LẠI:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

### Luồng chi tiết các thao tác cốt lõi (`lenh_cho.py`)

1. **`OrderLine.add_last(value)` — O(1)**: Tạo `new_node = Node(value)`. Nếu `tail is None` thì gán cả `head` và `tail` bằng `new_node`; ngược lại nối `tail.next = new_node` rồi cập nhật `tail = new_node`. Tăng `size += 1`.
2. **`OrderLine.remove_first()` — O(1)**: Nếu `head is None` báo `IndexError("danh sách rỗng, không có phần tử để lấy")`. Lưu `first_value = head.value`, dịch `head = head.next`. Nếu sau khi dịch `head is None` (vừa lấy node cuối cùng — Bẫy 1) thì gán `tail = None`. Giảm `size -= 1` và trả về `first_value`.
3. **`submit(line, account_text, amount_text)`**: Kiểm tra `account` sau `strip()` có đúng 13 chữ số ASCII; kiểm tra `amount_text` sau `strip()` là số nguyên nằm trong `[10.000, 500.000.000]`. Chỉ khi cả hai hợp lệ mới tăng `line.issued += 1`, tạo mã `f"LC{line.issued:04d}"` và gọi `line.add_last((code, account, amount))`.
4. **`process(line, k_text)`**: Kiểm tra `k_text` sau `strip()` là số nguyên dương trước; tiếp theo kiểm tra `line.size == 0` để báo `ValueError("Không có lệnh chờ xử lý")`. Lặp `min(k, line.size)` lần gọi `line.remove_first()` và gom kết quả trả về.
5. **`bench_drain(sizes, number=1)`**: Với mỗi `n` và mỗi lượt lặp trong `number`: tạo mới `sample_list = list(range(n))`, bật đồng hồ `timeit.default_timer()`, chạy vòng `while sample_list: sample_list.pop(0)`, cộng dồn thời gian. Tương tự, tạo mới `sample_line = OrderLine()` và nạp `n` phần tử ngoài đồng hồ, rồi chỉ tính giờ vòng `while sample_line.size > 0: sample_line.remove_first()`. Quy đổi trung bình sang mili-giây (`ms`).

---

## 3. Thời gian

| Thao tác | list | Danh sách liên kết | Lý do |
|---|---|---|---|
| Lấy một phần tử ở đầu | $O(n)$ | $O(1)$ | `list` lưu các con trỏ phần tử trong mảng liên tiếp; `pop(0)` phải dịch trái toàn bộ $n - 1$ phần tử còn lại về phía trước. `OrderLine` chỉ cần đọc `head.value` và dời con trỏ `head = head.next` trong số bước hằng số. |
| Lấy hết n phần tử | $O(n^2)$ | $O(n)$ | Với `list`, tổng số phép dịch phần tử là $(n-1) + (n-2) + \dots + 1 + 0 = \frac{n(n-1)}{2} = \Theta(n^2)$. Với danh sách liên kết, thực hiện $n$ lần `remove_first()` tốn $n \times O(1) = \Theta(n)$. |

### Số đo thực tế (Chức năng 4)

Phiên bản Python, máy đo: **Python 3.14.5 (64-bit), Windows 11 (`Intel64 Family 6 Model 170 Stepping 4, GenuineIntel`)**.

| n | pop(0) (ms) | remove_first (ms) |
|---|---|---|
| 10.000 | 115.9 | 0.9 |
| 20.000 | 469.3 | 2.1 |
| 40.000 | 1846.8 | 4.0 |

### Nhận xét mức tăng khi $n$ gấp đôi

- **Cột `pop(0)` (`list`)**:
  - Từ `10.000` lên `20.000`: $469{,}3 / 115{,}9 \approx \mathbf{4{,}05}$ lần.
  - Từ `20.000` lên `40.000`: $1846{,}8 / 469{,}3 \approx \mathbf{3{,}94}$ lần.
  - Khi $n$ tăng gấp đôi, thời gian tăng xấp xỉ **$2^2 = 4$ lần**, khớp chính xác với độ phức tạp $O(n^2)$.
- **Cột `remove_first` (`OrderLine`)**:
  - Từ `10.000` lên `20.000`: $2{,}1 / 0{,}9 \approx \mathbf{2{,}33}$ lần.
  - Từ `20.000` lên `40.000`: $4{,}0 / 2{,}1 \approx \mathbf{1{,}90}$ lần.
  - Khi $n$ tăng gấp đôi, thời gian tăng xấp xỉ **2 lần**, khớp với độ phức tạp tuyến tính $O(n)$.
- Ở mốc `40.000` lệnh, `remove_first` chỉ mất `4,0 ms` trong khi `pop(0)` mất `1.846,8 ms` (~1,85 giây) — tức danh sách liên kết **nhanh hơn khoảng 462 lần**.

---

## 4. Bộ nhớ

### Số đo thực tế trên máy đo (Python 3.14.5, 64-bit)

- **Mỗi ô `list`**:
  - `sys.getsizeof([]) = 56` byte, `sys.getsizeof([0] * 1000) = 8056` byte.
  - $\frac{8056 - 56}{1000} = \mathbf{8}$ **byte/phần tử**.
- **Mỗi `Node`** (tại trạng thái ổn định sau khi cấp phát nhiều `Node` trong Chức năng 4):
  - `sys.getsizeof(Node(0)) = 48` byte, `sys.getsizeof(Node(0).__dict__) = 88` byte.
  - Tổng cộng: $48 + 88 = \mathbf{136}$ **byte/node** (gấp **17 lần** so với 1 ô `list`).
  - *(Ghi chú: trên Python 3.10 là 152 byte; trên Python 3.14 giảm còn 136 byte nhờ tối ưu bố cục từ điển thuộc tính đối tượng của CPython 3.11+).*

### Vì sao mỗi `Node` tốn nhiều bộ nhớ hơn một ô `list`?

- Một **ô `list`** chỉ là **1 con trỏ (reference) 64-bit = 8 byte** nằm liền kề trong một mảng C duy nhất trỏ tới đối tượng giá trị (tuple lệnh). Bản thân ô đó không mang tiêu đề đối tượng hay bảng thuộc tính riêng.
- Một **`Node`** lại là **một đối tượng Python đầy đủ được cấp phát riêng biệt** cho từng lệnh, phải mang theo:
  1. Phần đầu đối tượng Python (`PyObject` + header cho bộ thu gom rác GC + con trỏ kiểu lớp `Node`): **48 byte**.
  2. Từ điển thuộc tính `__dict__` để lưu 2 thuộc tính `value` và `next` (vốn có chi phí cấu trúc bảng băm/bộ đệm khóa-giá trị cho phép gán thuộc tính động): **88 byte**.
- Cả hai cách đều cùng lưu đối tượng tuple `(mã, tài khoản, số tiền)` giống nhau nên sự khác biệt chỉ nằm ở phần "vỏ chứa" của từng phần tử.

### Chênh lệch bộ nhớ với 40.000 lệnh

- Bộ nhớ khung chứa của `list` (40.000 ô):
  $$40.000 \times 8 = 320.000 \text{ byte} = 312{,}5 \text{ KiB}$$
- Bộ nhớ khung chứa của danh sách liên kết `OrderLine` (40.000 `Node`):
  $$40.000 \times 136 = 5.440.000 \text{ byte} = 5.312{,}5 \text{ KiB} \approx 5{,}19 \text{ MiB}$$
- **Chênh lệch**:
  $$40.000 \times (136 - 8) = 40.000 \times 128 = 5.120.000 \text{ byte} = \frac{5.120.000}{1024} = \mathbf{5.000 \text{ KiB}} \approx \mathbf{4{,}88 \text{ MiB}}$$

---

## 5. Kết luận

- **Trả lời câu hỏi của chuyên viên vận hành**: Đúng là mỗi `Node` tốn bộ nhớ hơn rất nhiều so với một ô `list` (**136 byte** so với **8 byte**, tức gấp 17 lần). Tuy nhiên, xét về tổng dung lượng thực tế với **40.000 lệnh**, phần bộ nhớ tăng thêm chỉ là **5.000 KiB (~4,88 MiB)** — một mức chi phí cực kỳ nhỏ đối với các máy chủ ngân hàng hiện đại (thường có hàng chục GB RAM).
- **Lợi ích về hiệu năng vượt trội**: Đổi lại chỉ ~4,88 MiB RAM, hệ thống loại bỏ hoàn toàn nút thắt $O(n^2)$ của `list.pop(0)`. Tại 40.000 lệnh, thời gian xử lý rút từ **~1,85 giây xuống còn 4,0 ms** (nhanh hơn ~462 lần). Nếu ngày cao điểm tăng lên 200.000 lệnh (gấp 5 lần), bản dùng `list.pop(0)` sẽ tăng lên khoảng $25 \times 1{,}85 \approx 46$ giây chỉ riêng thao tác rút hàng đợi, trong khi `OrderLine.remove_first()` chỉ mất khoảng **20 ms**.
- **Khuyến nghị cho Agribank**: **Nên chuyển sang sử dụng danh sách liên kết đơn (`OrderLine`)** để đảm bảo tốc độ xử lý ổn định $O(1)$ cho cả thao tác nhận lệnh (`add_last`) và xử lý lệnh (`remove_first`) vào ngày cao điểm. Trong phiên bản sản phẩm thực tế, đội kỹ thuật có thể tối ưu thêm bộ nhớ bằng cách khai báo `__slots__ = ("value", "next")` cho lớp `Node` (loại bỏ `__dict__`, giảm kích thước mỗi `Node` xuống chỉ còn khoảng 48 byte) hoặc sử dụng `collections.deque` của thư viện chuẩn Python.
