"""
helpers.py
    Helper functions for the game.
    Author: Ryse93
"""

# Import libraries
import random
import tkinter
from PIL import Image, ImageTk

from paths import TILES

## Colors
# Gray
GRAY1: str = "#505050"
GRAY2: str = "#4D4D4D"
GRAY3: str = "#3C3C3C"
GRAY4: str = "#1E1E1E"
# Blue
BLUE1: str = "#1177BB"
BLUE2: str = "#0E639C"
BLUE3: str = "#094771"
# Red
RED: str = "#D71526"
# White
WHITE: str = "#FFFFFF"

## Variables
BG_TEMP: str = GRAY3
FG_TEMP: str = WHITE


def random_tile() -> tuple[int, int]:
    """Return two random integers between 0 and 3."""

    random_x: int = random.randint(0, 3)  # Pick an integer between 0 and 3
    random_y: int = random.randint(0, 3)  # Pick an integer between 0 and 3
    return random_x, random_y  # Return both integers


def load_tile_image(value: int, size: int) -> ImageTk.PhotoImage:
    """Return the image of the tile with the given value, resized for the window."""

    # Open the image
    image = Image.open(TILES / f"{value}.png")

    if size == 200:
        size = 189
    elif size == 150:
        size = 139
    elif size == 100:
        size = 95

    # Resize the image
    resized_image = image.resize((size, size))

    # Return the image
    return ImageTk.PhotoImage(resized_image)


def enter_close_button(event: tkinter.Event) -> None:
    """Change the close button color when the mouse enters it."""
    global BG_TEMP # pylint: disable=global-statement
    global FG_TEMP # pylint: disable=global-statement
    BG_TEMP = event.widget["bg"]
    FG_TEMP = event.widget["fg"]
    event.widget.configure(bg=RED, fg=WHITE)  # Change the button color


def leave_close_button(event: tkinter.Event) -> None:
    """Change the close button color when the mouse leaves it."""
    event.widget.configure(bg=BG_TEMP, fg=FG_TEMP)  # Change the button color


def enter_minimize_button(event: tkinter.Event) -> None:
    """Change the minimize button color when the mouse enters it."""
    global BG_TEMP # pylint: disable=global-statement
    global FG_TEMP # pylint: disable=global-statement
    BG_TEMP = event.widget["bg"]
    FG_TEMP = event.widget["fg"]
    event.widget.configure(bg=GRAY1, fg=WHITE)  # Change the button color


def leave_minimize_button(event):
    """Change the minimize button color when the mouse leaves it."""

    event.widget.configure(bg=BG_TEMP, fg=FG_TEMP)  # Change the button color


def enter_button(event):
    """Change the button color when the mouse enters it."""
    event.widget.configure(bg=BLUE1, fg=WHITE)  # Change the button color


def leave_button(event):
    """Change the button color when the mouse leaves it."""
    event.widget.configure(bg=BLUE2, fg=WHITE)  # Change the button color
