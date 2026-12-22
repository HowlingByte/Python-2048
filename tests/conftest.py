"""
conftest.py
    Make the game modules importable from the tests.
    Author: Bryan-Sowanna Ing
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
