"""
moves.py
    Tile movement functions.
    Author: Bryan-Sowanna Ing
"""

SIZE = 4

ROWS = [[(row, col) for col in range(SIZE)] for row in range(SIZE)]
COLUMNS = [[(row, col) for row in range(SIZE)] for col in range(SIZE)]


def _slide(line: list[int]) -> tuple[list[int], bool]:
    """Slide the tiles to the start of the line and merge equal neighbors once."""
    tiles = [value for value in line if value]
    result = []
    merged = False
    while tiles:
        value = tiles.pop(0)
        if tiles and tiles[0] == value:
            value += tiles.pop(0)
            merged = True
        result.append(value)
    return result + [0] * (len(line) - len(result)), merged


def _move(board: list[list[int]], lines) -> tuple[bool, bool]:
    """Slide each line of (row, col) cells, in place, and return (moved, merged)."""
    moved = False
    merged = False
    for cells in lines:
        before = [board[row][col] for row, col in cells]
        after, line_merged = _slide(before)
        for (row, col), value in zip(cells, after):
            board[row][col] = value
        moved = moved or after != before
        merged = merged or line_merged
    return moved, merged


def left(board: list[list[int]]) -> tuple[bool, bool]:
    """Move tiles left, in place. Return whether the board changed and tiles merged."""
    return _move(board, ROWS)


def right(board: list[list[int]]) -> tuple[bool, bool]:
    """Move tiles right, in place. Return whether the board changed and tiles merged."""
    return _move(board, [cells[::-1] for cells in ROWS])


def up(board: list[list[int]]) -> tuple[bool, bool]:
    """Move tiles up, in place. Return whether the board changed and tiles merged."""
    return _move(board, COLUMNS)


def down(board: list[list[int]]) -> tuple[bool, bool]:
    """Move tiles down, in place. Return whether the board changed and tiles merged."""
    return _move(board, [cells[::-1] for cells in COLUMNS])


DIRECTIONS = {"left": left, "right": right, "up": up, "down": down}
