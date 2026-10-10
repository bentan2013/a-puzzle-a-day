"""Render solutions as images (matplotlib)."""

from __future__ import annotations

from typing import Optional, Union
import os

import numpy as np

from . import board
from .pieces import PIECE_COUNT, place
from .solver import Solution

PathLike = Union[str, "os.PathLike[str]"]


def solution_grid(solution: Solution) -> np.ndarray:
    """``(HEIGHT, WIDTH)`` grid holding ``piece_index + 1`` per cell, 0 for uncovered."""
    grid = np.zeros((board.HEIGHT, board.WIDTH), dtype=np.int8)
    for piece, (rotation, move) in enumerate(zip(solution.rotations, solution.moves)):
        grid += place(piece, rotation, move) * (piece + 1)
    return grid


def _colormap():
    from matplotlib import colormaps
    from matplotlib.colors import ListedColormap

    piece_colors = colormaps["tab10"].colors[:PIECE_COUNT]
    return ListedColormap(["white"] + list(piece_colors))


def _draw(ax, solution: Solution, title: str) -> None:
    grid = solution_grid(solution)
    ax.matshow(grid, cmap=_colormap(), vmin=0, vmax=PIECE_COUNT)
    ax.set_title(title)
    ax.set_xticks([])
    ax.set_yticks([])
    for row, col in zip(*np.nonzero(grid == 0)):
        label = board.cell_label(int(row) * board.WIDTH + int(col))
        ax.text(col, row, label, ha="center", va="center", color="black", fontweight="bold")


def render_solution(solution: Solution, title: str = "", path: Optional[PathLike] = None) -> None:
    """Save the solution image to ``path`` or, if omitted, show it in a window."""
    if path is None:
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots()
        _draw(ax, solution, title)
        plt.show()
        plt.close(fig)
        return

    # Use the object-oriented API so saving works without any GUI backend
    # and figures are not leaked into pyplot's global state.
    from matplotlib.figure import Figure

    fig = Figure(figsize=(3, 4.5))
    _draw(fig.add_subplot(111), solution, title)
    fig.savefig(path, bbox_inches="tight")
