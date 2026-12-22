"""
helpers.py
    Colors and helper functions for the interface.
    Author: Bryan-Sowanna Ing
"""

import ctypes
import sys
import tkinter
import tkinter.messagebox
from functools import lru_cache

from PIL import Image, ImageTk

from paths import ICON, LOGO, TILES

WINDOWS = sys.platform == "win32"
MACOS = sys.platform == "darwin"

APP_ID = "HowlingByte.Python-2048"  # Identifies the game in the Windows taskbar

# Gray
GRAY1 = "#505050"
GRAY2 = "#4D4D4D"
GRAY3 = "#3C3C3C"
GRAY4 = "#1E1E1E"
# Blue
BLUE = "#094771"
# White
WHITE = "#FFFFFF"


@lru_cache(maxsize=None)
def open_tile(value: int) -> Image.Image:
    """Return the full size image of a tile, read from the disk only once."""
    with Image.open(TILES / f"{value}.png") as image:
        return image.copy()


def load_tile_image(value: int, size: int, background: str) -> ImageTk.PhotoImage:
    """
    Return the image of the tile with the given value and size in pixels.

    Its rounded corners are filled with the background color, because Tk draws
    transparent images too slowly for the animations.
    """
    tile = open_tile(value).resize((size, size))
    image = Image.new("RGB", tile.size, background)
    image.paste(tile, mask=tile)
    return ImageTk.PhotoImage(image)


def use_own_taskbar_icon() -> None:
    """
    Show the icon of the game in the Windows taskbar, instead of the Python one.

    Must be called before the first window is created.
    """
    if WINDOWS:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)


def set_window_icon(window: tkinter.Wm) -> None:
    """Set the icon of the window and of its taskbar entry."""
    if WINDOWS:
        window.iconbitmap(str(ICON))
    else:  # Only Windows supports .ico files
        window.icon_image = tkinter.PhotoImage(file=str(LOGO), master=window)
        window.iconphoto(True, window.icon_image)


def use_dark_title_bar(window: tkinter.Wm) -> None:
    """Use the dark theme for the title bar. Only needed on Windows 10 and 11."""
    if not WINDOWS:
        return
    use_immersive_dark_mode = 20  # DWMWA_USE_IMMERSIVE_DARK_MODE in the Windows API
    enabled = ctypes.c_int(1)
    window.update_idletasks()  # The system window must exist
    ctypes.windll.dwmapi.DwmSetWindowAttribute(
        ctypes.c_void_p(int(window.wm_frame(), 16)),
        use_immersive_dark_mode,
        ctypes.byref(enabled),
        ctypes.sizeof(enabled),
    )


def create_menu(window: tkinter.Tk) -> tuple[tkinter.Menu, tkinter.Frame | None]:
    """
    Create an empty "Menu" menu.

    Return it with the dark bar that holds it, which the caller must place at the
    top of the window. There is no bar on macOS, where the system shows the menu.
    """
    if MACOS:
        menu_bar = tkinter.Menu(window)
        dropdown_menu = tkinter.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="Menu", menu=dropdown_menu)
        window.configure(menu=menu_bar)
        return dropdown_menu, None

    # The system menu bar has no dark theme
    menu_bar = tkinter.Frame(window, bg=GRAY3, borderwidth=3)
    button = tkinter.Menubutton(
        menu_bar,
        text="Menu",
        bg=GRAY3,
        fg=WHITE,
        activebackground=GRAY1,
        activeforeground=WHITE,
    )
    button.pack(side="left")
    dropdown_menu = tkinter.Menu(
        button, bg=GRAY2, fg=WHITE, activebackground=BLUE, tearoff=0
    )
    button.configure(menu=dropdown_menu)
    return dropdown_menu, menu_bar


def show_about() -> None:
    """Show the about dialog."""
    tkinter.messagebox.showinfo(
        "À propos",
        "Python-2048\n\nCréé par :\n\n- Bryan-Sowanna Ing\n\nVersion : 10.0 (S10)",
        icon="info",
    )
