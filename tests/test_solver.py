import datetime as dt

import pytest

from a_puzzle_a_day import Solution, Solver, board, is_valid_solution, solve
from a_puzzle_a_day.pieces import PIECE_COUNT

# Solutions produced by the previous implementation (old play.py test data).
KNOWN_11_28_7 = [
    Solution((7, 0, 0, 6, 1, 2, 1, 4, 0), (10, 2, 16, 0, 14, 19, 19, 9, 1)),
    Solution((3, 0, 0, 6, 1, 4, 1, 2, 0), (10, 2, 16, 0, 14, 9, 19, 24, 1)),
    Solution((0, 0, 1, 1, 0, 2, 4, 6, 4), (15, 2, 21, 18, 0, 10, 6, 29, 9)),
]


def test_all_solutions_contains_known_ones():
    solutions = solve(11, 28, 7)
    assert set(KNOWN_11_28_7) <= set(solutions)


def test_all_solutions_are_valid_and_distinct():
    solutions = solve(9, 9, 2)
    assert len(solutions) == 57  # count found by the previous implementation
    assert len(set(solutions)) == len(solutions)
    assert all(is_valid_solution(s, 9, 9, 2) for s in solutions)


def test_first_only_returns_one_valid_solution():
    solutions = solve(10, 10, 6, first_only=True)
    assert len(solutions) == 1
    assert is_valid_solution(solutions[0], 10, 10, 6)


def test_every_day_of_a_year_is_solvable():
    day = dt.date(2024, 1, 1)  # leap year
    while day.year == 2024:
        date = (day.month, day.day, day.isoweekday())
        solutions = solve(*date, first_only=True)
        assert solutions and is_valid_solution(solutions[0], *date), day
        day += dt.timedelta(days=1)


def test_is_valid_solution_rejects_bad_input():
    good = KNOWN_11_28_7[0]
    assert not is_valid_solution(good, 11, 28, 6)  # wrong weekday -> overlap/gap
    assert not is_valid_solution(Solution(good.rotations[:-1], good.moves[:-1]), 11, 28, 7)
    assert not is_valid_solution(Solution(good.rotations, (999,) * 9), 11, 28, 7)


def test_solution_dict_round_trip():
    s = KNOWN_11_28_7[0]
    assert s.to_dict() == {"r": list(s.rotations), "m": list(s.moves)}
    assert Solution.from_dict(s.to_dict()) == s


def test_solver_rejects_wrong_number_of_free_cells():
    with pytest.raises(ValueError):
        Solver(0)


@pytest.mark.parametrize("bit", [board.CELL_COUNT, board.CELL_COUNT + PIECE_COUNT])
def test_solver_cannot_cover_out_of_board_bits(bit):
    blocked = board.target_mask(10, 10, 6)
    assert Solver(blocked | (1 << bit)).solve(first_only=True) == []
