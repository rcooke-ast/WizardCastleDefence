"""Stand-ins for the battle and the celebration, until they come.

The battle comes in Stages 5 and 6, and the celebration in Stage 9. For
now, the wizards win each battle straight away, and the friend says so.
Then the child chooses "Keep going" or "Stop here" (gameplay.md, "The
core loop"). Both are equally welcome, and progress is already saved.

When the learning engine ends the level, the friend celebrates, says
which baddies come next, and then, after a pause, which wizard comes to
help: praise first, then what comes next, then reassurance (RJC, Stage
4, Prompt 4). After the last level, the friend says every level is
finished.

The two choices wait for the friend to finish speaking (RJC, Stage 4,
Prompt 4).
"""

import pygame

from wizardcastle import text, theme as theme_tokens
from wizardcastle.canvas import Canvas
from wizardcastle.play.journey import Step
from wizardcastle.scenes.base import Scene
from wizardcastle.speech import names
from wizardcastle.speech.narrator import BREAK
from wizardcastle.ui import round_layout, scenery
from wizardcastle.ui.button import Button, ButtonGroup

BATTLE = 'battle'
CELEBRATE = 'celebrate'
FINISHED = 'finished'


class BattleStandIn(Scene):
    """The battle's place, until Stage 5, then "Keep going, or stop
    here?" """

    def __init__(self, app):
        super().__init__(app)
        journey = app.journey
        if journey.step == Step.BATTLE:
            journey.finish_battle()
            app.save()
        if journey.step == Step.CELEBRATE:
            self.mode = CELEBRATE
        elif journey.step == Step.FINISHED:
            self.mode = FINISHED
        else:
            self.mode = BATTLE
        self._built_for = None
        self._build()

    def _build(self) -> None:
        self._built_for = self.theme
        theme = self.theme
        words = self.app.script.line
        choices = []
        if self.mode != FINISHED:
            choices.append(
                (
                    words('pause.keep_going').words,
                    'icons/icon_keep_going',
                    self.keep_going,
                )
            )
        choices.append(
            (
                words('pause.stop_here').words,
                'icons/icon_stop_here',
                self.stop_here,
            )
        )
        # The buttons grow to fit their words, at every text size, as
        # in the pause menu.
        widest = max(
            text.measure(theme, label, role='button', bold=True)[0]
            for label, _, _ in choices
        )
        size = theme.size('menu_button')
        width = max(size, widest + 2 * theme.spacing('l'))
        height = size + theme.text_px('button') * theme_tokens.LINE_SPACING
        gap = theme.spacing('xl')
        lay = round_layout.for_theme(theme)
        area_right = lay.castle_zone.x - round_layout.COLUMN_GAP
        centre_x = (lay.panel.x + area_right) / 2
        total = len(choices) * width + (len(choices) - 1) * gap
        left = centre_x - total / 2
        top = lay.content.centery - height / 2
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
            + [
                self.speaker_button(),
                self.pause_button(),
                self.settings_button(),
            ],
            audio=self.app.audio,
            focus=0,
            waits_for=self.friend_speaking,
        )

    def enter(self) -> None:
        narrator = self.app.narrator
        if self.mode == BATTLE:
            narrator.say(
                narrator.speech('stand_in.battle'),
                BREAK,
                narrator.speech('battle.after'),
            )
        elif self.mode == CELEBRATE:
            speeches = [narrator.speech('level.celebrate')]
            journey = self.app.journey
            if journey.learner.finished_all_levels:
                speeches.append(narrator.speech('stand_in.all_done'))
            else:
                # "You did it! The castle is safe! Wait a moment, it
                # looks like some trolls are coming..." Then: "Don't
                # worry, Tam is here to help you!"
                gaps = names.level_gaps(self.app.characters, journey.table)
                speeches += [
                    narrator.speech('level.next_baddies', **gaps),
                    BREAK,
                    narrator.speech('level.new_wizard', **gaps),
                ]
            narrator.say(*speeches)
        else:
            narrator.say(narrator.speech('stand_in.all_done'))

    def keep_going(self) -> None:
        self.app.journey.keep_going()
        self.app.save()
        self.app.show_current_step()

    def stop_here(self) -> None:
        # Coming back, the child goes straight on to the next battle.
        self.app.journey.keep_going()
        self.app.stop_here()

    def handle_event(self, event) -> None:
        if self._built_for != self.theme:
            self._build()
        self.buttons.handle_event(event)

    def draw(self, canvas: Canvas) -> None:
        if self._built_for != self.theme:
            self._build()
        theme, assets = self.theme, self.app.assets
        lay = round_layout.for_theme(theme)
        scenery.draw_field(canvas, theme, assets)
        scenery.draw_steps(canvas, theme, assets, scenery.BATTLE_STEP)
        scenery.draw_castle(canvas, theme, assets, lay, 1.0)
        first = self.buttons.buttons[0].rect
        choices = [b for b in self.buttons.buttons if b.label]
        last = choices[-1].rect
        padding = theme.spacing('l')
        panel = pygame.FRect(
            first.x - padding,
            first.y - padding,
            last.right - first.x + 2 * padding,
            last.bottom - first.y + 2 * padding,
        )
        radius = theme.size('corner_radius')
        canvas.draw_rect(theme.colour('panel'), panel, radius=radius)
        canvas.draw_rect(
            theme.colour('outline'),
            panel,
            width=theme.size('outline'),
            radius=radius,
        )
        self.buttons.draw(canvas, theme, assets)
