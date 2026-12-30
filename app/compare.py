"""Benchmark and compare the sorting algorithms on the same input."""

import argparse
import random
import time

from .bubble_sort import bubble_sort
from .quick_sort import quick_sort
from .selection_sort import selection_sort

ALGORITHMS = {
    "bubble": bubble_sort,
    "selection": selection_sort,
    "quick": quick_sort,
    "builtin": sorted,
}


def benchmark(data: list[int]) -> dict[str, tuple[float, list[int]]]:
    """Run every algorithm on `data` and return {name: (seconds, sorted_result)}."""
    results: dict[str, tuple[float, list[int]]] = {}
    for name, func in ALGORITHMS.items():
        start = time.perf_counter()
        sorted_data = func(data)
        elapsed = time.perf_counter() - start
        results[name] = (elapsed, sorted_data)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare sorting algorithms")
    parser.add_argument("-n", "--size", type=int, default=500, help="number of random integers")
    parser.add_argument("--seed", type=int, default=42, help="random seed")
    parser.add_argument("--check", action="store_true", help="verify all outputs match built-in sorted")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    data = [rng.randint(-1000, 1000) for _ in range(args.size)]
    results = benchmark(data)
    expected = sorted(data)

    if args.check:
        for name, (_, output) in results.items():
            assert output == expected, f"{name} produced incorrect result"

    print(f"n={args.size}, seed={args.seed}")
    print(f"{'algorithm':<12}{'time (s)':>12}  {'ok':>4}")
    for name, (elapsed, output) in results.items():
        print(f"{name:<12}{elapsed:>12.6f}  {str(output == expected):>4}")


if __name__ == "__main__":
    main()
