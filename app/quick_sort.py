"""Quick sort implementation (ascending order, in-place Hoare partition)."""


def quick_sort(arr: list[int]) -> list[int]:
    """Return a new list sorted in ascending order using quick sort.

    Average time O(n log n), worst case O(n^2); recursion depth O(log n) average.
    """
    result = list(arr)

    def _sort(lo: int, hi: int) -> None:
        if lo >= hi:
            return
        pivot = result[(lo + hi) // 2]
        i, j = lo, hi
        while i <= j:
            while result[i] < pivot:
                i += 1
            while result[j] > pivot:
                j -= 1
            if i <= j:
                result[i], result[j] = result[j], result[i]
                i += 1
                j -= 1
        if lo < j:
            _sort(lo, j)
        if i < hi:
            _sort(i, hi)

    _sort(0, len(result) - 1)
    return result


if __name__ == "__main__":
    print(*quick_sort(list(map(int, input().split()))))
