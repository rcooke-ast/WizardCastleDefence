"""The pause menu: "keep going" or "stop here", over a softened screen.

It opens from every screen, with the pause button or the Escape key, and
nothing moves underneath while it is open. "Stop here" saves and closes
the game (gameplay.md, "The core loop"); the friend's goodbye comes in
Stage 3. Both choices are equally welcome.
"""

import pygame

from wizardcastle import text, theme as theme_tokens
from wizardcastle.canvas import CANVAS_HEIGHT, CANVAS_WIDTH, Canvas
from wizardcastle.scenes.base import Scene
from wizardcastle.ui.button import Button, ButtonGroup


class PauseMenu(Scene):
    overlay = True
    can_pause = False

    def __init__(self, app):
        super().__init__(app)
        theme = app.theme
        choices = (
            ('Keep going', 'icons/icon_keep_going', self.keep_going),
            ('Stop here', 'icons/icon_stop_here', self.stop_here),
        )
        # The buttons grow to fit their words, at every text size.
        widest = max(
            text.measure(theme, label, role='button', bold=True)[0]
            for label, _, _ in choices
        )
        size = theme.size('menu_button')
        width = max(size, widest + 2 * theme.spacing('l'))
        height = size + theme.text_px('button') * theme_tokens.LINE_SPACING
        gap = theme.spacing('xl')
        top = CANVAS_HEIGHT / 2 - height / 2 + theme.spacing('l')
        left = CANVAS_WIDTH / 2 - width - gap / 2
        self.buttons = ButtonGroup(
            [
                Button(
                    (left + number * (width + gap), top, width, height),
                    icon,
                    action,
                    label=label,
                )
                for number, (label, icon, action) in enumerate(choices)
            ],
            audio=app.audio,
            focus=0,
        )
        self._backdrop = None

    def keep_going(self) -> None:
        self.app.scenes.pop()

    def stop_here(self) -> None:
        self.app.stop_here()

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.keep_going()
            return
        self.buttons.handle_event(event)

    @property
    def needs_screen_below(self) -> bool:
        # Nothing behind the menu moves while the game is paused, so the
        # softened screen behind is drawn once and then kept. Drawing it
        # every frame would slow the game down on the Retina screen.
        return self._backdrop is None

    def draw(self, canvas: Canvas) -> None:
        theme = self.theme
        if self._backdrop is None:
            canvas.wash(theme.colour('background'), theme_tokens.WASH_ALPHA)
            self._backdrop = canvas.surface.copy()
        else:
            canvas.surface.blit(self._backdrop, (0, 0))
        first = self.buttons.buttons[0].rect
        last = self.buttons.buttons[-1].rect
        padding = theme.spacing('l')
        heading_height = theme.text_px('heading') * theme_tokens.LINE_SPACING
        panel = pygame.FRect(
            first.x - padding,
            first.y - padding - heading_height,
            last.right - first.x + 2 * padding,
            last.bottom - first.y + 2 * padding + heading_height,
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
            'Paused',
            (panel.centerx, panel.y + padding * 0.6),
            role='heading',
            bold=True,
            anchor='midtop',
        )
        self.buttons.draw(canvas, theme, self.app.assets)
