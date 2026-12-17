# Phân tích tìm yêu cầu đặt xe lặp

## 1. Input / Output

- `requests`: danh sách (`list[str]`) các yêu cầu dạng `"mã khách>điểm đến"`.
  Mỗi phần tử được so sánh sau khi `normalize` bỏ khoảng trắng ở hai đầu và
  chuyển thành chữ hoa. Các hàm không thay đổi danh sách đầu vào.
- `first_repeat_v1(requests)` và `first_repeat_v2(requests)`: trả về
  `(vị_trí_lần_đầu, vị_trí_lặp)` với vị trí đếm từ 1; nếu không có yêu cầu lặp
  thì trả về `None`. Kết quả là yêu cầu có vị trí lặp nhỏ nhất, không phải cặp
  có vị trí đầu tiên nhỏ nhất.
- `repeat_message(requests)`: trả về thông báo tiếng Việt. Nếu có lặp, nội dung
  yêu cầu trong ngoặc được chuẩn hóa; nếu không, thông báo ghi đúng số phần tử.

| Trường hợp | Kết quả tìm kiếm | Kết quả `repeat_message` |
|---|---|---|
| Có yêu cầu lặp | Tuple vị trí 1-based | Nêu vị trí lặp, yêu cầu chuẩn hóa và vị trí lần đầu |
| Không lặp, kể cả cùng khách nhưng khác điểm đến | `None` | `Không có yêu cầu lặp trong N yêu cầu.` |
| Danh sách rỗng `[]` | `None` | `Không có yêu cầu lặp trong 0 yêu cầu.` |
| Một phần tử, ví dụ `["A"]` | `None` | `Không có yêu cầu lặp trong 1 yêu cầu.` |
| Khác chữ hoa/thường hoặc có khoảng trắng đầu/cuối | Coi là cùng yêu cầu sau chuẩn hóa | In yêu cầu đã chuẩn hóa |
| `["A", "B", "B", "A"]` | `(2, 3)` | Chọn lần lặp ở vị trí 3, dù `"A"` lặp ở vị trí 4 |

## 2. Hai giải pháp

### Giải pháp 1: so sánh từng cặp (vòng lặp lồng nhau)

Chuẩn hóa danh sách một lần, sau đó với mỗi yêu cầu theo thứ tự, so sánh nó với
từng yêu cầu đứng trước. Trả ngay khi gặp trùng đầu tiên; vì duyệt chỉ số lặp
tăng dần nên đây luôn là yêu cầu lặp sớm nhất.

Trên ví dụ
`["KH001>NOIBAI", "KH002>HOANKIEM", "KH003>MYDINH", "kh002>hoankiem ", "KH001>NOIBAI"]`,
chuỗi thứ tư chuẩn hóa thành `KH002>HOANKIEM`, khớp với chuỗi thứ hai nên trả
`(2, 4)` và không cần xét chuỗi thứ năm.

```text
normalized = chuẩn_hóa_từng_phần_tử(requests)
for i từ 0 đến n - 1:
    for j từ 0 đến i - 1:
        comparisons += 1
        nếu normalized[j] == normalized[i]:
            trả về (j + 1, i + 1)
trả về None
```

### Giải pháp 2: từ điển lưu vị trí xuất hiện đầu tiên

Duyệt danh sách một lần và tra cứu yêu cầu đã chuẩn hóa trong từ điển. Nếu đã có,
vị trí lưu trong từ điển là lần đầu; nếu chưa có thì lưu vị trí hiện tại. Cách
này khác với so sánh từng cặp và có thời gian trung bình tuyến tính.

Trên cùng ví dụ, từ điển lần lượt lưu `KH001>NOIBAI: 1`,
`KH002>HOANKIEM: 2`, `KH003>MYDINH: 3`; khi đến vị trí 4, khóa
`KH002>HOANKIEM` đã có vị trí 2 nên trả `(2, 4)`.

```text
first_positions = từ_điển_rỗng
for i từ 1 đến n:
    key = normalize(requests[i - 1])
    lookups += 1
    nếu key có trong first_positions:
        trả về (first_positions[key], i)
    first_positions[key] = i
trả về None
```

## 3. Chạy tay trên ví dụ

Ký hiệu `A = KH001>NOIBAI`, `B = KH002>HOANKIEM`,
`C = KH003>MYDINH`. Sau chuẩn hóa, yêu cầu thứ tư cũng là `B`.

### Giải pháp 1

| Đọc yêu cầu | So sánh mới | Dữ liệu chuẩn hóa đã đọc | Tổng so sánh |
|---|---:|---|---:|
| 1: `A` | 0 | `[A]` | 0 |
| 2: `B` | 1 (`A != B`) | `[A, B]` | 1 |
| 3: `C` | 2 (`A != C`, `B != C`) | `[A, B, C]` | 3 |
| 4: `B` | 2 (`A != B`, `B == B`) | `[A, B, C, B]` | 5 |

Dừng tại yêu cầu thứ 4, trả `(2, 4)`. Có 5 phép so sánh chuỗi đến khi tìm thấy
lần lặp sớm nhất.

### Giải pháp 2

| Đọc yêu cầu | Tra cứu từ điển | Từ điển sau bước này | Tổng lượt tra cứu |
|---|---|---|---:|
| 1: `A` | Không thấy | `{A: 1}` | 1 |
| 2: `B` | Không thấy | `{A: 1, B: 2}` | 2 |
| 3: `C` | Không thấy | `{A: 1, B: 2, C: 3}` | 3 |
| 4: `B` | Thấy vị trí đầu là 2 | `{A: 1, B: 2, C: 3}` | 4 |

Dừng và trả `(2, 4)`. Biến đếm của giải pháp này đếm 4 phép tra cứu khóa
(`key in first_positions`), tức số quyết định tra cứu ở mức thuật toán; Python
có thể thực hiện thêm so sánh chuỗi nội bộ khi xử lý va chạm hash.

## 4. Đo thời gian và số phép so sánh

Đo bằng `timeit.repeat(..., number=1, repeat=3)` và lấy trung vị của ba lần chạy.
Mỗi bộ dữ liệu gồm các chuỗi duy nhất `KH{i:06}>Q{i}`, vì vậy đây là trường hợp
xấu nhất của giải pháp 1: không có kết quả sớm và phải duyệt hết các cặp. Thời
gian bao gồm chuẩn hóa trong hàm; phép đếm dưới đây được thực hiện riêng với
biến đếm để không làm sai lệch thời gian đo.

Máy đo: Python 3.14.2 64-bit, Windows 11 Pro, CPU 12th Gen Intel Core i9-12900H.

| Số yêu cầu `n` | v1: trung vị (giây) | v2: trung vị (giây) | v1: so sánh chuỗi | v2: tra cứu khóa |
|---:|---:|---:|---:|---:|
| 2.000 | 0,043538 | 0,000385 | 1.999.000 | 2.000 |
| 4.000 | 0,175092 | 0,000654 | 7.998.000 | 4.000 |
| 8.000 | 0,718697 | 0,001782 | 31.996.000 | 8.000 |

Số phép so sánh v1 là `n(n - 1) / 2`; biến đếm tăng một lần cho mỗi phép
`normalized[j] == normalized[i]`. Với v2, biến `lookups` tăng một lần trước mỗi
phép tra cứu từ điển nên có `n` lượt nếu không lặp, như trong dữ liệu benchmark.
Đây là số thao tác tra cứu ở mức mã nguồn, không phải số phép so sánh chuỗi nội
bộ của bảng hash.

Đoạn đếm dùng biến tăng dần cho từng thao tác:

```python
comparisons_v1 = 0
for i in range(len(data)):
    for j in range(i):
        comparisons_v1 += 1
        if data[j] == data[i]:
            break

lookups_v2 = 0
seen = set()
for key in data:
    lookups_v2 += 1
    if key in seen:
        break
    seen.add(key)
```

Các số đo phụ thuộc máy và tải hệ thống, nhưng tỷ lệ tăng trưởng thể hiện rõ:
v1 tăng theo bình phương kích thước đầu vào, còn v2 tăng gần tuyến tính trong
trường hợp thông thường.

## 5. So sánh và lựa chọn

| Tiêu chí | v1: so sánh từng cặp | v2: từ điển vị trí đầu |
|---|---|---|
| Thời gian (Big-O) | `O(n²)` | `O(n)` trung bình; trường hợp va chạm hash xấu có thể chậm hơn |
| Bộ nhớ phụ (Big-O) | `O(n)` do lưu chuỗi đã chuẩn hóa | `O(n)` do lưu các khóa và vị trí |
| Kết quả đo | 0,043538 / 0,175092 / 0,718697 giây ở n = 2k / 4k / 8k | 0,000385 / 0,000654 / 0,001782 giây ở n = 2k / 4k / 8k |
| Dễ đọc, bảo trì | Cấu trúc đơn giản nhưng vòng lặp lồng nhau, tăng thời gian nhanh | Dễ theo dõi: kiểm tra khóa, trả vị trí cũ hoặc lưu vị trí mới |
| Mức phù hợp bối cảnh | Không phù hợp kiểm tra 200.000 yêu cầu/phút | Phù hợp: duyệt một lượt, xử lý lặp ở cuối danh sách hiệu quả |

`repeat_message` dùng v2 vì yêu cầu chạy thường xuyên với tối đa khoảng 200.000
yêu cầu và vẫn phải nhanh khi phần tử lặp nằm cuối danh sách. v2 kiểm tra toàn
bộ danh sách trong thời gian trung bình tuyến tính; phép đo 8.000 yêu cầu chỉ
mất 0,001782 giây và kiểm thử danh sách 200.001 yêu cầu lặp ở cuối cũng đáp ứng
ngưỡng 1 giây. v1 được giữ làm một cách cài độc lập để đối chiếu tính đúng đắn
trên dữ liệu nhỏ.
