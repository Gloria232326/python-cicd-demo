import pytest

from app import sort_array


@pytest.mark.parametrize(
    "raw,expected",
    [
        ([3, 8, 1, 6, 9, 2, 7, 4, 5], [9, 7, 5, 3, 1, 2, 4, 6, 8]),
        ([], []),
        ([4, 2, 8], [2, 4, 8]),
        ([1, 3, 5], [5, 3, 1]),
        ([-3, -2, -1, 0, 1, 2, 3], [3, 1, -1, -3, -2, 0, 2]),
        ([7, 7, 4, 4, 7, 4], [7, 7, 7, 4, 4, 4]),
    ],
)
def test_sort_array(raw, expected):
    assert sort_array(raw) == expected


def test_does_not_mutate_input():
    raw = [2, 5, 1, 4]
    assert sort_array(raw) == [5, 1, 2, 4]
    assert raw == [2, 5, 1, 4]
