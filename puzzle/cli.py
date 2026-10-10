"""Command line interface: ``python play.py [--date YYYY-MM-DD] [--all] ...``."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import time
from typing import List, Optional

from . import board
from .render import solution_grid
from .solver import Solution, Solver
from .storage import puzzle_id, save_results

DEFAULT_OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "result")


def format_solution(solution: Solution) -> str:
    """Plain-text board: piece numbers 1-9, ``[label]`` on the uncovered cells."""
    grid = solution_grid(solution)
    lines = []
    for row in range(board.HEIGHT):
        cells = []
        for col in range(board.WIDTH):
            value = int(grid[row, col])
            text = str(value) if value else "[{}]".format(board.cell_label(row * board.WIDTH + col))
            cells.append(text.rjust(6))
        lines.append("".join(cells))
    return "\n".join(lines)


def _parse_date(text: str) -> dt.date:
    try:
        return dt.datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError("invalid date '{}', expected YYYY-MM-DD".format(text))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="play.py", description="Solve the 'A-Puzzle-A-Day' calendar puzzle.")
    parser.add_argument("--date", type=_parse_date, default=None,
                        help="date to solve, YYYY-MM-DD (default: today)")
    parser.add_argument("--weekday", type=int, choices=range(1, 8), metavar="1-7",
                        help="override the weekday (ISO: 1=Monday ... 7=Sunday)")
    parser.add_argument("--all", action="store_true", help="find all solutions instead of the first one")
    parser.add_argument("--output", default=DEFAULT_OUTPUT_DIR,
                        help="directory for JSON/PNG results (default: %(default)s)")
    parser.add_argument("--no-save", action="store_true", help="only print, do not write result files")
    parser.add_argument("--no-images", action="store_true", help="write the JSON file but no PNG images")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    date = args.date or dt.date.today()
    month, day = date.month, date.day
    weekday = args.weekday or date.isoweekday()
    pid = puzzle_id(month, day, weekday)

    print("Solving {} {} {} (id {}) ...".format(
        board.MONTH_NAMES[month - 1], day, board.WEEKDAY_NAMES[weekday - 1], pid))
    started = time.perf_counter()
    solutions = Solver.for_date(month, day, weekday).solve(first_only=not args.all)
    elapsed = time.perf_counter() - started
    print("Found {} solution(s) in {:.2f}s".format(len(solutions), elapsed))

    if not solutions:
        return 1
    print(format_solution(solutions[0]))

    if not args.no_save:
        json_path = save_results(pid, solutions, args.output, images=not args.no_images)
        print("Saved results to {}".format(json_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
