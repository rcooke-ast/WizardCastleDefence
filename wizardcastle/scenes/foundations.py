"""The Stage 1 test screen: proof that the foundations work.

It shows the field with its extra strip of sky, the castle, a line of
text in the theme font, the strip of four steps, and the speaker, pause,
and settings buttons in the places they keep on every screen. The
speaker button is silent until Stage 3, and the settings screen comes in
Stage 10, so for now those two buttons only make a soft tap.
"""

import pygame

from wizardcastle import text
from wizardcastle.canvas import CANVAS_WIDTH, Canvas
from wizardcastle.scenes.base import Scene
from wizardcastle.ui import layout
from wizardcastle.ui.button import Button, ButtonGroup

MESSAGE = 'The castle is ready. The rest of the game is on its way!'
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
                Button(
                    layout.SPEAKER_BUTTON, 'icons/icon_speaker', self.speak
                ),
                Button(layout.PAUSE_BUTTON, 'icons/icon_pause', app.pause),
                Button(
                    layout.SETTINGS_BUTTON,
                    'icons/icon_settings',
                    self.open_settings,
                ),
            ],
            audio=app.audio,
        )

    def speak(self) -> None:
        """Repeat the spoken words (voices come in Stage 3)."""

    def open_settings(self) -> None:
        """The settings screen comes in Stage 10."""

    def handle_event(self, event) -> None:
        self.buttons.handle_event(event)

    def draw(self, canvas: Canvas) -> None:
        theme = self.theme
        canvas.draw_rect(
            theme.colour('sky'), (0, 0, CANVAS_WIDTH, layout.SKY_STRIP)
        )
        self.picture(
            canvas,
            'scene/field',
            layout.FIELD.topleft,
            width=layout.FIELD.width,
        )
        self.picture(
            canvas,
            'scene/castle',
            (CASTLE_CENTRE_X, CASTLE_BOTTOM),
            width=CASTLE_WIDTH,
            anchor='midbottom',
        )
        self._draw_message(canvas)
        self._draw_steps(canvas)
        self.buttons.draw(canvas, theme, self.app.assets)

    def _draw_message(self, canvas: Canvas) -> None:
        theme = self.theme
        padding = theme.spacing('l')
        width = 760
        _, height = text.measure_text(canvas, theme, MESSAGE, max_width=width)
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
            MESSAGE,
            (panel.x + padding, panel.y + padding),
            max_width=width,
        )

    def _draw_steps(self, canvas: Canvas) -> None:
        theme = self.theme
        for number, step in enumerate(layout.STEPS):
            rect = layout.step_rect(number)
            if number == CURRENT_STEP:
                canvas.draw_circle(
                    theme.colour('highlight'), rect.center, rect.width * 0.62
                )
            self.picture(
                canvas,
                f'icons/icon_step_{step}',
                rect.center,
                width=rect.width,
                anchor='center',
            )
