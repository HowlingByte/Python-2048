"""
window_size.py
    Window size dialog shown before the game.
    Author: Ahhj93
"""

# Import libraries
import tkinter
import tkinter.messagebox
import signal
import sys
from PIL import Image, ImageTk

# Import game modules
from paths import ICON, LOGO
from helpers import (
    GRAY1,
    GRAY2,
    GRAY3,
    GRAY4,
    BLUE2,
    BLUE3,
    RED,
    WHITE,
    enter_close_button,
    leave_close_button,
    enter_button,
    leave_button,
)

X: int | None = None
Y: int | None = None


def choose_tile_size() -> int:
    """Ask the player for a window size and return the matching tile size in pixels."""

    def sigint_handler(_signal, _frame):
        """Close the window without an error on KeyboardInterrupt."""
        window.destroy()
        sys.exit()

    def start_moving_window(event):
        """Store the mouse position at the start of a drag."""
        global X, Y  # pylint: disable=W0603 # Get the x and y variables
        X = event.x  # Get the mouse x position
        Y = event.y  # Get the mouse y position

    def stop_moving_window(_event):
        """Clear the stored mouse position at the end of a drag."""
        global X, Y  # pylint: disable=W0603 # Get the x and y variables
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

    # Create the Tkinter window
    window = tkinter.Tk()

    # Window settings
    window.iconbitmap(str(ICON))  # Window icon
    window.title("2048")  # Window title
    window.geometry("280x370+100+100")  # Window size
    window.configure(background=GRAY4)  # Background color
    window.overrideredirect(True)
    window.attributes("-topmost", True)  # Keep the window on top

    # Custom title bar replacing the Windows one
    title_bar = tkinter.Frame(window, bg=GRAY3, borderwidth=2)
    title_bar.pack(side="top", fill="x")
    title_bar.bind("<ButtonPress-1>", start_moving_window)
    title_bar.bind("<ButtonRelease-1>", stop_moving_window)
    title_bar.bind("<B1-Motion>", move_window)

    # Icon in the title bar
    icon = Image.open(ICON)
    icon = icon.resize((16, 16))
    icon = ImageTk.PhotoImage(icon)
    icone_label = tkinter.Label(title_bar, image=icon, bg=GRAY3)
    icone_label.pack(side="left", padx=5, pady=5)
    icone_label.bind("<ButtonPress-1>", start_moving_window)
    icone_label.bind("<ButtonRelease-1>", stop_moving_window)
    icone_label.bind("<B1-Motion>", move_window)

    # Title in the title bar
    title_label = tkinter.Label(title_bar, text="  2048", bg=GRAY3, fg=WHITE)
    title_label.pack(side="left")
    title_label.bind("<ButtonPress-1>", start_moving_window)
    title_label.bind("<ButtonRelease-1>", stop_moving_window)
    title_label.bind("<B1-Motion>", move_window)

    # Close button
    close_button = tkinter.Button(
        title_bar,
        text="    X    ",
        command=lambda: [window.destroy(), sys.exit()],
        bg=GRAY3,
        fg=WHITE,
        activebackground=RED,
        activeforeground=WHITE,
        borderwidth=0,
        font=("Arial", 12),
    )
    close_button.pack(side="right")  # pylint: disable=W0101
    close_button.bind("<Enter>", enter_close_button)
    close_button.bind("<Leave>", leave_close_button)

    # Menu bar
    menu_bar = tkinter.Frame(window, borderwidth=3, bg=GRAY3)
    menu_bar.pack(side="top", fill="x")

    # Create the Menu tab
    menu = tkinter.Menubutton(
        menu_bar,
        text="Menu",
        bg=GRAY3,
        activebackground=GRAY1,
        activeforeground=WHITE,
        foreground=WHITE,
    )
    menu.pack(side="left")

    # Create a dropdown menu
    dropdown_menu = tkinter.Menu(
        menu, background=GRAY2, foreground=WHITE, activebackground=BLUE3, tearoff=0
    )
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

    # Image
    logo = tkinter.PhotoImage(file=str(LOGO))
    logo_label = tkinter.Label(window, image=logo, bg=GRAY4)
    logo_label.pack(pady=10)

    # Text
    text = tkinter.Label(
        window,
        text=f"Veuillez choisir la taille de la fenêtre\nVotre écran a une résolution {window.winfo_screenwidth()}x{window.winfo_screenheight()}",
        bg="#1E1E1E",
        fg=WHITE,
    )
    text.pack()

    # Create the size menu
    option_list = [
        "800x876",
        "600x676",
        "400x476",
    ]
    selected_size = tkinter.StringVar(window)
    size_menu = tkinter.OptionMenu(window, selected_size, *option_list)
    size_menu.config(
        background=GRAY3,
        activebackground=GRAY3,
        foreground=WHITE,
        activeforeground=WHITE,
        borderwidth=0,
        bd=0,
        highlightthickness=0,
        width=20,
        border=0,
    )
    size_menu["menu"].config(
        background=GRAY3,
        activebackground=BLUE3,
        foreground=WHITE,
        activeforeground=WHITE,
        borderwidth=0,
        bd=0,
    )
    size_menu.pack(pady=10)

    default_found = False
    for option in option_list:
        if (
            int(option.split("x", maxsplit=1)[0]) > window.winfo_screenwidth()
            or int(option.split("x")[1]) > window.winfo_screenheight()
        ):
            size_menu["menu"].entryconfig(option, state="disabled")

        elif not default_found:
            default_found = True
            selected_size.set(option)

    # Confirm button
    confirm_button = tkinter.Button(
        window,
        text="   Valider   ",
        command=window.destroy,
        borderwidth=0,
        bg=BLUE2,
        fg=WHITE,
        font=("Helvetica", 10),
    )
    confirm_button.pack()
    confirm_button.bind("<Enter>", enter_button)
    confirm_button.bind("<Leave>", leave_button)

    # Exit the program when the window is closed
    window.protocol("WM_DELETE_WINDOW", lambda: [window.destroy(), sys.exit()])

    # Handle KeyboardInterrupt
    signal.signal(signal.SIGINT, sigint_handler)  # pylint: disable=W0101

    # Run the window
    window.mainloop()

    # Get the tile size
    return int(int(selected_size.get().split("x")[0]) / 4)
