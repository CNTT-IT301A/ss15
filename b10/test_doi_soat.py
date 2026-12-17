from doi_soat import reconcile, report


def test_trip_resend_is_not_duplicate_and_unpaid_order_is_preserved():
    result = reconcile(
        ["CX0002", "CX0001", "CX0002", "CX0003"],
        [("CX0001", 100)],
    )

    assert result == {
        "chua_thanh_toan": ["CX0002", "CX0003"],
        "khong_co_chuyen": [],
        "thanh_toan_trung": [],
    }


def test_duplicate_payments_are_unique_and_can_be_without_a_trip():
    result = reconcile(
        ["CX0001"],
        [("CX0009", 10), ("CX0009", 10), ("CX0001", 20), ("CX0009", 10)],
    )

    assert result == {
        "chua_thanh_toan": [],
        "khong_co_chuyen": ["CX0009"],
        "thanh_toan_trung": ["CX0009"],
    }


def test_normalizes_case_and_surrounding_whitespace():
    result = reconcile(
        [" cx0003 "],
        [("CX0003", 100)],
    )

    assert result == {
        "chua_thanh_toan": [],
        "khong_co_chuyen": [],
        "thanh_toan_trung": [],
    }


def test_empty_sources_and_empty_report():
    result = reconcile([], [])
    unpaid_result = reconcile(["CX0001", "CX0002"], [])
    unlinked_result = reconcile([], [("CX0009", 10), ("CX0009", 10)])

    assert result == {
        "chua_thanh_toan": [],
        "khong_co_chuyen": [],
        "thanh_toan_trung": [],
    }
    assert unpaid_result == {
        "chua_thanh_toan": ["CX0001", "CX0002"],
        "khong_co_chuyen": [],
        "thanh_toan_trung": [],
    }
    assert unlinked_result == {
        "chua_thanh_toan": [],
        "khong_co_chuyen": ["CX0009"],
        "thanh_toan_trung": ["CX0009"],
    }
    assert report(result) == [
        "Chưa thanh toán (0): không có",
        "Thanh toán không có chuyến (0): không có",
        "Thanh toán trùng (0): không có",
    ]


def test_single_empty_source_and_report_order():
    result = reconcile(
        ["CX0002", "CX0001"],
        [("CX0009", 20), ("CX0009", 30)],
    )

    assert result == {
        "chua_thanh_toan": ["CX0002", "CX0001"],
        "khong_co_chuyen": ["CX0009"],
        "thanh_toan_trung": ["CX0009"],
    }
    assert report(result) == [
        "Chưa thanh toán (2): CX0002, CX0001",
        "Thanh toán không có chuyến (1): CX0009",
        "Thanh toán trùng (1): CX0009",
    ]
