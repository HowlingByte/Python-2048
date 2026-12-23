"""
test_paths.py
    Tests for the folder of the player data.
    Author: Bryan-Sowanna Ing
"""

from pathlib import Path

import pytest

import paths
from game import TILE_VALUES

HOME = Path("home")


def test_tile_images():
    """Every tile that fits on the board has an image, as well as the empty cell."""
    assert TILE_VALUES[-1] == 131072
    for value in [0, *TILE_VALUES]:
        assert (paths.TILES / f"{value}.png").is_file()


@pytest.mark.parametrize(
    "platform, variable, default",
    [
        ("win32", "LOCALAPPDATA", HOME / "AppData" / "Local"),
        ("darwin", None, HOME / "Library" / "Application Support"),
        ("linux", "XDG_DATA_HOME", HOME / ".local" / "share"),
    ],
)
def test_user_data_folder(monkeypatch, platform, variable, default):
    """Each system has its own folder, which an environment variable can change."""
    monkeypatch.setattr(paths.sys, "platform", platform)
    monkeypatch.setattr(paths.Path, "home", lambda: HOME)
    if variable:
        monkeypatch.delenv(variable, raising=False)
    assert paths.user_data_folder() == default / "Python-2048"
    if variable:
        monkeypatch.setenv(variable, "custom")
        assert paths.user_data_folder() == Path("custom") / "Python-2048"
