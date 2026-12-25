"""The round screen: charging the shield, and charging the wands.

Both rounds share this one screen (Stage 4, Query 1), so a child sees
the same shape every time: the fact on the left, the pad in the middle,
and the castle on the right (``wizardcastle/ui/round_layout.py``). What
happens at each step is plain logic in
``wizardcastle/play/questions.py``; this screen shows it, and passes on
what the child does.

- Nothing moves while the child is thinking. The shield grows, and a
  spark on the wand fills, only after a right answer, and gently. First
  a spark flies from the answer's box to it: blue to the shield, gold to
  the wand's next empty spark (RJC, Stage 4, Prompt 6), and the shield
  or the wand changes when it arrives. It flies while the friend cheers,
  so it adds no waiting. With reduce motion on, nothing flies, and they
  change at once.
- The fact is written large and spoken, and never captioned, because it
  is already on the screen. The friend's other words are captioned.
- The friend is never cut off (RJC, Stage 4, Prompt 2): what the friend
  says after something the child does waits until the friend has
  finished, and only the newest thing waits.
- The child waits for the friend (RJC, Stage 4, Prompt 4): while the
  friend speaks, the pad, Help, and the choices are faded and take no
  answers, and they brighten when it is the child's turn. The speaker
  and pause buttons always work. The friend pauses between messages,
  and counts no faster than one number a second.
- A child who waits is helped once: in the wand round Help glows, and in
  the shield round the answer to copy glows (Queries 2 and 3).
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
from wizardcastle.learning.answers import SpellStep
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
    round_layout,
    scenery,
    sparks,
)
from wizardcastle.ui.button import Button, ButtonGroup, Dwell, pointed_at
from wizardcastle.ui.flight import Flight
from wizardcastle.ui.number_pad import TICK_KEYS, AnswerEntry, NumberPad

SHIELD = 'shield'
WAND = 'wand'
SHIELD_START_LINE = 'shield.start'
SHIELD_DONE_LINE = 'shield.done'
SHIELD_NEXT_LINE = 'shield.next'
WAND_START_LINE = 'wand.start'
WAND_NEXT_LINE = 'wand.next'
HELP_BUTTON_LINE = 'help.button'
CHIME = 'chime'

# The phases of each question.
OPENING = 'opening'  # the friend is asking (or showing, in "see it")
ANSWERING = 'answering'
CHEERING = 'cheering'  # a right answer: a moment before moving on

SHORTEST_CHEER = 0.8  # seconds the right answer shows, at least
CATCH_UP = 4.0  # how quickly the shield and the wand catch up
POP_SECONDS = 0.35  # how long a row grows for as it lights
GLOW_SCALE = 1.6  # a flying spark's glow, as a share of its size
GLOW_ALPHA = 130  # how strongly the glow shows (0 to 255)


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
        # The questions whose spark has arrived. A right answer's spark
        # is still flying until it does.
        self.charged = self.finished
        self.flight: Flight | None = None
        self.total = max(1, self.journey.round_length)
        self.shown = self._target()  # the shield or wand, as drawn
        self.wait = WaitPrompt(app.tuning.friend_first_wait_seconds)
        self.counting: Counting | None = None
        self._explanation = None  # the narrator's explanation, when said
        self._explanation_playing = False
        self._wait_step = None  # the step the wait prompt belongs to
        self._hold = 0.0
        self._pop_row = None
        self._pop_time = POP_SECONDS
        self.dwell = Dwell()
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
            + [self.pause_button(), self.settings_button()],
            audio=self.app.audio,
            grid=True,
            waits_for=self.friend_speaking,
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

    # --- Questions
    # ------------------------------------------------------

    def enter(self) -> None:
        self._start_question(first=True)

    def _start_question(self, first: bool) -> None:
        question = self.journey.current_question()
        state = self.journey.question_state
        if self.kind == SHIELD:
            self.flow = ShieldSpellFlow(
                question, slipped=bool(state.get('slipped'))
            )
        else:
            step = state.get('help_step', 0)
            if not isinstance(step, int) or not 0 <= step <= 3:
                step = 0
            self.flow = WandQuestionFlow(question, help_step=step)
            self.flow.begin_timing()
        self.entry.clear()
        self.wait = WaitPrompt(self.app.tuning.friend_first_wait_seconds)
        self._wait_step = self._step_key()
        self.dwell = Dwell()
        self.counting = None
        self._explanation = None
        self._explanation_playing = False
        if self.flow.counting:
            # Back after stopping in the middle of the explanation: the
            # rows are all counted, and the answer shows to copy.
            self.counting = Counting(self.flow.fact.first, False)
            self.counting.lit = self.counting.rows
            self.counting.done = True
        self._label_choices()
        self.phase = OPENING
        if first and self.announce:
            # "Let's charge the shield! Are you ready?" is a message of
            # its own, so the friend pauses before the first fact (RJC,
            # Stage 4, Prompt 4), and the speaker button repeats the
            # fact.
            start = (
                SHIELD_START_LINE if self.kind == SHIELD else WAND_START_LINE
            )
            self._say([Say.line(start)])
            self._say(self.flow.opening(), replace=False)
        else:
            self._say(self.flow.opening())

    def accepting(self) -> bool:
        """Whether the child can answer now: not while the friend is
        speaking, or after a right answer."""
        return (
            self.phase in (OPENING, ANSWERING)
            and self.flow is not None
            and not self.app.narrator.holding
        )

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
        # "Well done! One times four is four. Next question." (or
        # another way of saying it). The last question of a round leads
        # into what comes next instead, after a pause.
        says = list(outcome.says)
        if self.kind == SHIELD:
            self.round_done = self.journey.finish_spell(flow.helped)
            if self.round_done:
                says += [Say.pause(), Say.line(SHIELD_DONE_LINE)]
        else:
            seconds = None if flow.helped else flow.seconds
            self.round_done = self.journey.finish_wand_question(
                flow.helped, seconds
            )
        if not self.round_done:
            next_line = (
                SHIELD_NEXT_LINE if self.kind == SHIELD else WAND_NEXT_LINE
            )
            says.append(Say.line(next_line))
        self.finished += 1
        self.app.save()
        self._say(says)
        self.phase = CHEERING
        self._hold = SHORTEST_CHEER
        self._send_spark()

    def _send_spark(self) -> None:
        """The right answer charges the shield or the wand. A spark
        flies there from the answer's box first, and the shield or the
        wand changes when it arrives (RJC, Stage 4, Prompt 6). With
        reduce motion on, it changes at once."""
        if self.app.settings.reduce_motion:
            self.charged = self.finished
            return
        lay = self.layout
        start = self._answer_box(lay).center
        if self.kind == SHIELD:
            shield = scenery.shield_rect(
                lay.shield_smallest, lay.shield_full, self.shown
            )
            end = scenery.shield_landing(shield)
        else:
            centres = scenery.wand_sparks(
                self.theme, lay.wand_row, self.total
            )[1]
            end = centres[min(self.charged, len(centres) - 1)]
        self.flight = Flight(start, end, fades_out=self.kind == SHIELD)

    def _answer_box(self, lay, rect=None) -> pygame.FRect:
        """The answer's box beside the fact on the line ``rect``: by
        default the question's line, where the child's answer is."""
        fact = self.flow.fact
        rect = rect or lay.question_line
        parts = facts.question_parts(fact.first, fact.second)
        end = rect.x + facts.measure_fact(self.theme, parts, lay.fact_px)
        width, height = lay.answer_box
        return pygame.FRect(
            end + self.theme.spacing('m'),
            rect.centery - height / 2,
            width,
            height,
        )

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
            if say.kind == questions.PAUSE:
                result.append(narration.BREAK)
            elif say.kind == questions.LINE:
                gaps = {}
                if fact is not None:
                    gaps = {
                        'fact': scripts.fact(fact.first, fact.second),
                        'turned': scripts.fact(fact.second, fact.first),
                    }
                if say.typed is not None:
                    gaps['digits'] = scripts.digits(say.typed)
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
                # beside the rows as they are said, so they are not. The
                # friend counts at a steady pace, no faster than one
                # number a second (RJC, Stage 4, Prompt 4).
                parts = scripts.explanation(fact.first, fact.second)
                beat = narration.Pause(beat=self._row_seconds())
                result += parts[:2]
                for part in parts[2:-1]:
                    result += [Speech('', part.spoken), beat]
                result.append(Speech('', parts[-1].spoken))
        return result

    def _row_seconds(self) -> float:
        return self.app.tuning.counting_seconds_per_number

    def _say(self, says: list[Say], replace: bool = True) -> None:
        """Say something, after anything the friend is saying now. With
        ``replace``, it takes the place of anything still waiting that
        the child hasn't heard, so only the newest thing waits."""
        if not says:
            return
        narrator = self.app.narrator
        explaining = any(say.kind == questions.EXPLANATION for say in says)
        dropped = (
            replace
            and self._explanation is not None
            and narrator.is_waiting(self._explanation)
        )
        if dropped and not explaining:
            # The explanation was waiting, and now won't be said.
            self._stop_counting()
        utterance = narrator.say(*self.speeches(says), replace_waiting=replace)
        if explaining:
            self._explanation = utterance
            self._explanation_playing = False
            self.counting = Counting(
                self.flow.fact.first,
                follows_voice=narrator.can_speak,
                row_seconds=self._row_seconds(),
            )

    def _stop_counting(self) -> None:
        """The explanation won't be said after all, such as after a
        right answer while it was waiting: every row is counted, and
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
        """The shield or the wand when it has caught up: with every
        spark that has arrived."""
        if self.kind == SHIELD:
            return self.charged / self.total
        return float(self.charged)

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
        if self.phase == ANSWERING:
            self._update_wait(dt, busy)
        if self.phase == CHEERING:
            self._hold -= dt
            # The spark has arrived, and the shield or wand caught up.
            arrived = self.flight is None
            caught_up = arrived and abs(self.shown - self._target()) < 0.02
            if self._hold <= 0 and not busy and caught_up:
                self._next()

    def _step_key(self):
        """What the wait prompt belongs to: each step of a shield spell,
        or the whole of a wand question."""
        if isinstance(self.flow, ShieldSpellFlow):
            return self.flow.step
        return None

    def _update_wait(self, dt: float, busy: bool) -> None:
        """After a quiet wait, the friend says the step's words once
        (Queries 2 and 3)."""
        key = self._step_key()
        if key != self._wait_step:
            # A new step of the spell: a new wait.
            self.wait = WaitPrompt(self.app.tuning.friend_first_wait_seconds)
            self._wait_step = key
        says = self.flow.waiting_says()
        if self.wait.update(dt, busy or not says):
            self._say(says)

    def answer_glow(self) -> float:
        """How strongly the answer to copy glows: on and off, after a
        child waits while copying (Query 3)."""
        if not self.flow.glows_answer:
            return 0.0
        return self.wait.glow(self.app.settings.reduce_motion)

    def _say_pointed_choice(self, dt: float) -> None:
        """Resting on one of Help's three choices says its number, so a
        child can hear 48 and 84 apart, straight away (RJC, Stage 4,
        Prompt 4). The number is on the button, so it is not captioned.
        It waits until the friend is quiet. It is an aside: the child
        can choose while it is said, and the speaker button still
        repeats the question."""
        pointed = None
        quiet = not self.app.narrator.busy
        if quiet and self.accepting() and self.flow.shows_choices:
            pointed = pointed_at(self.buttons, self.choice_buttons)
        pointed = self.dwell.update(dt, pointed)
        if pointed is not None:
            value = self.flow.choices[pointed]
            spoken = scripts.number(value).spoken
            self.app.narrator.say(Speech('', spoken), aside=True)

    def _update_counting(self, dt: float) -> None:
        counting = self.counting
        explanation = self._explanation
        if counting is None or explanation is None:
            return
        narrator = self.app.narrator
        if narrator.is_waiting(explanation):
            return  # it starts when the friend has finished
        current = narrator.current is explanation
        if current and not self._explanation_playing and counting.done:
            # Said again, after the speaker button: count again.
            counting = self.counting = Counting(
                counting.rows,
                follows_voice=narrator.can_speak,
                row_seconds=self._row_seconds(),
            )
        self._explanation_playing = current
        if counting.done:
            return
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
        flow = self.flow
        if counting.done and isinstance(flow, WandQuestionFlow):
            says = flow.finish_explanation().says
            # "Now you type it in.", after the counting, unless the
            # question is done or the friend already has more to say.
            if not flow.done and not narrator.waiting:
                self._say(says, replace=False)

    def _animate(self, dt: float) -> None:
        self._fly(dt)
        target = self._target()
        if self.app.settings.reduce_motion:
            self.shown = target
        else:
            self.shown += (target - self.shown) * min(1.0, dt * CATCH_UP)
            if abs(target - self.shown) < 0.01:
                self.shown = target
        self._pop_time = min(POP_SECONDS, self._pop_time + dt)

    def _fly(self, dt: float) -> None:
        """Move the flying spark on. When it arrives, the shield starts
        to grow, or the wand's spark is full: the flying spark has
        become it."""
        flight = self.flight
        if flight is None:
            return
        if self.app.settings.reduce_motion:
            flight.land()  # turned on mid-flight: arrive at once
        flight.update(dt)
        if flight.done:
            self.flight = None
            self.charged = self.finished
            if self.kind == WAND:
                self.shown = self._target()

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
        scenery.draw_castle(canvas, theme, assets, lay, shield)
        if self.kind == WAND:
            scenery.draw_wand(
                canvas, theme, assets, lay.wand_row, self.shown, self.total
            )
        self.buttons.draw(canvas, theme, assets)
        self._draw_flight(canvas, lay)

    def _draw_flight(self, canvas: Canvas, lay) -> None:
        """The flying spark, over everything, with a soft glow so it is
        easy to follow across the pad: gold for the wand, blue for the
        shield. A spark for the wand settles to the size of the wand's
        sparks as it arrives, and its glow fades, so it becomes the
        spark it fills. A spark for the shield fades into it."""
        flight = self.flight
        if flight is None:
            return
        strength = flight.strength()
        if strength <= 0:
            return
        theme = self.theme
        big = theme.size('flying_spark')
        settled = 0.0
        size = big
        if self.kind == WAND:
            settled = flight.settling()
            small = scenery.wand_sparks(theme, lay.wand_row, self.total)[0]
            size = big + (small - big) * settled
        centre = flight.position()
        glow = strength * (1.0 - settled)
        if glow > 0:
            reach = big * GLOW_SCALE
            colour = 'shield' if self.kind == SHIELD else 'highlight'
            canvas.draw_soft_rect(
                theme.colour(colour),
                pygame.FRect(0, 0, reach, reach).move_to(center=centre),
                round(GLOW_ALPHA * glow),
                radius=reach / 2,
            )
        name = scenery.SHIELD_SPARK if self.kind == SHIELD else scenery.SPARK
        image = self.app.assets.image(name, canvas.px(big), canvas.px(big))
        if size != big:
            pixels = canvas.px(size)
            image = pygame.transform.smoothscale(image, (pixels, pixels))
        elif strength < 1:
            image = image.copy()
        if strength < 1:
            image.set_alpha(round(255 * strength))
        canvas.blit(image, centre, anchor='center')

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
        facts.draw_fact(
            canvas,
            theme,
            facts.question_parts(fact.first, fact.second),
            (rect.x, rect.centery),
            px,
        )
        box = self._answer_box(lay, rect)
        radius = theme.size('corner_radius') * 0.6
        glow = self.answer_glow() if model else 0.0
        if glow > 0:
            reach = theme.size('glow')
            canvas.draw_soft_rect(
                theme.colour('highlight'),
                box.inflate(2 * reach, 2 * reach),
                round(255 * glow),
                radius=radius + reach,
            )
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
