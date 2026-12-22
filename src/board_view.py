"""
board_view.py
    Draw the board and animate the tiles.
    Author: Bryan-Sowanna Ing
"""

import time
import tkinter

from helpers import load_tile_image
from moves import SIZE, Move

IMAGE_RATIO = 0.945  # Part of a cell covered by its tile, leaving a gap between tiles

FRAME_DELAY = 10  # Milliseconds between two frames
SLIDE_DURATION = 0.1  # Seconds
POP_DURATION = 0.1
# Sizes of the tiles during the pop. There are few of them, because creating their
# images takes time.
MERGED_SCALES = (1.06, 1.12, 1.06, 1)
NEW_TILE_SCALES = (0.3, 0.55, 0.8, 1)


class BoardView(tkinter.Canvas):
    """Canvas showing the tiles of a game."""

    def __init__(self, parent, board: list[list[int]], tile_size: int, background: str):
        super().__init__(parent, bg=background, borderwidth=0, highlightthickness=0)
        self.background = background
        self.board = board
        self.tile_size = tile_size
        self.images = {}
        self.job = None  # Next frame of the current animation
        self.on_done = None  # Called at the end of the current animation
        self.set_tile_size(tile_size)

    # Drawing

    def tile_image(self, value: int, scale: float = 1):
        """Return the image of a tile, created only once for each size and color."""
        key = (value, round(self.tile_size * IMAGE_RATIO * scale), self.background)
        if key not in self.images:
            self.images[key] = load_tile_image(*key)
        return self.images[key]

    def center(self, cell: tuple[int, int]) -> tuple[float, float]:
        """Return the x and y coordinates of the center of a cell."""
        row, col = cell
        return (col + 0.5) * self.tile_size, (row + 0.5) * self.tile_size

    def set_tile_size(self, tile_size: int) -> None:
        """Resize the board, skipping the end of the current animation."""
        self.finish()
        self.tile_size = tile_size
        self.images.clear()
        self.configure(width=SIZE * tile_size, height=SIZE * tile_size)
        self.delete("empty")
        for row in range(SIZE):
            for col in range(SIZE):
                self.create_image(
                    self.center((row, col)), image=self.tile_image(0), tags="empty"
                )
        self.show(self.board)

    def set_background(self, background: str) -> None:
        """Change the color between the tiles."""
        if background == self.background:
            return
        self.background = background
        self.configure(bg=background)
        self.itemconfigure("empty", image=self.tile_image(0))
        if not self.on_done:  # Otherwise, done at the end of the animation
            self.show(self.board)

    def show(self, board: list[list[int]]) -> dict[tuple[int, int], int]:
        """
        Draw the board without animation, dropping the current one.

        Return the canvas item of each tile.
        """
        self._stop()
        self.board = board
        self.delete("tile")
        return {
            (row, col): self._create_tile((row, col), value)
            for row, values in enumerate(board)
            for col, value in enumerate(values)
            if value
        }

    def _create_tile(self, cell: tuple[int, int], value: int) -> int:
        """Draw a tile and return its canvas item."""
        return self.create_image(
            self.center(cell), image=self.tile_image(value), tags="tile"
        )

    # Animation

    def animate(self, move: Move, board: list[list[int]], on_done) -> None:
        """Animate a move leading to the given board, then call on_done()."""
        self.finish()
        self.board = board
        self.on_done = on_done
        self.delete("tile")
        tiles = [
            (self._create_tile(slide.start, slide.value), slide) for slide in move.slides
        ]

        def slide_tiles(progress):
            progress = 1 - (1 - progress) ** 2  # Slow down at the end
            for item, slide in tiles:
                if slide.start == slide.end:
                    continue
                start_x, start_y = self.center(slide.start)
                end_x, end_y = self.center(slide.end)
                self.coords(
                    item,
                    start_x + (end_x - start_x) * progress,
                    start_y + (end_y - start_y) * progress,
                )

        self._run(SLIDE_DURATION, slide_tiles, lambda: self._pop(move))

    def _pop(self, move: Move) -> None:
        """Make the merged tiles bounce and the new tile appear."""
        on_done = self.on_done
        items = self.show(self.board)
        self.on_done = on_done
        for cell in move.merged_cells:
            self.tag_raise(items[cell])

        def scale_tiles(progress):
            step = int(progress * (len(MERGED_SCALES) - 1))
            scales = {cell: MERGED_SCALES[step] for cell in move.merged_cells}
            scales[move.new_cell] = NEW_TILE_SCALES[step]
            for cell, scale in scales.items():
                value = self.board[cell[0]][cell[1]]
                self.itemconfigure(items[cell], image=self.tile_image(value, scale))

        self._run(POP_DURATION, scale_tiles, self.finish)

    def _run(self, duration: float, draw, then) -> None:
        """Call draw() with a progress from 0 to 1, then call then()."""
        start = time.perf_counter()

        def frame():
            progress = min(1, (time.perf_counter() - start) / duration)
            draw(progress)
            if progress < 1:
                self.job = self.after(FRAME_DELAY, frame)
            else:
                self.job = None
                then()

        frame()

    def finish(self) -> None:
        """Skip to the end of the current animation, if there is one."""
        on_done = self.on_done
        if on_done:
            self.show(self.board)
            on_done()

    def _stop(self) -> None:
        """Drop the current animation."""
        if self.job:
            self.after_cancel(self.job)
        self.job = None
        self.on_done = None
