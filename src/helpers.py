"""
helpers.py
    Colors and helper functions shared by the windows.
    Author: Ryse93
"""

import sys
import tkinter
import tkinter.messagebox

from PIL import Image, ImageTk

from paths import ICON, LOGO, TILES

WINDOWS = sys.platform == "win32"
MACOS = sys.platform == "darwin"

# Gray
GRAY1 = "#505050"
GRAY2 = "#4D4D4D"
GRAY3 = "#3C3C3C"
GRAY4 = "#1E1E1E"
# Blue
BLUE1 = "#1177BB"
BLUE2 = "#0E639C"
BLUE3 = "#094771"
# Red
RED = "#D71526"
# White
WHITE = "#FFFFFF"

# Image size for each tile size, leaving a gap between the tiles
IMAGE_SIZES = {200: 189, 150: 139, 100: 95}


def load_tile_image(value: int, tile_size: int) -> ImageTk.PhotoImage:
    """Return the image of the tile with the given value, resized for the window."""
    size = IMAGE_SIZES.get(tile_size, tile_size)
    with Image.open(TILES / f"{value}.png") as image:
        return ImageTk.PhotoImage(image.resize((size, size)))


def set_window_icon(window: tkinter.Wm) -> None:
    """Set the icon of the window and of its taskbar entry."""
    if WINDOWS:
        window.iconbitmap(str(ICON))
    else:  # Only Windows supports .ico files
        window.icon_image = tkinter.PhotoImage(file=str(LOGO), master=window)
        window.iconphoto(True, window.icon_image)


def load_title_icon() -> ImageTk.PhotoImage:
    """Return the small icon shown in the title bars."""
    with Image.open(ICON) as image:
        return ImageTk.PhotoImage(image.resize((16, 16)))


def add_hover(widget: tkinter.Widget, color: str) -> None:
    """Change the widget background while the mouse is over it."""
    normal = {}

    def enter(_event):
        normal.update(bg=widget["bg"], fg=widget["fg"])
        widget.configure(bg=color, fg=WHITE)

    def leave(_event):
        widget.configure(**normal)

    widget.bind("<Enter>", enter)
    widget.bind("<Leave>", leave)


def make_draggable(window: tkinter.Wm, *widgets: tkinter.Widget) -> None:
    """Let the player move the window by dragging any of the widgets."""
    offset = {"x": 0, "y": 0}

    def start(event):
        offset["x"] = event.x_root - window.winfo_x()
        offset["y"] = event.y_root - window.winfo_y()

    def drag(event):
        window.geometry(f"+{event.x_root - offset['x']}+{event.y_root - offset['y']}")

    for widget in widgets:
        widget.bind("<ButtonPress-1>", start)
        widget.bind("<B1-Motion>", drag)


def show_about() -> None:
    """Show the about dialog."""
    tkinter.messagebox.showinfo(
        "À propos",
        "Python-2048\n\nCréé par :\n\n- Ryse93\n\nVersion : 10.0 (S10)",
        icon="info",
    )
