"""Selection sort implementation (ascending order)."""


def selection_sort(arr: list[int]) -> list[int]:
    """Return a new list sorted in ascending order using selection sort.

    Time O(n^2), space O(n) for the returned copy.
    """
    result = list(arr)
    n = len(result)
    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            if result[j] < result[min_idx]:
                min_idx = j
        if min_idx != i:
            result[i], result[min_idx] = result[min_idx], result[i]
    return result


if __name__ == "__main__":
    print(*selection_sort(list(map(int, input().split()))))
