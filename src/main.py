"""
main.py
    Main file of the 2048 game.
    Author: Ahhj93
"""

# Import libraries
import tkinter
import tkinter.messagebox
import copy
import os
import signal
import time
import sys
import pygame
from PIL import Image, ImageTk

# Import game modules
import moves
from paths import AUDIO, ICON, HIGH_SCORE_FILE
from helpers import (
    GRAY1,
    GRAY2,
    GRAY3,
    GRAY4,
    BLUE3,
    RED,
    WHITE,
    enter_close_button,
    leave_close_button,
    random_tile,
    enter_minimize_button,
    leave_minimize_button,
    load_tile_image,
)
from window_size import choose_tile_size

# Start - Discord RPC
try:
    from pypresence import Presence, baseclient
    from pypresence.exceptions import PyPresenceException

    def find_discord(pipe=None):
        """
        Return the path of the Discord pipe on Windows, or None.

        pypresence checks it with os.path.exists(), which can return False
        even though the pipe exists.
        """
        prefix = f"discord-ipc-{'' if pipe is None else pipe}"
        for entry in os.scandir("\\\\.\\pipe\\"):
            if entry.name.startswith(prefix):
                return entry.path
        return None

    if sys.platform == "win32":
        baseclient.get_ipc_path = find_discord

    CLIENT_ID = "1111927811419164682"
    RPC = Presence(CLIENT_ID)
    try:
        RPC.connect()
        RPC_MODULE = True
    except (PyPresenceException, OSError) as error:
        RPC_MODULE = False
        print(f"Discord RPC disabled: {error}")
except ModuleNotFoundError:
    RPC_MODULE = False
    print("Module pypresence not found so the Discord RPC is not working")
# End - Discord RPC

# Initialize variables
board = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
tile_labels = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
tile_images = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
MOVE_COUNT = 0
LOST = False
WON = False
PLAYING = True

X: int | None = None
Y: int | None = None


def reset_high_score():
    """Reset the high score."""
    high_score_file = open(
        HIGH_SCORE_FILE, "w", encoding="utf-8"
    )  # Open record.txt for writing
    high_score_file.write("0")  # Write 0 to the file
    high_score_file.close()  # Close the file
    update_display()


def window_focus_in(_event):
    """Update the window colors when it gains focus."""

    title_bar.configure(bg=GRAY3)
    title_label.configure(bg=GRAY3, fg=WHITE)
    window_buttons_frame.configure(bg=GRAY3)
    close_button.configure(bg=GRAY3, fg=WHITE)
    minimize_button.configure(bg=GRAY3, fg=WHITE)
    icon_label.configure(bg=GRAY3)
    menu.configure(bg=GRAY3, fg=WHITE)
    dropdown_menu.configure(bg=GRAY3, fg=WHITE)
    window.configure(bg=GRAY2)
    high_score_label.configure(bg=GRAY2, fg=WHITE)
    move_count_label.configure(bg=GRAY2, fg=WHITE)
    score_label.configure(bg=GRAY2, fg=WHITE)
    timer_label.configure(bg=GRAY2, fg=WHITE)
    for row in range(4):
        for col in range(4):
            tile_labels[row][col].configure(bg=GRAY2)  # type: ignore


def window_focus_out(_event):
    """Update the window colors when it loses focus."""

    title_bar.configure(bg=GRAY4)
    title_label.configure(bg=GRAY4, fg=GRAY1)
    window_buttons_frame.configure(bg=GRAY4)
    close_button.configure(bg=GRAY4, fg=GRAY1)
    minimize_button.configure(bg=GRAY4, fg=GRAY1)
    icon_label.configure(bg=GRAY4)
    menu.configure(bg=GRAY4, fg=GRAY1)
    dropdown_menu.configure(bg=GRAY4, fg=GRAY1)
    window.configure(bg=GRAY3)
    high_score_label.configure(bg=GRAY3, fg=GRAY1)
    move_count_label.configure(bg=GRAY3, fg=GRAY1)
    score_label.configure(bg=GRAY3, fg=GRAY1)
    timer_label.configure(bg=GRAY3, fg=GRAY1)
    for row in range(4):
        for col in range(4):
            tile_labels[row][col].configure(bg=GRAY3)  # type: ignore


def update_timer(elapsed_seconds: int, timer_text: tkinter.StringVar):
    """
    Update the timer label and the Discord status every second.

    elapsed_seconds: elapsed time in seconds
    timer_text: variable shown in the timer label
    """
    global RPC_MODULE  # pylint: disable=global-statement

    minutes = f"0{elapsed_seconds//60}"[-2:]  # Get the minutes
    seconds = f"0{elapsed_seconds%60}"[-2:]  # Get the seconds
    timer_text.set(f"  Timer : {minutes}:{seconds}")  # Update the label
    elapsed_seconds = round(time.time() - START_TIME)  # Update the elapsed time

    if RPC_MODULE:
        score = (
            sum(board[0])
            + sum(board[1])
            + sum(board[2])
            + sum(board[3])
        )
        largest_tile = max(
            *board[0], *board[1], *board[2], *board[3]
        )
        try:
            RPC.update(
                details="Un jeu de puzzle numérique addictif",
                state="Score : " + str(score),
                start=START_TIME,
                large_image="logo",
                large_text="Python-2048",
                small_image=str(largest_tile),
                small_text="Plus grand nombre : " + str(largest_tile),
                buttons=[
                    {"label": "GitHub", "url": "https://github.com/Ryse93/Python-2048"}
                ],
            )
        except (PyPresenceException, OSError) as error:
            # Discord was closed: keep playing without it
            RPC_MODULE = False
            print(f"Discord RPC disabled: {error}")

    # Call update_timer() again after 1 second
    window.after(1000, lambda: [update_timer(elapsed_seconds, timer_text)])


def focus(_event):
    """Bring the window to the front and give it the focused colors."""

    window.focus_get()  # Get the window focus
    window.lift()  # Raise the window
    window_focus_in(None)


def minimize(_event):
    """Minimize the window."""

    window.withdraw()


def restore(_event):
    """Restore the window."""

    window.deiconify()


def sigint_handler(_signal, _frame):
    """Close the window without an error on KeyboardInterrupt."""

    window.destroy()  # Close the window
    pygame.mixer.quit()  # Close pygame
    sys.exit()  # Exit the program


def start_moving_window(event):
    """Store the mouse position at the start of a drag."""
    global X, Y  # pylint: disable=global-statement # Get the x and y variables
    X = event.x  # Get the mouse x position
    Y = event.y  # Get the mouse y position


def stop_moving_window(_event):
    """Clear the stored mouse position at the end of a drag."""
    global X, Y  # pylint: disable=global-statement # Get the x and y variables
    X = None  # Reset x
    Y = None  # Reset y


def move_window(event):
    """Move the window with the mouse."""

    delta_x = (
        event.x - X
    )  # Distance from the mouse position at the start of the drag
    delta_y = (
        event.y - Y
    )  # Distance from the mouse position at the start of the drag
    new_x = (
        window.winfo_x() + delta_x
    )  # New window position, based on that distance
    new_y = (
        window.winfo_y() + delta_y
    )  # New window position, based on that distance
    window.geometry(f"+{new_x}+{new_y}")  # Move the window


def quit_game():
    """Ask for confirmation, then close Tkinter and pygame."""

    # Ask for confirmation
    if tkinter.messagebox.askyesno(
        "Quitter 2048", "Voulez-vous vraiment quitter ?", icon="question"
    ):
        window.destroy()  # Close the window
        pygame.mixer.quit()  # Close pygame
        sys.exit()  # Exit the program


def toggle_sound():
    """Start or stop pygame.mixer depending on sound_enabled."""

    # If sound_enabled is True
    if sound_enabled.get():
        pygame.mixer.init()  # Initialize pygame.mixer
    else:  # Otherwise
        pygame.mixer.quit()  # Stop pygame.mixer


def play_sound(sound_file: str):
    """Play the given sound (file name in assets/audio)."""

    # If sound_enabled is True
    if sound_enabled.get():
        pygame.mixer.music.load(AUDIO / sound_file)  # Load the sound
        pygame.mixer.music.play(loops=0)  # Play the sound


def update_display():
    """Update the tiles, the move count, the score and the high score."""

    for row in range(4):
        # Create the images
        for col in range(4):
            tile_images[row][col] = load_tile_image(board[row][col], tile_size)  # type: ignore # Create the images
            tile_labels[row][col].configure(image=tile_images[row][col])  # type: ignore
            tile_labels[row][col].image = tile_images[row][col]  # type: ignore

    # Show the number of moves
    move_count_var.set(f"  Nombre de déplacement : {MOVE_COUNT}")

    # Show the score (sum of the board)
    score = (
        sum(board[0])
        + sum(board[1])
        + sum(board[2])
        + sum(board[3])
    )
    score_var.set(f"  Score : {score}")

    # Show the high score
    try:
        with open(HIGH_SCORE_FILE, "r", encoding="utf-8") as file:
            high_score = int(file.read())
    except FileNotFoundError:  # First game: no high score yet
        high_score = 0
    if score > high_score:
        high_score_file = open(HIGH_SCORE_FILE, "w", encoding="utf-8")
        high_score_file.write(str(score))
        high_score_file.close()
        high_score = score
    high_score_var.set(f"  Record score : {high_score}")


def restart():
    """Restart the game."""

    # Global variables
    global MOVE_COUNT  # pylint: disable=global-statement
    global LOST  # pylint: disable=global-statement
    global START_TIME  # pylint: disable=global-statement

    # Reset the board
    for row in range(4):
        board[row] = [0, 0, 0, 0]

    # Reset the number of moves
    MOVE_COUNT = 0
    # Reset the lost flag
    LOST = False
    # Reset the start time
    START_TIME = int(time.time())

    # Place two 2 tiles on the board
    start_tiles = 0
    while start_tiles < 2:
        random_x, random_y = random_tile()
        if board[random_y][random_x] == 0:
            board[random_y][random_x] = 2
            start_tiles += 1

    # Show the game
    update_display()


def on_key_release(event):
    """Handle a key release: move the tiles, then check for a win or a loss."""

    # Global variables
    global LOST  # pylint: disable=global-statement
    global WON  # pylint: disable=global-statement
    global MOVE_COUNT  # pylint: disable=global-statement
    global PLAYING  # pylint: disable=global-statement

    # Local variables
    has_empty_tile = False
    tile_added = False
    can_move = False
    move_done = False

    # An empty tile means a move is possible
    for row in range(0, 4):
        for col in range(0, 4):
            if board[row][col] == 0:
                has_empty_tile = True
                can_move = True

    # Try each direction on a copy of the board
    board_left = copy.deepcopy(board)
    moved_left, merged_left = moves.left(board_left)

    board_up = copy.deepcopy(board)
    moved_up, merged_up = moves.up(board_up)

    board_right = copy.deepcopy(board)
    moved_right, merged_right = moves.right(board_right)

    board_down = copy.deepcopy(board)
    moved_down, merged_down = moves.down(board_down)

    if (
        moved_left
        or moved_up
        or moved_right
        or moved_down
        or merged_left
        or merged_up
        or merged_right
        or merged_down
    ):
        can_move = True

    # No possible move: the game is lost
    if not can_move and not LOST and PLAYING:
        LOST = True
        play_sound("lose.mp3")
        PLAYING = False
        if tkinter.messagebox.showinfo(
            "Perdu",
            f"Vous avez perdu !\n{move_count_var.get()}\n{score_var.get()}\n{timer.get()}",
            icon="info",
        ):
            restart()
            PLAYING = True

    elif can_move and PLAYING:
        # Get the key code of the pressed key
        keycode = event.keycode

        # 37 Left arrow
        # 81 Q
        # 100 Numeric keypad left
        if (
            (keycode == 37 or keycode == 81 or keycode == 100)
            and (moved_left or merged_left)
            and board != board_left
        ):
            moves.left(board)
            move_done = True

            if merged_left:
                play_sound("merge.mp3")  # Play the merge sound
            else:
                # Play the move sound
                play_sound("move.mp3")

        # 38 Up arrow
        # 90 Z
        # 104 Numeric keypad up
        elif (
            (keycode == 38 or keycode == 90 or keycode == 104)
            and (moved_up or merged_up)
            and board != board_up
        ):
            moves.up(board)
            move_done = True

            if merged_up:
                play_sound("merge.mp3")  # Play the merge sound
            else:
                # Play the move sound
                play_sound("move.mp3")

        # 39 Right arrow
        # 68 D
        # 102 Numeric keypad right
        elif (
            (keycode == 39 or keycode == 68 or keycode == 102)
            and (moved_right or merged_right)
            and board != board_right
        ):
            moves.right(board)
            move_done = True

            if merged_right:
                play_sound("merge.mp3")  # Play the merge sound
            else:
                # Play the move sound
                play_sound("move.mp3")

        # 40 Down arrow
        # 83 S
        # 98 Numeric keypad down
        elif (
            (keycode == 40 or keycode == 83 or keycode == 98)
            and (moved_down or merged_down)
            and board != board_down
        ):
            moves.down(board)
            move_done = True

            if merged_down:
                play_sound("merge.mp3")  # Play the merge sound
            else:
                # Play the move sound
                play_sound("move.mp3")

    if has_empty_tile and move_done:
        # Add a new 2 tile
        while not tile_added:
            random_x, random_y = random_tile()
            if board[random_y][random_x] == 0:
                board[random_y][random_x] = 2
                tile_added = True

        # Add 1 to the move counter
        MOVE_COUNT += 1

    # Show the board values in the window
    update_display()

    # Check if 2048 is reached
    for row in range(4):
        if 2048 in board[row] and not WON and PLAYING:
            PLAYING = False
            WON = True
            # Winning sound
            play_sound("win.mp3")
            # Victory message
            tkinter.messagebox.showinfo(
                "Gagné",
                f"Vous avez gagné !\n{move_count_var.get()} \
                \n{score_var.get()} \
                \n{timer.get()}",
                icon="info",
            )
            # Ask the player whether to continue
            if not tkinter.messagebox.askyesno(
                "Continuer", "Voulez-vous continuez ?", icon="question"
            ):
                restart()
                PLAYING = True
            else:
                PLAYING = True


# Main
# Place two 2 tiles on the board
START_TILES = 0
while START_TILES < 2:
    RANDOM_X, RANDOM_Y = random_tile()
    if board[RANDOM_Y][RANDOM_X] == 0:
        board[RANDOM_Y][RANDOM_X] = 2
        START_TILES += 1

# Ask the player for the window size
tile_size = choose_tile_size()

# Create the Tkinter window
root = tkinter.Tk()
root.attributes("-alpha", 0.0)
root.bind("<Unmap>", minimize)
root.bind("<Map>", restore)
window = tkinter.Toplevel(root)

root.iconbitmap(str(ICON))  # Window icon
root.title("2048")  # Window title

# Window settings
window.iconbitmap(str(ICON))  # Window icon
window.title("2048")  # Window title
window.resizable(False, False)  # Prevent resizing
window.geometry("+0+0")  # Window position

# Remove the Windows title bar
window.overrideredirect(True)
# window.attributes("-topmost", True) # Keep the window on top

# Custom title bar replacing the Windows one
title_bar = tkinter.Frame(window, bg=GRAY3, borderwidth=1)
title_bar.grid(row=0, columnspan=4, sticky="nsew")
title_bar.bind("<ButtonPress-1>", start_moving_window)
title_bar.bind("<ButtonRelease-1>", stop_moving_window)
title_bar.bind("<B1-Motion>", move_window)

# Title in the title bar
title_label = tkinter.Label(window, text="  2048", bg=GRAY3, fg="white")
title_label.grid(row=0, column=1, columnspan=2)
title_label.bind("<ButtonPress-1>", start_moving_window)
title_label.bind("<ButtonRelease-1>", stop_moving_window)
title_label.bind("<B1-Motion>", move_window)

# Close and minimize buttons in the title bar
window_buttons_frame = tkinter.Frame(window, bg=GRAY3, borderwidth=2)
window_buttons_frame.grid(row=0, columnspan=4, sticky="ne")
close_button = tkinter.Button(
    window_buttons_frame,
    text="    X    ",
    command=quit_game,
    bg=GRAY3,
    fg="white",
    activebackground=RED,
    activeforeground="white",
    borderwidth=0,
    font=("Arial", 12),
)
close_button.grid(row=0, column=1, sticky="ne")
close_button.bind("<Enter>", enter_close_button)
close_button.bind("<Leave>", leave_close_button)
minimize_button = tkinter.Button(
    window_buttons_frame,
    text="    —    ",
    command=lambda: [window.withdraw(), root.iconify()],
    bg=GRAY3,
    fg="white",
    activebackground=GRAY1,
    activeforeground="white",
    borderwidth=0,
    font=("Arial", 12),
)
minimize_button.grid(row=0, column=0, sticky="ne")
minimize_button.bind("<Enter>", enter_minimize_button)
minimize_button.bind("<Leave>", leave_minimize_button)

# Icon in the title bar
icon = Image.open(ICON)
icon = icon.resize((16, 16))
icon = ImageTk.PhotoImage(icon)
icon_label = tkinter.Label(title_bar, image=icon, bg=GRAY3)
icon_label.grid(row=0, column=0, padx=5, pady=5)
icon_label.bind("<ButtonPress-1>", start_moving_window)
icon_label.bind("<ButtonRelease-1>", stop_moving_window)
icon_label.bind("<B1-Motion>", move_window)

# Create the Menu tab
menu = tkinter.Menubutton(
    title_bar,
    text="Menu",
    bg=GRAY3,
    activebackground=GRAY1,
    activeforeground="white",
    foreground="white",
)
menu.grid(row=0, column=1)

# Create a dropdown menu
dropdown_menu = tkinter.Menu(
    menu, background=GRAY2, foreground=WHITE, tearoff=0, activebackground=BLUE3
)

# Add a sound checkbox to the menu
sound_enabled = tkinter.BooleanVar()
sound_enabled.set(True)
dropdown_menu.add_checkbutton(
    label="Son", onvalue=True, offvalue=False, variable=sound_enabled, command=toggle_sound()  # type: ignore
)

# Add a restart button to the menu
dropdown_menu.add_command(label="Recommencer", command=restart)

# Add a reset high score button to the menu
dropdown_menu.add_command(label="Reinitialiser le score", command=reset_high_score)

# Add a separator
dropdown_menu.add_separator()

# Add a minimize button to the menu
dropdown_menu.add_command(
    label="Minimiser", command=lambda: [window.withdraw(), root.iconify()]
)

# Add a quit button to the menu
dropdown_menu.add_command(label="Quitter", command=quit_game)

# Add a separator
dropdown_menu.add_separator()

# Add an about button to the menu
dropdown_menu.add_command(
    label="À propos",
    command=lambda: [
        tkinter.messagebox.showinfo(
            "À propos",
            "Python-2048\n\nCréé par :\n\n- Ryse93\n\nVersion : 10.0 (S10)",
            icon="info",
        )
    ],
)

# Attach the dropdown menu to the Menu tab
menu.configure(menu=dropdown_menu)

# Tile labels
for i in range(4):
    for j in range(4):
        tile_images[i][j] = load_tile_image(  # type: ignore # Create the images
            board[i][j], tile_size
        )
        tile_labels[i][j] = tkinter.Label(  # type: ignore # Create the tile
            window, image=tile_images[i][j], bg=GRAY2 # type: ignore
        )
        # Place the tile in the window grid
        tile_labels[i][j].grid(row=i + 6, column=j)  # type: ignore

# High score label
high_score_var = tkinter.StringVar()
high_score_label = tkinter.Label(
    window,
    textvariable=high_score_var,
    bg=GRAY2,
    fg="white",
    font=("Helvetica", 10, "bold"),
)
high_score_label.grid(row=2, column=0, columnspan=4, sticky="w")

# Move count label
move_count_var = tkinter.StringVar()
move_count_var.set(f"  Nombre de déplacement : {MOVE_COUNT}")
move_count_label = tkinter.Label(
    window,
    textvariable=move_count_var,
    bg=GRAY2,
    fg="white",
    font=("Helvetica", 10, "bold"),
)
move_count_label.grid(row=3, column=0, columnspan=4, sticky="w")

# Score label
score_var = tkinter.StringVar()
score_var.set(f"  Score : {0}")
score_label = tkinter.Label(
    window,
    textvariable=score_var,
    bg=GRAY2,
    fg="white",
    font=("Helvetica", 10, "bold"),
)
score_label.grid(row=4, column=0, columnspan=4, sticky="w")

# Timer
START_TIME: int = int(time.time())
elapsed: int = round(time.time() - START_TIME)
timer = tkinter.StringVar()
timer.set(str(elapsed))
timer_label = tkinter.Label(
    window, textvariable=timer, bg=GRAY2, fg="white", font=("Helvetica", 10, "bold")
)
timer_label.grid(row=5, column=0, columnspan=4, sticky="w")
update_timer(elapsed, timer)

# Show the board
update_display()

# Spacing between tiles
for i in range(4):
    window.grid_columnconfigure(i, minsize=tile_size)
    window.grid_rowconfigure(i + 6, minsize=tile_size)

# Background color
window.configure(background=GRAY2)

# Run quit_game() when the window is closed
window.protocol("WM_DELETE_WINDOW", quit_game)

# Listen for key presses
window.bind_all("<KeyRelease>", on_key_release)

# Handle KeyboardInterrupt
signal.signal(signal.SIGINT, sigint_handler)

# Bring the window to the front with focus
window.focus_force()
window.lift()

# Detect when the window gains or loses focus
root.bind("<FocusIn>", focus)
root.bind("<FocusOut>", window_focus_out)
window.bind("<FocusIn>", window_focus_in)
window.bind("<FocusOut>", window_focus_out)

# Mainloop
window.mainloop()
