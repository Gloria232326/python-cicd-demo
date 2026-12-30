"""Bubble sort implementation (ascending order)."""


def bubble_sort(arr: list[int]) -> list[int]:
    """Return a new list sorted in ascending order using bubble sort.

    Uses an early-exit flag so already-sorted input finishes in O(n).
    """
    result = list(arr)
    n = len(result)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if result[j] > result[j + 1]:
                result[j], result[j + 1] = result[j + 1], result[j]
                swapped = True
        if not swapped:
            break
    return result


if __name__ == "__main__":
    data = list(map(int, input().split()))
    print(*bubble_sort(data))
