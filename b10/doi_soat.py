import sys


def normalize(trip_id):
    """Chuẩn hóa mã chuyến cũ: bỏ khoảng trắng ở hai đầu và viết hoa."""
    return trip_id.strip().upper()


def reconcile(trips, payments):
    """Đối soát danh sách chuyến đi và giao dịch thanh toán theo thứ tự xuất hiện."""
    # Dùng set để kiểm tra mã có tồn tại ở nguồn còn lại trong thời gian trung bình O(1).
    trip_ids = {normalize(trip_id) for trip_id in trips}

    payment_ids = set()
    payment_counts = {}
    payments_without_trip = []
    duplicate_payments = []
    seen_without_trip = set()
    seen_duplicates = set()

    for trip_id, _amount in payments:
        normalized_id = normalize(trip_id)
        payment_ids.add(normalized_id)

        # Dùng dict đếm số lần thanh toán trong O(1) thay vì quét lại danh sách payments.
        count = payment_counts.get(normalized_id, 0) + 1
        payment_counts[normalized_id] = count

        if normalized_id not in trip_ids and normalized_id not in seen_without_trip:
            payments_without_trip.append(normalized_id)
            seen_without_trip.add(normalized_id)

        # Chỉ thêm vào danh sách trùng đúng lần đầu đạt 2 giao dịch để không bị lặp.
        if count == 2 and normalized_id not in seen_duplicates:
            duplicate_payments.append(normalized_id)
            seen_duplicates.add(normalized_id)

    unpaid_trips = []
    seen_unpaid = set()
    for trip_id in trips:
        normalized_id = normalize(trip_id)
        if normalized_id not in payment_ids and normalized_id not in seen_unpaid:
            unpaid_trips.append(normalized_id)
            seen_unpaid.add(normalized_id)

    return {
        "chua_thanh_toan": unpaid_trips,
        "khong_co_chuyen": payments_without_trip,
        "thanh_toan_trung": duplicate_payments,
    }


def report(result):
    """Tạo báo cáo 3 dòng từ kết quả đối soát."""
    report_lines = []
    sections = (
        ("chua_thanh_toan", "Chưa thanh toán"),
        ("khong_co_chuyen", "Thanh toán không có chuyến"),
        ("thanh_toan_trung", "Thanh toán trùng"),
    )

    for key, label in sections:
        trip_ids = result[key]
        detail = ", ".join(trip_ids) if trip_ids else "không có"
        report_lines.append(f"{label} ({len(trip_ids)}): {detail}")

    return report_lines


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")

    trips = ["cx0001", "CX0002", "CX0002", "CX0003", "CX0004"]
    payments = [
        ("CX0001", 100000),
        ("CX0001", 100000),
        ("CX0003", 150000),
        ("CX0009", 50000),
        ("CX0009", 50000),
        ("CX0009", 50000),
    ]

    for line in report(reconcile(trips, payments)):
        print(line)

    large_trips = [f"CX{trip_number:06d}" for trip_number in range(200000)]
    large_payments = [
        (f"CX{payment_number:06d}", 100000)
        for payment_number in range(1000, 201000)
    ]
    large_result = reconcile(large_trips, large_payments)
    print(
        "Ngày lớn:",
        len(large_result["chua_thanh_toan"]),
        len(large_result["khong_co_chuyen"]),
        len(large_result["thanh_toan_trung"]),
    )
