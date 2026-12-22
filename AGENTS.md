# AGENTS.md

Instructions for AI coding agents working on Python-2048, a 2048 game written in Python with Tkinter. People should start with [README.md](README.md) and [CONTRIBUTING.md](CONTRIBUTING.md).

## Commands

Run everything from the repository root.

```sh
python -m pip install -r requirements.txt pytest flake8     # install
python src/main.py                                          # run the game (blocks until the window is closed)
python -m pytest                                            # all tests
python -m pytest tests/test_moves.py                        # game rules only, no window
python -m flake8 . --select=E9,F63,F7,F82 --show-source     # blocking lint
```

Run the lint and all the tests before you say a change is done. `tests/test_game.py` opens a real window for a few seconds and is skipped outside Windows, so a pass on Linux or macOS does not show that the game starts.

## Layout

| Path                      | Role                                                                |
| ------------------------- | ------------------------------------------------------------------- |
| `src/main.py`             | Main window, game loop, timer, high score and Discord Rich Presence |
| `src/moves.py`            | Move and merge rules, with no interface code                        |
| `src/window_size.py`      | Window size dialog shown before the game                            |
| `src/helpers.py`          | Colors, tile images, random tile position and button hover effects  |
| `src/paths.py`            | Paths to the assets and the high score file                         |
| `assets/`                 | Sounds (`audio/`), tiles (`tiles/`), icon and logo (`images/`)      |
| `tests/`                  | Unit tests for the rules and a smoke test that plays the real game  |

`src/` is not a package: its modules import each other directly, as in `import moves`.

## Things to know

* **Importing `main.py` starts the game.** It has no `if __name__ == "__main__"` guard. Put logic you want to unit test in another module of `src/`, such as `src/moves.py`.
* **The functions in `src/moves.py` modify the grid in place** and return `(moved, merged)`. `moved` can be `True` when nothing moved, because shifting empty cells counts. Compare the grid before and after to know if a move did something, as `on_key_release()` does.
* **Take file paths from `src/paths.py`.** They are absolute, so the game works from any folder. Don't write relative paths in the code.
* **The smoke test uses names from `main.py`**: `on_key_release`, `MOVE_COUNT`, `RPC_MODULE` and `timer`. If you rename one, update `tests/test_game.py`.
* **Key codes in `on_key_release()` are Windows virtual key codes.** They differ on other systems.
* **Discord is optional.** The game must start and keep running when Discord is missing or closes mid-game. Keep the error handling around `RPC.connect()` and `RPC.update()`.
* **Keep `find_discord()` in `main.py`.** It replaces the Discord detection of pypresence on Windows, which can miss a running Discord because `os.path.exists()` can return `False` for an existing pipe.
* **pygame depends on the Python version**: `pygame` below 3.14, `pygame-ce` from 3.14. Both provide the `pygame` module, so never install them together. Code must work with both, and with Python 3.10.
* **`record.txt` is the player's own high score.** It is ignored by Git. Don't commit, reset or delete it. The game creates it when it is missing.

## Conventions

* Write names, comments, docstrings, commit messages and the Markdown documentation in English.
* Keep the text shown to players in French (menus, dialogs, labels and Discord status).
* Follow [Conventional Commits](CONTRIBUTING.md#commit-messages) for every commit.
* Keep changes focused: don't reformat or rename code unrelated to the task.
* Commit or push only when the user asks for it.
