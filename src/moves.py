"""
moves.py
    Tile movement functions.
    Author: Bryan-Sowanna Ing
"""

from dataclasses import dataclass, field
from typing import NamedTuple

SIZE = 4

ROWS = [[(row, col) for col in range(SIZE)] for row in range(SIZE)]
COLUMNS = [[(row, col) for row in range(SIZE)] for col in range(SIZE)]


class Slide(NamedTuple):
    """Path of a tile during a move, with its value before any merge."""

    start: tuple[int, int]
    end: tuple[int, int]
    value: int


@dataclass
class Move:
    """What happened to the tiles during a move."""

    slides: list[Slide] = field(default_factory=list)
    merged_cells: list[tuple[int, int]] = field(default_factory=list)
    new_cell: tuple[int, int] | None = None  # Tile added after the move

    @property
    def moved(self) -> bool:
        """Whether the board changed."""
        return any(slide.start != slide.end for slide in self.slides)


def _slide_line(board: list[list[int]], cells, move: Move) -> None:
    """Slide the tiles to the first cells and merge equal neighbors once, in place."""
    values = []
    for start in cells:
        value = board[start[0]][start[1]]
        if value == 0:
            continue
        last_cell = cells[len(values) - 1]
        if values and values[-1] == value and last_cell not in move.merged_cells:
            values[-1] += value
            move.merged_cells.append(last_cell)
        else:
            values.append(value)
        move.slides.append(Slide(start, cells[len(values) - 1], value))

    values += [0] * (len(cells) - len(values))
    for (row, col), value in zip(cells, values):
        board[row][col] = value


def _move(board: list[list[int]], lines) -> Move:
    """Slide each line of (row, col) cells, in place."""
    move = Move()
    for cells in lines:
        _slide_line(board, cells, move)
    return move


def left(board: list[list[int]]) -> Move:
    """Move the tiles left, in place."""
    return _move(board, ROWS)


def right(board: list[list[int]]) -> Move:
    """Move the tiles right, in place."""
    return _move(board, [cells[::-1] for cells in ROWS])


def up(board: list[list[int]]) -> Move:
    """Move the tiles up, in place."""
    return _move(board, COLUMNS)


def down(board: list[list[int]]) -> Move:
    """Move the tiles down, in place."""
    return _move(board, [cells[::-1] for cells in COLUMNS])


DIRECTIONS = {"left": left, "right": right, "up": up, "down": down}


def swipe_direction(x: float, y: float, min_distance: float) -> str | None:
    """Return the direction of a swipe that ends at x, y from its start, if clear."""
    if max(abs(x), abs(y)) < min_distance:
        return None
    if abs(x) > abs(y):
        return "right" if x > 0 else "left"
    return "down" if y > 0 else "up"
