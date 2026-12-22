"""
high_score.py
    Load and save the high score.
"""

from paths import HIGH_SCORE_FILE


def load() -> int:
    """Return the saved high score, or 0 if the file is missing or invalid."""
    try:
        return int(HIGH_SCORE_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        return 0


def save(score: int) -> None:
    """Save the high score."""
    HIGH_SCORE_FILE.write_text(str(score), encoding="utf-8")
