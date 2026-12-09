<h1 align="center">A-Puzzle-A-Day 日历拼图求解器</h1>

<p align="center">
  <a href="https://github.com/bentan2013/a-puzzle-a-day/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/bentan2013/a-puzzle-a-day/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-2a78d6">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-008300"></a>
</p>

<p align="center"><a href="README.md">English</a> · <b>简体中文</b></p>

“每日一题”日历拼图的快速求解器：用 9 块拼图铺满 6 × 9 的棋盘，只露出三格，
正好是当天的**月份**、**日期**和**星期**。任意日期都能在毫秒级找到一组解，
也可以列出全部解并画成图。

<p align="center">
  <img src="docs/images/hero.svg" width="720"
       alt="2026 年 1 月 1 日（周四）、7 月 4 日（周六）、12 月 25 日（周五）的解">
</p>

- **快**：基于位棋盘的精确覆盖搜索，找到第一组解平均约 30 毫秒，
  枚举某一天的**全部**解平均约 0.5 秒。
- **完备**：12 × 31 × 7 = 2,604 种“月/日/星期”组合全部有解，
  连 2 月 30 日这种不存在的日期也不例外，详见[统计](#统计)。
- **好用**：提供命令行工具和简洁的 Python API，输出 JSON 和 PNG。
- **可靠**：mypy 严格模式类型检查、Ruff 代码检查，pytest 测试覆盖闰年的每一天。

## 拼图规则

<p align="center">
  <img src="docs/images/puzzle.svg" width="720"
       alt="6 × 9 棋盘（月份、日期、星期标签）和 9 块拼图">
</p>

棋盘共 54 格：12 个月份、1 到 31 日、7 个星期，外加 4 个空白格。
9 块拼图（6 块各 6 格，3 块各 5 格）共 51 格，铺满后剩下 3 格。
拼图可以旋转，也可以翻面。露出的 3 格恰好是某天的月份、日期和星期，就算解出了这一天。
空白格也必须被盖住。

棋盘每格左上角的小数字是代码里使用的格子编号（`格子 = 行 × 6 + 列`）。

## 安装

需要 Python 3.10 或更高版本。

```bash
pip install "git+https://github.com/bentan2013/a-puzzle-a-day.git"
```

或者克隆后安装：

```bash
git clone https://github.com/bentan2013/a-puzzle-a-day.git
cd a-puzzle-a-day
python -m pip install .
```

## 使用方法

```bash
a-puzzle-a-day                             # 求今天的第一组解
a-puzzle-a-day --date 2026-12-25           # 指定日期，星期自动计算
a-puzzle-a-day --date 2026-12-25 --weekday 3   # 手动指定星期（1 = 周一 … 7 = 周日）
a-puzzle-a-day --all                       # 枚举全部解
a-puzzle-a-day --no-save                   # 只在终端打印，不写文件
a-puzzle-a-day --no-images --output out/   # 只写 JSON，输出到 out/
```

`python -m a_puzzle_a_day` 以及克隆后免安装运行的 `python play.py` 支持同样的参数。
终端会打印第一组解，数字 1 到 9 是拼图编号，方括号里是露出的格子：

```text
$ a-puzzle-a-day --date 2026-10-28
Solving OCT 28 WED (id 10-28-3) ...
Found 1 solution(s) in 0.09s
     2     6     6     6     6     6
     2     2     2 [OCT]     6     1
     2     5     9     1     1     1
     2     5     9     9     1     4
     7     5     9     9     1     4
     7     5     4     4     4     4
     7     5     5  [28]     3     3
     7     7     8     8     3 [WED]
     8     8     8     3     3     3
Saved results to result/10-28-3.json
```

结果默认写入当前目录下的 `result/`：每组解一张 PNG，外加一个 JSON 汇总
（见[输出文件](#输出文件)）。

### Python API

```python
from a_puzzle_a_day import is_valid_solution, solve
from a_puzzle_a_day.render import render_solution
from a_puzzle_a_day.storage import save_results

solutions = solve(month=12, day=25, weekday=5)  # 全部解（weekday：1 = 周一）
first = solve(12, 25, 5, first_only=True)[0]
assert is_valid_solution(first, 12, 25, 5)

print(first.to_dict())  # {'r': [...], 'm': [...]}
render_solution(first, "Christmas 2026", "christmas.png")
save_results("12-25-5", solutions, "result")
```

`a_puzzle_a_day.Solver(blocked_mask)` 可以指定任意一组要露出的格子，
`Solver.iter_solutions()` 按需逐个产出解。

## 输出文件

对编号为 `<月>-<日>-<星期>` 的题目，输出目录中会有：

- `<编号>-<n>.png`：第 *n* 组解的图片（从 0 开始）。
- `<编号>.json`：全部解的紧凑记录：

```json
{
  "id": "10-28-3",
  "count": 1,
  "rlt": [
    { "r": [4, 5, 1, 7, 6, 3, 6, 3, 0], "m": [7, 0, 27, 11, 11, 1, 20, 21, 12] }
  ],
  "png": ["./10-28-3-0.png"]
}
```

加 `--all` 时文件里会列出全部解（这一天共 20 组）。

`r` 和 `m` 各有 9 个数，依次对应拼图 1 到 9：

- `r` 是**朝向**（0 到 7）：0 到 3 表示逆时针旋转 `r × 90°`；
  4 到 7 表示先左右镜像，再逆时针旋转 `(r − 4) × 90°`。
- `m` 是旋转后拼图外接矩形的**位置**：`m = y × (7 − w) + x`，
  其中 `w` 是外接矩形的宽，`(x, y)` 是它左上角所在的格子。

<p align="center">
  <img src="docs/images/orientations.svg" width="720"
       alt="拼图 1 的 8 种朝向，r = 0 到 7">
</p>

用 `load_results("result/10-28-3.json")` 可以把文件读回为 `Solution` 对象。

## 算法原理

棋盘是一个 54 位整数，每一种拼图摆法也是一个位掩码。所有拼图在所有朝向
（对称的朝向只算一次）、所有位置上的摆法共 1,792 种，预先计算一次，
并按各自**覆盖的最小格子编号**分组。

搜索时先把日期对应的 3 格标记为已占用，然后反复执行一步：找到编号最小的空格，
只尝试“最小格子恰好是这一格”且拼图尚未用过的摆法。比它小的格子都已经填满，
所以只有这些摆法能盖住它。这样每种铺法恰好被找到一次，不会重复，
一个日期的完整搜索大约只需访问 5 万到 45 万个中间状态，纯 Python 也足以枚举全部解。

代码见 [`a_puzzle_a_day/solver.py`](a_puzzle_a_day/solver.py)；棋盘和拼图的定义分别在
[`a_puzzle_a_day/board.py`](a_puzzle_a_day/board.py) 和 [`a_puzzle_a_day/pieces.py`](a_puzzle_a_day/pieces.py)。

## 统计

对每种组合枚举全部解的结果（数据见 [`docs/solution-counts.csv`](docs/solution-counts.csv)）：

- 全部 **2,604** 种“月/日/星期”组合（12 × 31 × 7）都有解，合计 86,771 组解。
- 真实存在的日期（2,562 种组合）有 **1 到 162** 组解，中位数为 27。
- 有 17 种组合只有唯一解，例如 1 月 24 日周四；解最多的是 1 月 31 日周日，共 162 组。
- 2026 年最难的一天是 **6 月 19 日（周五）**，只有一组解。

<p align="center">
  <img src="docs/images/solution-counts.svg" width="720"
       alt="2026 年每一天解的数量热力图">
</p>

星期的影响最大。周日的格子在棋盘角上，解最多；周四和周五的解最少：

| 星期 | 周一 | 周二 | 周三 | 周四 | 周五 | 周六 | 周日 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 平均解数 | 32.6 | 38.0 | 33.8 | 16.9 | 16.9 | 33.2 | 60.8 |
| 最少 | 3 | 2 | 1 | 1 | 1 | 2 | 1 |
| 最多 | 140 | 148 | 142 | 63 | 63 | 134 | 162 |

## 开发

```bash
python -m pip install -e ".[dev]"
pytest                                   # 运行测试
ruff check . && ruff format --check .    # 代码检查与格式检查
mypy                                     # 类型检查（严格模式）
python scripts/make_figures.py           # 重新生成 docs/images 下的插图
python scripts/make_figures.py --stats   # 同时重新统计全部解（需要几分钟）
```

```text
a_puzzle_a_day/         Python 包
  board.py              棋盘布局、日期到格子的映射
  pieces.py             拼图形状、朝向与摆放位置
  solver.py             位棋盘精确覆盖搜索
  render.py             绘图（matplotlib）
  storage.py            JSON 与 PNG 结果文件
  cli.py                命令行接口
scripts/make_figures.py 生成 docs/ 下的插图和统计数据
tests/                  pytest 测试
play.py                 克隆后免安装运行命令行
```

欢迎提交 issue 和 pull request。提交 PR 前请先跑一遍上面的检查。

这个项目始于一页手绘的棋盘和拼图草图，保存在
[`docs/images/original-sketch.jpg`](docs/images/original-sketch.jpg)。

## 许可证

[MIT](LICENSE)
