![Banner](https://github.com/HowlingByte/Python-2048/assets/69793084/ff1190bb-9d49-4bc7-bfac-c42546e71774)

[![pypresence](https://img.shields.io/badge/using-pypresence-00bb88.svg?style=flat-square&logo=discord&logoWidth=20)](https://github.com/qwertyquerty/pypresence)
[![Tests](https://github.com/HowlingByte/Python-2048/actions/workflows/python-app.yml/badge.svg?branch=main)](https://github.com/HowlingByte/Python-2048/actions/workflows/python-app.yml)

The 2048 game in Python, with a Tkinter interface, sounds, a saved high score and optional Discord Rich Presence.

## 🛠️ Built With

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)

## 🚀 Getting Started

It's a school project, so it's not perfect. We are three students working on this project. We are French, so the game is in French. We are not professionals, so the code is not perfect. We are open to any suggestions, so don't hesitate to contact us. We are not responsible for any problems that may occur.

## 🔧 Prerequisites

* Windows (the window icon uses the `.ico` format, which Tkinter does not support on Linux)
* Python 3.10 or later

Clone the repository and install the dependencies:

```sh
git clone https://github.com/HowlingByte/Python-2048.git
cd Python-2048
python -m pip install -r requirements.txt
```

On Python 3.14 and later, this installs [pygame-ce](https://github.com/pygame-community/pygame-ce) instead of pygame, which has no prebuilt package for these versions.

## 🎮 Usage

Run the game from the project folder:

```sh
python src/main.py
```

Choose a window size, then move the tiles:

| Direction | Arrow keys | Letters (AZERTY) | Numeric keypad |
| --------- | ---------- | ---------------- | -------------- |
| Up        | ↑          | Z                | 8              |
| Left      | ←          | Q                | 4              |
| Down      | ↓          | S                | 2              |
| Right     | →          | D                | 6              |

Your high score is saved in `record.txt`, which is created on the first run and ignored by Git.

To show your score on your Discord profile, open the Discord desktop app before starting the game. The game also works without Discord.

## 🧪 Tests

```sh
python -m pip install pytest
python -m pytest
```

A game window opens briefly during the tests. GitHub Actions runs them on Windows with Python 3.10 and 3.14.

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the setup, the checks to run and the commit message format.

## 📝 License

Distributed under the GPL-3.0 License. See [LICENSE](LICENSE) for more information.

## 👥 Authors

* [**@Ahhj93**](https://github.com/Ahhj93)
* *2 other students*
