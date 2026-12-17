# Phân tích bài toán đối soát

## 1. Input/Output

### `normalize(trip_id)`

- Đầu vào: chuỗi mã chuyến (`str`), có thể có chữ thường và khoảng trắng ở hai đầu.
- Giá trị trả về: mã đã bỏ khoảng trắng hai đầu và chuyển thành chữ hoa.
- Ví dụ: `" cx0003 "` trả về `"CX0003"`.
- Việc chuẩn hóa mã trước khi so sánh giúp `cx0003` và `CX0003` được xem là cùng một mã.

### `reconcile(trips, payments)`

- Đầu vào:
  - `trips`: list các chuỗi mã chuyến, có thể chứa mã lặp.
  - `payments`: list các cặp `(mã_chuyến, số_tiền)`. Số tiền không ảnh hưởng tới ba kết quả đối soát.
- Giá trị trả về: dict có đúng ba khóa, mỗi giá trị là list mã đã chuẩn hóa:
  - `chua_thanh_toan`: mã chuyến không xuất hiện trong thanh toán; giữ thứ tự lần đầu gặp trong `trips`.
  - `khong_co_chuyen`: mã thanh toán không xuất hiện trong chuyến; giữ thứ tự lần đầu gặp trong `payments`.
  - `thanh_toan_trung`: mã có ít nhất hai thanh toán; giữ thứ tự lần đầu xuất hiện trong `payments`.
- Mỗi mã chỉ xuất hiện tối đa một lần trong từng danh sách. Mã vừa không có chuyến vừa thanh toán trùng có mặt trong cả hai danh sách tương ứng.
- Bẫy dữ liệu:
  1. Mã lặp trong `trips` được khử trùng khi tạo tập chuyến và khi tạo danh sách chưa thanh toán.
  2. Mã thanh toán chỉ được thêm vào danh sách trùng khi số đếm lần đầu đạt 2; các lần tiếp theo không thêm lại.
  3. Cả hai nguồn được chuẩn hóa trước khi so sánh.
  4. Với list rỗng, vòng lặp không thêm phần tử và các kết quả tương ứng là list rỗng.
  5. Các phép kiểm tra thành viên sử dụng `set`/`dict`, không quét list nguồn lặp lại.

### `report(result)`

- Đầu vào: dict kết quả theo cấu trúc của `reconcile`.
- Giá trị trả về: list ba chuỗi theo thứ tự `chua_thanh_toan`, `khong_co_chuyen`, `thanh_toan_trung`. Mỗi dòng có số lượng trong ngoặc; danh sách rỗng in `không có`.
- Với kết quả kịch bản chạy thử, ba dòng là:
  - `Chưa thanh toán (2): CX0002, CX0004`
  - `Thanh toán không có chuyến (1): CX0009`
  - `Thanh toán trùng (2): CX0001, CX0009`

## 2. Thiết kế cấu trúc dữ liệu

- `trip_ids` (`set`): tập mã chuyến đã chuẩn hóa, dùng để kiểm tra mã thanh toán có chuyến hay không.
- `payment_ids` (`set`): tập mã thanh toán đã chuẩn hóa, dùng để kiểm tra chuyến có thanh toán hay không.
- `payment_counts` (`dict`): số lần mỗi mã xuất hiện trong thanh toán. Khi số đếm đạt 2, mã được thêm vào danh sách trùng.
- Ba list kết quả giữ đúng thứ tự thêm vào. Các set `seen_unpaid`, `seen_without_trip`, `seen_duplicates` chặn mã lặp khi tạo từng list.

Set/dict được dùng cho tra cứu trung bình O(1); thứ tự báo cáo không phụ thuộc thứ tự set mà được giữ bởi các list kết quả trong lúc duyệt nguồn theo thứ tự đầu vào.

Không thể dùng `list(set(...))` để tạo danh sách báo cáo vì set không đảm bảo thứ tự xuất hiện. Ví dụ, nếu các mã thanh toán lần đầu xuất hiện theo thứ tự `CX0009`, rồi `CX0001`, kết quả đúng cần giữ thứ tự đó; `list(set(["CX0009", "CX0001"]))` có thể trả về thứ tự khác.

Nếu kiểm tra từng chuyến bằng `mã in list_mã_thanh_toán`, một lần kiểm tra có thể so sánh tới 200.000 mã. Với 200.000 chuyến, trường hợp xấu nhất là khoảng `200.000 × 200.000 = 40.000.000.000` phép so sánh chỉ cho chiều kiểm tra chuyến có thanh toán không. Nếu vị trí khớp phân bố đều thì trung bình khoảng 20 tỷ phép so sánh; mã không khớp phải quét hết list. Đối soát cả hai chiều bằng list còn có thể tốn tương tự thêm một lượt nữa. Dùng set/dict tránh chi phí bậc hai này.

## 3. Chạy tay kịch bản mẫu

Đầu vào:

```text
trips = ["cx0001", "CX0002", "CX0002", "CX0003", "CX0004"]
payments = [
    ("CX0001", 100000), ("CX0001", 100000), ("CX0003", 150000),
    ("CX0009", 50000), ("CX0009", 50000), ("CX0009", 50000)
]
```

Sau khi duyệt `trips` và chuẩn hóa:

```text
trip_ids = {"CX0001", "CX0002", "CX0003", "CX0004"}
```

Sau khi duyệt `payments`:

```text
payment_ids = {"CX0001", "CX0003", "CX0009"}
payment_counts = {"CX0001": 2, "CX0003": 1, "CX0009": 3}
payments_without_trip = ["CX0009"]
duplicate_payments = ["CX0001", "CX0009"]
```

Khi duyệt lại `trips` theo thứ tự ban đầu, các mã chưa thanh toán là:

```text
unpaid_trips = ["CX0002", "CX0004"]
```

## 4. Bộ dữ liệu thử

Các kết quả mong đợi dưới đây được tính theo quy tắc nghiệp vụ trước khi chạy. Cột kết quả chạy thật ghi các list của dict `reconcile`.

| # | `trips` | `payments` | Mong đợi = chạy thật (`chua_thanh_toan`; `khong_co_chuyen`; `thanh_toan_trung`) |
|---|---|---|---|
| 1 | `["cx0001", "CX0002", "CX0002", "CX0003", "CX0004"]` | `[("CX0001", 100), ("CX0001", 100), ("CX0003", 100), ("CX0009", 50), ("CX0009", 50), ("CX0009", 50)]` | `["CX0002", "CX0004"]; ["CX0009"]; ["CX0001", "CX0009"]` |
| 2 | `["CX0002", "CX0001", "CX0002", "CX0003"]` | `[("CX0001", 100)]` | `["CX0002", "CX0003"]; []; []` |
| 3 | `["CX0001"]` | `[("CX0009", 10), ("CX0009", 10), ("CX0001", 20), ("CX0009", 10)]` | `[]; ["CX0009"]; ["CX0009"]` |
| 4 | `[" cx0003 "]` | `[("CX0003", 100)]` | `[]; []; []` |
| 5 | `[]` | `[]` | `[]; []; []` |
| 6 | `["CX0002", "CX0001"]` | `[("CX0009", 20), ("CX0009", 30)]` | `["CX0002", "CX0001"]; ["CX0009"]; ["CX0009"]` |
| 7 | `["CX0002", "CX0001"]` | `[]` | `["CX0002", "CX0001"]; []; []` |

## 5. Độ phức tạp

Gọi `n` là số phần tử `trips`, `m` là số phần tử `payments`, `u` là số mã chuyến khác nhau, `v` là số mã thanh toán khác nhau. Xét thêm `L` là tổng độ dài các chuỗi mã cần chuẩn hóa.

| Hàm | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `normalize` | O(k), với `k` là độ dài mã | O(k) cho chuỗi chuẩn hóa trả về | `strip`/`upper` duyệt mã. |
| `reconcile` | O(n + m + L) trung bình | O(u + v) | Duyệt `trips` hai lần và `payments` một lần; truy vấn/cập nhật set và dict trung bình O(1). Các tập, dict và danh sách kết quả chỉ chứa tối đa số mã phân biệt. |
| `report` | O(r + S), với `r` là tổng số mã và `S` là tổng độ dài các mã kết quả | O(S) cho các chuỗi dòng trả về | Ghép các mã theo đúng thứ tự và tạo ba dòng văn bản. |

Nếu giả định độ dài mã giới hạn, thời gian của `reconcile` viết theo kích thước hai đầu vào là O(n + m) trung bình.
