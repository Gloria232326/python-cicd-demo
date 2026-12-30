"""Sort an integer array: odds first (descending), then evens (ascending)."""


def sort_array(arr: list[int]) -> list[int]:
    """Return a new list with odd numbers first sorted descending,
    followed by even numbers sorted ascending.
    """
    return sorted(arr, key=lambda x: (x % 2 == 0, -x if x % 2 else x))


if __name__ == "__main__":
    data = list(map(int, input().split()))
    print(*sort_array(data))
