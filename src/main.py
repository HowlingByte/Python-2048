"""
main.py
    Main window of the 2048 game.
    Author: Bryan-Sowanna Ing
"""

import signal
import sys
import tkinter
import tkinter.messagebox

import pygame

import high_score
from discord_status import DiscordStatus
from game import Game
from helpers import (
    GRAY1,
    GRAY2,
    GRAY3,
    GRAY4,
    MACOS,
    WHITE,
    create_menu,
    load_tile_image,
    set_window_icon,
    show_about,
    use_dark_title_bar,
)
from moves import SIZE
from paths import AUDIO

# Lower case Tk key names: arrow key, letter (ZQSD), then numeric keypad, whose
# names depend on the system and on Num Lock
KEYS = {
    "left": ("left", "q", "4", "kp_4", "kp_left"),
    "up": ("up", "z", "8", "kp_8", "kp_up"),
    "right": ("right", "d", "6", "kp_6", "kp_right"),
    "down": ("down", "s", "2", "kp_2", "kp_down"),
}
KEY_DIRECTIONS = {key: direction for direction, keys in KEYS.items() for key in keys}

BOARD_ROW = 5  # The rows above hold the menu and the game information
DEFAULT_TILE_SIZE = 150
MIN_TILE_SIZE = 75


class GameWindow:
    """Main window of the game."""

    def __init__(self):
        self.tile_size = DEFAULT_TILE_SIZE
        self.game = Game()
        self.high_score = high_score.load()
        self.discord = DiscordStatus()
        self.playing = True  # False while a dialog is open
        self.tile_images = {}
        self.resize_job = None  # Pending update of the tile size

        self.window = tkinter.Tk()
        self.window.withdraw()  # Hidden until it is ready
        set_window_icon(self.window)
        self.window.title("2048")
        use_dark_title_bar(self.window)

        self.sound_enabled = tkinter.BooleanVar(value=True)
        self.toggle_sound()

        self._create_menu()
        self._create_information()
        self._create_tiles()
        self._set_initial_size()
        self._bind_events()

        self.refresh()
        self.update_timer()
        self.window.deiconify()
        self.window.focus_force()

    # Interface

    def _create_menu(self) -> None:
        """Create the menu."""
        self.dropdown_menu, self.menu_bar = create_menu(self.window)
        if self.menu_bar:
            self.menu_bar.grid(row=0, columnspan=SIZE, sticky="ew")
        self.dropdown_menu.add_checkbutton(
            label="Son", variable=self.sound_enabled, command=self.toggle_sound
        )
        self.dropdown_menu.add_command(label="Recommencer", command=self.restart)
        self.dropdown_menu.add_command(
            label="Réinitialiser le score", command=self.reset_high_score
        )
        self.dropdown_menu.add_separator()
        self.dropdown_menu.add_command(label="Minimiser", command=self.minimize)
        self.dropdown_menu.add_command(label="Quitter", command=self.ask_quit)
        self.dropdown_menu.add_separator()
        self.dropdown_menu.add_command(label="À propos", command=show_about)

    def _create_information(self) -> None:
        """Create the high score, move count, score and timer labels."""
        self.high_score_text = tkinter.StringVar()
        self.move_count_text = tkinter.StringVar()
        self.score_text = tkinter.StringVar()
        self.timer_text = tkinter.StringVar()

        self.information_labels = []
        texts = (
            self.high_score_text,
            self.move_count_text,
            self.score_text,
            self.timer_text,
        )
        for row, text in enumerate(texts, start=1):
            label = tkinter.Label(
                self.window,
                textvariable=text,
                bg=GRAY2,
                fg=WHITE,
                font=("Helvetica", 10, "bold"),
            )
            label.grid(row=row, column=0, columnspan=SIZE, sticky="w")
            self.information_labels.append(label)

    def _create_tiles(self) -> None:
        """Create the grid of tiles."""
        self.window.configure(background=GRAY2)
        # The board stays centered in the space left by the rows above
        self.board_frame = tkinter.Frame(self.window, bg=GRAY2)
        self.board_frame.grid(row=BOARD_ROW, columnspan=SIZE)
        self.window.grid_rowconfigure(BOARD_ROW, weight=1)
        for col in range(SIZE):
            self.window.grid_columnconfigure(col, weight=1, uniform="column")

        self.tile_labels = []
        for row in range(SIZE):
            labels = [
                tkinter.Label(self.board_frame, bg=GRAY2, borderwidth=0)
                for _ in range(SIZE)
            ]
            for col, label in enumerate(labels):
                label.grid(row=row, column=col)
            self.tile_labels.append(labels)

    def _resize_cells(self) -> None:
        """Apply the tile size to the grid."""
        for index in range(SIZE):
            self.board_frame.grid_columnconfigure(index, minsize=self.tile_size)
            self.board_frame.grid_rowconfigure(index, minsize=self.tile_size)

    def _set_initial_size(self) -> None:
        """Give the window its default size, or a smaller one on a small screen."""
        self.window.update_idletasks()
        # Keep some space for the title bar and the taskbar
        available_height = int(self.window.winfo_screenheight() * 0.85)
        largest = (available_height - self.header_height()) // SIZE
        self.tile_size = max(MIN_TILE_SIZE, min(DEFAULT_TILE_SIZE, largest))
        self._resize_cells()

        self.window.minsize(*self.window_size(MIN_TILE_SIZE))
        width, height = self.window_size(self.tile_size)
        self.window.geometry(f"{width}x{height}")

    def _bind_events(self) -> None:
        """Connect the window events to the game."""
        self.window.protocol("WM_DELETE_WINDOW", self.ask_quit)
        self.window.bind_all("<KeyRelease>", self.on_key_release)
        signal.signal(signal.SIGINT, lambda *_args: self.quit())

        if MACOS:
            self.window.createcommand("::tk::mac::Quit", self.ask_quit)  # Cmd+Q

        self.window.bind("<Configure>", self.on_configure)
        self.window.bind("<FocusIn>", self.on_focus_in)
        self.window.bind("<FocusOut>", self.on_focus_out)

    def _set_colors(self, bar: str, background: str, text: str) -> None:
        """Set the colors of the menu bar, the background and the text."""
        if self.menu_bar:
            self.menu_bar.configure(bg=bar)
            for button in self.menu_bar.winfo_children():
                button.configure(bg=bar, fg=text)
        for label in self.information_labels:
            label.configure(bg=background, fg=text)
        for widget in (self.window, self.board_frame, *sum(self.tile_labels, [])):
            widget.configure(bg=background)

    # Display

    def tile_image(self, value: int):
        """Return the image of a tile, loaded only once."""
        if value not in self.tile_images:
            self.tile_images[value] = load_tile_image(value, self.tile_size)
        return self.tile_images[value]

    def refresh(self) -> None:
        """Update the tiles, the move count, the score and the high score."""
        self.refresh_tiles()

        score = self.game.score
        if score > self.high_score:
            self.high_score = score
            high_score.save(score)

        self.high_score_text.set(f"  Record : {self.high_score}")
        self.move_count_text.set(f"  Nombre de déplacements : {self.game.move_count}")
        self.score_text.set(f"  Score : {score}")
        self.refresh_timer()

    def refresh_tiles(self) -> None:
        """Update the images of the tiles."""
        for labels, values in zip(self.tile_labels, self.game.board):
            for label, value in zip(labels, values):
                label.configure(image=self.tile_image(value))

    def refresh_timer(self) -> None:
        """Update the timer label."""
        minutes, seconds = divmod(self.game.elapsed_seconds, 60)
        self.timer_text.set(f"  Timer : {minutes:02}:{seconds:02}")

    def update_timer(self) -> None:
        """Update the timer and the Discord status, every second."""
        self.refresh_timer()
        self.discord.update(
            self.game.score, self.game.largest_tile, self.game.start_time
        )
        self.window.after(1000, self.update_timer)

    # Size

    def header_height(self) -> int:
        """Return the height of the rows above the board."""
        return self.window.grid_bbox(0, 0, SIZE - 1, BOARD_ROW - 1)[3]

    def window_size(self, tile_size: int) -> tuple[int, int]:
        """Return the width and height of a window that fits the board exactly."""
        return SIZE * tile_size, self.header_height() + SIZE * tile_size

    def on_configure(self, event) -> None:
        """Plan an update of the tiles when the window size changes."""
        # Many events arrive during a resize: update the tiles at most every 15 ms
        if event.widget is self.window and self.resize_job is None:
            self.resize_job = self.window.after(15, self.resize_tiles)

    def resize_tiles(self) -> None:
        """Give the tiles the largest size that fits in the window."""
        self.resize_job = None
        tile_size = max(
            MIN_TILE_SIZE,
            min(
                self.window.winfo_width() // SIZE,
                (self.window.winfo_height() - self.header_height()) // SIZE,
            ),
        )
        if tile_size != self.tile_size:
            self.tile_size = tile_size
            self.tile_images.clear()
            self._resize_cells()
            self.refresh_tiles()

    # Sound

    def toggle_sound(self) -> None:
        """Start or stop the sound, depending on the menu checkbox."""
        if not self.sound_enabled.get():
            pygame.mixer.quit()
            return
        try:
            pygame.mixer.init()
        except pygame.error as error:  # For example, no audio device
            self.sound_enabled.set(False)
            print(f"Sound disabled: {error}")

    def play_sound(self, sound_file: str) -> None:
        """Play the given sound (file name in assets/audio)."""
        if self.sound_enabled.get():
            pygame.mixer.music.load(AUDIO / sound_file)
            pygame.mixer.music.play()

    # Events

    def on_focus_in(self, _event) -> None:
        """Use the normal colors when the window gains focus."""
        self._set_colors(bar=GRAY3, background=GRAY2, text=WHITE)

    def on_focus_out(self, _event) -> None:
        """Use darker colors when the window loses focus."""
        self._set_colors(bar=GRAY4, background=GRAY3, text=GRAY1)

    def on_key_release(self, event) -> None:
        """Play the move matching the released key."""
        direction = KEY_DIRECTIONS.get(event.keysym.lower())
        if direction is None or not self.playing:
            return

        moved, merged = self.game.play(direction)
        if not moved:
            return
        self.play_sound("merge.mp3" if merged else "move.mp3")
        self.refresh()

        # No key is handled while the dialogs are open
        self.playing = False
        self.check_win()
        self.check_loss()
        self.playing = True

    def check_win(self) -> None:
        """Announce the win once per game and offer to continue."""
        if self.game.win_announced or not self.game.is_won():
            return
        self.game.win_announced = True
        self.play_sound("win.mp3")
        tkinter.messagebox.showinfo("Gagné", self.summary("Vous avez gagné !"))
        if not tkinter.messagebox.askyesno("Continuer", "Voulez-vous continuer ?"):
            self.restart()

    def check_loss(self) -> None:
        """Announce the loss and start a new game."""
        if self.game.is_lost():
            self.play_sound("lose.mp3")
            tkinter.messagebox.showinfo("Perdu", self.summary("Vous avez perdu !"))
            self.restart()

    def summary(self, title: str) -> str:
        """Return the title followed by the move count, the score and the timer."""
        self.refresh_timer()
        texts = (self.move_count_text, self.score_text, self.timer_text)
        return "\n".join([title, *(text.get() for text in texts)])

    # Actions

    def restart(self) -> None:
        """Start a new game."""
        self.game.restart()
        self.refresh()

    def reset_high_score(self) -> None:
        """Reset the high score to the score of the current game."""
        self.high_score = 0
        self.refresh()

    def minimize(self) -> None:
        """Minimize the game to the taskbar."""
        self.window.iconify()

    def ask_quit(self) -> None:
        """Quit the game if the player confirms."""
        if tkinter.messagebox.askyesno("Quitter 2048", "Voulez-vous vraiment quitter ?"):
            self.quit()

    def quit(self) -> None:
        """Close the window and exit the program."""
        self.window.destroy()
        pygame.mixer.quit()
        sys.exit()

    def run(self) -> None:
        """Run the game until the window is closed."""
        self.window.mainloop()


def main() -> None:
    """Run the game."""
    GameWindow().run()


if __name__ == "__main__":
    main()
