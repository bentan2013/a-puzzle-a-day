# a-puzzle-a-day

[中文](#中文) | [English](#english)

## 中文

“每日一题”日历拼图求解器：6×9 的棋盘上用 9 块拼图覆盖除 **月份 / 日期 / 星期** 三格之外的所有格子。
棋盘与拼图的原始草图见 [data_struct.JPG](data_struct.JPG)。

### 安装

需要 Python 3.8 或更新版本，运行时依赖 NumPy 和 Matplotlib。在项目根目录运行：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows 使用 `py -m venv .venv` 创建环境，使用 `.venv\Scripts\Activate.ps1` 在 PowerShell 中激活。

### 命令行用法

```bash
python play.py                                   # 求今天的第一组解，保存到 result/
python play.py --date 2026-09-09                 # 指定日期（星期自动计算）
python play.py --date 2026-09-09 --weekday 2     # 手动指定星期（1=周一 … 7=周日）
python play.py --all                             # 枚举全部解
python play.py --no-save                         # 只在终端打印
python play.py --no-images --output out/         # 只写 JSON，输出到 out/
python -m puzzle --help                          # 等价入口
```

默认只求第一组解，默认输出目录为项目根目录下的 `result/`。`--all` 会枚举并将全部解保存在内存中，生成图片可能较慢；可配合 `--no-images` 使用。
`--no-save` 不写任何文件，优先于 `--output` 和 `--no-images`；找到解时退出码为 0，无解时为 1，参数错误时为 2。

### 输出格式

终端会打印第一组解（数字为拼图编号 1-9，`[...]` 为露出的日期格），并在输出目录写入：

- `<月>-<日>-<星期>.json`：`{"id", "count", "rlt": [{"r": [...], "m": [...]}, ...], "png": [...]}`
- `<月>-<日>-<星期>-<n>.png`：每组解一张图

`r`/`m` 各 9 个整数，按拼图编号排列，与旧版本生成的结果文件格式保持兼容：

- `r`：0-3 表示逆时针旋转 0/90/180/270°；4-7 表示先左右镜像，再按相同角度旋转。
- `m`：旋转后包围盒的位置，`m = y * (6 - 包围盒宽度 + 1) + x`，`x`/`y` 从 0 开始。
- PNG 编号从 0 开始，`png` 中的路径相对于 JSON 所在目录；禁用图片时为 `[]`。

重复保存同一日期会覆盖同名文件，但不会清理之前多余的 PNG；需要干净输出时请使用新目录。

### Python API

与命令行不同，`solve()` 默认返回全部解；仅需第一组时使用 `first_only=True`。返回值为 `Solution` 列表，无解时为空列表。
API 分别验证月份（1-12）、日期（1-31）和星期（1-7），不校验三者是否对应真实日历日期；命令行 `--date` 则必须是有效日期。

```python
from puzzle import solve, is_valid_solution
from puzzle.storage import load_results, save_results

solutions = solve(month=9, day=9, weekday=2, first_only=True)
if solutions:
    first = solutions[0]
    print(is_valid_solution(first, 9, 9, 2))
    print(first.to_dict())
    path = save_results("9-9-2", solutions, "result")
    restored = load_results(path)
```

### 工程结构

```
play.py              命令行入口（薄封装）
puzzle/
  board.py           棋盘布局、日期 → 格子映射
  pieces.py          9 块拼图形状、旋转/平移、所有摆放位置
  solver.py          位掩码精确覆盖搜索（Solver / solve / is_valid_solution）
  render.py          matplotlib 绘图
  storage.py         JSON/PNG 结果读写
  cli.py             命令行参数解析
```

### 贡献与许可证

欢迎通过 Issue 报告问题，或通过 Pull Request 提交改进。请附上运行命令、日期参数、Python/依赖版本及预期与实际结果；修改求解逻辑时应验证解的有效性和结果格式兼容性。

仓库目前尚未提供许可证。公开仓库并不等于授予开源使用权限；正式开源发布前，维护者应选择并添加许可证，并确认草图等资源的授权。

## English

A solver for the “A-Puzzle-A-Day” calendar puzzle. Place nine pieces on a board with six columns and nine rows, leaving only the **month, day and weekday** uncovered.
See [data_struct.JPG](data_struct.JPG) for the original board and piece sketch.

### Installation

Requires Python 3.8 or newer, NumPy and Matplotlib. Run from the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, create the environment with `py -m venv .venv` and activate it in PowerShell with `.venv\Scripts\Activate.ps1`.

### Command-line usage

```bash
python play.py                                  # Solve today; save the first solution
python play.py --date 2026-09-09                  # Weekday is calculated automatically
python play.py --date 2026-09-09 --weekday 2      # Override weekday: 1=Monday ... 7=Sunday
python play.py --all                             # Find all solutions
python play.py --no-save                         # Print only; write no files
python play.py --no-images --output out/          # Save JSON only to out/
python -m puzzle --help                          # Equivalent module entry point
```

By default, only the first solution is found and results are saved to `result/` under the project root.
`--all` collects every solution in memory; saving all images may be slow, so consider `--no-images`.
`--no-save` overrides saving regardless of `--output` or `--no-images`.
Exit codes are 0 for success, 1 when no solution exists and 2 for invalid arguments.

### Output format

The terminal displays the first solution: numbers 1-9 identify pieces, and `[...]` marks the uncovered date labels. The output directory contains:

- `<month>-<day>-<weekday>.json`: `{"id", "count", "rlt": [{"r": [...], "m": [...]}, ...], "png": [...]}`
- `<month>-<day>-<weekday>-<n>.png`: one image per solution, numbered from 0.

Each `r` and `m` contains nine integers in piece order, compatible with earlier result files:

- `r`: indices 0-3 rotate counterclockwise by 0/90/180/270°; indices 4-7 mirror left/right first, then apply the same rotations.
- `m`: the oriented bounding box position, `m = y * (6 - bounding_box_width + 1) + x`, with zero-based `x` and `y`.
- `png`: paths relative to the JSON directory, or `[]` when images are disabled.

Saving the same date again overwrites matching files but does not remove extra PNGs from previous runs. Use a new directory for clean output.

### Python API

Unlike the CLI, `solve()` returns all solutions by default. Pass `first_only=True` for just the first one.
The result is a list of `Solution` objects, or an empty list if no solution exists.
The API validates month (1-12), day (1-31) and weekday (1-7) independently, not their calendar consistency; CLI `--date` must be a valid calendar date.

```python
from puzzle import solve, is_valid_solution
from puzzle.storage import load_results, save_results

solutions = solve(month=9, day=9, weekday=2, first_only=True)
if solutions:
    first = solutions[0]
    print(is_valid_solution(first, 9, 9, 2))
    print(first.to_dict())
    path = save_results("9-9-2", solutions, "result")
    restored = load_results(path)
```

### Project structure

```text
play.py              Command-line entry point
puzzle/
  board.py           Board layout and date-to-cell mapping
  pieces.py          Piece shapes, orientations and placements
  solver.py          Bitmask exact-cover search and solution validation
  render.py          Matplotlib rendering
  storage.py         JSON/PNG persistence
  cli.py             Argument parsing and command execution
```

### Contributing and license

Report problems through Issues or propose improvements through Pull Requests. Include the command, date arguments, Python/dependency versions, and expected versus actual results.
Changes to the solver should preserve solution validity and result-format compatibility.

This repository does not currently include a license. Public visibility alone does not grant open-source usage rights.
Before an open-source release, the maintainer should choose and add a license and confirm permission to distribute assets such as the sketch.