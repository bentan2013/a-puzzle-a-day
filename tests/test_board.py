import pytest

from a_puzzle_a_day import board


def test_board_dimensions():
    assert board.CELL_COUNT == 54
    assert board.FULL_MASK == (1 << 54) - 1


@pytest.mark.parametrize(
    "month, day, weekday, expected",
    [
        (1, 1, 1, (0, 12, 45)),
        (12, 31, 7, (11, 42, 53)),
        (11, 21, 7, (10, 32, 53)),
        (9, 9, 3, (8, 20, 47)),
        (9, 9, 4, (8, 20, 50)),
    ],
)
def test_target_cells(month, day, weekday, expected):
    assert board.target_cells(month, day, weekday) == expected


def test_target_mask_has_three_bits():
    assert bin(board.target_mask(2, 29, 5)).count("1") == 3


@pytest.mark.parametrize(
    "args", [(0, 1, 1), (13, 1, 1), (1, 0, 1), (1, 32, 1), (1, 1, 0), (1, 1, 8)]
)
def test_target_cells_rejects_out_of_range(args):
    with pytest.raises(ValueError):
        board.target_cells(*args)


def test_cell_labels():
    assert board.cell_label(0) == "JAN"
    assert board.cell_label(11) == "DEC"
    assert board.cell_label(12) == "1"
    assert board.cell_label(42) == "31"
    assert board.cell_label(45) == "MON"
    assert board.cell_label(53) == "SUN"
    assert [board.cell_label(c) for c in (43, 44, 48, 49)] == ["", "", "", ""]
