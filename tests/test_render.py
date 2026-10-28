import pytest
from matplotlib.figure import Figure

from a_puzzle_a_day import solve
from a_puzzle_a_day.render import PIECE_COLORS, _piece_path, draw_board, draw_solution


def test_one_color_per_piece():
    assert len(PIECE_COLORS) == len(set(PIECE_COLORS)) == 9


@pytest.mark.parametrize(
    "point, inside",
    [
        ((0.5, 0.5), True),  # cell centre
        ((0.95, 0.5), True),  # bridge towards the right neighbour of the same piece
        ((0.5, 0.95), True),  # bridge towards the neighbour below
        ((0.85, 0.85), True),  # inside the concave corner
        ((0.95, 0.95), False),  # gap at the concave corner
        ((0.02, 0.5), False),  # gap along the outer edge
        ((1.5, 1.5), False),  # cell that is not part of the piece
    ],
)
def test_piece_path_keeps_a_gap_around_the_piece(point, inside):
    path = _piece_path([(0, 0), (0, 1), (1, 0)], gap=0.1)  # (row, col); x = col, y = row
    assert path.contains_point(point) is inside


def test_draw_board_labels_every_printed_cell():
    ax = Figure().add_subplot()
    draw_board(ax)
    labels = [text.get_text() for text in ax.texts]
    assert len(labels) == 12 + 31 + 7
    assert {"JAN", "31", "SUN"} <= set(labels)


def test_draw_solution_labels_only_uncovered_cells():
    ax = Figure().add_subplot()
    draw_solution(ax, solve(10, 28, 3, first_only=True)[0], "title", piece_numbers=True)
    labels = sorted(text.get_text() for text in ax.texts)
    assert labels == sorted(["OCT", "28", "WED", *map(str, range(1, 10))])
    assert ax.get_title() == "title"
