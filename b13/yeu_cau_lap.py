import sys


def normalize(request: str) -> str:
    """Chuẩn hóa yêu cầu; O(k) thời gian và O(k) bộ nhớ cho chuỗi dài k."""
    return request.strip().upper()


def first_repeat_v1(requests: list[str]) -> tuple[int, int] | None:
    """So từng yêu cầu với các yêu cầu trước; O(n^2) thời gian, O(n) bộ nhớ."""
    normalized_requests = [normalize(request) for request in requests]

    for repeated_index, request in enumerate(normalized_requests):
        for first_index in range(repeated_index):
            if normalized_requests[first_index] == request:
                return first_index + 1, repeated_index + 1
    return None


def first_repeat_v2(requests: list[str]) -> tuple[int, int] | None:
    """Tra cứu vị trí đầu tiên bằng từ điển; O(n) thời gian trung bình, O(n) bộ nhớ."""
    first_positions: dict[str, int] = {}

    for index, request in enumerate(requests, start=1):
        normalized_request = normalize(request)
        if normalized_request in first_positions:
            return first_positions[normalized_request], index
        first_positions[normalized_request] = index
    return None


def repeat_message(requests: list[str]) -> str:
    """Tạo thông báo dùng thuật toán tuyến tính; O(n) trung bình và O(n) bộ nhớ."""
    repeat = first_repeat_v2(requests)
    if repeat is None:
        return f"Không có yêu cầu lặp trong {len(requests)} yêu cầu."

    first_index, repeated_index = repeat
    normalized_request = normalize(requests[repeated_index - 1])
    return (
        f"Yêu cầu thứ {repeated_index} ({normalized_request}) "
        f"lặp lại yêu cầu thứ {first_index}."
    )


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    example_requests = [
        "KH001>NOIBAI",
        "KH002>HOANKIEM",
        "KH003>MYDINH",
        "kh002>hoankiem ",
        "KH001>NOIBAI",
    ]
    print(first_repeat_v1(example_requests), first_repeat_v2(example_requests))
    print(repeat_message(["A", "B", "C"]))
    print(repeat_message([]))

    large_requests = [f"KH{index:06}>Q1" for index in range(200_000)]
    large_requests.append("KH000123>Q1")
    print(repeat_message(large_requests))
