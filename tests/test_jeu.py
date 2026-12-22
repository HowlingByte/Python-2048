"""Lance le vrai main.py et joue quelques coups, sans Discord."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent

# Exécuté dans un autre processus, sur une copie du jeu
SCRIPT = """
import os, sys, tkinter, types, runpy
CAS, SRC = sys.argv[1:]
sys.path.insert(0, SRC)
import pypresence, taille_fenetre
from pypresence.exceptions import DiscordNotFound, PipeClosed

class FauxDiscord:
    def __init__(self, *args, **kwargs): pass
    def connect(self):
        if CAS == "absent":
            raise DiscordNotFound
    def update(self, **kwargs):
        raise PipeClosed

def erreur_tk(self, *args):
    sys.excepthook(*args)
    sys.stderr.flush()
    os._exit(1)

def jouer(fenetre, n=0):
    jeu = sys._getframe(1).f_globals
    for touche in (37, 38, 39, 40):
        jeu["appuyer"](types.SimpleNamespace(keycode=touche))
    assert jeu["NB_DEPLACEMENT"] > 0
    assert jeu["RPC_MODULE"] is False
    # Le timer affiche la valeur du tour précédent : il faut deux tours
    fenetre.after(3000, fenetre.quit)
    fenetre.tk.mainloop(n)
    assert jeu["timer"].get().strip() != "Timer : 00:00"
    print("PARTIE OK", flush=True)
    os._exit(0)

pypresence.Presence = FauxDiscord
taille_fenetre.taille_fenetre = lambda: 100
tkinter.Misc.report_callback_exception = erreur_tk
tkinter.Misc.mainloop = jouer
runpy.run_path(os.path.join(SRC, "main.py"), run_name="__main__")
"""


@pytest.mark.skipif(sys.platform != "win32", reason="Le jeu utilise une icône .ico")
@pytest.mark.parametrize("cas", ["absent", "ferme_en_cours"])
def test_partie(tmp_path, monkeypatch, cas):
    """Le jeu démarre et tourne si Discord est absent ou se ferme."""
    copie = tmp_path / "copie"
    for dossier in ("src", "assets"):
        shutil.copytree(RACINE / dossier, copie / dossier)
    # Pas de record.txt : le jeu doit le créer

    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
    resultat = subprocess.run(
        [sys.executable, "-c", SCRIPT, cas, str(copie / "src")],
        cwd=tmp_path,  # Le jeu doit marcher depuis un autre dossier
        capture_output=True,
        encoding="utf-8",
        timeout=45,
        check=False,
    )
    assert resultat.returncode == 0, resultat.stdout + resultat.stderr
    assert "PARTIE OK" in resultat.stdout
    assert int((copie / "record.txt").read_text(encoding="utf-8")) > 0
