import pytest

from app import selection_sort


@pytest.mark.parametrize(
    "raw",
    [
        [],
        [1],
        [5, 3, 8, 4, 2],
        [1, 2, 3, 4, 5],
        [5, 4, 3, 2, 1],
        [-3, 0, -1, 7, -7, 2],
        [4, 4, 1, 4, 1],
    ],
)
def test_selection_sort_matches_builtin(raw):
    assert selection_sort(raw) == sorted(raw)


def test_selection_sort_does_not_mutate_input():
    raw = [5, 1, 4, 2]
    assert selection_sort(raw) == [1, 2, 4, 5]
    assert raw == [5, 1, 4, 2]
