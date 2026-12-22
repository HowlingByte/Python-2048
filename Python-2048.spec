# PyInstaller configuration: "pyinstaller Python-2048.spec" builds the game in dist/

import sys

sys.path.insert(0, "src")
from version import VERSION

NAME = "Python-2048"
ICON = "assets/images/2048.ico"

analysis = Analysis(
    ["src/main.py"],
    pathex=["src"],
    datas=[("assets", "assets")],
    hiddenimports=["PIL._tkinter_finder"],  # Needed by Pillow on Linux
    excludes=["numpy"],  # Optional in pygame, and not used by the game
)
pyz = PYZ(analysis.pure)

if sys.platform == "darwin":
    exe = EXE(
        pyz, analysis.scripts, exclude_binaries=True, name=NAME, icon=ICON, console=False
    )
    files = COLLECT(exe, analysis.binaries, analysis.datas, name=NAME)
    app = BUNDLE(
        files,
        name=f"{NAME}.app",
        icon=ICON,
        bundle_identifier="io.github.howlingbyte.python-2048",
        version=VERSION,
    )
else:  # A single file
    exe = EXE(
        pyz,
        analysis.scripts,
        analysis.binaries,
        analysis.datas,
        name=NAME,
        icon=ICON,
        console=False,
    )
