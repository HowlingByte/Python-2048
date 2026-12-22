"""
menu.py
    Menu of the game, in dark colors on Windows and Linux.
    Author: Bryan-Sowanna Ing
"""

import tkinter

from helpers import BLUE, GRAY1, GRAY3, MACOS, WHITE


class DropdownMenu(tkinter.Frame):
    """
    Dark menu that opens inside the window, below its button.

    It replaces tkinter.Menu, whose border is always light on Windows. It has the
    same methods to add items.
    """

    def __init__(self, window: tkinter.Tk, button: tkinter.Label):
        super().__init__(window, bg=GRAY1, padx=1, pady=1)  # Thin gray border
        self.button = button
        self.items = {}  # Row of each item, by label

        button.bind("<Enter>", lambda _event: button.configure(state="active"))
        button.bind("<Leave>", lambda _event: button.configure(state="normal"))
        button.bind("<Button-1>", self.toggle)
        window.bind("<Button-1>", self.on_click, add="+")
        window.bind("<KeyPress>", self.close, add="+")
        window.bind("<FocusOut>", self.close, add="+")

    def add_command(self, label: str, command) -> None:
        """Add an item that calls command()."""
        self._add_item(label, tkinter.StringVar(self), command)

    def add_checkbutton(self, label: str, variable: tkinter.BooleanVar, command) -> None:
        """Add an item that switches the variable, then calls command()."""
        mark = tkinter.StringVar(self)

        def update_mark(*_args):
            mark.set("✓" if variable.get() else "")

        def switch():
            variable.set(not variable.get())
            command()

        variable.trace_add("write", update_mark)
        update_mark()
        self._add_item(label, mark, switch)

    def add_separator(self) -> None:
        """Add a line between two items."""
        line = tkinter.Frame(self, bg=GRAY1, height=1)
        line.pack(fill="x")

    def _add_item(self, label: str, mark: tkinter.StringVar, command) -> None:
        """Add a row with a mark and a label."""
        row = tkinter.Frame(self, bg=GRAY3)
        row.pack(fill="x")
        mark_label = tkinter.Label(row, textvariable=mark, width=3, bg=GRAY3, fg=WHITE)
        mark_label.pack(side="left")
        text_label = tkinter.Label(row, text=label, anchor="w", bg=GRAY3, fg=WHITE)
        text_label.pack(side="left", fill="x", expand=True, padx=(0, 20), pady=2)

        def set_background(color):
            for widget in (row, mark_label, text_label):
                widget.configure(bg=color)

        def run(_event):
            set_background(GRAY3)
            self.close()
            self.update_idletasks()  # Hide the menu before a dialog opens
            command()

        row.bind("<Enter>", lambda _event: set_background(BLUE))
        row.bind("<Leave>", lambda _event: set_background(GRAY3))
        for widget in (row, mark_label, text_label):
            widget.bind("<ButtonRelease-1>", run)
        self.items[label] = row

    def is_open(self) -> bool:
        """Return whether the menu is shown."""
        return self.winfo_manager() == "place"

    def toggle(self, _event=None) -> None:
        """Open the menu, or close it if it is open."""
        if self.is_open():
            self.close()
        else:
            bar = self.button.master
            self.place(x=bar.winfo_x(), y=bar.winfo_y() + bar.winfo_height())
            self.lift()

    def close(self, _event=None) -> None:
        """Hide the menu."""
        self.place_forget()

    def on_click(self, event) -> None:
        """Close the menu when the player clicks somewhere else."""
        clicked = str(event.widget)
        if clicked != str(self.button) and not clicked.startswith(str(self)):
            self.close()


def create_menu(window: tkinter.Tk):
    """
    Create an empty "Menu" menu.

    Return it with the dark bar that holds it, which the caller must place at the
    top of the window. There is no bar on macOS, where the system shows the menu.
    """
    if MACOS:
        menu_bar = tkinter.Menu(window)
        native_menu = tkinter.Menu(menu_bar, tearoff=0)
        menu_bar.add_cascade(label="Menu", menu=native_menu)
        window.configure(menu=menu_bar)
        return native_menu, None

    menu_bar = tkinter.Frame(window, bg=GRAY3, borderwidth=3)
    button = tkinter.Label(
        menu_bar,
        text="Menu",
        bg=GRAY3,
        fg=WHITE,
        activebackground=GRAY1,
        activeforeground=WHITE,
        padx=6,
        pady=3,
    )
    button.pack(side="left")
    return DropdownMenu(window, button), menu_bar
