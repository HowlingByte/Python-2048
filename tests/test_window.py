"""
test_window.py
    Start the real main.py and play a few moves, without Discord.
    Author: Bryan-Sowanna Ing
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

# Runs in another process, on a copy of the game
SCRIPT = """
import os, sys, time, tkinter, tkinter.messagebox, types, runpy
CASE, SRC, USER_DATA = sys.argv[1:]
sys.path.insert(0, SRC)
import pathlib, paths
# Keep the player's real data out of the test
paths.HIGH_SCORE_FILE = pathlib.Path(USER_DATA, "high_score.json")
paths.GAME_FILE = pathlib.Path(USER_DATA, "game.json")
paths.SETTINGS_FILE = pathlib.Path(USER_DATA, "settings.json")
paths.STATS_FILE = pathlib.Path(USER_DATA, "stats.json")
import helpers, high_score, storage
import pypresence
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
def answer(title, message, **kwargs):
    if title == "Quit 2048":  # Someone closed the window during the test
        return False
    dialogs.append(title)
    return True

def play(window, n=0):
    ui = sys._getframe(1).f_locals["self"]
    assert ui.tile_size <= round(150 * helpers.display_scale(window))
    view = ui.board_view

    def press(key):
        ui.on_key_release(types.SimpleNamespace(keysym=key))
        view.finish()

    def wait_for(condition):
        end = time.time() + 5
        while not condition() and time.time() < end:
            window.update()
        assert condition()

    # The saved game is resumed. The player confirms before losing it
    assert ui.score_text.get().strip() == "Score: 12"
    assert ui.timer_text.get().strip().startswith("Time: 01:")
    assert len(view.find_withtag("tile")) == 3
    ui.ask_restart()
    assert dialogs == ["New game"] and ui.game.move_count == 0
    ui.ask_restart()  # There is nothing to lose yet
    stats = storage.load_stats()  # Only the first game counts: the other had no move
    assert (stats.games, stats.wins, stats.largest_tile) == (1, 1, 131072)
    ui.ask_reset_high_score()
    assert dialogs == ["New game", "Reset high score"]
    dialogs.clear()

    # The first start creates the high score file, and a reset is saved
    # even when the current game has no points
    assert high_score.HIGH_SCORE_FILE.exists()
    high_score.save(64)
    ui.high_score = 64
    ui.reset_high_score()
    assert ui.high_score == high_score.load() == 0

    for key in ("q", "4", "space"):  # Only the arrow keys play
        press(key)
    assert ui.game.move_count == 0
    for key in ("Left", "Up", "Right", "Down"):
        press(key)
    assert 0 < ui.game.move_count <= 4
    assert not ui.discord.connected

    # A move is animated: here, two tiles slide and merge
    ui.game.board = [[0, 2, 0, 2]] + [[0] * 4 for _ in range(3)]
    score = ui.game.score
    ui.on_key_release(types.SimpleNamespace(keysym="Left"))
    assert ui.game.score == score + 4
    assert ui.score_text.get().strip() == f"Score: {ui.game.score}"
    assert ui.points_label["text"] == "+4" and ui.points_label.job
    assert view.job
    assert len(view.find_withtag("tile")) == 2
    wait_for(lambda: not view.job)
    assert ui.game.board[0][0] == 4
    centers = {tuple(view.coords(item)) for item in view.find_withtag("tile")}
    assert len(centers) == 2 and view.center((0, 0)) in centers

    # Each move is saved, and the last one can be taken back
    ui.undo()
    assert ui.game.board[0] == [0, 2, 0, 2] and ui.game.score == score
    assert not ui.points_label.job and not ui.points_label.winfo_manager()
    assert ui.score_text.get().strip() == f"Score: {score}"
    assert len(view.find_withtag("tile")) == 2
    assert storage.load_game().board == ui.game.board

    # A key pressed during an animation is played at once
    count = ui.game.move_count
    ui.game.board = [[0, 2, 0, 0]] + [[0] * 4 for _ in range(3)]
    for key in ("Left", "Right"):
        ui.on_key_release(types.SimpleNamespace(keysym=key))
    assert ui.game.move_count == count + 2
    view.finish()

    # The mouse also plays, by swiping the board
    def swipe(x, y):
        window.update()
        view.event_generate("<ButtonPress-1>", x=100, y=100)
        view.event_generate("<ButtonRelease-1>", x=100 + x, y=100 + y)
        view.finish()

    ui.game.board = [[0, 2, 0, 0]] + [[0] * 4 for _ in range(3)]
    count = ui.game.move_count
    swipe(5, 5)
    assert ui.game.move_count == count
    swipe(ui.tile_size, 5)
    assert ui.game.move_count == count + 1 and ui.game.board[0][3] == 2

    # The points of a merge disappear after a moment
    ui.game.board = [[8, 8, 16, 16]] + [[0] * 4 for _ in range(3)]
    press("Left")
    assert ui.points_label["text"] == "+48"
    assert ui.points_label.winfo_manager()  # Before an update, which can last longer
    wait_for(lambda: not ui.points_label.winfo_manager())

    # The keys are ignored while the last move is animated
    # The win is announced once, and the game continues
    def click(label):
        window.update()  # Tk ignores clicks on buttons that are not shown yet
        screen.buttons[label].event_generate("<ButtonRelease-1>")

    screen = ui.overlay
    ui.game.board = [[1024, 1024, 0, 0]] + [[0] * 4 for _ in range(3)]
    count = ui.game.move_count
    ui.on_key_release(types.SimpleNamespace(keysym="Left"))
    ui.on_key_release(types.SimpleNamespace(keysym="Right"))
    assert ui.game.move_count == count + 1 and not screen.is_open()
    view.finish()
    assert screen.is_open() and screen.title == "You won!"
    assert list(screen.buttons) == ["Keep playing", "New game"]
    assert f"Moves: {count + 1}" in screen.details
    press("Right")
    assert ui.game.move_count == count + 1
    click("Keep playing")
    assert not screen.is_open() and ui.playing
    press("Right")
    assert ui.game.move_count == count + 2 and not screen.is_open()
    assert ui.game.largest_tile == 2048

    # Each larger tile is a new win
    ui.game.board = [[2048, 2048, 0, 0]] + [[0] * 4 for _ in range(3)]
    press("Left")
    assert screen.is_open() and screen.title == "4096!"
    click("Keep playing")
    assert not screen.is_open() and ui.playing

    # After a loss, the board stays visible and the timer stops
    # The new tile, a 2 or a 4, cannot merge with its neighbors
    lost_board = [
        [8, 4, 16, 0], [32, 64, 128, 256], [4, 8, 16, 32], [64, 128, 256, 512]
    ]
    ui.game.board = [list(row) for row in lost_board]
    press("Right")
    assert screen.is_open() and screen.title == "You lost!"
    assert ui.game.paused_at is not None
    window.update()
    size = 4 * ui.tile_size
    assert (screen.winfo_width(), screen.winfo_height()) == (size, size)
    assert screen.image.width() == size
    for button in screen.buttons.values():  # The buttons fit in the window
        assert 0 <= button.winfo_x() <= size - button.winfo_width()

    ui.on_hide(types.SimpleNamespace(widget=window))
    ui.on_show(types.SimpleNamespace(widget=window))
    assert ui.game.paused_at is not None

    # The statistics can be read without leaving a lost game
    ui.show_statistics()
    assert screen.title == "Statistics"
    assert "Games played: 1\\nWon: 1 (100%)" in screen.details
    click("Close")
    assert screen.is_open() and screen.title == "You lost!"

    # The last move can be taken back, or a new game starts
    click("Undo last move")
    assert not screen.is_open() and ui.playing
    assert ui.game.board == lost_board and ui.game.paused_at is None
    press("Right")
    assert screen.is_open()
    ui.on_key_press(types.SimpleNamespace(keysym="Return"))
    assert not screen.is_open() and ui.playing
    assert ui.game.move_count == 0
    assert (ui.stats.games, ui.stats.wins, ui.stats.streak) == (2, 1, 0)
    ui.show_statistics()
    ui.on_key_press(types.SimpleNamespace(keysym="Return"))
    assert not screen.is_open() and ui.playing and ui.game.paused_at is None
    ui.on_key_press(types.SimpleNamespace(keysym="Return"))  # Only for that screen
    press("Left")
    press("Right")
    assert ui.game.move_count > 0

    # The timer stops when the window is minimized, not when a part of it is hidden
    ui.on_hide(types.SimpleNamespace(widget=screen))
    assert ui.game.paused_at is None
    ui.on_hide(types.SimpleNamespace(widget=window))
    assert ui.game.paused_at is not None
    ui.on_show(types.SimpleNamespace(widget=window))
    assert ui.game.paused_at is None

    # A win on a full board is followed by a loss
    ui.game.board = [
        [1024, 1024, 4, 16], [32, 64, 128, 256], [4, 8, 16, 32], [64, 128, 256, 512]
    ]
    press("Right")
    assert screen.title == "You won!"
    ui.game.board[0] = [2, 2048, 4, 16]
    click("Keep playing")
    assert screen.is_open() and screen.title == "You lost!"
    ui.ask_restart()  # No need to confirm: the game is over
    assert dialogs == [] and not screen.is_open()

    # The screen follows the size of the board
    screen.open("Title", "Details", {"New game": ui.restart, "Undo last move": ui.undo})
    window.geometry(f"300x{ui.header_height() + 300}")
    wait_for(lambda: screen.image.width() == 300)
    for button in screen.buttons.values():
        assert 0 <= button.winfo_x() <= 300 - button.winfo_reqwidth()
    ui.restart()

    if ui.menu_bar:  # macOS has its own menu
        menu = ui.dropdown_menu
        menu.toggle()
        window.update()
        assert menu.is_open()
        menu.items["Sound"].event_generate("<ButtonRelease-1>")
        assert not menu.is_open()
        assert not ui.sound_enabled.get()
        assert not storage.load_sound()
        menu.toggle()
        view.event_generate("<Button-1>")  # A click elsewhere closes the menu
        assert not menu.is_open()
    else:
        ui.sound_enabled.set(False)
        ui.toggle_sound()
    ui.play_sound("move.mp3")
    ui.on_focus_out(None)
    assert view.background == view["bg"] == "#3C3C3C"
    ui.on_focus_in(None)

    # The tiles take the largest size that fits in the window
    for width, board_height, tile_size in ((500, 500, 125), (520, 400, 100)):
        window.geometry(f"{width}x{ui.header_height() + board_height}")
        wait_for(lambda: ui.tile_size == tile_size)
        assert view.tile_image(2).width() == round(tile_size * 0.945)

    window.after(2200, window.quit)
    window.tk.mainloop(n)
    assert ui.timer_text.get().strip() != "Time: 00:00"
    print("GAME OK", flush=True)
    os._exit(0)

pypresence.Presence = FakeDiscord
tkinter.messagebox.showinfo = tkinter.messagebox.askyesno = answer
tkinter.Misc.report_callback_exception = tk_error
tkinter.Misc.mainloop = play
runpy.run_path(os.path.join(SRC, "main.py"), run_name="__main__")
"""


@pytest.mark.parametrize("case", ["missing", "closed_mid_game"])
def test_window(tmp_path, monkeypatch, case):
    """The game starts and runs when Discord is missing or closes."""
    game_copy = tmp_path / "copy"
    for folder in ("src", "assets"):
        shutil.copytree(ROOT / folder, game_copy / folder)

    user_data = tmp_path / "user_data"
    user_data.mkdir()
    saved_game = {
        "board": [[2, 4, 131072, 0]] + [[0] * 4] * 3,
        "score": 12,
        "move_count": 5,
        "elapsed_seconds": 65,
        "win_announced": True,
    }
    (user_data / "game.json").write_text(json.dumps(saved_game), encoding="utf-8")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
    result = subprocess.run(
        [sys.executable, "-c", SCRIPT, case, str(game_copy / "src"), str(user_data)],
        cwd=tmp_path,  # The game must work from another folder
        capture_output=True,
        encoding="utf-8",
        timeout=45,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "GAME OK" in result.stdout
    high_score_file = user_data / "high_score.json"
    assert json.loads(high_score_file.read_text(encoding="utf-8"))["high_score"] > 0
