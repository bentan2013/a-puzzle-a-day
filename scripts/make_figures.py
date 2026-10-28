"""Regenerate the figures in ``docs/images``.

Usage::

    python scripts/make_figures.py            # drawings (fast)
    python scripts/make_figures.py --stats    # also recount all solutions (a few minutes)

``--stats`` enumerates every solution of every month/day/weekday combination
and writes ``docs/solution-counts.csv``; the heat map is drawn from that file.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import matplotlib as mpl
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from a_puzzle_a_day import Solver, board, pieces, render, solve  # noqa: E402

IMAGES = ROOT / "docs" / "images"
COUNTS_CSV = ROOT / "docs" / "solution-counts.csv"

# Reproducible SVG output: no timestamp, stable element ids.
mpl.rcParams["svg.hashsalt"] = "a-puzzle-a-day"
mpl.rcParams["font.family"] = "DejaVu Sans"
SVG_METADATA = {"Date": None, "Creator": None}


def _save(fig: Figure, name: str) -> None:
    path = IMAGES / name
    fig.savefig(path, bbox_inches="tight", pad_inches=0.12, metadata=SVG_METADATA)
    print(f"wrote {path.relative_to(ROOT)}")


def _piece_grid(shapes: list[tuple[int, np.ndarray]], spacing: int = 1) -> np.ndarray:
    """Lay ``(piece, shape)`` pairs out left to right, bottom aligned, in one grid."""
    height = max(shape.shape[0] for _, shape in shapes)
    width = sum(shape.shape[1] for _, shape in shapes) + spacing * (len(shapes) - 1)
    grid = np.zeros((height, width), dtype=np.int8)
    col = 0
    for piece, shape in shapes:
        rows, cols = shape.shape
        grid[height - rows :, col : col + cols] += shape * (piece + 1)
        col += cols + spacing
    return grid


def _draw_free_pieces(
    ax: Axes, grid: np.ndarray, *, piece_numbers: bool = True, fontsize: float = 9
) -> None:
    height, width = grid.shape
    ax.set_xlim(-0.1, width + 0.1)
    ax.set_ylim(height + 0.1, -0.1)
    ax.set_aspect("equal")
    ax.set_axis_off()
    render.draw_pieces(ax, grid, piece_numbers=piece_numbers, fontsize=fontsize)


def hero() -> None:
    """Three dates of 2026, each with its first solution."""
    dates = [dt.date(2026, 1, 1), dt.date(2026, 7, 4), dt.date(2026, 12, 25)]
    fig = Figure(figsize=(7.2, 3.9), facecolor=render.SURFACE)
    for index, date in enumerate(dates):
        solution = solve(date.month, date.day, date.isoweekday(), first_only=True)[0]
        ax = fig.add_subplot(1, len(dates), index + 1)
        render.draw_solution(ax, solution, f"{date:%a, %b} {date.day} {date.year}", fontsize=8)
    fig.subplots_adjust(wspace=0.12)
    _save(fig, "hero.svg")


def puzzle_overview() -> None:
    """The board (with cell indices) next to the nine pieces."""
    fig = Figure(figsize=(7.2, 4.6), facecolor=render.SURFACE)
    board_ax = fig.add_axes((0.0, 0.0, 0.42, 0.92))
    render.draw_board(board_ax, cell_indices=True, fontsize=8.5)

    # Three rows of three pieces in their reference orientation (rotation 0).
    rows = [[0, 1, 2], [3, 4, 5], [6, 7, 8]]
    grids = [_piece_grid([(p, pieces.PIECES[p]) for p in row]) for row in rows]
    width = max(grid.shape[1] for grid in grids)
    total_height = sum(grid.shape[0] for grid in grids) + len(grids) - 1
    stacked = np.zeros((total_height, width), dtype=np.int8)
    top = 0
    for grid in grids:
        stacked[top : top + grid.shape[0], : grid.shape[1]] = grid
        top += grid.shape[0] + 1
    pieces_ax = fig.add_axes((0.5, 0.04, 0.5, 0.82))
    _draw_free_pieces(pieces_ax, stacked, fontsize=8.5)
    for x, title in ((0.21, "Board: 6 × 9 cells"), (0.75, "Nine pieces: 51 cells")):
        fig.text(x, 0.96, title, ha="center", va="bottom", color=render.INK, fontsize=10)
    _save(fig, "puzzle.svg")


def orientations() -> None:
    """The eight orientations of piece 1, as stored in the ``r`` field."""
    shapes = [(0, pieces.orient(pieces.PIECES[0], r)) for r in range(pieces.ORIENTATION_COUNT)]
    grid = _piece_grid(shapes)
    fig = Figure(figsize=(7.2, 1.7), facecolor=render.SURFACE)
    ax = fig.add_axes((0, 0.18, 1, 0.62))
    _draw_free_pieces(ax, grid, piece_numbers=False)
    col = 0.0
    for rotation, (_, shape) in enumerate(shapes):
        center = col + shape.shape[1] / 2
        ax.text(
            center, grid.shape[0] + 0.55, f"r = {rotation}", ha="center", va="top",
            color=render.INK_SECONDARY, fontsize=8.5,
        )  # fmt: skip
        col += shape.shape[1] + 1
    split = sum(shape.shape[1] + 1 for _, shape in shapes[:4]) - 0.5
    ax.plot([split, split], [-0.3, grid.shape[0] + 0.3], color=render.GRID_LINE, linewidth=1)
    for x, label in (
        (split / 2, "rotate r × 90° counter-clockwise"),
        ((split + grid.shape[1]) / 2, "mirror left/right, then rotate (r − 4) × 90°"),
    ):
        ax.text(x, -0.55, label, ha="center", va="bottom", color=render.INK, fontsize=9)
    _save(fig, "orientations.svg")


def _count(date: tuple[int, int, int]) -> tuple[int, int, int, int]:
    return (*date, sum(1 for _ in Solver.for_date(*date).iter_solutions()))


def recount() -> None:
    combos = [(m, d, w) for m in range(1, 13) for d in range(1, 32) for w in range(1, 8)]
    started = time.perf_counter()
    with Pool() as pool:
        rows = pool.map(_count, combos, chunksize=8)
    with COUNTS_CSV.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(["month", "day", "weekday", "solutions"])
        writer.writerows(rows)
    elapsed = time.perf_counter() - started
    print(f"wrote {COUNTS_CSV.relative_to(ROOT)} ({len(rows)} rows, {elapsed:.0f}s)")


# Sequential blue ramp (light -> dark) for the solution-count classes.
COUNT_BINS = (1, 2, 6, 11, 26, 51, 101)  # lower bound of each class
COUNT_COLORS = ("#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b")


def _bin_label(index: int) -> str:
    low = COUNT_BINS[index]
    if index == len(COUNT_BINS) - 1:
        return f"{low}+"
    high = COUNT_BINS[index + 1] - 1
    return str(low) if low == high else f"{low}–{high}"


def solution_heatmap(year: int) -> None:
    """Number of solutions for every day of ``year``, as a month x day calendar."""
    from matplotlib.patches import Rectangle

    with COUNTS_CSV.open(encoding="utf-8") as fp:
        counts = {
            (int(r["month"]), int(r["day"]), int(r["weekday"])): int(r["solutions"])
            for r in csv.DictReader(fp)
        }
    fig = Figure(figsize=(7.2, 3.3), facecolor=render.SURFACE)
    ax = fig.add_axes((0.06, 0.2, 0.93, 0.7))
    ax.set_xlim(0, 31)
    ax.set_ylim(12, 0)
    ax.set_aspect("equal")
    for side in ax.spines.values():
        side.set_visible(False)
    ax.tick_params(length=0, labelsize=7, labelcolor=render.INK_SECONDARY)
    ax.set_xticks([d - 0.5 for d in range(1, 32)], [str(d) for d in range(1, 32)])
    ax.set_yticks([m - 0.5 for m in range(1, 13)], [n.title() for n in board.MONTH_NAMES])
    ax.xaxis.tick_top()

    gap = 0.06
    for month in range(1, 13):
        for day in range(1, 32):
            try:
                date = dt.date(year, month, day)
            except ValueError:
                continue
            value = counts[(month, day, date.isoweekday())]
            index = max(i for i, low in enumerate(COUNT_BINS) if value >= low)
            ax.add_patch(
                Rectangle(
                    (day - 1 + gap, month - 1 + gap), 1 - 2 * gap, 1 - 2 * gap,
                    facecolor=COUNT_COLORS[index], edgecolor="none",
                )
            )  # fmt: skip
            ax.text(
                day - 0.5, month - 0.47, str(value), ha="center", va="center", fontsize=4.6,
                color=render.INK if index < 3 else "#ffffff",
            )  # fmt: skip

    # Legend: one swatch per class, left to right.
    legend = fig.add_axes((0.06, 0.08, 0.72, 0.07))
    legend.set_axis_off()
    legend.set_xlim(0, len(COUNT_BINS) * 2.3 + 2.6)
    legend.set_ylim(1, 0)
    legend.text(0, 0.5, "solutions", ha="left", va="center", fontsize=7.5, color=render.INK)
    for index, color in enumerate(COUNT_COLORS):
        x = 2.6 + index * 2.3
        legend.add_patch(Rectangle((x, 0.1), 0.5, 0.8, facecolor=color, edgecolor="none"))
        legend.text(
            x + 0.62, 0.5, _bin_label(index), ha="left", va="center", fontsize=7,
            color=render.INK_SECONDARY,
        )  # fmt: skip
    _save(fig, "solution-counts.svg")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stats", action="store_true", help="recount all solutions first")
    parser.add_argument("--year", type=int, default=2026, help="year shown in the heat map")
    args = parser.parse_args()

    IMAGES.mkdir(parents=True, exist_ok=True)
    hero()
    puzzle_overview()
    orientations()
    if args.stats:
        recount()
    solution_heatmap(args.year)


if __name__ == "__main__":
    main()
