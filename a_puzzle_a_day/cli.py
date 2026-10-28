"""Command line interface: ``a-puzzle-a-day [--date YYYY-MM-DD] [--all] ...``."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import time

from . import __version__, board
from .render import solution_grid
from .solver import Solution, Solver
from .storage import puzzle_id, save_results

DEFAULT_OUTPUT_DIR = "result"


def format_solution(solution: Solution) -> str:
    """Plain-text board: piece numbers 1-9, ``[label]`` on the uncovered cells."""
    grid = solution_grid(solution)
    lines = []
    for row in range(board.HEIGHT):
        cells = []
        for col in range(board.WIDTH):
            value = int(grid[row, col])
            text = str(value) if value else f"[{board.cell_label(row * board.WIDTH + col)}]"
            cells.append(text.rjust(6))
        lines.append("".join(cells))
    return "\n".join(lines)


def _parse_date(text: str) -> dt.date:
    try:
        return dt.datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid date '{text}', expected YYYY-MM-DD") from None


def build_parser(prog: str | None = None) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=prog, description="Solve the A-Puzzle-A-Day calendar puzzle for any date."
    )
    parser.add_argument(
        "--date", type=_parse_date, default=None, help="date to solve, YYYY-MM-DD (default: today)"
    )
    parser.add_argument(
        "--weekday", type=int, choices=range(1, 8), metavar="1-7",
        help="override the weekday (ISO: 1=Monday ... 7=Sunday)",
    )  # fmt: skip
    parser.add_argument(
        "--all", action="store_true", help="find all solutions instead of the first one"
    )
    parser.add_argument(
        "--output", default=DEFAULT_OUTPUT_DIR,
        help="directory for JSON/PNG results (default: ./%(default)s)",
    )  # fmt: skip
    parser.add_argument(
        "--no-save", action="store_true", help="only print, do not write result files"
    )
    parser.add_argument(
        "--no-images", action="store_true", help="write the JSON file but no PNG images"
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None, prog: str | None = None) -> int:
    args = build_parser(prog).parse_args(argv)
    try:
        status = _run(args)
        sys.stdout.flush()  # a closed pipe must fail here, not at interpreter exit
        return status
    except BrokenPipeError:
        # stdout was closed early, e.g. ``a-puzzle-a-day --all | head``. Point it
        # at devnull so the interpreter's final flush does not fail as well.
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
        return 1


def _run(args: argparse.Namespace) -> int:
    date = args.date or dt.date.today()
    month, day = date.month, date.day
    weekday = args.weekday or date.isoweekday()
    pid = puzzle_id(month, day, weekday)

    month_name, weekday_name = board.MONTH_NAMES[month - 1], board.WEEKDAY_NAMES[weekday - 1]
    print(f"Solving {month_name} {day} {weekday_name} (id {pid}) ...")
    started = time.perf_counter()
    solutions = Solver.for_date(month, day, weekday).solve(first_only=not args.all)
    elapsed = time.perf_counter() - started
    print(f"Found {len(solutions)} solution(s) in {elapsed:.2f}s")

    if not solutions:
        return 1
    print(format_solution(solutions[0]))

    if not args.no_save:
        json_path = save_results(pid, solutions, args.output, images=not args.no_images)
        print(f"Saved results to {json_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
