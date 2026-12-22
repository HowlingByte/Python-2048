"""
paths.py
    Paths to the game files, valid from any working directory.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ASSETS = ROOT / "assets"
AUDIO = ASSETS / "audio"
TILES = ASSETS / "tiles"
ICON = ASSETS / "images" / "2048.ico"
LOGO = ASSETS / "images" / "2048_logo.png"

HIGH_SCORE_FILE = ROOT / "record.txt"
