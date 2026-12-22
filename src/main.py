"""
main.py
    Main window of the 2048 game.
    Author: Ahhj93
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
    load_tile_image,
    load_title_icon,
    make_draggable,
    set_window_icon,
    show_about,
)
from moves import SIZE
from paths import AUDIO
from window_size import choose_tile_size

# Lower case Tk key names: arrow key, letter (ZQSD), then numeric keypad, whose
# names depend on the system and on Num Lock
KEYS = {
    "left": ("left", "q", "4", "kp_4", "kp_left"),
    "up": ("up", "z", "8", "kp_8", "kp_up"),
    "right": ("right", "d", "6", "kp_6", "kp_right"),
    "down": ("down", "s", "2", "kp_2", "kp_down"),
}
KEY_DIRECTIONS = {key: direction for direction, keys in KEYS.items() for key in keys}

FIRST_TILE_ROW = 6  # The rows above hold the title bar and the game information


class GameWindow:
    """Main window of the game."""

    def __init__(self, tile_size: int):
        self.tile_size = tile_size
        self.game = Game()
        self.high_score = high_score.load()
        self.discord = DiscordStatus()
        self.playing = True  # False while a dialog is open
        self.tile_images = {}

        self.root = tkinter.Tk()
        if WINDOWS:
            # Without the Windows title bar, the window has no taskbar icon:
            # the invisible root window provides it
            self.root.attributes("-alpha", 0.0)
            self.window = tkinter.Toplevel(self.root)
            self.window.geometry("+0+0")
            self.window.overrideredirect(True)
        else:
            self.window = self.root
        for window in {self.root, self.window}:
            set_window_icon(window)
            window.title("2048")
        self.window.resizable(False, False)

        self.sound_enabled = tkinter.BooleanVar(value=True)
        self.toggle_sound()

        # Widgets whose colors follow the focus of the title bar
        self.bar_widgets = []
        self.bar_text_widgets = []
        if WINDOWS:
            self._create_title_bar()
        self._create_menu()
        self._create_information()
        self._create_tiles()
        self._bind_events()

        self.refresh()
        self.update_timer()

    # Interface

    def _create_title_bar(self) -> None:
        """Create the custom title bar replacing the Windows one."""
        self.title_bar = tkinter.Frame(self.window, bg=GRAY3, borderwidth=1)
        self.title_bar.grid(row=0, columnspan=SIZE, sticky="nsew")

        self.title_label = tkinter.Label(
            self.window, text="  2048", bg=GRAY3, fg=WHITE
        )
        self.title_label.grid(row=0, column=1, columnspan=2)

        self.window_buttons_frame = tkinter.Frame(self.window, bg=GRAY3, borderwidth=2)
        self.window_buttons_frame.grid(row=0, columnspan=SIZE, sticky="ne")
        self.minimize_button = self._create_window_button(
            "    —    ", self.minimize, GRAY1, column=0
        )
        self.close_button = self._create_window_button(
            "    X    ", self.ask_quit, RED, column=1
        )

        self.icon = load_title_icon()
        self.icon_label = tkinter.Label(self.title_bar, image=self.icon, bg=GRAY3)
        self.icon_label.grid(row=0, column=0, padx=5, pady=5)

        make_draggable(self.window, self.title_bar, self.title_label, self.icon_label)
        self.bar_widgets += [
            self.title_bar,
            self.window_buttons_frame,
            self.icon_label,
        ]
        self.bar_text_widgets += [
            self.title_label,
            self.close_button,
            self.minimize_button,
        ]

    def _create_window_button(self, text, command, color, column) -> tkinter.Button:
        """Create a button of the title bar."""
        button = tkinter.Button(
            self.window_buttons_frame,
            text=text,
            command=command,
            bg=GRAY3,
            fg=WHITE,
            activebackground=color,
            activeforeground=WHITE,
            borderwidth=0,
            font=("Arial", 12),
        )
        button.grid(row=0, column=column, sticky="ne")
        add_hover(button, color)
        return button

    def _create_menu(self) -> None:
        """Create the menu: in the custom title bar on Windows, in a menu bar elsewhere."""
        if WINDOWS:
            self.menu = tkinter.Menubutton(
                self.title_bar,
                text="Menu",
                bg=GRAY3,
                activebackground=GRAY1,
                activeforeground=WHITE,
                foreground=WHITE,
            )
            self.menu.grid(row=0, column=1)
            self.bar_text_widgets.append(self.menu)
        else:
            self.menu = tkinter.Menu(self.window)
            self.window.configure(menu=self.menu)

        self.dropdown_menu = tkinter.Menu(
            self.menu,
            background=GRAY2,
            foreground=WHITE,
            tearoff=0,
            activebackground=BLUE3,
        )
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
        self.bar_text_widgets.append(self.dropdown_menu)

        if WINDOWS:
            self.menu.configure(menu=self.dropdown_menu)
        else:
            self.menu.add_cascade(label="Menu", menu=self.dropdown_menu)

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
        for row, text in enumerate(texts, start=2):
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
        self.tile_labels = []
        for row in range(SIZE):
            self.window.grid_columnconfigure(row, minsize=self.tile_size)
            self.window.grid_rowconfigure(row + FIRST_TILE_ROW, minsize=self.tile_size)
            labels = [tkinter.Label(self.window, bg=GRAY2) for _ in range(SIZE)]
            for col, label in enumerate(labels):
                label.grid(row=row + FIRST_TILE_ROW, column=col)
            self.tile_labels.append(labels)

    def _bind_events(self) -> None:
        """Connect the window events to the game."""
        self.window.protocol("WM_DELETE_WINDOW", self.ask_quit)
        self.window.bind_all("<KeyRelease>", self.on_key_release)
        signal.signal(signal.SIGINT, lambda *_args: self.quit())

        if WINDOWS:
            # The game window follows its taskbar icon
            self.root.bind("<Unmap>", lambda _event: self.window.withdraw())
            self.root.bind("<Map>", lambda _event: self.window.deiconify())
            self.root.bind("<FocusIn>", self.on_root_focus)
            self.root.bind("<FocusOut>", self.on_focus_out)
        elif MACOS:
            self.window.createcommand("::tk::mac::Quit", self.ask_quit)  # Cmd+Q

        self.window.focus_force()
        self.window.lift()
        self.window.bind("<FocusIn>", self.on_focus_in)
        self.window.bind("<FocusOut>", self.on_focus_out)

    def _set_colors(self, bar: str, background: str, text: str) -> None:
        """Set the colors of the title bar, the background and the text."""
        for widget in self.bar_widgets:
            widget.configure(bg=bar)
        for widget in self.bar_text_widgets:
            widget.configure(bg=bar, fg=text)
        for label in self.information_labels:
            label.configure(bg=background, fg=text)
        for widget in (self.window, *sum(self.tile_labels, [])):
            widget.configure(bg=background)

    # Display

    def tile_image(self, value: int):
        """Return the image of a tile, loaded only once."""
        if value not in self.tile_images:
            self.tile_images[value] = load_tile_image(value, self.tile_size)
        return self.tile_images[value]

    def refresh(self) -> None:
        """Update the tiles, the move count, the score and the high score."""
        for labels, values in zip(self.tile_labels, self.game.board):
            for label, value in zip(labels, values):
                label.configure(image=self.tile_image(value))

        score = self.game.score
        if score > self.high_score:
            self.high_score = score
            high_score.save(score)

        self.high_score_text.set(f"  Record : {self.high_score}")
        self.move_count_text.set(f"  Nombre de déplacements : {self.game.move_count}")
        self.score_text.set(f"  Score : {score}")
        self.refresh_timer()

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

    def on_root_focus(self, event) -> None:
        """Bring the game to the front when it is selected in the taskbar."""
        self.window.lift()
        self.on_focus_in(event)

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
        if WINDOWS:
            self.window.withdraw()
        self.root.iconify()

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
    """Ask for the window size, then run the game."""
    GameWindow(choose_tile_size()).run()


if __name__ == "__main__":
    main()
