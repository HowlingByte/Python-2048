![Banner](https://github.com/HowlingByte/Python-2048/assets/69793084/ff1190bb-9d49-4bc7-bfac-c42546e71774)

[![Tests](https://github.com/HowlingByte/Python-2048/actions/workflows/python-app.yml/badge.svg?branch=main)](https://github.com/HowlingByte/Python-2048/actions/workflows/python-app.yml)
![Python 3.10 or later](https://img.shields.io/badge/python-3.10+-3776AB?logo=python&logoColor=white)
![Windows, Linux and macOS](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-555555)
[![GPL-3.0 license](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)

The 2048 puzzle game for your desktop, written in Python. Slide the tiles, merge the ones with the same number, and try to reach **2048**.

The complete documentation is available on the [Python-2048 website](https://howlingbyte.github.io/Python-2048/).

<p align="center">
  <img src="docs/demo.gif" alt="A game of 2048: the tiles slide and merge until they reach 2048" width="360">
</p>

This started as a school project.

## ✨ Features

* Animated tiles and sound effects
* Played with the arrow keys, the mouse or a touch screen
* Dark window that you can resize, with tiles that follow its size
* High score saved between games
* Game saved after each move, so you can close the window and continue later
* Undo for the last move, even if it lost the game
* Statistics: games won, winning streak, largest tile and average time
* Option to keep playing after reaching 2048, with a new goal each time: 4096, 8192...
* Score shown on your Discord profile, if Discord is open

## 📥 Download

Get the file for your system from the [latest release](https://github.com/HowlingByte/Python-2048/releases/latest). You do not need Python.

| System                     | File                 | How to start the game                                  |
| -------------------------- | -------------------- | ------------------------------------------------------ |
| Windows                    | `windows-x64.exe`    | Open the file                                          |
| Linux                      | `linux-x64.tar.gz`   | Extract the archive, then run `./Python-2048`          |
| macOS, on an Apple chip    | `macos-arm64.zip`    | Extract the archive, then open `Python-2048`           |

The executables are not signed, so your system may warn you the first time:

* **Windows**: select **More info**, then **Run anyway**.
* **macOS**: try to open the game once, then go to **System Settings > Privacy & Security** and select **Open Anyway**.

On a Mac with an Intel chip, or on a Linux older than Ubuntu 24.04, use the source code instead.

## 🔧 Installation from source

You need [Python](https://www.python.org/downloads/) 3.10 or later, and [Git](https://git-scm.com/downloads) to download the game.

### Windows

```sh
git clone https://github.com/HowlingByte/Python-2048.git
cd Python-2048
python -m pip install -r requirements.txt
```

### Linux and macOS

Install Tkinter first if your Python does not include it:

* Debian and Ubuntu: `sudo apt install python3-tk python3-venv`
* macOS with Homebrew: `brew install python-tk`
* macOS with the python.org installer: already included

Then install the game in a virtual environment:

```sh
git clone https://github.com/HowlingByte/Python-2048.git
cd Python-2048
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run `source .venv/bin/activate` again each time you open a new terminal.

## 🎮 How to play

Start the game from the project folder:

```sh
python src/main.py
```

Use the **arrow keys** (← ↑ → ↓), or swipe the board with the mouse or a finger, to slide all the tiles in one direction. Two tiles with the same number merge into one, and a new tile appears after each move. The game ends when no move is possible.

Each merge scores the value of the new tile: two 8 tiles make a 16 and score 16 points.

Press **Ctrl+Z** (**Cmd+Z** on macOS) to take back your last move. Only one move can be taken back at a time.

The timer stops while the window is minimized.

When you lose, you can start a new game or take back the last move. **Enter** starts the new game. After 2048, it keeps the game going.

Use the menu to turn off the sound, start a new game, see your statistics or reset the high score. A game counts in the statistics once you start the next one. It is won if you reached 2048, even if you lost or abandoned it later.

### Saved data

The high score (`high_score.json`), the game in progress (`game.json`), the statistics (`stats.json`) and the sound setting (`settings.json`) are saved outside the project folder:

| System  | Folder                                      |
| ------- | ------------------------------------------- |
| Windows | `%LOCALAPPDATA%\Python-2048`                |
| Linux   | `~/.local/share/Python-2048`                |
| macOS   | `~/Library/Application Support/Python-2048` |

### Discord

Open the Discord desktop app before you start the game to show your score on your profile. The game also works without Discord.

## 🛠️ Built with

* [Tkinter](https://docs.python.org/3/library/tkinter.html) for the interface
* [Pillow](https://python-pillow.org/) for the images
* [pygame](https://github.com/pygame/pygame) for the sounds, or [pygame-ce](https://pyga.me/) on Python 3.14 and later, where pygame has no prebuilt package
* [pypresence](https://github.com/qwertyquerty/pypresence) for Discord

## 🤝 Contributing

Bug reports, ideas and pull requests are welcome. [CONTRIBUTING.md](CONTRIBUTING.md) explains how to set up the project, run the tests and write commit messages.

The tests run on Windows and Linux with Python 3.10 and 3.14, and on macOS with Python 3.11 and 3.14:

```sh
python -m pip install pytest
python -m pytest
```

## 📝 License

Distributed under the [GPL-3.0 license](LICENSE).

## 👤 Author

[**Bryan-Sowanna Ing**](https://github.com/ahhj93)
