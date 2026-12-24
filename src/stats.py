"""
stats.py
    Statistics of the finished games.
    Author: Bryan-Sowanna Ing
"""

from dataclasses import dataclass, fields

from game import Game


@dataclass
class Stats:
    """Statistics of the games that were won, lost or abandoned."""

    games: int = 0
    wins: int = 0
    streak: int = 0  # Games won in a row, up to the last one
    best_streak: int = 0
    largest_tile: int = 0
    total_seconds: int = 0

    @classmethod
    def from_dict(cls, data: dict) -> "Stats":
        """Return saved statistics. Raise an exception if the data is invalid."""
        values = {field.name: data[field.name] for field in fields(cls)}
        if any(type(value) is not int or value < 0 for value in values.values()):
            raise ValueError("Positive whole numbers expected")
        return cls(**values)

    def add_game(self, game: Game) -> None:
        """Add a finished game."""
        self.games += 1
        if game.is_won():
            self.wins += 1
            self.streak += 1
        else:
            self.streak = 0
        self.best_streak = max(self.best_streak, self.streak)
        self.largest_tile = max(self.largest_tile, game.largest_tile)
        self.total_seconds += game.elapsed_seconds

    @property
    def win_percentage(self) -> int:
        """Part of the games that were won, from 0 to 100."""
        return round(100 * self.wins / self.games) if self.games else 0

    @property
    def average_seconds(self) -> int:
        """Average time of a game."""
        return round(self.total_seconds / self.games) if self.games else 0
