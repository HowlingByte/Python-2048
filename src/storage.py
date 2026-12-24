"""
storage.py
    Load and save the game in progress, the settings and the statistics.
    Author: Bryan-Sowanna Ing
"""

import json
from dataclasses import asdict
from pathlib import Path

from game import Game
from paths import GAME_FILE, SETTINGS_FILE, STATS_FILE
from stats import Stats


def write_json(file: Path, data: dict) -> None:
    """
    Write the data to the file, creating its folder if needed.

    The previous file is replaced at the end only, so it stays valid if the game
    stops in the middle.
    """
    temporary_file = file.with_suffix(".tmp")
    try:
        file.parent.mkdir(parents=True, exist_ok=True)
        temporary_file.write_text(json.dumps(data), encoding="utf-8")
        temporary_file.replace(file)
    except OSError as error:  # For example, a full disk: keep playing
        print(f"{file.name} not saved: {error}")


def load_game() -> Game:
    """Return the saved game, or a new one if it is missing or invalid."""
    try:
        return Game.from_dict(json.loads(GAME_FILE.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError):
        return Game()


def save_game(game: Game) -> None:
    """Save the game in progress."""
    write_json(GAME_FILE, game.to_dict())


def load_sound() -> bool:
    """Return whether the player wants the sound, which is the default."""
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        return data["sound"] is not False
    except (OSError, ValueError, KeyError, TypeError):
        return True


def save_sound(enabled: bool) -> None:
    """Save whether the player wants the sound."""
    write_json(SETTINGS_FILE, {"sound": enabled})


def load_stats() -> Stats:
    """Return the saved statistics, or empty ones if they are missing or invalid."""
    try:
        return Stats.from_dict(json.loads(STATS_FILE.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError):
        return Stats()


def save_stats(stats: Stats) -> None:
    """Save the statistics."""
    write_json(STATS_FILE, asdict(stats))
