"""
test_stats.py
    Tests for the statistics.
    Author: Bryan-Sowanna Ing
"""

from dataclasses import asdict

import pytest

from game import Game
from stats import Stats


def finished_game(largest_tile, seconds):
    """Return a game with the given largest tile and time."""
    game = Game()
    game.board[0][0] = largest_tile
    game.start_time -= seconds
    game.pause()
    return game


def test_no_games():
    """Everything is 0 before the first game."""
    stats = Stats()
    assert (stats.games, stats.win_percentage, stats.average_seconds) == (0, 0, 0)


def test_add_games():
    """Each game changes the totals, the records and the winning streak."""
    stats = Stats()
    for largest_tile, seconds, streak in [
        (2048, 100, 1), (4096, 200, 2), (512, 60, 0), (2048, 40, 1)
    ]:
        stats.add_game(finished_game(largest_tile, seconds))
        assert stats.streak == streak
    assert asdict(stats) == {
        "games": 4,
        "wins": 3,
        "streak": 1,
        "best_streak": 2,
        "largest_tile": 4096,
        "total_seconds": 400,
    }
    assert (stats.win_percentage, stats.average_seconds) == (75, 100)


@pytest.mark.parametrize("change", [{"games": -1}, {"wins": "3"}, {"streak": 1.5}])
def test_invalid_data(change):
    """Impossible values are refused."""
    with pytest.raises(ValueError):
        Stats.from_dict({**asdict(Stats()), **change})
