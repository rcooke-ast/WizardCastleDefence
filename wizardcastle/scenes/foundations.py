"""The Stage 1 test screen: proof that the foundations work.

It shows the field with its extra strip of sky, the castle, a line of
text in the theme font, the strip of four steps, and the speaker, pause,
and settings buttons in the places they keep on every screen. The friend
says the line of text when the screen opens, and the speaker button says
it again (Stage 3). The settings screen comes in Stage 10, so for now
the settings button only makes a soft tap.
"""

import pygame

from wizardcastle import text
from wizardcastle.canvas import Canvas
from wizardcastle.scenes.base import Scene
from wizardcastle.ui import layout, scenery
from wizardcastle.ui.button import Button, ButtonGroup

MESSAGE_LINE = 'test_screen.message'
CASTLE_WIDTH = 500
CASTLE_CENTRE_X = 1650
CASTLE_BOTTOM = 880
# The step strip shows the battle step lit, to check its place on the
# screen.
CURRENT_STEP = 3


class FoundationsScreen(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.buttons = ButtonGroup(
            [
                self.speaker_button(),
                Button(layout.PAUSE_BUTTON, 'icons/icon_pause', app.pause),
                Button(
                    layout.SETTINGS_BUTTON,
                    'icons/icon_settings',
                    self.open_settings,
                ),
            ],
            audio=app.audio,
        )

    @property
    def message(self) -> str:
        return self.app.script.line(MESSAGE_LINE).words

    def enter(self) -> None:
        # The words are already on the screen, so there is no caption.
        self.app.narrator.say_line(MESSAGE_LINE, show_caption=False)

    def open_settings(self) -> None:
        """The settings screen comes in Stage 10."""

    def handle_event(self, event) -> None:
        self.buttons.handle_event(event)

    def draw(self, canvas: Canvas) -> None:
        theme = self.theme
        scenery.draw_field(canvas, theme, self.app.assets)
        self.picture(
            canvas,
            'scene/castle',
            (CASTLE_CENTRE_X, CASTLE_BOTTOM),
            width=CASTLE_WIDTH,
            anchor='midbottom',
        )
        self._draw_message(canvas)
        scenery.draw_steps(canvas, theme, self.app.assets, CURRENT_STEP)
        self.buttons.draw(canvas, theme, self.app.assets)

    def _draw_message(self, canvas: Canvas) -> None:
        theme = self.theme
        padding = theme.spacing('l')
        width = 760
        message = self.message
        _, height = text.measure_text(canvas, theme, message, max_width=width)
        panel = pygame.FRect(
            140, 420, width + 2 * padding, height + 2 * padding
        )
        canvas.draw_rect(
            theme.colour('panel'), panel, radius=theme.size('corner_radius')
        )
        canvas.draw_rect(
            theme.colour('outline'),
            panel,
            width=theme.size('outline'),
            radius=theme.size('corner_radius'),
        )
        text.draw_text(
            canvas,
            theme,
            message,
            (panel.x + padding, panel.y + padding),
            max_width=width,
        )
