"""The pause menu: "keep going" or "stop here", over a softened screen.

It opens from every screen, with the pause button or the Escape key, at
any moment, and nothing moves underneath while it is open. The friend
stops speaking and asks "Keep going, or stop here?", and the menu has
its own speaker button. "Keep going" does not replay what the friend was
saying, but the speaker button still repeats it. "Stop here" saves, and
closes the game after the friend says goodbye (gameplay.md, "The core
loop"). Both choices are equally welcome. The words come from
config/script.toml.

As everywhere else, the child listens first (RJC, Stage 4, Prompt 6):
"Keep going" and "Stop here" are faded and do nothing until the friend
has asked, and so does the Escape key. So a child hears what the two
choices are before choosing, and can't close the game by accident.
Opening the menu never waits.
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
        words = app.script.line
        choices = (
            (
                words('pause.keep_going').words,
                'icons/icon_keep_going',
                self.keep_going,
            ),
            (
                words('pause.stop_here').words,
                'icons/icon_stop_here',
                self.stop_here,
            ),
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
        # The speaker button comes last, so "Keep going" has the focus
        # and the menu's two choices come first with the Tab key.
        self.buttons = ButtonGroup(
            [
                Button(
                    (left + number * (width + gap), top, width, height),
                    icon,
                    action,
                    label=label,
                )
                for number, (label, icon, action) in enumerate(choices)
            ]
            + [self.speaker_button()],
            audio=app.audio,
            focus=0,
            waits_for=self.friend_speaking,
        )
        self.heading = words('pause.heading').words
        self._backdrop = None
        self._said_before = None

    def enter(self) -> None:
        narrator = self.app.narrator
        self._said_before = narrator.last
        narrator.stop()
        narrator.say_line('pause.menu')

    def exit(self) -> None:
        # Back on the screen below, the speaker button repeats what the
        # friend said there.
        narrator = self.app.narrator
        if not self.app.closing:
            narrator.stop()
            narrator.last = self._said_before

    def keep_going(self) -> None:
        self.app.scenes.pop()

    def stop_here(self) -> None:
        self.app.stop_here()

    def handle_event(self, event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            # Escape is "Keep going", so it waits for the friend too.
            if not self.buttons.waiting:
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
        last = self.buttons.buttons[1].rect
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
            self.heading,
            (panel.centerx, panel.y + padding * 0.6),
            role='heading',
            bold=True,
            anchor='midtop',
        )
        self.buttons.draw(canvas, theme, self.app.assets)
