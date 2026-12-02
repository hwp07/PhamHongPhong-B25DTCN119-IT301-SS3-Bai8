"""Chương trình menu dòng lệnh kiểm tra voucher Lazada. Chạy: python main.py"""
from voucher import make_vouchers, issue, total_value, find_duplicates_v1, find_duplicates_v2, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== LAZADA - KIỂM TRA VOUCHER ĐỢT 11.11 =====")
    print("1. Xem lô voucher")
    print("2. Phát thêm voucher")
    print("3. Kiểm tra mã trùng")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def view_menu(vouchers):
    """Chức năng 1, menu phụ: 1 toàn bộ kèm tổng giá trị; 2 k voucher phát gần nhất (mới nhất trước)."""
    print("1. Toàn bộ  2. k voucher gần nhất")
    choice = input("Chọn cách xem: ").strip()

    if choice == "1":
        if not vouchers:
            print("Lô voucher đang trống.")
            return
        for idx, (code, val) in enumerate(vouchers, start=1):
            print(f"{idx}. {code} | {val}k")
        print(f"Tổng: {len(vouchers)} voucher, giá trị {total_value(vouchers)}k")

    elif choice == "2":
        if not vouchers:
            print("Lô voucher đang trống.")
            return
        k_str = input("Nhập số lượng voucher (k): ").strip()
        if not k_str.isdigit() or int(k_str) <= 0:
            print("Lỗi: Số voucher phải là số nguyên dương")
            return
        k = int(k_str)
        recent = vouchers[-k:][::-1]
        for idx, (code, val) in enumerate(recent, start=1):
            print(f"{idx}. {code} | {val}k")

    else:
        print("Lựa chọn không hợp lệ.")


def duplicate_menu(vouchers):
    """Chức năng 3, menu phụ: chọn giải pháp; in "Mã trùng: <mã> (<k> lần), ..." hoặc "Không có mã trùng."."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    choice = input("Chọn giải pháp: ").strip()

    if choice == "1":
        dups = find_duplicates_v1(vouchers)
    elif choice == "2":
        dups = find_duplicates_v2(vouchers)
    else:
        print("Lựa chọn không hợp lệ.")
        return

    if not dups:
        print("Không có mã trùng.")
    else:
        formatted = ", ".join(f"{code} ({count} lần)" for code, count in dups)
        print(f"Mã trùng: {formatted}")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian hai giải pháp với n = 1.000, 2.000, 4.000."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    prev_t1, prev_t2 = None, None
    for n, t1, t2 in rows:
        if prev_t1 is None:
            print(f"{n} | {t1:.1f} | {t2:.1f}")
        else:
            r1 = t1 / prev_t1 if prev_t1 > 0 else 0
            r2 = t2 / prev_t2 if prev_t2 > 0 else 0
            print(f"{n} | {t1:.1f} (x{r1:.1f}) | {t2:.1f} (x{r2:.1f})")
        prev_t1, prev_t2 = t1, t2


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    vouchers = make_vouchers()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        match choice:
            case "1":
                view_menu(vouchers)
            case "2":
                code_text = input("Mã voucher: ")
                value_text = input("Giá trị (nghìn đồng): ")
                try:
                    new_v = issue(vouchers, code_text, value_text)
                    print(f"Đã phát {new_v[0]} trị giá {new_v[1]}k. Lô có {len(vouchers)} voucher.")
                except ValueError as err:
                    print(f"Lỗi: {err}")
            case "3":
                duplicate_menu(vouchers)
            case "4":
                benchmark_menu()
            case "5":
                print("Đã khóa lô voucher. Tạm biệt!")
                break
            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()