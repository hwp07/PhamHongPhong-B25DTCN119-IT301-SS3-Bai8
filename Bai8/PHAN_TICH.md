# Phân tích và thiết kế: kiểm tra voucher Lazada

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | `choice` (`str`: `"1"` đến `"5"`) | Chuyển sang chức năng tương ứng | Nhập ngoài `"1"`–`"5"`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 1. Xem lô voucher | `sub_choice` (`str`: `"1"` hoặc `"2"`), `k` (`str` chuyển thành `int > 0`) | Chọn `1`: in danh sách `STT. <mã> \| <giá trị>k` và dòng `Tổng: <n> voucher, giá trị <tổng>k`. Chọn `2`: in `k` voucher gần nhất (mới nhất trước) | Lô rỗng: `Lô voucher đang trống.` — Menu phụ sai: `Lựa chọn không hợp lệ.` — `k` không nguyên dương: `Lỗi: Số voucher phải là số nguyên dương` |
| 2. Phát thêm voucher | `code_text` (`str`), `value_text` (`str`) | Thêm voucher vào cuối lô (kể cả mã trùng) và in: `Đã phát <mã> trị giá <giá trị>k. Lô có <n> voucher.` | Mã sai định dạng: `Lỗi: Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ` — Giá trị sai: `Lỗi: Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)` |
| 3. Kiểm tra mã trùng | `sub_choice` (`str`: `"1"` hoặc `"2"`) | In `Mã trùng: <mã> (<k> lần), ...` xếp tăng dần theo mã; giữ nguyên thứ tự lô gốc | Không có mã trùng / lô rỗng / 1 voucher: `Không có mã trùng.` — Menu phụ sai: `Lựa chọn không hợp lệ.` |
| 4. Đo so sánh | Không nhập từ bàn phím (dùng `SIZES = (1000, 2000, 4000)`) | In bảng thời gian chạy (ms) và hệ số tăng giữa hai giải pháp | Tự sinh dữ liệu giả lập chuẩn, không phát sinh bẫy nhập liệu |
| 5. Thoát | `choice = "5"` | In `Đã khóa lô voucher. Tạm biệt!` và kết thúc chương trình | Không có |

## 2. Luồng chương trình

    BẮT ĐẦU
      vouchers <- make_vouchers()
      LẶP VÔ HẠN:
        In menu chính (1..5)
        choice <- nhập từ bàn phím (bỏ khoảng trắng hai đầu)
        NẾU choice == "1":
          Gọi view_menu(vouchers)
        NẾU choice == "2":
          Nhập code_text, value_text
          THỬ gọi issue(vouchers, code_text, value_text) -> in xác nhận
          NẾU ValueError -> in "Lỗi: <thông báo>"
        NẾU choice == "3":
          Gọi duplicate_menu(vouchers)
        NẾU choice == "4":
          Gọi benchmark_menu()
        NẾU choice == "5":
          In "Đã khóa lô voucher. Tạm biệt!"
          THOÁT LẶP
        NGƯỢC LẠI:
          In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    KẾT THÚC

## 3. Hai giải pháp tìm mã trùng

### Giải pháp 1

* **Ý tưởng:** Duyệt vét cạn (Brute-force). Với từng phần tử trong lô, nếu mã đó chưa từng được xét thì duyệt lại toàn bộ danh sách từ đầu đến cuối để đếm số lần xuất hiện. Nếu đếm được từ `2` lần trở lên thì ghi nhận `(mã, số lần)` vào danh sách kết quả, cuối cùng sắp xếp tăng dần theo mã.
* **Minh họa trên lô mẫu (`7` voucher):**
  * Lô mẫu: `[LZ8K2Q1A, LZ3M9P0B, LZ8K2Q1A, LZ7T4R2C, LZ3M9P0B, LZ1X5W6D, LZ8K2Q1A]`
  * Xét `LZ8K2Q1A` (vị trí 0): quét cả 7 phần tử $\rightarrow$ gặp 3 lần $\rightarrow$ lưu `("LZ8K2Q1A", 3)`.
  * Xét `LZ3M9P0B` (vị trí 1): quét cả 7 phần tử $\rightarrow$ gặp 2 lần $\rightarrow$ lưu `("LZ3M9P0B", 2)`.
  * Xét `LZ8K2Q1A` (vị trí 2): đã nằm trong danh sách đã kiểm tra $\rightarrow$ bỏ qua.
  * Xét `LZ7T4R2C` (vị trí 3): quét cả 7 phần tử $\rightarrow$ gặp 1 lần $\rightarrow$ bỏ qua.
  * Các vị trí 4, 5, 6: `LZ3M9P0B` (bỏ qua), `LZ1X5W6D` (gặp 1 lần, bỏ qua), `LZ8K2Q1A` (bỏ qua).
  * Sắp xếp tăng dần theo mã $\rightarrow$ `[("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]`.
* **Mã giả:**

      HÀM find_duplicates_v1(vouchers):
          duplicates <- []
          checked_codes <- []
          FOR i FROM 0 TO len(vouchers) - 1:
              code <- vouchers[i][0]
              IF code IN checked_codes:
                  CONTINUE
              Thêm code vào checked_codes
              count <- 0
              FOR j FROM 0 TO len(vouchers) - 1:
                  IF vouchers[j][0] == code:
                      count <- count + 1
              IF count >= 2:
                  Thêm (code, count) vào duplicates
          Sắp xếp duplicates tăng dần theo code
          RETURN duplicates

### Giải pháp 2

* **Ý tưởng:** Sử dụng bảng băm (`dict`) để đếm tần suất trong một lần duyệt duy nhất. Mỗi khi gặp một mã, tăng bộ đếm tương ứng trong từ điển lên `1`. Sau khi duyệt xong toàn bộ lô, lọc ra các cặp `(mã, số lần)` có `số lần >= 2` và sắp xếp tăng dần theo mã.
* **Minh họa trên lô mẫu (`7` voucher):**
  * Duyệt tuần tự từng voucher và cập nhật từ điển `counts`:
    * Đọc `LZ8K2Q1A` $\rightarrow$ `{"LZ8K2Q1A": 1}`
    * Đọc `LZ3M9P0B` $\rightarrow$ `{"LZ8K2Q1A": 1, "LZ3M9P0B": 1}`
    * Đọc `LZ8K2Q1A` $\rightarrow$ `{"LZ8K2Q1A": 2, "LZ3M9P0B": 1}`
    * Đọc `LZ7T4R2C` $\rightarrow$ `{"LZ8K2Q1A": 2, "LZ3M9P0B": 1, "LZ7T4R2C": 1}`
    * Đọc `LZ3M9P0B` $\rightarrow$ `{"LZ8K2Q1A": 2, "LZ3M9P0B": 2, "LZ7T4R2C": 1}`
    * Đọc `LZ1X5W6D` $\rightarrow$ `{"LZ8K2Q1A": 2, "LZ3M9P0B": 2, "LZ7T4R2C": 1, "LZ1X5W6D": 1}`
    * Đọc `LZ8K2Q1A` $\rightarrow$ `{"LZ8K2Q1A": 3, "LZ3M9P0B": 2, "LZ7T4R2C": 1, "LZ1X5W6D": 1}`
  * Lọc phần tử có giá trị $\ge 2$ và sắp xếp theo khóa $\rightarrow$ `[("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]`.
* **Mã giả:**

      HÀM find_duplicates_v2(vouchers):
          counts <- {}
          FOR mỗi item IN vouchers:
              code <- item[0]
              counts[code] <- counts.get(code, 0) + 1
          duplicates <- [(code, count) FOR (code, count) IN counts IF count >= 2]
          Sắp xếp duplicates tăng dần theo code
          RETURN duplicates

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | $O(n^2)$ — Kích thước tăng gấp đôi thì thời gian tăng gấp ~4 lần (20.0 ms ở $n=1.000$ lên 313.4 ms ở $n=4.000$) | $O(n + k \log k)$ (xấp xỉ $O(n)$ với $k$ là số mã trùng) — Thời gian tăng tuyến tính (0.2 ms ở $n=1.000$ lên 0.7 ms ở $n=4.000$) |
| Bộ nhớ phụ | $O(u)$ với $u$ là số mã duy nhất (mảng `checked_codes`) | $O(u)$ với $u$ là số mã duy nhất (bảng băm `counts`) |
| Độ dễ đọc | Dễ hiểu tư duy cơ bản nhưng dùng hai vòng lặp lồng nhau và tự quản lý danh sách đã duyệt | Ngắn gọn, trực quan, thể hiện rõ logic đếm tần suất bằng từ điển |
| Dễ bảo trì | Khó mở rộng thêm thống kê khác (ví dụ: tổng tiền theo từng mã) mà không làm chậm thêm | Dễ bảo trì và mở rộng sang các bài toán gom nhóm/thống kê khác |
| Phù hợp lô 200.000 mã | Không phù hợp (ước tính mất hơn 10 phút cho $200.000^2$ phép so sánh) | Phù hợp (chạy xong 200.000 mã trong dưới 0.1 giây) |

Phiên bản Python, máy đo: Python 3.10 (i5 - 7200U)

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 73.7 | 0.2 |
| 2.000 | 223.3 | 0.3 |
| 4.000 | 951.5 | 0.7 |

Lựa chọn và lý do: Chọn **Giải pháp 2** cho hệ thống vận hành đợt 11.11 của Lazada. Lô dữ liệu thực tế có quy mô trên 200.000 voucher nên Giải pháp 1 với độ phức tạp $O(n^2)$ không thể xử lý kịp trước giờ mở bán. Giải pháp 2 sử dụng bảng băm (`dict`) cho độ phức tạp tuyến tính $O(n)$, vừa đảm bảo tốc độ phản hồi tức thì, vừa giữ nguyên thứ tự lô voucher gốc.