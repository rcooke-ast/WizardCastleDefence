"""The shape every screen has (the pygame-scene skill).

A screen draws in logical units on the 1920 by 1200 canvas, reads its
colours and sizes from the theme, and gets its pictures by name. Its
rules live in plain methods that can be tested without a window.
"""

from typing import TYPE_CHECKING

from wizardcastle.canvas import Canvas

if TYPE_CHECKING:
    from wizardcastle.app import App


class Scene:
    """One screen of the game."""

    # An overlay, such as the pause menu, is drawn over the screen below
    # it, which stays visible but stops moving.
    overlay = False

    @property
    def needs_screen_below(self) -> bool:
        """Whether the screen below must be drawn before this one."""
        return self.overlay

    # Whether the pause menu can open over this screen.
    can_pause = True

    def __init__(self, app: 'App'):
        self.app = app

    @property
    def theme(self):
        return self.app.theme

    def enter(self) -> None:
        """Called when the screen comes to the front."""

    def exit(self) -> None:
        """Called when the screen is closed."""

    def handle_event(self, event) -> None:
        """React to one event. Mouse positions are in logical units."""

    def update(self, dt: float) -> None:
        """Move on by ``dt`` seconds, whatever the frame rate."""

    def draw(self, canvas: Canvas) -> None:
        """Draw the screen."""

    def picture(
        self,
        canvas: Canvas,
        name: str,
        position,
        width: float | None = None,
        height: float | None = None,
        anchor: str = 'topleft',
    ):
        """Draw a picture by name, at a logical size."""
        image = self.app.assets.image(
            name,
            canvas.px(width) if width else None,
            canvas.px(height) if height else None,
        )
        return canvas.blit(image, position, anchor)
