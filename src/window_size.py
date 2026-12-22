"""
window_size.py
    Window size dialog shown before the game.
    Author: Ahhj93
"""

import signal
import sys
import tkinter

from helpers import (
    BLUE1,
    BLUE2,
    BLUE3,
    GRAY1,
    GRAY2,
    GRAY3,
    GRAY4,
    MACOS,
    RED,
    WHITE,
    WINDOWS,
    add_hover,
    load_title_icon,
    make_draggable,
    set_window_icon,
    show_about,
)
from paths import LOGO

# Tile size in pixels for each window size, from largest to smallest
TILE_SIZES = {"800x876": 200, "600x676": 150, "400x476": 100}


def fits_screen(window_size: str, screen_width: int, screen_height: int) -> bool:
    """Return whether a "WIDTHxHEIGHT" window fits on the screen."""
    width, height = map(int, window_size.split("x"))
    return width <= screen_width and height <= screen_height


def create_windows_title_bar(window: tkinter.Tk, close) -> None:
    """Replace the Windows title bar with a custom one, followed by a menu bar."""
    window.overrideredirect(True)

    title_bar = tkinter.Frame(window, bg=GRAY3, borderwidth=2)
    title_bar.pack(side="top", fill="x")
    window.title_icon = load_title_icon()  # Tkinter does not keep a reference
    icon_label = tkinter.Label(title_bar, image=window.title_icon, bg=GRAY3)
    icon_label.pack(side="left", padx=5, pady=5)
    title_label = tkinter.Label(title_bar, text="  2048", bg=GRAY3, fg=WHITE)
    title_label.pack(side="left")
    make_draggable(window, title_bar, icon_label, title_label)

    close_button = tkinter.Button(
        title_bar,
        text="    X    ",
        command=close,
        bg=GRAY3,
        fg=WHITE,
        activebackground=RED,
        activeforeground=WHITE,
        borderwidth=0,
        font=("Arial", 12),
    )
    close_button.pack(side="right")
    add_hover(close_button, RED)

    menu_bar = tkinter.Frame(window, borderwidth=3, bg=GRAY3)
    menu_bar.pack(side="top", fill="x")
    menu = tkinter.Menubutton(
        menu_bar,
        text="Menu",
        bg=GRAY3,
        activebackground=GRAY1,
        activeforeground=WHITE,
        foreground=WHITE,
    )
    menu.pack(side="left")
    dropdown_menu = tkinter.Menu(
        menu, background=GRAY2, foreground=WHITE, activebackground=BLUE3, tearoff=0
    )
    dropdown_menu.add_command(label="À propos", command=show_about)
    menu.configure(menu=dropdown_menu)


def create_native_menu(window: tkinter.Tk) -> None:
    """Create a standard menu bar, for Linux and macOS."""
    menu_bar = tkinter.Menu(window)
    dropdown_menu = tkinter.Menu(menu_bar, tearoff=0)
    dropdown_menu.add_command(label="À propos", command=show_about)
    menu_bar.add_cascade(label="Menu", menu=dropdown_menu)
    window.configure(menu=menu_bar)


def choose_tile_size() -> int:
    """Ask the player for a window size and return the matching tile size in pixels."""

    window = tkinter.Tk()

    def close(*_args):
        """Exit the program without choosing a size."""
        window.destroy()
        sys.exit()

    # Window settings
    set_window_icon(window)
    window.title("2048")
    window.configure(background=GRAY4)
    window.attributes("-topmost", True)  # Keep the window on top
    if WINDOWS:
        window.geometry("280x370+100+100")
        create_windows_title_bar(window, close)
    else:
        window.geometry("+100+100")  # The size depends on the system fonts
        create_native_menu(window)

    # Logo
    logo = tkinter.PhotoImage(file=str(LOGO))
    tkinter.Label(window, image=logo, bg=GRAY4).pack(pady=10)

    # Text
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    tkinter.Label(
        window,
        text="Veuillez choisir la taille de la fenêtre\n"
        f"Votre écran a une résolution de {screen_width}x{screen_height}",
        bg=GRAY4,
        fg=WHITE,
    ).pack(padx=0 if WINDOWS else 15)

    # Size menu, on the largest size that fits (or the smallest one if none does)
    fitting_sizes = [
        size for size in TILE_SIZES if fits_screen(size, screen_width, screen_height)
    ]
    selected_size = tkinter.StringVar(window, (fitting_sizes or list(TILE_SIZES)[-1:])[0])
    size_menu = tkinter.OptionMenu(window, selected_size, *TILE_SIZES)
    size_menu.config(width=20, highlightthickness=0)
    for size in TILE_SIZES:
        if size not in fitting_sizes:
            size_menu["menu"].entryconfig(size, state="disabled")
    size_menu.pack(pady=10)

    # Confirm button
    confirm_button = tkinter.Button(
        window,
        text="   Valider   ",
        command=window.destroy,
        font=("Helvetica", 10),
    )
    confirm_button.pack(pady=(0, 0 if WINDOWS else 15))

    # macOS draws its own buttons: white text would be unreadable on them
    if not MACOS:
        size_menu.config(
            background=GRAY3,
            activebackground=GRAY3,
            foreground=WHITE,
            activeforeground=WHITE,
            borderwidth=0,
        )
        size_menu["menu"].config(
            background=GRAY3,
            activebackground=BLUE3,
            foreground=WHITE,
            activeforeground=WHITE,
            borderwidth=0,
        )
        confirm_button.config(borderwidth=0, bg=BLUE2, fg=WHITE)
        add_hover(confirm_button, BLUE1)

    window.protocol("WM_DELETE_WINDOW", close)
    signal.signal(signal.SIGINT, close)

    window.mainloop()

    return TILE_SIZES[selected_size.get()]
