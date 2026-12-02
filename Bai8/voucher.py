"""Nghiệp vụ kiểm tra mã voucher phát trùng trong một đợt khuyến mãi của Lazada.

Mỗi voucher là một list: [mã voucher, giá trị (nghìn đồng)]. Voucher được phát từ nhiều máy chủ nên một mã có thể bị phát nhiều lần.
"""
import timeit

SAMPLE_VOUCHERS = [
    ["LZ8K2Q1A", 50], ["LZ3M9P0B", 20], ["LZ8K2Q1A", 50], ["LZ7T4R2C", 100],
    ["LZ3M9P0B", 20], ["LZ1X5W6D", 10], ["LZ8K2Q1A", 50],
]
VALUES = (10, 20, 50, 100)


def make_vouchers():
    """Có sẵn. Trả về bản sao lô voucher mẫu."""
    return [v[:] for v in SAMPLE_VOUCHERS]


def make_big_vouchers(n):
    """Có sẵn. Lô giả lập n voucher, khoảng 1% số mã bị phát trùng."""
    return [[f"LZ{(k * 7919) % (n - n // 100):06d}", 10] for k in range(n)]


def issue(vouchers, code_text, value_text):
    """Phát thêm một voucher vào cuối lô (mã trùng vẫn được phát), trả về voucher. Lỗi (lô giữ nguyên):
    "Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ", "Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)"."""
    code = code_text.strip().upper()
    if len(code) != 8 or not code.isalnum() or not code.startswith("LZ"):
        raise ValueError("Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ")

    val_str = str(value_text).strip()
    if not val_str.isdigit():
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    val = int(val_str)
    if val not in VALUES:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    new_voucher = [code, val]
    vouchers.append(new_voucher)
    return new_voucher


def total_value(vouchers):
    """Tổng giá trị lô (nghìn đồng)."""
    return sum(v[1] for v in vouchers)


def find_duplicates_v1(vouchers):
    """Giải pháp 1. List bộ (mã, số lần xuất hiện) của các mã xuất hiện từ 2 lần, xếp tăng dần theo mã;
    không làm đổi vouchers."""
    checked = []
    duplicates = []
    n = len(vouchers)

    for i in range(n):
        code = vouchers[i][0]
        if code in checked:
            continue
        checked.append(code)

        # Đếm số lần xuất hiện của mã trong toàn bộ lô
        count = 0
        for j in range(n):
            if vouchers[j][0] == code:
                count += 1

        if count >= 2:
            duplicates.append((code, count))

    duplicates.sort(key=lambda item: item[0])
    return duplicates


def find_duplicates_v2(vouchers):
    """Giải pháp 2: cùng đầu ra với giải pháp 1, cách làm khác và nhanh hơn rõ rệt khi lô lớn."""
    counts = {}
    for v in vouchers:
        code = v[0]
        counts[code] = counts.get(code, 0) + 1

    duplicates = [(code, count) for code, count in counts.items() if count >= 2]
    duplicates.sort(key=lambda item: item[0])
    return duplicates


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_vouchers(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for n in sizes:
        sample = make_big_vouchers(n)
        t1 = timeit.timeit(lambda: find_duplicates_v1(sample), number=number) * 1000 / number
        t2 = timeit.timeit(lambda: find_duplicates_v2(sample), number=number) * 1000 / number
        results.append((n, t1, t2))
    return results