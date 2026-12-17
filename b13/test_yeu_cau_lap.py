import random
import time

from yeu_cau_lap import (
    first_repeat_v1,
    first_repeat_v2,
    repeat_message,
)


def test_no_repeat_including_same_customer_different_destination():
    requests = ["KH001>Q1", "KH001>Q2", "KH002>Q1"]
    original_requests = requests.copy()
    assert first_repeat_v1(requests) is None
    assert first_repeat_v2(requests) is None
    assert requests == original_requests


def test_empty_and_single_request_messages():
    for requests, expected_count in [([], 0), (["A"], 1)]:
        assert first_repeat_v1(requests) is None
        assert first_repeat_v2(requests) is None
        assert repeat_message(requests) == (
            f"Không có yêu cầu lặp trong {expected_count} yêu cầu."
        )


def test_earliest_repeat_is_selected_by_repeated_position():
    requests = ["A", "B", "B", "A"]
    assert first_repeat_v1(requests) == (2, 3)
    assert first_repeat_v2(requests) == (2, 3)


def test_normalized_values_and_exact_message():
    requests = ["KH001>NOIBAI", "kh002>hoankiem ", "KH002>HOANKIEM"]
    assert first_repeat_v1(requests) == (2, 3)
    assert first_repeat_v2(requests) == (2, 3)
    assert repeat_message(requests) == (
        "Yêu cầu thứ 3 (KH002>HOANKIEM) lặp lại yêu cầu thứ 2."
    )


def test_both_solutions_match_on_200_random_lists():
    generator = random.Random(301)
    choices = ["A", "B", "C", "a ", " KH002>Q1", "KH002>Q1"]

    for _ in range(200):
        requests = [
            generator.choice(choices)
            for _ in range(generator.randrange(0, 30))
        ]
        assert first_repeat_v1(requests) == first_repeat_v2(requests)


def test_large_list_with_repeat_at_end_finishes_within_one_second():
    requests = [f"KH{index:06}>Q1" for index in range(200_000)]
    requests.append("KH000123>Q1")

    start = time.perf_counter()
    message = repeat_message(requests)
    elapsed = time.perf_counter() - start

    assert message == (
        "Yêu cầu thứ 200001 (KH000123>Q1) lặp lại yêu cầu thứ 124."
    )
    assert elapsed < 1.0
