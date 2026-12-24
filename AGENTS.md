# AGENTS.md

Instructions for AI coding agents working on Python-2048, a 2048 game written in Python with Tkinter. People should start with [README.md](README.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

## Commands

Run everything from the repository root.

```sh
python -m pip install -r requirements.txt pytest flake8     # install
python src/main.py                                          # run the game (blocks until the window is closed)
python -m pytest                                            # all tests
python -m pytest --ignore=tests/test_window.py              # unit tests only, no window
python -m flake8 src tests --select=E9,F63,F7,F82 --show-source  # blocking lint
```

Run the lint and all the tests before you say a change is done. `tests/test_window.py` opens a real window for a few seconds. On a Linux machine with no screen, run the tests with `xvfb-run -a`.

## Layout

| Path                    | Role                                                              |
| ----------------------- | ----------------------------------------------------------------- |
| `src/main.py`           | Main window: interface, events, sounds and dialogs                |
| `src/board_view.py`     | Canvas that draws and animates the tiles                          |
| `src/overlay.py`        | Screen over the board: end of the game and statistics             |
| `src/game.py`           | State and rules of a game, with no interface code                 |
| `src/moves.py`          | Move and merge rules                                              |
| `src/menu.py`           | Dark menu on Windows and Linux, native menu on macOS              |
| `src/high_score.py`     | Load and save the high score                                      |
| `src/stats.py`          | Statistics of the finished games                                  |
| `src/storage.py`        | Load and save the game in progress, the sound and the statistics  |
| `src/points_label.py`   | Points of the last move, next to the score                        |
| `src/discord_status.py` | Discord Rich Presence                                             |
| `src/helpers.py`        | Colors, images, dark title bar, taskbar icon and about dialog     |
| `src/version.py`        | Version of the game, which must match the release tag             |
| `src/paths.py`          | Paths to the assets and the player data                           |
| `assets/`               | Sounds (`audio/`), tiles (`tiles/`), icon and logo (`images/`)    |
| `Python-2048.spec`      | PyInstaller configuration for the executables                     |
| `docs/`                 | Images for the README, not used by the game                       |
| `tests/`                | Unit tests for the rules and a smoke test that plays the real game |

`src/` is not a package: its modules import each other directly, as in `import moves`.

## Things to know

* **Keep the rules out of the interface.** Put them in `src/game.py` or `src/moves.py`, where they can be tested without a window.
* **The functions in `src/moves.py` modify the board in place** and return a `Move`, with the path of each tile for the animation. `Move.moved` tells whether the board changed.
* **The board changes at once, the animation follows.** `BoardView.animate()` only draws, and calls `GameWindow.end_move()` when it ends. In tests, call `board_view.finish()` to skip it.
* **Keep tile images opaque.** Tk draws transparent images about three times slower, which makes the animation jerky.
* **Take file paths from `src/paths.py`.** They are absolute, so the game works from any folder. Don't write relative paths in the code. In an executable, the assets are in a temporary folder, so never save anything next to them.
* **The smoke test drives `GameWindow` directly**, through its methods and attributes. If you rename one, check `tests/test_window.py`.
* **The game runs on Windows, Linux and macOS.** Use `WINDOWS` and `MACOS` from `src/helpers.py` for the differences: `.ico` icons and the dark title bar only exist on Windows, and macOS shows the menu in its own menu bar. Read keys with `event.keysym`, because key codes change between systems.
* **Discord is optional.** The game must start and keep running when Discord is missing or closes mid-game. Keep the error handling in `DiscordStatus`.
* **Keep `find_discord()` in `src/discord_status.py`.** It replaces the Discord detection of pypresence on Windows, which can miss a running Discord because `os.path.exists()` can return `False` for an existing pipe.
* **pygame depends on the Python version**: `pygame` below 3.14, `pygame-ce` from 3.14. Both provide the `pygame` module, so never install them together. Code must work with both, and with Python 3.10.
* **The high score, the saved game, the statistics and the settings are the player's own data.** `user_data_folder()` in `src/paths.py` gives their folder on each system. Don't reset or delete them, and replace `paths.HIGH_SCORE_FILE`, `paths.GAME_FILE`, `paths.STATS_FILE` and `paths.SETTINGS_FILE` in tests that run the game.
* **Tk measures in real pixels.** On Windows, multiply default sizes by `display_scale()` from `src/helpers.py`, because the display is often scaled.

## Conventions

* Write everything in English: names, comments, docstrings, commit messages, the Markdown documentation and the text shown to players.
* Follow [Conventional Commits](CONTRIBUTING.md#commit-messages) for every commit.
* Keep changes focused: don't reformat or rename code unrelated to the task.
* Commit or push only when the user asks for it. Pushing a version tag publishes a release, so never do it without being asked.
