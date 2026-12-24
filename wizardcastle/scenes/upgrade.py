"""Choosing an upgrade, when the wand is full (Stage 4, Task 7).

Three big picture buttons: Stronger, Further, and More often. Under
each, three small circles show how many times it has been chosen in this
level (up to 3): pictures, never numbers. A full upgrade is faded and
can't be chosen, and when all three are full this screen is skipped.

The friend says "Your wand is full! Choose an upgrade." and then stays
quiet. After a wait it explains the choices, and after a longer wait it
suggests one, which glows (gameplay.md, "Choosing an upgrade"). Resting
the mouse on a choice, or moving to it with the keyboard, says what it
does, so no reading is needed.
"""

import pygame

from wizardcastle import text
from wizardcastle.canvas import Canvas
from wizardcastle.play import upgrades
from wizardcastle.play.upgrades import UpgradeHelp
from wizardcastle.scenes.base import Scene
from wizardcastle.ui import layout, round_layout, scenery
from wizardcastle.ui.button import (
    Button,
    ButtonGroup,
    Dwell,
    label_size,
    pointed_at,
)

WAND_FULL_LINE = 'wand.full'
EXPLAIN_LINE = 'upgrade.explain'
POINT_SECONDS = 0.6  # resting on a choice this long says what it does
SHORTEST_THANKS = 0.8  # the choice shows at least this long


class UpgradeScreen(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.journey = app.journey
        self.help = UpgradeHelp(
            app.tuning.friend_first_wait_seconds,
            app.tuning.friend_second_wait_seconds,
        )
        self.suggested: str | None = None
        self.chosen: str | None = None
        self._hold = 0.0
        self.dwell = Dwell(POINT_SECONDS)
        self._built_for = None
        self._build()

    def _build(self) -> None:
        self._built_for = self.theme
        theme = self.theme
        lay = round_layout.for_theme(theme)
        words = self.app.script.line
        labels = [
            words(upgrades.LABELS[kind]).words for kind in upgrades.KINDS
        ]
        area = pygame.FRect(
            lay.panel.x,
            lay.content.y,
            lay.castle_zone.x - round_layout.COLUMN_GAP - lay.panel.x,
            lay.content.height,
        )
        # The buttons grow to fit their words, as far as there is room;
        # a label still too long wraps onto a second line.
        gap = theme.spacing('xl')
        widest = max(
            text.measure(theme, label, role='button', bold=True)[0]
            for label in labels
        )
        size = theme.size('upgrade_button')
        width = min(
            max(size, widest + 2 * theme.spacing('m')),
            (area.width - 2 * gap) / 3,
        )
        label_height = max(
            label_size(theme, label, width)[1] for label in labels
        )
        height = size + label_height
        row = 3 * width + 2 * gap
        left = area.centerx - row / 2
        top = area.centery - (height + theme.spacing('xl')) / 2
        self.choice_buttons = [
            Button(
                (left + number * (width + gap), top, width, height),
                upgrades.ICONS[kind],
                self._chooser(kind),
                label=labels[number],
                glow=self._glower(kind),
                enabled=self._available(kind),
            )
            for number, kind in enumerate(upgrades.KINDS)
        ]
        self.buttons = ButtonGroup(
            [self.speaker_button()]
            + self.choice_buttons
            + [
                Button(
                    layout.PAUSE_BUTTON, 'icons/icon_pause', self.app.pause
                ),
                Button(
                    layout.SETTINGS_BUTTON,
                    'icons/icon_settings',
                    self.open_settings,
                ),
            ],
            audio=self.app.audio,
            grid=True,
        )

    def _chooser(self, kind: str):
        return lambda: self.choose(kind)

    def _glower(self, kind: str):
        return lambda: self.suggested == kind or self.chosen == kind

    def _available(self, kind: str):
        return lambda: not self.journey.upgrades.full(kind)

    def open_settings(self) -> None:
        """The settings screen comes in Stage 10."""

    def enter(self) -> None:
        self.app.narrator.say_line(WAND_FULL_LINE)

    def choose(self, kind: str) -> None:
        if self.chosen is not None:
            return
        if not self.journey.choose_upgrade(kind):
            return
        self.chosen = kind
        self.app.save()
        self.app.narrator.say_line(upgrades.LINES[kind])
        self._hold = SHORTEST_THANKS

    def handle_event(self, event) -> None:
        if self._built_for != self.theme:
            self._build()
        self.buttons.handle_event(event)

    def update(self, dt: float) -> None:
        narrator = self.app.narrator
        if self.chosen is not None:
            self._hold -= dt
            if self._hold <= 0 and not narrator.busy:
                self.app.show_current_step()
            return
        pointed = self.dwell.update(
            dt, pointed_at(self.buttons, self.choice_buttons)
        )
        if pointed is not None:
            kind = upgrades.KINDS[pointed]
            narrator.say_line(upgrades.LINES[kind])
        what = self.help.update(dt, narrator.busy)
        if what == upgrades.EXPLAIN:
            narrator.say_line(EXPLAIN_LINE)
        elif what == upgrades.SUGGEST:
            self.suggested = self.journey.upgrades.suggestion()
            if self.suggested is not None:
                narrator.say_line(upgrades.SUGGESTIONS[self.suggested])

    def draw(self, canvas: Canvas) -> None:
        if self._built_for != self.theme:
            self._build()
        theme, assets = self.theme, self.app.assets
        lay = round_layout.for_theme(theme)
        scenery.draw_field(canvas, theme, assets)
        scenery.draw_steps(canvas, theme, assets, scenery.WAND_STEP)
        scenery.draw_castle(canvas, theme, assets, lay.castle, lay.shield, 1.0)
        total = self.app.tuning.wand_questions
        scenery.draw_wand(canvas, theme, assets, lay.wand_row, total, total)
        self.buttons.draw(canvas, theme, assets)
        for kind, button in zip(upgrades.KINDS, self.choice_buttons):
            self._draw_times(canvas, button.rect, kind)

    def _draw_times(self, canvas: Canvas, rect: pygame.FRect, kind) -> None:
        """Three circles under a choice: one filled for each time it has
        been chosen in this level."""
        theme = self.theme
        upgrade = self.journey.upgrades
        radius = 16
        gap = 44
        y = rect.bottom + theme.spacing('l')
        for number in range(upgrade.limit):
            centre = (
                rect.centerx + (number - (upgrade.limit - 1) / 2) * gap,
                y,
            )
            if number < upgrade.times(kind):
                canvas.draw_circle(theme.colour('highlight'), centre, radius)
            canvas.draw_circle(
                theme.colour('outline'), centre, radius, theme.size('outline')
            )
