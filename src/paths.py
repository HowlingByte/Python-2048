"""
paths.py
    Paths to the game files and the player data, valid from any working directory.
    Author: Bryan-Sowanna Ing
"""

import os
import sys
from pathlib import Path

# In an executable, PyInstaller extracts the files to the folder in sys._MEIPASS
ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))

ASSETS = ROOT / "assets"
AUDIO = ASSETS / "audio"
TILES = ASSETS / "tiles"
ICON = ASSETS / "images" / "2048.ico"
LOGO = ASSETS / "images" / "2048_logo.png"


def user_data_folder() -> Path:
    """Return the folder for the player data, outside the game folder."""
    home = Path.home()
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or home / "AppData" / "Local"
    elif sys.platform == "darwin":
        base = home / "Library" / "Application Support"
    else:
        base = os.environ.get("XDG_DATA_HOME") or home / ".local" / "share"
    return Path(base) / "Python-2048"


HIGH_SCORE_FILE = user_data_folder() / "high_score.json"
GAME_FILE = user_data_folder() / "game.json"
SETTINGS_FILE = user_data_folder() / "settings.json"
STATS_FILE = user_data_folder() / "stats.json"
