"""Render boards and solutions with matplotlib.

Pieces are drawn as solid shapes separated by a thin gap, like physical
pieces lying on the board; the uncovered cells show their printed label.
matplotlib is imported lazily so the solver works without it.
"""

from __future__ import annotations

import os
from collections.abc import Iterable
from typing import TYPE_CHECKING

import numpy as np

from . import board
from .pieces import place
from .solver import Solution

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.path import Path

PathLike = str | os.PathLike[str]

# One fixed color per piece (piece 1 first). Pieces are told apart by the gap
# around them; color is a secondary cue, so piece 9 takes a neutral tone.
PIECE_COLORS = (
    "#2a78d6",  # 1 blue
    "#eb6834",  # 2 orange
    "#1baf7a",  # 3 aqua
    "#eda100",  # 4 yellow
    "#e87ba4",  # 5 magenta
    "#008300",  # 6 green
    "#6250d6",  # 7 violet
    "#e34948",  # 8 red
    "#52514e",  # 9 slate
)
# Text drawn on top of a piece: white, except on the light yellow piece.
PIECE_TEXT_COLORS = tuple("#0b0b0b" if color == "#eda100" else "#ffffff" for color in PIECE_COLORS)

SURFACE = "#fcfcfb"
TRAY = "#f0efec"
GRID_LINE = "#d6d5ce"
INK = "#0b0b0b"
INK_SECONDARY = "#52514e"
INK_MUTED = "#898781"

GAP = 0.05  # empty space on each side of a piece, in cell units


def solution_grid(solution: Solution) -> np.ndarray:
    """``(HEIGHT, WIDTH)`` grid holding ``piece_index + 1`` per cell, 0 for uncovered."""
    grid = np.zeros((board.HEIGHT, board.WIDTH), dtype=np.int8)
    for piece, (rotation, move) in enumerate(zip(solution.rotations, solution.moves, strict=True)):
        grid += place(piece, rotation, move) * (piece + 1)
    return grid


def _piece_path(cells: Iterable[tuple[int, int]], gap: float = GAP) -> Path:
    """Outline of the union of ``(row, col)`` cells, shrunk by ``gap`` on every side.

    Each cell is split into a 3 x 3 patch (``gap`` wide borders): the centre is
    always filled, a border strip only towards a neighbour of the same piece,
    and a corner only if the three cells around it belong to the piece too.
    The result is one compound path, so it renders without seams.
    """
    from matplotlib.path import Path

    cell_set = set(cells)
    spans = ((0.0, gap), (gap, 1.0 - 2 * gap), (1.0 - gap, gap))
    vertices: list[tuple[float, float]] = []
    codes: list[np.uint8] = []
    for row, col in cell_set:
        same = {
            (d_row, d_col): (row + d_row, col + d_col) in cell_set
            for d_row in (-1, 0, 1)
            for d_col in (-1, 0, 1)
        }
        for i, d_row in enumerate((-1, 0, 1)):
            for j, d_col in enumerate((-1, 0, 1)):
                if d_row and d_col:
                    keep = same[d_row, 0] and same[0, d_col] and same[d_row, d_col]
                else:
                    keep = not (d_row or d_col) or same[d_row, d_col]
                if not keep:
                    continue
                x0, y0 = col + spans[j][0], row + spans[i][0]
                x1, y1 = x0 + spans[j][1], y0 + spans[i][1]
                vertices += [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
                codes += [Path.MOVETO, Path.LINETO, Path.LINETO, Path.LINETO, Path.CLOSEPOLY]
    return Path(vertices, codes)


def _setup_axes(ax: Axes, height: int, width: int) -> None:
    """Board coordinates: x = column, y = row (downwards); one unit per cell."""
    from matplotlib.patches import Rectangle

    ax.set_xlim(-0.02, width + 0.02)
    ax.set_ylim(height + 0.02, -0.02)
    ax.set_aspect("equal")
    ax.set_axis_off()
    ax.add_patch(Rectangle((0, 0), width, height, facecolor=TRAY, edgecolor="none", zorder=0))


def _draw_grid_lines(ax: Axes, height: int, width: int) -> None:
    for row in range(height + 1):
        ax.plot([0, width], [row, row], color=GRID_LINE, linewidth=0.6, zorder=0.5)
    for col in range(width + 1):
        ax.plot([col, col], [0, height], color=GRID_LINE, linewidth=0.6, zorder=0.5)


def draw_pieces(
    ax: Axes,
    grid: np.ndarray,
    *,
    piece_numbers: bool = False,
    fontsize: float = 9,
) -> None:
    """Draw every piece of ``grid`` (cell value = piece index + 1, 0 = empty)."""
    from matplotlib.patches import PathPatch

    for value in np.unique(grid):
        if value == 0:
            continue
        piece = int(value) - 1
        cells = [(int(r), int(c)) for r, c in zip(*np.nonzero(grid == value), strict=True)]
        patch = PathPatch(
            _piece_path(cells), facecolor=PIECE_COLORS[piece], edgecolor="none", zorder=1
        )
        ax.add_patch(patch)
        if piece_numbers:
            # Label the cell closest to the piece's centre of mass.
            center = np.mean(cells, axis=0)
            row, col = min(cells, key=lambda cell: float(np.hypot(*(np.array(cell) - center))))
            ax.text(
                col + 0.5, row + 0.5, str(piece + 1), ha="center", va="center",
                color=PIECE_TEXT_COLORS[piece], fontsize=fontsize, fontweight="bold",
            )  # fmt: skip


def draw_board(ax: Axes, *, cell_indices: bool = False, fontsize: float = 9) -> None:
    """Draw the empty calendar board with its printed labels."""
    _setup_axes(ax, board.HEIGHT, board.WIDTH)
    _draw_grid_lines(ax, board.HEIGHT, board.WIDTH)
    for cell in range(board.CELL_COUNT):
        row, col = divmod(cell, board.WIDTH)
        label = board.cell_label(cell)
        if label:
            ax.text(
                col + 0.5, row + 0.53, label, ha="center", va="center",
                color=INK, fontsize=fontsize, fontweight="bold" if label.isalpha() else "normal",
            )  # fmt: skip
        if cell_indices:
            ax.text(
                col + 0.07, row + 0.08, str(cell), ha="left", va="top",
                color=INK_MUTED, fontsize=fontsize * 0.55,
            )  # fmt: skip


def draw_solution(
    ax: Axes,
    solution: Solution,
    title: str = "",
    *,
    piece_numbers: bool = False,
    fontsize: float = 9,
) -> None:
    """Draw ``solution`` on the board; uncovered cells show their label."""
    grid = solution_grid(solution)
    _setup_axes(ax, board.HEIGHT, board.WIDTH)
    _draw_grid_lines(ax, board.HEIGHT, board.WIDTH)
    draw_pieces(ax, grid, piece_numbers=piece_numbers, fontsize=fontsize)
    for row, col in zip(*np.nonzero(grid == 0), strict=True):
        label = board.cell_label(int(row) * board.WIDTH + int(col))
        ax.text(
            col + 0.5, row + 0.53, label, ha="center", va="center",
            color=INK, fontsize=fontsize, fontweight="bold",
        )  # fmt: skip
    if title:
        ax.set_title(title, color=INK, fontsize=fontsize * 1.1, pad=6)


def render_solution(solution: Solution, title: str = "", path: PathLike | None = None) -> None:
    """Save the solution image to ``path`` or, if omitted, show it in a window."""
    if path is None:
        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(3, 4.5), facecolor=SURFACE)
        draw_solution(ax, solution, title)
        plt.show()
        plt.close(fig)
        return

    # Use the object-oriented API so saving works without any GUI backend
    # and figures are not leaked into pyplot's global state.
    from matplotlib.figure import Figure

    fig = Figure(figsize=(3, 4.5), facecolor=SURFACE)
    draw_solution(fig.add_subplot(111), solution, title)
    fig.savefig(path, dpi=150, bbox_inches="tight", pad_inches=0.1)
