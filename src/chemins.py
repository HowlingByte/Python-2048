"""
chemins.py
    Chemins des fichiers du jeu, valables quel que soit le dossier de lancement.
"""

from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent

ASSETS = RACINE / "assets"
AUDIO = ASSETS / "audio"
CASES = ASSETS / "cases"
ICONE = ASSETS / "images" / "2048.ico"
LOGO = ASSETS / "images" / "2048_logo.png"

RECORD = RACINE / "record.txt"
