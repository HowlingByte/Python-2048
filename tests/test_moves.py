"""
test_moves.py
    Tests for the move and merge rules.
    Author: Bryan-Sowanna Ing
"""

import copy

import pytest

import moves

# Starting row, expected result when moving left, whether tiles merge
CASES = [
    ([0, 0, 0, 2], [2, 0, 0, 0], False),
    ([2, 0, 4, 0], [2, 4, 0, 0], False),
    ([2, 2, 0, 0], [4, 0, 0, 0], True),
    ([2, 0, 0, 2], [4, 0, 0, 0], True),
    ([2, 2, 2, 0], [4, 2, 0, 0], True),
    ([2, 2, 2, 2], [4, 4, 0, 0], True),
    ([4, 2, 2, 0], [4, 4, 0, 0], True),
    ([1024, 1024, 0, 0], [2048, 0, 0, 0], True),
    ([2, 4, 8, 16], [2, 4, 8, 16], False),
]


def transpose(board):
    """Swap rows and columns."""
    return [list(row) for row in zip(*board)]


def orient(row, direction):
    """Build a board from the row, oriented for the tested direction."""
    if direction in ("right", "down"):
        row = row[::-1]
    board = [list(row) for _ in range(4)]
    return transpose(board) if direction in ("up", "down") else board


@pytest.mark.parametrize("direction", ["left", "right", "up", "down"])
@pytest.mark.parametrize("start, expected, expected_merge", CASES)
def test_move(direction, start, expected, expected_merge):
    """Every direction follows the same rules."""
    board = orient(start, direction)
    move = getattr(moves, direction)(board)
    assert board == orient(expected, direction)
    assert move.moved is (start != expected)
    assert bool(move.merged_cells) is expected_merge


@pytest.mark.parametrize("direction", ["left", "right", "up", "down"])
def test_blocked_board(direction):
    """A full board with no possible merge does not change."""
    board = [[2, 4, 2, 4], [4, 2, 4, 2], [2, 4, 2, 4], [4, 2, 4, 2]]
    before = copy.deepcopy(board)
    assert not getattr(moves, direction)(board).moved
    assert board == before


@pytest.mark.parametrize(
    "x, y, expected",
    [
        (50, 10, "right"),
        (-50, 10, "left"),
        (10, 50, "down"),
        (10, -50, "up"),
        (30, 0, "right"),
        (29, -29, None),  # Too short, for example a click
        (0, 0, None),
    ],
)
def test_swipe_direction(x, y, expected):
    """A swipe goes in its main direction, if it is long enough."""
    assert moves.swipe_direction(x, y, min_distance=30) == expected


def test_slides():
    """A move tells where each tile comes from and where it goes."""
    board = [[0, 2, 2, 4]] + [[0] * 4 for _ in range(3)]
    move = moves.left(board)
    assert move.slides == [
        ((0, 1), (0, 0), 2),
        ((0, 2), (0, 0), 2),
        ((0, 3), (0, 1), 4),
    ]
    assert move.merged_cells == [(0, 0)]
