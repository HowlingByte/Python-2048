"""
high_score.py
    Load and save the high score.
    Author: Bryan-Sowanna Ing
"""

import json

from paths import HIGH_SCORE_FILE
from storage import write_json


def load() -> int:
    """Return the saved high score, or 0 if the file is missing or invalid."""
    try:
        data = json.loads(HIGH_SCORE_FILE.read_text(encoding="utf-8"))
        return int(data["high_score"])
    except (FileNotFoundError, ValueError, KeyError, TypeError):
        return 0


def save(score: int) -> None:
    """Save the high score."""
    write_json(HIGH_SCORE_FILE, {"high_score": score})
