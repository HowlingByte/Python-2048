"""Start the real main.py and play a few moves, without Discord."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Runs in another process, on a copy of the game
SCRIPT = """
import os, sys, tkinter, types, runpy
CASE, SRC = sys.argv[1:]
sys.path.insert(0, SRC)
import pypresence, window_size
from pypresence.exceptions import DiscordNotFound, PipeClosed

class FakeDiscord:
    def __init__(self, *args, **kwargs): pass
    def connect(self):
        if CASE == "missing":
            raise DiscordNotFound
    def update(self, **kwargs):
        raise PipeClosed

def tk_error(self, *args):
    sys.excepthook(*args)
    sys.stderr.flush()
    os._exit(1)

def play(window, n=0):
    game = sys._getframe(1).f_globals
    for key in (37, 38, 39, 40):
        game["on_key_release"](types.SimpleNamespace(keycode=key))
    assert game["MOVE_COUNT"] > 0
    assert game["RPC_MODULE"] is False
    # The timer shows the value from the previous tick, so wait for two ticks
    window.after(3000, window.quit)
    window.tk.mainloop(n)
    assert game["timer"].get().strip() != "Timer : 00:00"
    print("GAME OK", flush=True)
    os._exit(0)

pypresence.Presence = FakeDiscord
window_size.choose_tile_size = lambda: 100
tkinter.Misc.report_callback_exception = tk_error
tkinter.Misc.mainloop = play
runpy.run_path(os.path.join(SRC, "main.py"), run_name="__main__")
"""


@pytest.mark.skipif(sys.platform != "win32", reason="The game uses an .ico icon")
@pytest.mark.parametrize("case", ["missing", "closed_mid_game"])
def test_game(tmp_path, monkeypatch, case):
    """The game starts and runs when Discord is missing or closes."""
    game_copy = tmp_path / "copy"
    for folder in ("src", "assets"):
        shutil.copytree(ROOT / folder, game_copy / folder)
    # No record.txt: the game must create it

    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
    result = subprocess.run(
        [sys.executable, "-c", SCRIPT, case, str(game_copy / "src")],
        cwd=tmp_path,  # The game must work from another folder
        capture_output=True,
        encoding="utf-8",
        timeout=45,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "GAME OK" in result.stdout
    assert int((game_copy / "record.txt").read_text(encoding="utf-8")) > 0
