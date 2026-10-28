"""Persist solutions as a JSON summary plus one PNG per solution."""

from __future__ import annotations

import json
import os
from collections.abc import Sequence

from .solver import Solution

PathLike = str | os.PathLike[str]


def puzzle_id(month: int, day: int, weekday: int) -> str:
    return f"{month}-{day}-{weekday}"


def save_results(
    pid: str,
    solutions: Sequence[Solution],
    output_dir: PathLike,
    images: bool = True,
) -> str:
    """Write ``<pid>.json`` (and ``<pid>-<n>.png`` files) into ``output_dir``.

    JSON layout::

        {"id": "9-9-2", "count": 2,
         "rlt": [{"r": [...9 ints], "m": [...9 ints]}, ...],
         "png": ["./9-9-2-0.png", "./9-9-2-1.png"]}

    Returns the path of the JSON file.
    """
    os.makedirs(output_dir, exist_ok=True)

    png_paths: list[str] = []
    if images:
        from .render import render_solution

        for index, solution in enumerate(solutions):
            file_name = f"{pid}-{index}.png"
            path = os.path.join(output_dir, file_name)
            render_solution(solution, title=f"Solution {index + 1}", path=path)
            png_paths.append("./" + file_name)

    summary = {
        "id": pid,
        "count": len(solutions),
        "rlt": [solution.to_dict() for solution in solutions],
        "png": png_paths,
    }
    json_path = os.path.join(output_dir, f"{pid}.json")
    with open(json_path, "w", encoding="utf-8") as fp:
        json.dump(summary, fp, indent=2)
    return json_path


def load_results(json_path: PathLike) -> list[Solution]:
    """Read solutions back from a JSON file written by :func:`save_results`."""
    with open(json_path, encoding="utf-8") as fp:
        data = json.load(fp)
    return [Solution.from_dict(item) for item in data["rlt"]]
