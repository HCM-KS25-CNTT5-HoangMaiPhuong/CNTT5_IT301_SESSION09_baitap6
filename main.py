"""Chương trình menu dòng lệnh lệnh chuyển tiền chờ Agribank. Chạy: python main.py"""
from lenh_cho import make_line, money, submit, pending_total, process, bench_drain, memory_per_item

SIZES = (10000, 20000, 40000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AGRIBANK - LỆNH CHUYỂN TIỀN CHỜ XỬ LÝ =====")
    print("1. Xem lệnh chờ")
    print("2. Nhập lệnh")
    print("3. Xử lý lệnh")
    print("4. Đo so sánh với list")
    print("5. Thoát")


def handle_view_pending(line):
    """Chức năng 1: In danh sách lệnh chờ theo thứ tự FIFO và tổng số lệnh, tổng tiền."""
    current_node = line.head
    while current_node is not None:
        order_code, account, amount = current_node.value
        print(f"{order_code} | {account} | {money(amount)}")
        current_node = current_node.next
    print(f"Tổng: {line.size} lệnh, {money(pending_total(line))}")


def handle_submit_order(line):
    """Chức năng 2: Nhập tài khoản nhận và số tiền, thêm lệnh vào cuối hàng đợi."""
    account_text = input("Tài khoản nhận: ")
    amount_text = input("Số tiền: ")
    try:
        order = submit(line, account_text, amount_text)
        print(f"Đã nhập {order[0]}: {money(order[2])}. Còn {line.size} lệnh chờ.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def handle_process_orders(line):
    """Chức năng 3: Xử lý tối đa k lệnh ở đầu hàng đợi."""
    k_text = input("Số lệnh cần xử lý: ")
    try:
        processed_orders = process(line, k_text)
        for order_code, _account, amount in processed_orders:
            print(f"Đã xử lý {order_code}: {money(amount)}")
        print(f"Còn {line.size} lệnh chờ.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def handle_benchmark():
    """Chức năng 4: Đo thời gian rút hết phần tử và bộ nhớ mỗi phần tử giữa list và OrderLine."""
    print("n | pop(0) (ms) | remove_first (ms)")
    for n, list_ms, linked_ms in bench_drain(SIZES):
        print(f"{n} | {list_ms:.1f} | {linked_ms:.1f}")
    list_slot_bytes, node_bytes = memory_per_item()
    print(f"Bộ nhớ mỗi phần tử: list {list_slot_bytes:g} byte, node {node_bytes:g} byte")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    order_line = make_line()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break

        if choice == "1":
            handle_view_pending(order_line)
        elif choice == "2":
            handle_submit_order(order_line)
        elif choice == "3":
            handle_process_orders(order_line)
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            print("Agribank cảm ơn quý khách!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
