"""The round screen: charging the shield, and charging the wands.

Both rounds share this one screen (Stage 4, Query 1), so a child sees
the same shape every time: the fact on the left, the pad in the middle,
and the castle on the right (``wizardcastle/ui/round_layout.py``). What
happens at each step is plain logic in
``wizardcastle/play/questions.py``; this screen shows it, and passes on
what the child does.

- Nothing moves while the child is thinking. The shield grows, and a
  spark on the wand fills, only after a right answer, and gently. With
  reduce motion on, they change at once.
- The fact is written large and spoken, and never captioned, because it
  is already on the screen. The friend's other words are captioned.
- The answer time leaves out pauses: the screen stops moving while the
  pause menu is open.
- Progress is saved after every answer, and whenever Help or a slip
  changes the question, so the child comes back to the same question.
"""

import math
from collections.abc import Callable

import pygame

from wizardcastle import text
from wizardcastle.canvas import Canvas
from wizardcastle.learning.answers import HelpStep, SpellStep
from wizardcastle.play import questions
from wizardcastle.play.questions import (
    Counting,
    Say,
    ShieldSpellFlow,
    WaitPrompt,
    WandQuestionFlow,
)
from wizardcastle.scenes.base import Scene
from wizardcastle.speech import narrator as narration, script as scripts
from wizardcastle.speech.script import Speech
from wizardcastle.ui import (
    fact as facts,
    layout,
    round_layout,
    scenery,
    sparks,
)
from wizardcastle.ui.button import Button, ButtonGroup, Dwell, pointed_at
from wizardcastle.ui.number_pad import TICK_KEYS, AnswerEntry, NumberPad

SHIELD = 'shield'
WAND = 'wand'
SHIELD_START_LINE = 'shield.start'
SHIELD_DONE_LINE = 'shield.done'
WAND_START_LINE = 'wand.start'
TAKE_YOUR_TIME_LINE = 'wand.take_your_time'
HELP_BUTTON_LINE = 'help.button'
CHIME = 'chime'

# The phases of each question.
OPENING = 'opening'  # the friend is asking (or showing, in "see it")
ANSWERING = 'answering'
CHEERING = 'cheering'  # a right answer: a moment before moving on

SHORTEST_CHEER = 0.8  # seconds the right answer shows, at least
POINT_SECONDS = 0.6  # resting on one of Help's choices says its number
CATCH_UP = 4.0  # how quickly the shield and the wand catch up
POP_SECONDS = 0.35  # how long a row grows for as it lights


class RoundScreen(Scene):
    """A shield round or a wand round, one question at a time."""

    def __init__(self, app, kind: str, announce: bool = True):
        super().__init__(app)
        if kind not in (SHIELD, WAND):
            raise ValueError(f'unknown round {kind!r}')
        self.kind = kind
        self.journey = app.journey
        # Say "Let's charge the shield!" (or the wands) first. After the
        # shield round, the friend has just said it.
        self.announce = announce
        self.entry = AnswerEntry()
        self.flow: ShieldSpellFlow | WandQuestionFlow | None = None
        self.phase = OPENING
        self.round_done = False
        self.finished = self.journey.question_number
        self.total = max(1, self.journey.round_length)
        self.shown = self._target()  # the shield or wand, as drawn
        self.wait = WaitPrompt(app.tuning.friend_first_wait_seconds)
        self.counting: Counting | None = None
        self._explanation = None  # the narrator's explanation, when said
        self._pending: list[Say] = []  # to say once the friend is done
        self._hold = 0.0
        self._pop_row = None
        self._pop_time = POP_SECONDS
        self.dwell = Dwell(POINT_SECONDS)
        self._built_for = None
        self._build()

    # --- The buttons
    # ----------------------------------------------------

    @property
    def layout(self) -> round_layout.RoundLayout:
        return round_layout.for_theme(self.theme)

    def _build(self) -> None:
        """Make the buttons for the layout. Made again if the text size
        or font changes."""
        lay = self.layout
        self._built_for = self.theme
        self.pad = NumberPad(
            lay.keys,
            self.entry,
            self.confirm,
            digits_showing=lambda: not (self.flow and self.flow.shows_choices),
            on_change=self._typed,
            accepting=self.accepting,
        )
        self.help_button = Button(
            lay.help_button,
            'icons/icon_help',
            self.press_help,
            label=self.app.script.line(HELP_BUTTON_LINE).words,
            visible=lambda: self.kind == WAND,
            glow=lambda: self.wait.glow(self.app.settings.reduce_motion),
        )
        self.choice_buttons = [
            Button(
                rect,
                None,
                self._chooser(number),
                text='',
                visible=lambda: bool(self.flow and self.flow.shows_choices),
            )
            for number, rect in enumerate(lay.choices)
        ]
        old = getattr(self, 'buttons', None)
        # In the order of Tab: the speaker, Help, the choices or the
        # keys, then pause and settings. The arrow keys move across the
        # screen as it looks.
        self.buttons = ButtonGroup(
            [self.speaker_button(), self.help_button]
            + self.choice_buttons
            + self.pad.buttons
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
        if old is not None:
            self.buttons.focus = old.focus
        self._label_choices()

    def _check_layout(self) -> None:
        if self._built_for != self.theme:
            self._build()

    def _chooser(self, number: int) -> Callable[[], None]:
        return lambda: self.choose(number)

    def _label_choices(self) -> None:
        choices = (
            self.flow.choices
            if isinstance(self.flow, WandQuestionFlow)
            else []
        )
        for button, value in zip(self.choice_buttons, choices):
            button.text = str(value)

    def open_settings(self) -> None:
        """The settings screen comes in Stage 10."""

    # --- Questions
    # ------------------------------------------------------

    def enter(self) -> None:
        self._start_question(first=True)

    def _start_question(self, first: bool) -> None:
        question = self.journey.current_question()
        state = self.journey.question_state
        rng = self.journey.rng
        if self.kind == SHIELD:
            self.flow = ShieldSpellFlow(
                question, slipped=bool(state.get('slipped')), rng=rng
            )
        else:
            step = state.get('help_step', 0)
            if not isinstance(step, int) or not 0 <= step <= 3:
                step = 0
            self.flow = WandQuestionFlow(question, help_step=step, rng=rng)
            self.flow.begin_timing()
        self.entry.clear()
        self.wait = WaitPrompt(self.app.tuning.friend_first_wait_seconds)
        self.dwell = Dwell(POINT_SECONDS)
        self.counting = None
        self._explanation = None
        self._pending = []
        if self.flow.counting:
            # Back after stopping in the middle of the explanation: the
            # rows are all counted, and the answer shows to copy.
            self.counting = Counting(self.flow.fact.first, False)
            self.counting.lit = self.counting.rows
            self.counting.done = True
        self._label_choices()
        says = []
        if first and self.announce:
            start = (
                SHIELD_START_LINE if self.kind == SHIELD else WAND_START_LINE
            )
            says.append(Say.line(start))
        self.phase = OPENING
        self._say(says + self.flow.opening())

    def accepting(self) -> bool:
        return self.phase in (OPENING, ANSWERING) and self.flow is not None

    def _typed(self) -> None:
        """A digit was typed or rubbed out."""
        self.wait.something_happened()
        if self.flow.kind == SHIELD and self.flow.step == SpellStep.SEE:
            self.flow.seen()  # straight on to copying
        self.phase = ANSWERING

    def choose(self, number: int) -> None:
        """One of Help's three choices: it goes in the answer box, and
        the tick confirms it, as with the number pad."""
        if not self.accepting() or not self.flow.shows_choices:
            return
        self.entry.set(self.flow.choices[number])
        self.wait.something_happened()

    def confirm(self) -> None:
        """The tick: check the typed answer."""
        if not self.accepting() or self.entry.empty:
            return
        flow = self.flow
        self.phase = ANSWERING
        self.wait.something_happened()
        outcome = flow.answer(self.entry.value)
        if outcome.finished:
            self._finish(outcome)
            return
        if outcome.clear:
            self.entry.clear()
        if outcome.keep:
            self.entry.mark_tried()
        self._say(outcome.says)
        self._keep_state()

    def press_help(self) -> None:
        flow = self.flow
        if not self.accepting() or not flow.help_available:
            return
        self.wait.help_pressed()
        self.phase = ANSWERING
        outcome = flow.press_help()
        if outcome.says:
            self._say(outcome.says)
        self._keep_state()

    def _keep_state(self) -> None:
        self.journey.keep_state(self.flow.state())
        self.app.save()

    def _finish(self, outcome: questions.Outcome) -> None:
        """A right answer: the question is done."""
        flow = self.flow
        if outcome.chime:
            self.app.audio.play_effect(CHIME)
        says = list(outcome.says)
        if self.kind == SHIELD:
            self.round_done = self.journey.finish_spell(flow.helped)
            if self.round_done:
                says.append(Say.line(SHIELD_DONE_LINE))
        else:
            seconds = None if flow.helped else flow.seconds
            self.round_done = self.journey.finish_wand_question(
                flow.helped, seconds
            )
        self.finished += 1
        self.app.save()
        self._pending = []
        self._say(says)
        self.phase = CHEERING
        self._hold = SHORTEST_CHEER

    def _next(self) -> None:
        if not self.round_done:
            self._start_question(first=False)
        elif self.kind == SHIELD:
            # The friend has said "Now let's charge your wands!"
            self.app.scenes.switch(RoundScreen(self.app, WAND, announce=False))
        else:
            self.app.show_current_step()

    # --- The friend's words
    # ---------------------------------------------

    def speeches(self, says: list[Say]) -> list[Speech]:
        """What the friend says, ready for the narrator. A fact on the
        screen is spoken but not captioned (Stage 3, Query 2)."""
        narrator = self.app.narrator
        result = []
        for say in says:
            fact = say.fact
            if say.kind == questions.LINE:
                gaps = {}
                if fact is not None:
                    gaps = {
                        'fact': scripts.fact(fact.first, fact.second),
                        'turned': scripts.fact(fact.second, fact.first),
                    }
                result.append(narrator.speech(say.line_id, **gaps))
            elif say.kind == questions.QUESTION:
                spoken = scripts.fact(fact.first, fact.second).spoken
                result.append(Speech('', spoken))
            elif say.kind == questions.ANSWER:
                spoken = scripts.answer(fact.first, fact.second).spoken
                result.append(Speech('', spoken))
            elif say.kind == questions.EXPLANATION:
                # "6 × 7 means 6 groups of 7 sparks. Let's count up in
                # sevens!" is captioned. The running totals are written
                # beside the rows as they are said, so they are not.
                parts = scripts.explanation(fact.first, fact.second)
                result += parts[:2]
                result += [Speech('', part.spoken) for part in parts[2:]]
        return result

    def _say(self, says: list[Say]) -> None:
        if not says:
            return
        narrator = self.app.narrator
        explaining = any(say.kind == questions.EXPLANATION for say in says)
        if not explaining:
            self._stop_counting()
        narrator.say(*self.speeches(says))
        if explaining:
            self._explanation = narrator.current
            self.counting = Counting(
                self.flow.fact.first,
                follows_voice=narrator.state != narration.READING,
            )

    def _stop_counting(self) -> None:
        """The friend is about to say something else before the counting
        has finished, such as after an answer: every row is counted, and
        the answer shows at the top, with nothing more to say."""
        counting = self.counting
        if counting is None or counting.done:
            return
        counting.lit = counting.rows
        counting.done = True
        if isinstance(self.flow, WandQuestionFlow):
            self.flow.explained = True

    # --- Moving on
    # -------------------------------------------------------

    def _target(self) -> float:
        if self.kind == SHIELD:
            return self.finished / self.total
        return float(self.finished)

    def update(self, dt: float) -> None:
        if self.flow is None:
            return
        narrator = self.app.narrator
        busy = narrator.busy
        self._animate(dt)
        if isinstance(self.flow, WandQuestionFlow):
            self.flow.tick(dt)
        if self.phase == OPENING and not busy:
            self.phase = ANSWERING
            if self.flow.kind == SHIELD:
                self.flow.seen()
        self._update_counting(dt)
        self._say_pointed_choice(dt)
        if self._pending and not busy:
            pending, self._pending = self._pending, []
            self._say(pending)
        if self.phase == ANSWERING and self.kind == WAND:
            can_help_more = self.flow.help_step < HelpStep.EXPLANATION
            if self.wait.update(dt, busy or not can_help_more):
                self._say([Say.line(TAKE_YOUR_TIME_LINE)])
        if self.phase == CHEERING:
            self._hold -= dt
            caught_up = abs(self.shown - self._target()) < 0.02
            if self._hold <= 0 and not busy and caught_up:
                self._next()

    def _say_pointed_choice(self, dt: float) -> None:
        """Resting on one of Help's three choices says its number, so a
        child can hear 48 and 84 apart. The number is on the button, so
        it is not captioned."""
        pointed = None
        if self.accepting() and self.flow.shows_choices:
            pointed = pointed_at(self.buttons, self.choice_buttons)
        pointed = self.dwell.update(dt, pointed)
        if pointed is not None:
            value = self.flow.choices[pointed]
            spoken = scripts.number(value).spoken
            self.app.narrator.say(Speech('', spoken))

    def _update_counting(self, dt: float) -> None:
        counting = self.counting
        if counting is None or counting.done:
            return
        narrator = self.app.narrator
        current = narrator.current is not None and (
            narrator.current is self._explanation
        )
        finished = not current or narrator.state in (
            narration.LINGERING,
            narration.IDLE,
            narration.READING,
        )
        before = counting.lit
        counting.update(
            dt,
            narrator.part if current else 0,
            current and narrator.state == narration.PLAYING,
            finished and counting.follows_voice,
        )
        if counting.lit > before:
            self._pop_row = counting.lit - 1
            self._pop_time = 0.0
        if counting.done and isinstance(self.flow, WandQuestionFlow):
            self._pending += self.flow.finish_explanation().says

    def _animate(self, dt: float) -> None:
        target = self._target()
        if self.app.settings.reduce_motion:
            self.shown = target
        else:
            self.shown += (target - self.shown) * min(1.0, dt * CATCH_UP)
            if abs(target - self.shown) < 0.01:
                self.shown = target
        self._pop_time = min(POP_SECONDS, self._pop_time + dt)

    # --- Input
    # -----------------------------------------------------------

    def handle_event(self, event) -> None:
        self._check_layout()
        if event.type == pygame.KEYDOWN:
            # Enter presses the button the focus ring is on, if the
            # child moved it there with the keyboard. Otherwise, such as
            # after clicking the keys, Enter is the tick.
            group = self.buttons
            on_button = group.focused is not None and group.focus_from_keys
            if not (event.key in TICK_KEYS and on_button):
                if self.pad.handle_key(event.key):
                    # Typing on the keyboard hides the focus ring, so
                    # Enter then always means the tick.
                    group.focus = None
                    return
        self.buttons.handle_event(event)

    # --- Drawing
    # ---------------------------------------------------------

    def draw(self, canvas: Canvas) -> None:
        self._check_layout()
        theme, assets = self.theme, self.app.assets
        lay = self.layout
        scenery.draw_field(canvas, theme, assets)
        scenery.draw_steps(
            canvas,
            theme,
            assets,
            scenery.SHIELD_STEP if self.kind == SHIELD else scenery.WAND_STEP,
        )
        if self.flow is not None:
            self._draw_panel(canvas, lay)
        shield = self.shown if self.kind == SHIELD else 1.0
        scenery.draw_castle(
            canvas, theme, assets, lay.castle, lay.shield, shield
        )
        if self.kind == WAND:
            scenery.draw_wand(
                canvas, theme, assets, lay.wand_row, self.shown, self.total
            )
        self.buttons.draw(canvas, theme, assets)

    def _draw_panel(self, canvas: Canvas, lay) -> None:
        theme = self.theme
        radius = theme.size('corner_radius')
        canvas.draw_rect(theme.colour('panel'), lay.panel, radius=radius)
        canvas.draw_rect(
            theme.colour('outline'),
            lay.panel,
            width=theme.size('outline'),
            radius=radius,
        )
        flow = self.flow
        fact = flow.fact
        if flow.shows_model:
            self._draw_line(
                canvas, lay, lay.model_line, str(fact.answer), True
            )
        if flow.shows_question:
            self._draw_line(canvas, lay, lay.question_line, None, False)
        if flow.shows_picture:
            picture = sparks.layout_sparks(
                fact.first,
                fact.second,
                lay.picture_area,
                sparks.totals_width(theme),
            )
            lit = None
            if flow.counting and self.counting is not None:
                lit = self.counting.lit
            sparks.draw_sparks(
                canvas,
                theme,
                self.app.assets,
                picture,
                lit_rows=lit,
                pop_row=self._pop_row,
                pop=self._pop(),
            )

    def _pop(self) -> float:
        if self.app.settings.reduce_motion or self._pop_time >= POP_SECONDS:
            return 0.0
        return math.sin(math.pi * self._pop_time / POP_SECONDS)

    def _draw_line(
        self, canvas: Canvas, lay, rect, answer: str | None, model: bool
    ) -> None:
        """``6 × 7 =`` and the answer's box: the answer to copy (a
        gold box), or the child's answer."""
        theme = self.theme
        fact = self.flow.fact
        px = lay.fact_px
        end = facts.draw_fact(
            canvas,
            theme,
            facts.question_parts(fact.first, fact.second),
            (rect.x, rect.centery),
            px,
        )
        box_width, box_height = lay.answer_box
        box = pygame.FRect(
            end + theme.spacing('m'),
            rect.centery - box_height / 2,
            box_width,
            box_height,
        )
        radius = theme.size('corner_radius') * 0.6
        fill = 'button' if model else 'background'
        canvas.draw_rect(theme.colour(fill), box, radius=radius)
        canvas.draw_rect(
            theme.colour('outline'),
            box,
            width=theme.size('outline'),
            radius=radius,
        )
        colour = 'text'
        if answer is None:
            answer = self.entry.digits
            if not answer:
                answer, colour = '?', 'text_soft'
            elif self.entry.tried:
                colour = 'text_soft'
        text.draw_text(
            canvas,
            theme,
            answer,
            box.center,
            colour=colour,
            bold=True,
            anchor='center',
            px=px,
        )
