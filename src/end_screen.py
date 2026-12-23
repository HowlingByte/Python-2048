"""
end_screen.py
    Screen shown over the board when the game is won or lost.
    Author: Bryan-Sowanna Ing
"""

import tkinter

from PIL import Image, ImageTk

from board_view import IMAGE_RATIO, BoardView
from helpers import (
    BLUE_BUTTON,
    BLUE_BUTTON_ACTIVE,
    GRAY1,
    GRAY3,
    WHITE,
    draw_tile,
)
from moves import SIZE

DARKNESS = 0.8  # From 0, the board as it is, to 1, a black screen
MIN_TEXT_SIZE = 13  # Pixels


def dark_board_image(board_view: BoardView) -> ImageTk.PhotoImage:
    """
    Return a darkened image of the whole board.

    It is opaque, because Tk has no transparent widgets to put over the board.
    """
    tile_size = board_view.tile_size
    size = round(tile_size * IMAGE_RATIO)
    margin = (tile_size - size) // 2
    image = Image.new("RGB", (SIZE * tile_size,) * 2, board_view.background)
    for row, values in enumerate(board_view.board):
        for col, value in enumerate(values):
            position = (col * tile_size + margin, row * tile_size + margin)
            image.paste(draw_tile(value, size, board_view.background), position)
    black = Image.new("RGB", image.size)
    return ImageTk.PhotoImage(Image.blend(image, black, DARKNESS))


class EndScreen(tkinter.Canvas):
    """Result of the game with a few buttons, over the darkened board."""

    def __init__(self, board_view: BoardView):
        super().__init__(board_view.master, borderwidth=0, highlightthickness=0)
        self.board_view = board_view
        self.title = ""
        self.details = ""
        self.commands = {}  # By button label
        self.buttons = {}  # Widgets, by label
        self.image = None  # Tk does not keep the images it shows
        self.drawn = None  # Tile size and background of the current drawing

    def is_open(self) -> bool:
        """Return whether the screen is shown."""
        return self.winfo_manager() == "place"

    def open(self, title: str, details: str, commands: dict) -> None:
        """
        Show the result of the game, with a button for each command.

        The first button stands out, and the Enter key does the same.
        """
        self.close()
        self.title = title
        self.details = details
        self.commands = commands
        for label in commands:
            self.buttons[label] = self._create_button(label, main=not self.buttons)
        self.place(in_=self.board_view, relwidth=1, relheight=1)
        self.draw()

    def close(self) -> None:
        """Show the board again."""
        self.place_forget()
        for button in self.buttons.values():
            button.destroy()
        self.buttons = {}
        self.commands = {}
        self.drawn = None

    def run_main_command(self) -> None:
        """Do the same as the first button, if the screen is shown."""
        if self.commands:
            next(iter(self.commands.values()))()

    def _create_button(self, label: str, main: bool) -> tkinter.Label:
        """Create a button. It is a label, because macOS ignores button colors."""
        button = tkinter.Label(
            self,
            text=label,
            bg=BLUE_BUTTON if main else GRAY3,
            fg=WHITE,
            activebackground=BLUE_BUTTON_ACTIVE if main else GRAY1,
            activeforeground=WHITE,
            cursor="hand2",
        )
        button.bind("<Enter>", lambda _event: button.configure(state="active"))
        button.bind("<Leave>", lambda _event: button.configure(state="normal"))
        button.bind("<ButtonRelease-1>", lambda _event: self.commands[label]())
        return button

    def draw(self) -> None:
        """
        Draw the screen, if it is shown and not up to date.

        Must be called when the tile size or the background of the board changes.
        """
        tile_size = self.board_view.tile_size
        state = (tile_size, self.board_view.background)
        if not self.is_open() or state == self.drawn:
            return
        self.drawn = state

        self.delete("all")
        self.image = dark_board_image(self.board_view)
        self.create_image(0, 0, image=self.image, anchor="nw")
        middle = SIZE * tile_size / 2
        text_size = max(MIN_TEXT_SIZE, round(tile_size * 0.16))
        self._draw_text(self.title, tile_size * 1.1, round(tile_size * 0.42))
        self._draw_text(self.details, tile_size * 1.95, text_size)

        gap = round(tile_size * 0.12)
        for button in self.buttons.values():
            font = ("Helvetica", -text_size, "bold")
            button.configure(font=font, padx=text_size, pady=text_size // 2)
        widths = [button.winfo_reqwidth() for button in self.buttons.values()]
        x = middle - (sum(widths) + gap * (len(widths) - 1)) / 2
        for button, width in zip(self.buttons.values(), widths):
            self.create_window(x, tile_size * 2.85, window=button, anchor="w")
            x += width + gap

    def _draw_text(self, text: str, y: float, size: int) -> None:
        """Draw centered text with the given height in pixels."""
        self.create_text(
            SIZE * self.board_view.tile_size / 2,
            y,
            text=text,
            fill=WHITE,
            font=("Helvetica", -size, "bold"),
            justify="center",
        )
