"""
test_storage.py
    Tests for the saved game and settings.
    Author: Bryan-Sowanna Ing
"""

import json

import pytest

import storage
from game import Game
from stats import Stats

SAVED_GAME = {
    "board": [[2, 4, 0, 0], [0, 0, 0, 0], [0, 0, 131072, 0], [0, 0, 0, 0]],
    "score": 12,
    "move_count": 5,
    "elapsed_seconds": 65,
    "win_announced": True,
}


@pytest.fixture(name="folder", autouse=True)
def fixture_folder(tmp_path, monkeypatch):
    """A folder that does not exist yet, instead of the one of the player."""
    folder = tmp_path / "Python-2048"
    monkeypatch.setattr(storage, "GAME_FILE", folder / "game.json")
    monkeypatch.setattr(storage, "SETTINGS_FILE", folder / "settings.json")
    monkeypatch.setattr(storage, "STATS_FILE", folder / "stats.json")
    return folder


def write_game(folder, content):
    """Write the content of the saved game."""
    folder.mkdir()
    (folder / "game.json").write_text(content, encoding="utf-8")


def test_resume_game(monkeypatch):
    """A saved game is resumed as it was, without counting the time away."""
    monkeypatch.setattr("time.time", lambda: 1000)
    storage.save_game(Game.from_dict(SAVED_GAME))
    monkeypatch.setattr("time.time", lambda: 9000)
    game = storage.load_game()
    assert game.to_dict() == SAVED_GAME
    assert not game.undo()


def test_no_saved_game():
    """Without a saved game, a new one starts."""
    assert storage.load_game().move_count == 0


def test_stats():
    """The statistics are empty at first, then kept."""
    assert storage.load_stats() == Stats()
    stats = Stats(games=3, wins=2, streak=1, best_streak=1, largest_tile=2048)
    storage.save_stats(stats)
    assert storage.load_stats() == stats


@pytest.mark.parametrize(
    "change",
    [
        {"board": None},
        {"board": []},
        {"board": [2, 4, 8, 16]},
        {"board": [[2, 4, 0]] * 4},
        {"board": [[3, 0, 0, 0]] * 4},
        {"board": [[2.0, 0, 0, 0]] * 4},
        {"board": [["2", 0, 0, 0]] * 4},
        {"board": [[262144, 0, 0, 0]] * 4},  # There is no image for this tile
        {"score": -4},
        {"score": "12"},
        {"move_count": None},
        {"elapsed_seconds": 1.5},
    ],
)
def test_invalid_game(folder, change):
    """A new game starts if the saved one makes no sense."""
    write_game(folder, json.dumps({**SAVED_GAME, **change}))
    assert storage.load_game().move_count == 0


@pytest.mark.parametrize("content", ["", "abc", "128", "{}", "[]", "null"])
def test_unreadable_files(folder, content):
    """The game starts with default values if the files cannot be understood."""
    write_game(folder, content)
    (folder / "settings.json").write_text(content, encoding="utf-8")
    (folder / "stats.json").write_text(content, encoding="utf-8")
    assert storage.load_stats() == Stats()
    assert storage.load_game().move_count == 0
    assert storage.load_sound() is True


def test_sound():
    """The sound is on by default, then the choice of the player is kept."""
    assert storage.load_sound() is True
    for enabled in (False, True):
        storage.save_sound(enabled)
        assert storage.load_sound() is enabled


def test_failed_save(folder, capsys):
    """The game keeps running when it cannot save."""
    folder.write_text("A file where the folder should be", encoding="utf-8")
    storage.save_game(Game())
    assert "game.json not saved" in capsys.readouterr().out
