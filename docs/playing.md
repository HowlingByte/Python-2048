---
icon: lucide/joystick
description: Learn the controls and the rules of Python-2048.
---

# How to play

Start the game by opening the executable or running:

```sh
python src/main.py
```

## Move the tiles

Use the **arrow keys** (`Left`, `Up`, `Right`, `Down`) or swipe the board with a mouse or finger. Every tile moves as far as possible in the selected direction.

Two adjacent tiles with the same number merge into one. A new tile appears after each move. The game ends when no move is possible.

## Score

Each merge scores the value of the new tile. For example:

- Two `8` tiles become `16`.
- The move scores `16` points.
- A merge of two `16` tiles scores `32` points.

## Undo

Press `Ctrl+Z` on Windows and Linux, or `Cmd+Z` on macOS, to undo the last move. Only one move can be undone at a time.

The timer stops while the window is minimized.

## Continue after 2048

After reaching 2048, you can keep playing. Each reached goal becomes the next target: 4096, 8192, and beyond.

When you lose, you can start a new game or undo the last move. Press `Enter` to start a new game.

## Menu

The menu can turn off the sound, start a new game, show statistics or reset the high score.

A game is counted in the statistics once you start the next game. It counts as won if you reached 2048, even if you lose or abandon it later.
