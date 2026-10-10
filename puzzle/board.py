"""Calendar board layout.

The board is a 6 x 9 grid (6 columns, 9 rows), indexed row-major so that
cell ``i`` lives at ``(row, col) = divmod(i, WIDTH)``::

    row 0 : JAN FEB MAR APR MAY JUN          cells  0- 5
    row 1 : JUL AUG SEP OCT NOV DEC          cells  6-11
    row 2 :   1   2   3   4   5   6          cells 12-17
    ...
    row 6 :  25  26  27  28  29  30          cells 36-41
    row 7 :  31   .   . MON TUE WED          cells 42-47
    row 8 :   .   . THU FRI SAT SUN          cells 48-53

``.`` cells carry no label but still have to be covered by a piece.
A day's puzzle leaves exactly three cells uncovered: the month, the day of
month and the weekday. See ``data_struct.JPG`` for the original sketch.
"""

from __future__ import annotations

from typing import Tuple

WIDTH = 6
HEIGHT = 9
CELL_COUNT = WIDTH * HEIGHT
FULL_MASK = (1 << CELL_COUNT) - 1

MONTH_NAMES = (
    "JAN", "FEB", "MAR", "APR", "MAY", "JUN",
    "JUL", "AUG", "SEP", "OCT", "NOV", "DEC",
)
WEEKDAY_NAMES = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")

_MONTH_FIRST_CELL = 0
_DAY_FIRST_CELL = 12
# ISO weekday (1 = Monday ... 7 = Sunday) -> cell index.
_WEEKDAY_CELLS = {1: 45, 2: 46, 3: 47, 4: 50, 5: 51, 6: 52, 7: 53}


def month_cell(month: int) -> int:
    if not 1 <= month <= 12:
        raise ValueError("month must be in 1..12, got {}".format(month))
    return _MONTH_FIRST_CELL + month - 1


def day_cell(day: int) -> int:
    if not 1 <= day <= 31:
        raise ValueError("day must be in 1..31, got {}".format(day))
    return _DAY_FIRST_CELL + day - 1


def weekday_cell(weekday: int) -> int:
    if weekday not in _WEEKDAY_CELLS:
        raise ValueError("weekday must be in 1..7 (ISO, Monday=1), got {}".format(weekday))
    return _WEEKDAY_CELLS[weekday]


def target_cells(month: int, day: int, weekday: int) -> Tuple[int, int, int]:
    """Cells that must stay uncovered for the given date."""
    return month_cell(month), day_cell(day), weekday_cell(weekday)


def target_mask(month: int, day: int, weekday: int) -> int:
    """Bitmask of the cells that must stay uncovered for the given date."""
    mask = 0
    for cell in target_cells(month, day, weekday):
        mask |= 1 << cell
    return mask


def cell_label(cell: int) -> str:
    """Human readable label printed on the physical board ('' for blanks)."""
    if not 0 <= cell < CELL_COUNT:
        raise ValueError("cell must be in 0..{}, got {}".format(CELL_COUNT - 1, cell))
    if cell < _DAY_FIRST_CELL:
        return MONTH_NAMES[cell - _MONTH_FIRST_CELL]
    if cell < _DAY_FIRST_CELL + 31:
        return str(cell - _DAY_FIRST_CELL + 1)
    for weekday, weekday_cell_index in _WEEKDAY_CELLS.items():
        if weekday_cell_index == cell:
            return WEEKDAY_NAMES[weekday - 1]
    return ""
