"""Exact-cover search for the daily puzzle.

The search mask has one bit per board cell followed by one bit per piece.
A set bit marks an occupied cell or a used piece, so one intersection tests
both constraints. At every step the solver picks the lowest empty cell and only
tries placements whose lowest cell is exactly that cell: every cell below it
is already filled, so any placement that covers it must start there. This
visits each tiling exactly once and is orders of magnitude faster than trying
every placement of every piece in a fixed order.
"""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from typing import NamedTuple

from . import board
from .pieces import PIECE_COUNT, Placement, grid_to_mask, piece_size, place, placements


class Solution(NamedTuple):
    """Rotation and move index of every piece, ordered by piece index."""

    rotations: tuple[int, ...]
    moves: tuple[int, ...]

    def to_dict(self) -> dict[str, list[int]]:
        return {"r": list(self.rotations), "m": list(self.moves)}

    @classmethod
    def from_dict(cls, data: dict[str, Sequence[int]]) -> Solution:
        return cls(tuple(data["r"]), tuple(data["m"]))


def _lowest_bit_index(mask: int) -> int:
    return (mask & -mask).bit_length() - 1


_Candidate = tuple[int, Placement]  # combined search mask and original placement


def _build_index() -> list[list[_Candidate]]:
    """Group all placements of all pieces by their lowest covered cell."""
    by_cell: list[list[_Candidate]] = [[] for _ in range(board.CELL_COUNT)]
    for piece in range(PIECE_COUNT):
        piece_bit = 1 << (board.CELL_COUNT + piece)
        for placement in placements(piece):
            cell = _lowest_bit_index(placement.mask)
            by_cell[cell].append((placement.mask | piece_bit, placement))
    return by_cell


_PLACEMENTS_BY_CELL: list[list[_Candidate]] | None = None


def _placements_by_cell() -> list[list[_Candidate]]:
    global _PLACEMENTS_BY_CELL
    if _PLACEMENTS_BY_CELL is None:
        _PLACEMENTS_BY_CELL = _build_index()
    return _PLACEMENTS_BY_CELL


class Solver:
    """Finds all ways to cover every cell except ``blocked_mask``."""

    def __init__(self, blocked_mask: int) -> None:
        free_cells = board.CELL_COUNT - bin(blocked_mask & board.FULL_MASK).count("1")
        total_piece_cells = sum(piece_size(p) for p in range(PIECE_COUNT))
        if free_cells != total_piece_cells:
            raise ValueError(
                f"pieces cover {total_piece_cells} cells but {free_cells} cells are free"
            )
        self.blocked_mask = blocked_mask
        self._by_cell = [
            [candidate for candidate in cell_placements if not candidate[0] & blocked_mask]
            for cell_placements in _placements_by_cell()
        ]

    @classmethod
    def for_date(cls, month: int, day: int, weekday: int) -> Solver:
        return cls(board.target_mask(month, day, weekday))

    def iter_solutions(self) -> Iterator[Solution]:
        # Out-of-board bits cannot be covered and must not double as piece flags.
        if self.blocked_mask & ~board.FULL_MASK:
            return
        chosen: list[Placement | None] = [None] * PIECE_COUNT
        for _ in self._search(self.blocked_mask, chosen):
            yield Solution(
                tuple(p.rotation for p in chosen),  # type: ignore[union-attr]
                tuple(p.move for p in chosen),  # type: ignore[union-attr]
            )

    def solve(self, first_only: bool = False) -> list[Solution]:
        solutions = []
        for solution in self.iter_solutions():
            solutions.append(solution)
            if first_only:
                break
        return solutions

    def _search(self, filled: int, chosen: list[Placement | None]) -> Iterator[None]:
        empty = ~filled & board.FULL_MASK
        if not empty:
            yield None
            return
        cell = _lowest_bit_index(empty)
        for mask, placement in self._by_cell[cell]:
            if mask & filled:
                continue
            chosen[placement.piece] = placement
            yield from self._search(filled | mask, chosen)


def solve(month: int, day: int, weekday: int, first_only: bool = False) -> list[Solution]:
    """Solve the puzzle for a date (``weekday`` is ISO: Monday=1 ... Sunday=7)."""
    return Solver.for_date(month, day, weekday).solve(first_only=first_only)


def is_valid_solution(solution: Solution, month: int, day: int, weekday: int) -> bool:
    """Check that ``solution`` covers exactly the non-target cells, without overlap."""
    if len(solution.rotations) != PIECE_COUNT or len(solution.moves) != PIECE_COUNT:
        return False
    covered = board.target_mask(month, day, weekday)
    for piece, (rotation, move) in enumerate(zip(solution.rotations, solution.moves, strict=True)):
        try:
            mask = grid_to_mask(place(piece, rotation, move))
        except ValueError:
            return False
        if covered & mask:
            return False
        covered |= mask
    return covered == board.FULL_MASK
