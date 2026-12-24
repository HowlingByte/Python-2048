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
import storage
from board_view import BoardView
from discord_status import DiscordStatus
from game import WINNING_TILE
from helpers import (
    GRAY1,
    GRAY2,
    GRAY3,
    GRAY4,
    MACOS,
    WHITE,
    display_scale,
    set_window_icon,
    show_about,
    use_dark_title_bar,
    use_own_taskbar_icon,
    use_sharp_display,
)
from menu import create_menu
from moves import SIZE, swipe_direction
from overlay import Overlay
from paths import AUDIO
from points_label import PointsLabel

# Arrow keys, by Tk key name
KEY_DIRECTIONS = {"Left": "left", "Up": "up", "Right": "right", "Down": "down"}

BOARD_ROW = 5  # The rows above hold the menu and the game information
DEFAULT_TILE_SIZE = 150
MIN_TILE_SIZE = 75
MIN_SWIPE = 0.3  # Shortest swipe that plays a move, compared to the size of a tile


def format_time(seconds: int) -> str:
    """Return a time in minutes and seconds, such as "02:05"."""
    return f"{seconds // 60:02}:{seconds % 60:02}"


class GameWindow:
    """Main window of the game."""

    def __init__(self):
        self.tile_size = DEFAULT_TILE_SIZE
        self.game = storage.load_game()
        self.high_score = high_score.load()
        self.stats = storage.load_stats()
        self.discord = DiscordStatus()
        self.playing = True  # False from the last move until the overlay is closed
        self.resize_job = None  # Pending update of the tile size
        self.swipe_start = None  # Position of the mouse when its button was pressed

        self.window = tkinter.Tk()
        self.window.withdraw()  # Hidden until it is ready
        set_window_icon(self.window)
        self.window.title("2048")
        use_dark_title_bar(self.window)

        self.sound_enabled = tkinter.BooleanVar(value=storage.load_sound())
        self.toggle_sound()

        self._create_menu()
        self._create_information()
        self._create_board()
        self._set_initial_size()
        self._bind_events()

        self.refresh()
        if self.game.is_lost():  # The game was closed before starting a new one
            self.restart()
        if self.high_score == 0:
            # Create the file at the first start: check_executable.py waits for it
            high_score.save(0)
        self.update_timer()
        self.window.deiconify()
        self.window.focus_force()

    # Interface

    def _create_menu(self) -> None:
        """Create the menu."""
        self.dropdown_menu, self.menu_bar = create_menu(self.window)
        if self.menu_bar:
            self.menu_bar.grid(row=0, sticky="ew")
        self.dropdown_menu.add_checkbutton(
            label="Sound", variable=self.sound_enabled, command=self.change_sound
        )
        self.dropdown_menu.add_command(
            label=f"Undo ({'Cmd' if MACOS else 'Ctrl'}+Z)", command=self.undo
        )
        self.dropdown_menu.add_command(label="New game", command=self.ask_restart)
        self.dropdown_menu.add_command(label="Statistics", command=self.show_statistics)
        self.dropdown_menu.add_command(
            label="Reset high score", command=self.ask_reset_high_score
        )
        self.dropdown_menu.add_separator()
        self.dropdown_menu.add_command(label="Minimize", command=self.minimize)
        self.dropdown_menu.add_command(label="Quit", command=self.ask_quit)
        self.dropdown_menu.add_separator()
        self.dropdown_menu.add_command(label="About", command=show_about)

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
            label.grid(row=row, sticky="w")
            self.information_labels.append(label)
        score_label = self.information_labels[texts.index(self.score_text)]
        self.points_label = PointsLabel(score_label)

    def _create_board(self) -> None:
        """Create the board, centered in the space left by the rows above."""
        self.window.configure(background=GRAY2)
        self.window.grid_rowconfigure(BOARD_ROW, weight=1)
        self.window.grid_columnconfigure(0, weight=1)
        self.board_view = BoardView(
            self.window, self.game.board, self.tile_size, background=GRAY2
        )
        self.board_view.grid(row=BOARD_ROW)
        self.overlay = Overlay(self.board_view)

    def _set_initial_size(self) -> None:
        """Give the window its default size, or a smaller one on a small screen."""
        self.window.update_idletasks()
        # Keep some space for the title bar and the taskbar
        available_height = int(self.window.winfo_screenheight() * 0.85)
        largest = (available_height - self.header_height()) // SIZE
        default = round(DEFAULT_TILE_SIZE * display_scale(self.window))
        self.tile_size = max(MIN_TILE_SIZE, min(default, largest))
        self.board_view.set_tile_size(self.tile_size)

        self.window.minsize(*self.window_size(MIN_TILE_SIZE))
        width, height = self.window_size(self.tile_size)
        self.window.geometry(f"{width}x{height}")

    def _bind_events(self) -> None:
        """Connect the window events to the game."""
        self.window.protocol("WM_DELETE_WINDOW", self.ask_quit)
        self.window.bind_all("<KeyRelease>", self.on_key_release)
        self.window.bind("<KeyPress>", self.on_key_press, add="+")
        self.board_view.bind("<ButtonPress-1>", self.on_swipe_start)
        self.board_view.bind("<ButtonRelease-1>", self.on_swipe_end)
        modifier = "Command" if MACOS else "Control"
        for key in ("z", "Z"):  # Z when Caps Lock is on
            self.window.bind_all(f"<{modifier}-{key}>", lambda _event: self.undo())
        signal.signal(signal.SIGINT, lambda *_args: self.quit())

        if MACOS:
            self.window.createcommand("::tk::mac::Quit", self.ask_quit)  # Cmd+Q

        self.window.bind("<Configure>", self.on_configure)
        self.window.bind("<FocusIn>", self.on_focus_in)
        self.window.bind("<FocusOut>", self.on_focus_out, add="+")
        self.window.bind("<Unmap>", self.on_hide)
        self.window.bind("<Map>", self.on_show)

    def _set_colors(self, bar: str, background: str, text: str) -> None:
        """Set the colors of the menu bar, the background and the text."""
        if self.menu_bar:
            self.menu_bar.configure(bg=bar)
            for button in self.menu_bar.winfo_children():
                button.configure(bg=bar, fg=text)
        for label in self.information_labels:
            label.configure(bg=background, fg=text)
        self.window.configure(bg=background)
        self.board_view.set_background(background)
        self.overlay.draw()

    # Display

    def refresh(self) -> None:
        """Update the move count, the score and the high score, and save the game."""
        score = self.game.score
        if score > self.high_score:
            self.high_score = score
            high_score.save(score)

        self.high_score_text.set(f"  High score: {self.high_score}")
        self.move_count_text.set(f"  Moves: {self.game.move_count}")
        self.score_text.set(f"  Score: {score}")
        self.refresh_timer()
        storage.save_game(self.game)

    def refresh_timer(self) -> None:
        """Update the timer label."""
        self.timer_text.set(f"  Time: {format_time(self.game.elapsed_seconds)}")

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
        return self.window.grid_bbox(0, 0, 0, BOARD_ROW - 1)[3]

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
            self.board_view.set_tile_size(tile_size)
            self.overlay.draw()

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

    def change_sound(self) -> None:
        """Start or stop the sound, and remember this choice."""
        self.toggle_sound()
        storage.save_sound(self.sound_enabled.get())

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

    def on_hide(self, event) -> None:
        """Stop the timer when the window is minimized."""
        if event.widget is self.window:
            self.game.pause()

    def on_show(self, event) -> None:
        """Start the timer again when the window is back, unless the game is over."""
        if event.widget is self.window and not self.overlay.is_open():
            self.game.resume()

    def on_key_press(self, event) -> None:
        """Use the main button of the overlay with the Enter key."""
        if event.keysym in ("Return", "KP_Enter"):
            self.overlay.run_main_command()

    def on_key_release(self, event) -> None:
        """Play the move matching the released key."""
        direction = KEY_DIRECTIONS.get(event.keysym)
        if direction:
            self.play(direction)

    def on_swipe_start(self, event) -> None:
        """Remember where a swipe starts on the board, with the mouse or a finger."""
        self.swipe_start = (event.x, event.y)

    def on_swipe_end(self, event) -> None:
        """Play the move matching the swipe."""
        if self.swipe_start is None:
            return
        x, y = self.swipe_start
        self.swipe_start = None
        min_distance = MIN_SWIPE * self.tile_size
        direction = swipe_direction(event.x - x, event.y - y, min_distance)
        if direction:
            self.play(direction)

    def play(self, direction: str) -> None:
        """Play a move, unless the game waits for the overlay to be closed."""
        if not self.playing:
            return
        self.board_view.finish()  # Do not wait for the previous move
        score = self.game.score
        move = self.game.play(direction)
        if not move.moved:
            return
        self.play_sound("merge.mp3" if move.merged_cells else "move.mp3")
        self.refresh()
        if move.merged_cells:
            self.points_label.show(self.game.score - score)

        # After the last move, ignore the keys until the overlay is closed
        self.playing = not (self.game.is_lost() or self.is_new_win())
        self.board_view.animate(move, self.game.board, self.end_move)

    def is_new_win(self) -> bool:
        """Return whether the game is won and the player does not know it yet."""
        return self.game.is_won() and not self.game.win_announced

    def end_move(self) -> None:
        """Show the result if the last move won or lost the game."""
        if self.is_new_win():
            self.game.win_announced = True
            self.play_sound("win.mp3")
            commands = {"Keep playing": self.keep_playing, "New game": self.restart}
            tile = self.game.largest_tile
            title = "You won!" if tile == WINNING_TILE else f"{tile}!"
            self.show_overlay(title, self.result(), commands)
        elif self.game.is_lost():
            self.play_sound("lose.mp3")
            self.show_loss()
        else:
            self.playing = True

    def show_loss(self) -> None:
        """Tell the player that the game is lost."""
        commands = {"New game": self.restart, "Undo last move": self.undo}
        self.show_overlay("You lost!", self.result(), commands)

    def result(self) -> str:
        """Return the move count, the score and the time of the game."""
        self.refresh_timer()
        texts = (self.move_count_text, self.score_text, self.timer_text)
        return "\n".join(text.get().strip() for text in texts)

    def show_overlay(self, title: str, details: str, commands: dict) -> None:
        """Stop the game and show texts and buttons over the board."""
        self.playing = False
        self.game.pause()
        self.overlay.open(title, details, commands)

    def close_overlay(self) -> None:
        """Show the board again and let the player move."""
        self.overlay.close()
        self.game.resume()
        self.playing = True

    # Actions

    def restart(self) -> None:
        """Start a new game, after adding the current one to the statistics."""
        if self.game.move_count > 0:
            self.stats.add_game(self.game)
            storage.save_stats(self.stats)
        self.game.restart()
        self.points_label.hide()
        self.close_overlay()
        self.board_view.show(self.game.board)
        self.refresh()

    def ask_restart(self) -> None:
        """Start a new game, if the player agrees to lose the current one."""
        self.board_view.finish()
        nothing_to_lose = self.game.move_count == 0 or self.game.is_lost()
        if nothing_to_lose or tkinter.messagebox.askyesno(
            "New game", "Do you really want to abandon this game?"
        ):
            self.restart()

    def show_statistics(self) -> None:
        """Show the statistics of the finished games."""
        self.board_view.finish()
        stats = self.stats
        lines = (
            f"Games played: {stats.games}",
            f"Won: {stats.wins} ({stats.win_percentage}%)",
            f"Winning streak: {stats.streak} (best: {stats.best_streak})",
            f"Largest tile: {max(stats.largest_tile, self.game.largest_tile)}",
            f"Average time: {format_time(stats.average_seconds)}",
        )
        commands = {"Close": self.close_statistics}
        self.show_overlay("Statistics", "\n".join(lines), commands)

    def close_statistics(self) -> None:
        """Go back to the game, which can already be lost."""
        self.close_overlay()
        if self.game.is_lost():
            self.show_loss()

    def keep_playing(self) -> None:
        """Continue the game after a win, unless no move is possible."""
        self.close_overlay()
        self.end_move()

    def undo(self) -> None:
        """Take back the last move, even if it ended the game."""
        if self.game.undo():
            self.points_label.hide()
            self.close_overlay()
            self.board_view.show(self.game.board)  # Also drops the animation
            self.refresh()

    def ask_reset_high_score(self) -> None:
        """Reset the high score if the player confirms."""
        if tkinter.messagebox.askyesno(
            "Reset high score", "Do you really want to reset the high score?"
        ):
            self.reset_high_score()

    def reset_high_score(self) -> None:
        """Reset the high score to the score of the current game."""
        self.high_score = self.game.score
        high_score.save(self.high_score)
        self.refresh()

    def minimize(self) -> None:
        """Minimize the game to the taskbar."""
        self.window.iconify()

    def ask_quit(self) -> None:
        """Quit the game if the player confirms."""
        if tkinter.messagebox.askyesno("Quit 2048", "Do you really want to quit?"):
            self.quit()

    def quit(self) -> None:
        """Save the game, close the window and exit the program."""
        storage.save_game(self.game)
        self.window.destroy()
        pygame.mixer.quit()
        sys.exit()

    def run(self) -> None:
        """Run the game until the window is closed."""
        self.window.mainloop()


def main() -> None:
    """Run the game."""
    use_own_taskbar_icon()
    use_sharp_display()
    GameWindow().run()


if __name__ == "__main__":
    main()
