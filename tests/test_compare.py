from app.compare import benchmark


def test_benchmark_all_algorithms_match():
    data = [5, 3, 8, 4, 2, -1, 3, 0]
    results = benchmark(data)
    assert set(results) == {"bubble", "selection", "quick", "builtin"}
    for elapsed, output in results.values():
        assert elapsed >= 0
        assert output == sorted(data)
