# python-cicd-demo

Python 项目 CI/CD 示例：GitHub Actions 在每次 push / PR 到 `main` 或 `master` 时自动执行「构建 + 测试检查」。

## 功能

`app.array_sort.sort_array(arr)`：奇数在前按从大到小排序，偶数在后按从小到大排序。

```python
from app import sort_array
print(sort_array([3, 8, 1, 6, 9, 2, 7, 4, 5]))
# [9, 7, 5, 3, 1, 2, 4, 6, 8]
```

## 本地运行

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m build
```

## CI 流水线（.github/workflows/python-ci.yml）

- 触发：push / pull_request 到 `main`、`master`
- 矩阵：Python 3.10 / 3.11 / 3.12 / 3.13
- 步骤：检出代码 → 安装依赖并启用 pip 缓存 → 语法检查 → `pytest` 测试 → `python -m build` 打包 → 上传 `dist/` 构建产物
