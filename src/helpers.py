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
from version import VERSION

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
BLUE_BUTTON = "#0077A1"  # Color of the 128 tile
BLUE_BUTTON_ACTIVE = "#0095CA"  # Color of the 64 tile
# White
WHITE = "#FFFFFF"


def mix_colors(start: str, end: str, amount: float) -> str:
    """
    Return a color between two others, such as "#4D4D4D".

    The amount goes from 0, the start color, to 1, the end color.
    """
    channels = zip(bytes.fromhex(start[1:]), bytes.fromhex(end[1:]))
    return "#" + bytes(round(a + (b - a) * amount) for a, b in channels).hex().upper()


@lru_cache(maxsize=None)
def open_tile(value: int) -> Image.Image:
    """Return the full size image of a tile, read from the disk only once."""
    with Image.open(TILES / f"{value}.png") as image:
        return image.copy()


def draw_tile(value: int, size: int, background: str) -> Image.Image:
    """
    Return the image of the tile with the given value and size in pixels.

    Its rounded corners are filled with the background color, because Tk draws
    transparent images too slowly for the animations.
    """
    tile = open_tile(value).resize((size, size))
    image = Image.new("RGB", tile.size, background)
    image.paste(tile, mask=tile)
    return image


def load_tile_image(value: int, size: int, background: str) -> ImageTk.PhotoImage:
    """Return the same image as draw_tile(), for Tk."""
    return ImageTk.PhotoImage(draw_tile(value, size, background))


def use_own_taskbar_icon() -> None:
    """
    Show the icon of the game in the Windows taskbar, instead of the Python one.

    Must be called before the first window is created.
    """
    if WINDOWS:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)


def use_sharp_display() -> None:
    """
    Draw the game at the real resolution of the screen on Windows.

    Otherwise, Windows stretches the window when the display is scaled, for example
    at 125%, which makes it blurry. Must be called before the first window is created.
    """
    if WINDOWS:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # PROCESS_SYSTEM_DPI_AWARE


def display_scale(window: tkinter.Misc) -> float:
    """Return the scale of the display on Windows, such as 1.25 for 125%."""
    return round(window.winfo_fpixels("1i") / 96, 2) if WINDOWS else 1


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


def show_about() -> None:
    """Show the about dialog."""
    tkinter.messagebox.showinfo(
        "About",
        f"Python-2048\n\nCreated by:\n\n- Bryan-Sowanna Ing\n\nVersion: {VERSION}",
        icon="info",
    )
