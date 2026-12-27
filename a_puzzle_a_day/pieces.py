"""Puzzle pieces and their placements on the board.

A placement of a piece is identified by two indices, kept compatible with the
result files produced by earlier versions of this project:

* ``rotation`` (0-7): 0-3 rotate the shape by ``rotation * 90`` degrees
  counter-clockwise (``np.rot90``); 4-7 mirror it left/right first and then
  rotate by ``(rotation - 4) * 90`` degrees.
* ``move`` (0..N-1): position of the oriented shape's bounding box,
  ``move = y * x_positions + x`` where ``x_positions = WIDTH - cols + 1``.
"""

from __future__ import annotations

from typing import NamedTuple

import numpy as np

from .board import HEIGHT, WIDTH

ORIENTATION_COUNT = 8

# fmt: off
_SHAPES = (
    [[1, 0, 0],
     [1, 1, 1],
     [0, 1, 0],
     [0, 1, 0]],

    [[1, 1, 1, 1],
     [0, 1, 0, 0],
     [0, 1, 0, 0]],

    [[1, 0, 0],
     [1, 1, 1],
     [1, 0, 1]],

    [[1, 1, 1],
     [1, 0, 0],
     [1, 0, 0],
     [1, 0, 0]],

    [[1, 1],
     [1, 0],
     [1, 0],
     [1, 0],
     [1, 0]],

    [[1, 0],
     [1, 1],
     [1, 0],
     [1, 0],
     [1, 0]],

    [[1, 1],
     [1, 0],
     [1, 0],
     [1, 0]],

    [[1, 0],
     [1, 1],
     [0, 1],
     [0, 1]],

    [[1, 0],
     [1, 1],
     [1, 1]],
)
# fmt: on

PIECES: tuple[np.ndarray, ...] = tuple(np.array(shape, dtype=np.int8) for shape in _SHAPES)
PIECE_COUNT = len(PIECES)


class Placement(NamedTuple):
    piece: int
    rotation: int
    move: int
    mask: int  # bitmask of covered board cells


def orient(shape: np.ndarray, rotation: int) -> np.ndarray:
    """Return ``shape`` in the given orientation (see module docstring)."""
    if not 0 <= rotation < ORIENTATION_COUNT:
        raise ValueError(f"rotation must be in 0..{ORIENTATION_COUNT - 1}, got {rotation}")
    if rotation >= 4:
        shape = np.fliplr(shape)
    return np.rot90(shape, rotation % 4)


def _position_counts(oriented: np.ndarray) -> tuple[int, int]:
    rows, cols = oriented.shape
    return WIDTH - cols + 1, HEIGHT - rows + 1


def move_count(piece: int, rotation: int) -> int:
    """Number of valid ``move`` indices for a piece in a given orientation."""
    x_positions, y_positions = _position_counts(orient(PIECES[piece], rotation))
    return x_positions * y_positions


def place(piece: int, rotation: int, move: int) -> np.ndarray:
    """Return a ``(HEIGHT, WIDTH)`` 0/1 grid with the piece placed on it."""
    oriented = orient(PIECES[piece], rotation)
    x_positions, y_positions = _position_counts(oriented)
    if not 0 <= move < x_positions * y_positions:
        raise ValueError(
            f"move must be in 0..{x_positions * y_positions - 1} "
            f"for piece {piece} rotation {rotation}, got {move}"
        )
    y, x = divmod(move, x_positions)
    rows, cols = oriented.shape
    grid = np.zeros((HEIGHT, WIDTH), dtype=np.int8)
    grid[y : y + rows, x : x + cols] = oriented
    return grid


def grid_to_mask(grid: np.ndarray) -> int:
    mask = 0
    for cell in np.flatnonzero(grid):
        mask |= 1 << int(cell)
    return mask


def piece_size(piece: int) -> int:
    return int(PIECES[piece].sum())


def placements(piece: int) -> list[Placement]:
    """All distinct placements of ``piece`` on the empty board.

    Orientations that produce the same shape (symmetric pieces) are only
    listed once, under the lowest rotation index.
    """
    result = []
    seen_shapes = set()
    for rotation in range(ORIENTATION_COUNT):
        oriented = orient(PIECES[piece], rotation)
        key = (oriented.shape, oriented.tobytes())
        if key in seen_shapes:
            continue
        seen_shapes.add(key)
        x_positions, y_positions = _position_counts(oriented)
        origin = grid_to_mask(place(piece, rotation, 0))
        for move in range(x_positions * y_positions):
            # Move indices wrap at x_positions, but board bits wrap at WIDTH.
            y, x = divmod(move, x_positions)
            mask = origin << (y * WIDTH + x)
            result.append(Placement(piece, rotation, move, mask))
    return result
