"""The window, and how the logical canvas sits inside it.

The game runs full screen on this Mac (RJC, Prompt 8), at the screen's
full Retina resolution. The 1920 by 1200 canvas is scaled to fit and
centred, and any thin gap left over is filled with the background
colour. A window can be asked for during development, and an off-screen
display is used by the tests and the screen-check tool.
"""

import pygame

from wizardcastle.canvas import CANVAS_HEIGHT, CANVAS_WIDTH, Canvas

TITLE = 'Wizard Castle Defence'
# The window used with --window: a 16:10 shape that fits easily on this
# Mac's screen.
WINDOW_SIZE = (1440, 900)


class Display:
    """A window's surface, or an off-screen one, holding the canvas."""

    # The hidden window that off-screen displays share (see offscreen).
    _helper: pygame.Window | None = None

    def __init__(
        self, surface: pygame.Surface, window: pygame.Window | None = None
    ):
        self.window = window
        self.surface = surface
        width, height = surface.get_size()
        self.scale = min(width / CANVAS_WIDTH, height / CANVAS_HEIGHT)
        canvas_width = round(CANVAS_WIDTH * self.scale)
        canvas_height = round(CANVAS_HEIGHT * self.scale)
        self.canvas_rect = pygame.Rect(
            (width - canvas_width) // 2,
            (height - canvas_height) // 2,
            canvas_width,
            canvas_height,
        )
        self.canvas = Canvas(surface.subsurface(self.canvas_rect), self.scale)
        # Mouse positions come in the window's points; the surface is in
        # pixels, which on a Retina screen is twice as many.
        self.pixels_per_point = width / window.size[0] if window else 1.0

    @classmethod
    def open(cls, windowed: bool = False, hidden: bool = False) -> 'Display':
        """Open the window: full screen, or windowed for development."""
        if windowed:
            window = pygame.Window(
                TITLE, WINDOW_SIZE, allow_high_dpi=True, hidden=hidden
            )
        else:
            desktop = pygame.display.get_desktop_sizes()[0]
            window = pygame.Window(
                TITLE,
                desktop,
                fullscreen_desktop=True,
                allow_high_dpi=True,
                hidden=hidden,
            )
        return cls(window.get_surface(), window)

    @classmethod
    def offscreen(cls, size: tuple[int, int]) -> 'Display':
        """A display with no window, for tests and screen pictures.

        pygame can only convert pictures once a window surface exists,
        so one tiny hidden window is made, the first time, and shared.
        """
        if Display._helper is None:
            Display._helper = pygame.Window('helper', (16, 16), hidden=True)
            Display._helper.get_surface()
        return cls(pygame.Surface(size))

    def to_canvas(self, window_position) -> tuple[float, float]:
        """Turn a mouse position into a logical canvas position."""
        x, y = window_position
        pixel_x = x * self.pixels_per_point - self.canvas_rect.x
        pixel_y = y * self.pixels_per_point - self.canvas_rect.y
        return self.canvas.to_logical((pixel_x, pixel_y))

    def fill_gaps(self, colour) -> None:
        """Fill any thin gap around the canvas, left from scaling it."""
        width, height = self.surface.get_size()
        rect = self.canvas_rect
        for gap in (
            pygame.Rect(0, 0, width, rect.top),
            pygame.Rect(0, rect.bottom, width, height - rect.bottom),
            pygame.Rect(0, 0, rect.left, height),
            pygame.Rect(rect.right, 0, width - rect.right, height),
        ):
            if gap.width > 0 and gap.height > 0:
                self.surface.fill(colour, gap)

    def flip(self) -> None:
        if self.window is not None:
            self.window.flip()

    def close(self) -> None:
        if self.window is not None:
            self.window.destroy()
            self.window = None
