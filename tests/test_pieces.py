import numpy as np
import pytest

from a_puzzle_a_day import board, pieces


def test_piece_sizes_fill_board_minus_three_cells():
    total = sum(pieces.piece_size(p) for p in range(pieces.PIECE_COUNT))
    assert total == board.CELL_COUNT - 3


def test_orient_keeps_cell_count():
    for shape in pieces.PIECES:
        for rotation in range(pieces.ORIENTATION_COUNT):
            assert pieces.orient(shape, rotation).sum() == shape.sum()


def test_orient_semantics():
    shape = pieces.PIECES[8]
    assert np.array_equal(pieces.orient(shape, 1), np.rot90(shape))
    assert np.array_equal(pieces.orient(shape, 5), np.rot90(np.fliplr(shape)))


def test_orient_rejects_invalid_rotation():
    with pytest.raises(ValueError):
        pieces.orient(pieces.PIECES[0], 8)


def test_move_index_layout():
    # piece 9 (index 8) is 3 rows x 2 cols -> 5 x positions, 7 y positions
    assert pieces.move_count(8, 0) == 5 * 7
    grid = pieces.place(8, 0, 6)  # y=1, x=1
    assert grid[1, 1] == 1 and grid[0].sum() == 0 and grid[:, 0].sum() == 0


def test_place_rejects_invalid_move():
    with pytest.raises(ValueError):
        pieces.place(0, 0, pieces.move_count(0, 0))


def test_placements_are_unique_and_on_board():
    for piece in range(pieces.PIECE_COUNT):
        placements = pieces.placements(piece)
        masks = [p.mask for p in placements]
        assert len(masks) == len(set(masks))
        for p in placements:
            assert p.mask & ~board.FULL_MASK == 0
            assert bin(p.mask).count("1") == pieces.piece_size(piece)


def test_placement_masks_match_grid_positions():
    for piece in range(pieces.PIECE_COUNT):
        for p in pieces.placements(piece):
            grid = pieces.place(piece, p.rotation, p.move)
            assert p.mask == pieces.grid_to_mask(grid)
