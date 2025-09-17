# a-puzzle-a-day

## 功能更新：快速返回第一组解

`Play.run` 与 `Play.run_multi_cpu_optimized` 现在支持 `first_only` 参数；同时新增便捷方法 `Play.run_first()`，用于在找到第一组可行解后立即停止搜索。

### 新增参数

```python
Play.run(first_only: bool = False)
Play.run_multi_cpu_optimized(first_only: bool = False)
```

当 `first_only=True` 时，搜索到第一组合法解后立即返回，不再继续遍历所有解，可显著减少耗时。

### 便捷方法

```python
Play.run_first(optimized: bool = True) -> dict | None
```

说明：
- `optimized=True` 时使用启发式 + 多块预计算的版本（内部顺序执行任务以保证早停有效）
- 返回第一组解的字典 `{"r": [...], "m": [...]}`，若无解返回 `None`

### 使用示例

```python
from block import BlockUtils
from play import Play

bu = BlockUtils()
p = Play(bu, 9, 9, 2)

# 方式1：直接获取第一组解（推荐）
solution = p.run_first(optimized=True)
print("First solution:", solution)

# 方式2：手动调用优化搜索，仅取第一解
p.run_multi_cpu_optimized(first_only=True)
print(p.result[0])

# 方式3：使用基础回溯版本
p.run(first_only=True)
print(p.result[0])

# 保存（若只想保存第一解，确保 result 里只有一个）
if p.result:
		p.save_result()
```

### 兼容性

未指定 `first_only` 参数的旧代码行为不变，仍会枚举所有解。

### 返回结果结构

```json
{
	"r": [旋转序列...],
	"m": [平移序列...]
}
```

`r` 和 `m` 各包含 9 个整数，分别对应 9 个块的旋转与位移索引。

---

欢迎继续提出改进需求！