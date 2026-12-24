"""
points_label.py
    Points of the last move, shown next to the score.
    Author: Bryan-Sowanna Ing
"""

import time
import tkinter

from helpers import mix_colors

DURATION = 0.9  # Seconds
FRAME_DELAY = 20  # Milliseconds between two frames
RISE = 0.7  # Distance, compared to the height of the score


class PointsLabel(tkinter.Label):
    """Points that rise and fade on the right of the score."""

    def __init__(self, score_label: tkinter.Label):
        super().__init__(
            score_label.master, font=score_label["font"], borderwidth=0, pady=0
        )
        self.score_label = score_label
        self.job = None  # Next frame of the animation

    def show(self, points: int) -> None:
        """Show the points, replacing the previous ones."""
        self.hide()
        self.configure(text=f"+{points}")
        start = time.perf_counter()

        def frame():
            progress = (time.perf_counter() - start) / DURATION
            if progress >= 1:
                self.hide()
                return
            # Tk has no transparent text: mix its color with the background instead
            background = str(self.score_label["bg"])
            color = mix_colors(str(self.score_label["fg"]), background, progress**2)
            self.configure(bg=background, fg=color)
            rise = round(progress * RISE * self.score_label.winfo_height())
            self.place(in_=self.score_label, relx=1, rely=0.5, y=-rise, anchor="w")
            self.job = self.after(FRAME_DELAY, frame)

        frame()

    def hide(self) -> None:
        """Remove the points."""
        if self.job:
            self.after_cancel(self.job)
        self.job = None
        self.place_forget()
