# python-cicd-demo

Python 项目 CI/CD 示例：GitHub Actions 在每次 push / PR 到 `main` 或 `master` 时自动执行「构建 + 测试检查」。

## 功能

`app.array_sort.sort_array(arr)`：奇数在前按从大到小排序，偶数在后按从小到大排序。

```python
from app import sort_array, bubble_sort, selection_sort, quick_sort
print(sort_array([3, 8, 1, 6, 9, 2, 7, 4, 5]))
# [9, 7, 5, 3, 1, 2, 4, 6, 8]
print(bubble_sort([5, 3, 8, 4, 2]))
# [2, 3, 4, 5, 8]
```

| 函数 | 说明 | 平均时间复杂度 |
| --- | --- | --- |
| `sort_array(arr)` | 奇数在前降序、偶数在后升序 | O(n log n) |
| `bubble_sort(arr)` | 冒泡排序，带提前退出优化 | O(n²) |
| `selection_sort(arr)` | 选择排序，每次选最小元素 | O(n²) |
| `quick_sort(arr)` | 快速排序，Hoare 分区 | O(n log n) |

上述升序排序算法均返回新列表，不修改原输入；对应脚本支持 `python app/bubble_sort.py` 等命令行方式，从标准输入读取一行空格分隔整数。

### 性能对比工具

```bash
python -m app.compare --size 500 --seed 42 --check
```

在同一组随机整数上对比 bubble / selection / quick / builtin 耗时，`--check` 校验所有结果一致。

## 本地运行

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m build
```

### 小册 E2E 自动化测试（e2e/）

针对「每日待办小册」线上页面的 12 个核心场景自动化测试，默认访问
`https://gloria232326.github.io/weekly-todo-booklet/`，可通过 `BOOKLET_URL` 覆盖：

| 链路 | 场景编号 | 覆盖内容 |
| --- | --- | --- |
| 本周记录 | A1 / A2 / A3 / A5 / A7 / A9 | 当周渲染、添加、勾选完成、删除、跨周隔离、localStorage 持久化 |
| 历史记录 | B1 / B2 / B3 | 标签切换、按周倒序归档、只读约束 |
| JSON 备份 | C1 / C2 / C3 | 导出、导入合并去重、非法文件处理 |

```bash
python -m pip install -r requirements-e2e.txt
python -m playwright install chromium   # 首次运行；本机有 Edge 时自动复用
python -m pytest -q e2e
```

## CI 流水线（.github/workflows/python-ci.yml）

- 触发：push / pull_request 到 `main`、`master`
- `build-and-test` 矩阵：Python 3.10 / 3.11 / 3.12 / 3.13，检出代码 → 安装依赖并启用 pip 缓存 → `ruff check` 代码检查 → 语法检查 → `python -m pytest` 测试 → `python -m build` 打包 → 上传 `dist/` 构建产物
- `e2e-todo-booklet` 独立 Job：Python 3.12 + Playwright Chromium，对小册线上页面执行 12 个核心场景 E2E 测试
