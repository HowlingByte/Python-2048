"""Start the real main.py and play a few moves, without Discord."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Runs in another process, on a copy of the game
SCRIPT = """
import os, sys, tkinter, tkinter.messagebox, types, runpy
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

dialogs = []
def answer_yes(title, message, **kwargs):
    dialogs.append(title)
    return True

def play(window, n=0):
    ui = sys._getframe(1).f_locals["self"]
    press = lambda key: ui.on_key_release(types.SimpleNamespace(keycode=key))
    for key in (65, 37, 38, 39, 40):  # 65 (A) is not a game key
        press(key)
    assert 0 < ui.game.move_count <= 4
    assert not ui.discord.connected

    # The win is announced once, and the game continues
    ui.game.board = [[1024, 1024, 0, 0]] + [[0] * 4 for _ in range(3)]
    press(37)
    press(39)
    assert dialogs == ["Gagné", "Continuer"]
    assert ui.game.largest_tile == 2048

    # The loss is announced right after the last move, then a new game starts
    ui.game.board = [
        [4, 8, 16, 0], [32, 64, 128, 256], [4, 8, 16, 32], [64, 128, 256, 512]
    ]
    press(39)
    assert dialogs[2:] == ["Perdu"]
    assert ui.game.move_count == 0 and ui.playing

    ui.sound_enabled.set(False)
    ui.toggle_sound()
    ui.play_sound("move.mp3")
    ui.on_focus_out(None)
    ui.on_focus_in(None)

    window.after(2200, window.quit)
    window.tk.mainloop(n)
    assert ui.timer_text.get().strip() != "Timer : 00:00"
    print("GAME OK", flush=True)
    os._exit(0)

pypresence.Presence = FakeDiscord
window_size.choose_tile_size = lambda: 100
tkinter.messagebox.showinfo = tkinter.messagebox.askyesno = answer_yes
tkinter.Misc.report_callback_exception = tk_error
tkinter.Misc.mainloop = play
runpy.run_path(os.path.join(SRC, "main.py"), run_name="__main__")
"""


@pytest.mark.skipif(sys.platform != "win32", reason="The game uses an .ico icon")
@pytest.mark.parametrize("case", ["missing", "closed_mid_game"])
def test_window(tmp_path, monkeypatch, case):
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
