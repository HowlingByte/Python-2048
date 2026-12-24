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
FOUR_PROBABILITY = 0.1  # Chance that a new tile is a 4 instead of a 2
# Powers of 2, up to the largest tile that fits on the board: 131072
TILE_VALUES = [2**power for power in range(1, moves.SIZE**2 + 2)]


class Game:
    """A 2048 game in progress."""

    def __init__(self):
        self.restart()

    def restart(self) -> None:
        """Start a new game with two tiles."""
        self.board = [[0] * moves.SIZE for _ in range(moves.SIZE)]
        self.score = 0  # Sum of the tiles created by merges
        self.move_count = 0
        self.start_time = int(time.time())
        self.win_announced = False
        self.paused_at = None  # Time when the timer was stopped
        self.previous = None  # State before the last move, for undo()
        self.add_tile()
        self.add_tile()

    def add_tile(self) -> tuple[int, int]:
        """
        Add a 2 or a 4 tile on a random empty cell and return its position.

        The board must not be full.
        """
        empty_cells = [
            (row, col)
            for row, values in enumerate(self.board)
            for col, value in enumerate(values)
            if value == 0
        ]
        row, col = random.choice(empty_cells)
        self.board[row][col] = 4 if random.random() < FOUR_PROBABILITY else 2
        return row, col

    def play(self, direction: str) -> moves.Move:
        """Play a move ("left", "right", "up" or "down")."""
        previous = (
            copy.deepcopy(self.board), self.score, self.move_count, self.win_announced
        )
        largest_tile = self.largest_tile
        move = moves.DIRECTIONS[direction](self.board)
        if move.moved:
            self.previous = previous
            self.score += sum(self.board[row][col] for row, col in move.merged_cells)
            move.new_cell = self.add_tile()
            self.move_count += 1
        if self.largest_tile > largest_tile:
            self.win_announced = False  # After 2048, each larger tile is a new win
        return move

    def undo(self) -> bool:
        """
        Take back the last move and return whether there was one.

        Only one move can be taken back, until the next one is played.
        """
        if self.previous is None:
            return False
        self.board, self.score, self.move_count, self.win_announced = self.previous
        self.previous = None
        return True

    def pause(self) -> None:
        """Stop the timer."""
        if self.paused_at is None:
            self.paused_at = int(time.time())

    def resume(self) -> None:
        """Start the timer again, without counting the pause."""
        if self.paused_at is not None:
            self.start_time += int(time.time()) - self.paused_at
            self.paused_at = None

    def to_dict(self) -> dict:
        """Return the data to save in order to resume the game later."""
        return {
            "board": self.board,
            "score": self.score,
            "move_count": self.move_count,
            "elapsed_seconds": self.elapsed_seconds,
            "win_announced": self.win_announced,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Game":
        """
        Return the game with the given data, made by to_dict().

        Raise a ValueError, a KeyError or a TypeError if the data is invalid.
        """
        board = data["board"]
        numbers = [data[key] for key in ("score", "move_count", "elapsed_seconds")]
        tiles = [value for row in board for value in row]
        if [len(row) for row in board] != [moves.SIZE] * moves.SIZE:
            raise ValueError("Wrong board size")
        if any(type(value) is not int for value in tiles + numbers):
            raise TypeError("Whole numbers expected")
        if not set(tiles) <= {0, *TILE_VALUES} or min(numbers) < 0:
            raise ValueError("Impossible value")

        game = cls()
        game.board = board
        game.score, game.move_count, elapsed_seconds = numbers
        game.start_time -= elapsed_seconds  # The time away does not count
        game.win_announced = data["win_announced"] is True
        return game

    @property
    def largest_tile(self) -> int:
        """Highest value on the board."""
        return max(map(max, self.board))

    @property
    def elapsed_seconds(self) -> int:
        """Time since the start of the game, without the pauses."""
        now = int(time.time()) if self.paused_at is None else self.paused_at
        # Not negative, even if the clock of the computer was set back
        return max(0, now - self.start_time)

    def is_won(self) -> bool:
        """Return whether the winning tile was reached."""
        return self.largest_tile >= WINNING_TILE

    def is_lost(self) -> bool:
        """Return whether no move can change the board."""
        return not any(
            move(copy.deepcopy(self.board)).moved for move in moves.DIRECTIONS.values()
        )
