---
icon: lucide/download
description: Download Python-2048 or install it from source.
---

# Get started

## Downloaded executables

Download the file for your system from the [latest release](https://github.com/HowlingByte/Python-2048/releases/latest).

### Windows

Open `windows-x64.exe`. If Windows displays a security warning:

1. Select **More info**.
2. Select **Run anyway**.

### Linux

Extract `linux-x64.tar.gz`, open a terminal in the extracted folder and run:

```sh
./Python-2048
```

### macOS

Open `macos-arm64.zip` and extract `Python-2048`. On a Mac with an Apple chip, open the application.

If macOS blocks the application:

1. Try to open it once.
2. Open **System Settings**.
3. Select **Privacy & Security**.
4. Select **Open Anyway**.

## Install from source

You need Python 3.10 or later and Git.

### Windows

```sh
git clone https://github.com/HowlingByte/Python-2048.git
cd Python-2048
python -m pip install -r requirements.txt
python src/main.py
```

### Linux

Install Tkinter if your Python installation does not include it:

```sh
sudo apt install python3-tk python3-venv
```

Then create a virtual environment:

```sh
git clone https://github.com/HowlingByte/Python-2048.git
cd Python-2048
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python src/main.py
```

Run `source .venv/bin/activate` again each time you open a new terminal.

### macOS

Install Tkinter if needed:

```sh
brew install python-tk
```

The python.org installer includes Tkinter. Then follow the Linux steps to create the virtual environment and run the game.

## Run the documentation

Install Zensical and start the local documentation server:

```sh
python -m pip install zensical
zensical serve
```

Open the address shown in the terminal, usually `http://localhost:8000/`.
