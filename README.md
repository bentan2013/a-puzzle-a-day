# a-puzzle-a-day

“每日一题”日历拼图求解器：6×9 的棋盘上用 9 块拼图覆盖除 **月份 / 日期 / 星期** 三格之外的所有格子。
棋盘与拼图的原始草图见 [data_struct.JPG](data_struct.JPG)。

## 安装

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt        # numpy, matplotlib
.venv/bin/pip install -r requirements-dev.txt    # pytest（仅跑测试需要）
```

## 命令行用法

```bash
python play.py                                   # 求今天的第一组解，保存到 result/
python play.py --date 2026-09-09                 # 指定日期（星期自动计算）
python play.py --date 2026-09-09 --weekday 2     # 手动指定星期（1=周一 … 7=周日）
python play.py --all                             # 枚举全部解
python play.py --no-save                         # 只在终端打印
python play.py --no-images --output out/         # 只写 JSON，输出到 out/
python -m puzzle --help                          # 等价入口
```

终端会打印第一组解（数字为拼图编号 1-9，`[...]` 为露出的日期格），并在输出目录写入：

- `<月>-<日>-<星期>.json`：`{"id", "count", "rlt": [{"r": [...], "m": [...]}, ...], "png": [...]}`
- `<月>-<日>-<星期>-<n>.png`：每组解一张图

`r`/`m` 各 9 个整数，依次为每块拼图的旋转序号（0-3 旋转、4-7 镜像后旋转）和平移序号，
与旧版本生成的结果文件格式保持兼容。

## Python API

```python
from puzzle import solve, is_valid_solution
from puzzle.storage import save_results

solutions = solve(month=9, day=9, weekday=2)                  # 全部解
first = solve(9, 9, 2, first_only=True)[0]                    # 只要第一组
assert is_valid_solution(first, 9, 9, 2)
print(first.to_dict())                                        # {"r": [...], "m": [...]}
save_results("9-9-2", solutions, "result")
```

## 工程结构

```
play.py              命令行入口（薄封装）
puzzle/
  board.py           棋盘布局、日期 → 格子映射
  pieces.py          9 块拼图形状、旋转/平移、所有摆放位置
  solver.py          位掩码精确覆盖搜索（Solver / solve / is_valid_solution）
  render.py          matplotlib 绘图
  storage.py         JSON/PNG 结果读写
  cli.py             命令行参数解析
tests/               pytest 测试
```

## 测试

```bash
.venv/bin/python -m pytest
```