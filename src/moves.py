"""
moves.py
    Tile movement functions.
    Author: Ahhj93
"""

def left(board: list) -> tuple[bool, bool]:
    """
    Move tiles left and merge equal neighbors, in place.

    Return (moved, merged). moved can be True even if no tile changed place,
    because shifting empty cells counts.
    """

    merged = False
    moved = False

    # Loop over each row
    for i in range(4):
        # Move tiles left
        for _ in range(3):
            for j in range(3, 0, -1):
                if board[i][j - 1] == 0:
                    board[i][j - 1] = board[i][j]
                    board[i][j] = 0
                    moved = True

        # Merge tiles
        for j in range(0, 3):
            if board[i][j] == board[i][j + 1] and board[i][j] != 0:
                board[i][j] = (board[i][j]) * 2
                board[i][j + 1] = 0
                merged = True

        # Move tiles left
        for _ in range(3):
            for j in range(3, 0, -1):
                if board[i][j - 1] == 0:
                    board[i][j - 1] = board[i][j]
                    board[i][j] = 0
                    moved = True

    # Return whether tiles moved and merged
    return moved, merged


def up(board: list) -> tuple[bool, bool]:
    """
    Move tiles up and merge equal neighbors, in place.

    Return (moved, merged). moved can be True even if no tile changed place,
    because shifting empty cells counts.
    """

    moved = False
    merged = False

    # Loop over each column
    for j in range(4):
        # Move tiles up
        for _ in range(3):
            for i in range(3, 0, -1):
                if board[i - 1][j] == 0:
                    board[i - 1][j] = board[i][j]
                    board[i][j] = 0
                    moved = True

        # Merge tiles
        for i in range(0, 3):
            if board[i][j] == board[i + 1][j] and board[i][j] != 0:
                board[i][j] = (board[i][j]) * 2
                board[i + 1][j] = 0
                merged = True

        # Move tiles up
        for _ in range(3):
            for i in range(3, 0, -1):
                if board[i - 1][j] == 0:
                    board[i - 1][j] = board[i][j]
                    board[i][j] = 0
                    moved = True

    # Return whether tiles moved and merged
    return moved, merged


def right(board: list) -> tuple[bool, bool]:
    """
    Move tiles right and merge equal neighbors, in place.

    Return (moved, merged). moved can be True even if no tile changed place,
    because shifting empty cells counts.
    """

    moved = False
    merged = False

    # Loop over each row
    for i in range(4):
        # Move tiles right
        for _ in range(3):
            for j in range(0, 3):
                if board[i][j + 1] == 0:
                    board[i][j + 1] = board[i][j]
                    board[i][j] = 0
                    moved = True

        # Merge tiles
        for j in range(3, 0, -1):
            if board[i][j] == board[i][j - 1] and board[i][j] != 0:
                board[i][j] = (board[i][j]) * 2
                board[i][j - 1] = 0
                merged = True

        # Move tiles right
        for _ in range(3):
            for j in range(0, 3):
                if board[i][j + 1] == 0:
                    board[i][j + 1] = board[i][j]
                    board[i][j] = 0
                    moved = True

    # Return whether tiles moved and merged
    return moved, merged


def down(board: list) -> tuple[bool, bool]:
    """
    Move tiles down and merge equal neighbors, in place.

    Return (moved, merged). moved can be True even if no tile changed place,
    because shifting empty cells counts.
    """

    moved = False
    merged = False

    # Loop over each column
    for j in range(4):
        # Move tiles down
        for _ in range(3):
            for i in range(0, 3):
                if board[i + 1][j] == 0:
                    board[i + 1][j] = board[i][j]
                    board[i][j] = 0
                    moved = True

        # Merge tiles
        for i in range(3, 0, -1):
            if board[i][j] == board[i - 1][j] and board[i][j] != 0:
                board[i][j] = (board[i][j]) * 2
                board[i - 1][j] = 0
                merged = True

        # Move tiles right
        for _ in range(3):
            for i in range(0, 3):
                if board[i + 1][j] == 0:
                    board[i + 1][j] = board[i][j]
                    board[i][j] = 0
                    moved = True

    # Return whether tiles moved and merged
    return moved, merged
