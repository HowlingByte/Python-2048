"""
game.py
    State and rules of a 2048 game, with no interface code.
    Author: Bryan-Sowanna Ing
"""

import copy
import random
import time

import moves

WINNING_TILE = 2048


class Game:
    """A 2048 game in progress."""

    def __init__(self):
        self.restart()

    def restart(self) -> None:
        """Start a new game with two tiles."""
        self.board = [[0] * moves.SIZE for _ in range(moves.SIZE)]
        self.move_count = 0
        self.start_time = int(time.time())
        self.win_announced = False
        self.add_tile()
        self.add_tile()

    def add_tile(self) -> None:
        """Add a 2 tile on a random empty cell. The board must not be full."""
        empty_cells = [
            (row, col)
            for row, values in enumerate(self.board)
            for col, value in enumerate(values)
            if value == 0
        ]
        row, col = random.choice(empty_cells)
        self.board[row][col] = 2

    def play(self, direction: str) -> tuple[bool, bool]:
        """
        Play a move ("left", "right", "up" or "down").

        Return whether the board changed and whether tiles merged.
        """
        moved, merged = moves.DIRECTIONS[direction](self.board)
        if moved:
            self.add_tile()
            self.move_count += 1
        return moved, merged

    @property
    def score(self) -> int:
        """Sum of all the tiles."""
        return sum(map(sum, self.board))

    @property
    def largest_tile(self) -> int:
        """Highest value on the board."""
        return max(map(max, self.board))

    @property
    def elapsed_seconds(self) -> int:
        """Time since the start of the game."""
        return int(time.time()) - self.start_time

    def is_won(self) -> bool:
        """Return whether the winning tile was reached."""
        return self.largest_tile >= WINNING_TILE

    def is_lost(self) -> bool:
        """Return whether no move can change the board."""
        return not any(
            move(copy.deepcopy(self.board))[0] for move in moves.DIRECTIONS.values()
        )
