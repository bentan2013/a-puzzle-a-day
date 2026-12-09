<h1 align="center">A-Puzzle-A-Day Solver</h1>

<p align="center">
  <a href="https://github.com/bentan2013/a-puzzle-a-day/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/bentan2013/a-puzzle-a-day/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-2a78d6">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-008300"></a>
</p>

<p align="center"><b>English</b> · <a href="README.zh-CN.md">简体中文</a></p>

A fast solver for the calendar puzzle in which nine pieces cover a 6 × 9 board
so that exactly three cells stay visible: today's **month**, **day** and
**weekday**. It finds a solution for any date in milliseconds, lists every
solution, and draws them.

<p align="center">
  <img src="docs/images/hero.svg" width="720"
       alt="Solved boards for Thursday 1 January, Saturday 4 July and Friday 25 December 2026">
</p>

- **Fast.** A bitboard exact-cover search finds the first solution in about
  30 ms and *all* solutions for a date in about half a second.
- **Complete.** Every one of the 2,604 month/day/weekday combinations has a
  solution, including impossible dates such as 30 February. See
  [Statistics](#statistics).
- **Easy to use.** A command line tool, a small Python API, and JSON and PNG
  output.
- **Well tested.** Type-checked with mypy (strict), linted with Ruff, and
  covered by a pytest suite that solves every day of a leap year.

## The puzzle

<p align="center">
  <img src="docs/images/puzzle.svg" width="720"
       alt="The 6 by 9 board with month, day and weekday labels next to the nine pieces">
</p>

The board has 54 cells: 12 months, the days 1 to 31, 7 weekdays and 4 blank
cells. The nine pieces (six of 6 cells, three of 5 cells) cover 51 of them, so
three cells stay open. Pieces may be rotated and flipped over. A date is solved
when the open cells are its month, day and weekday. The blank cells must be
covered too.

The small numbers in the board's corners are the cell indices the code uses
(`cell = row * 6 + column`).

## Installation

Python 3.10 or newer is required.

```bash
pip install "git+https://github.com/bentan2013/a-puzzle-a-day.git"
```

Or install from a clone:

```bash
git clone https://github.com/bentan2013/a-puzzle-a-day.git
cd a-puzzle-a-day
python -m pip install .
```

## Usage

```bash
a-puzzle-a-day                             # today's puzzle, first solution
a-puzzle-a-day --date 2026-12-25           # any date; the weekday is computed
a-puzzle-a-day --date 2026-12-25 --weekday 3   # override the weekday (1 = Mon ... 7 = Sun)
a-puzzle-a-day --all                       # every solution
a-puzzle-a-day --no-save                   # print only, write no files
a-puzzle-a-day --no-images --output out/   # JSON only, into out/
```

`python -m a_puzzle_a_day` and `python play.py` (from a clone, without installing)
accept the same options. The first solution is printed with piece numbers 1 to
9; the open cells are shown in brackets:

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

By default the results go to `./result`: one PNG per solution and a JSON
summary (see [Output files](#output-files)).

### Python API

```python
from a_puzzle_a_day import is_valid_solution, solve
from a_puzzle_a_day.render import render_solution
from a_puzzle_a_day.storage import save_results

solutions = solve(month=12, day=25, weekday=5)  # all solutions (weekday: 1 = Monday)
first = solve(12, 25, 5, first_only=True)[0]
assert is_valid_solution(first, 12, 25, 5)

print(first.to_dict())  # {'r': [...], 'm': [...]}
render_solution(first, "Christmas 2026", "christmas.png")
save_results("12-25-5", solutions, "result")
```

`a_puzzle_a_day.Solver(blocked_mask)` accepts any set of cells to leave open, and
`Solver.iter_solutions()` yields solutions lazily.

## Output files

For a puzzle id `<month>-<day>-<weekday>` the output directory receives:

- `<id>-<n>.png`: an image of solution *n* (counting from 0).
- `<id>.json`: every solution in a compact form:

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

With `--all` the file lists every solution (20 for this date).

`r` and `m` hold one number per piece, pieces 1 to 9 in order:

- `r` is the **orientation**, 0 to 7: rotate the piece by `r × 90°`
  counter-clockwise, or for 4 to 7 mirror it left to right first and then
  rotate by `(r − 4) × 90°`.
- `m` is the **position** of the oriented piece's bounding box: `m = y × (7 − w) + x`,
  where `w` is the box width and `(x, y)` its top-left cell.

<p align="center">
  <img src="docs/images/orientations.svg" width="720"
       alt="Piece 1 in its eight orientations, r = 0 to 7">
</p>

`load_results("result/10-28-3.json")` reads a file back into `Solution`
objects.

## How it works

The board is a 54-bit integer and every piece placement is a bitmask. There
are 1,792 distinct placements: each piece in every orientation (symmetric
orientations counted once) at every position on the board. They are computed
once and grouped by their **lowest covered cell**.

The search marks the date's three cells as filled and repeats one step: take
the lowest empty cell and try only the placements whose lowest cell is that
cell, for pieces not yet used. Every cell below it is already covered, so
nothing else could fill it. This finds each tiling exactly once, without
duplicates, and keeps the full search for a date to roughly 50,000 to 450,000
partial boards: fast enough to enumerate everything in plain Python.

The code is in [`a_puzzle_a_day/solver.py`](a_puzzle_a_day/solver.py); the board and piece
definitions are in [`a_puzzle_a_day/board.py`](a_puzzle_a_day/board.py) and
[`a_puzzle_a_day/pieces.py`](a_puzzle_a_day/pieces.py).

## Statistics

Counting every solution of every combination (the data is in
[`docs/solution-counts.csv`](docs/solution-counts.csv)):

- All **2,604** month/day/weekday combinations (12 × 31 × 7) are solvable, with
  86,771 solutions in total.
- Real dates (2,562 combinations) have between **1 and 162** solutions, 27 in
  the median case.
- 17 combinations have exactly one solution, for example Thursday 24 January.
  Sunday 31 January has the most, 162.
- In 2026 the hardest day is **Friday 19 June**, with a single solution.

<p align="center">
  <img src="docs/images/solution-counts.svg" width="720"
       alt="Heat map of the number of solutions for every day of 2026">
</p>

The weekday matters most. Sundays, whose cell sits in a corner, have the most
solutions; Thursdays and Fridays have the fewest:

| Weekday | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mean number of solutions | 32.6 | 38.0 | 33.8 | 16.9 | 16.9 | 33.2 | 60.8 |
| Fewest | 3 | 2 | 1 | 1 | 1 | 2 | 1 |
| Most | 140 | 148 | 142 | 63 | 63 | 134 | 162 |

## Development

```bash
python -m pip install -e ".[dev]"
pytest                                   # tests
ruff check . && ruff format --check .    # lint and formatting
mypy                                     # type check (strict)
python scripts/make_figures.py           # redraw docs/images
python scripts/make_figures.py --stats   # also recount all solutions (takes minutes)
```

```text
a_puzzle_a_day/         the package
  board.py              board layout, date-to-cell mapping
  pieces.py             piece shapes, orientations and placements
  solver.py             bitboard exact-cover search
  render.py             drawings (matplotlib)
  storage.py            JSON and PNG result files
  cli.py                command line interface
scripts/make_figures.py regenerates the figures and statistics in docs/
tests/                  pytest suite
play.py                 runs the CLI from a clone without installing
```

Bug reports and pull requests are welcome. Please run the checks above before
opening a pull request.

The project started as a notebook sketch of the board and pieces; it is kept
in [`docs/images/original-sketch.jpg`](docs/images/original-sketch.jpg).

## License

[MIT](LICENSE)
