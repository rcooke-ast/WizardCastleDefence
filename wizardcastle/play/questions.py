"""The question screens' rules, as plain logic (question-screen).

A shield spell and a wand question are each a small state machine. The
screen tells it what the child did (an answer, or a press of Help), and
it says what the friend says next, what shows, and whether the question
is finished. Every question ends with the child giving the right answer
(gameplay.md, "Charging the shield" and "Charging the wands").

- **A shield spell:** see it, copy it, remember it. A slip on the last
  step brings the answer back to copy again.
- **A wand question:** from memory. A wrong answer moves to the next
  step of Help by itself, and swapped digits get a kind second look and
  don't count as a mistake.

Swapped digits a second time on the same question move Help on too, so
a child who doesn't see "the order" is never stuck (RJC, Stage 4, Query
4). A child who waits a while is helped once, gently (Queries 2 and 3).

The friend's words vary where they can (RJC, Stage 4, Prompt 4): the
cheers, "next question", and the waiting words are lines with several
ways of saying them, and the narrator chooses one. Instructions have
one way, so a child always hears the same words for the same thing.

Nothing here ever says "wrong", and there is never a buzzer.
"""

import math
from dataclasses import dataclass, field

from wizardcastle.learning.answers import (
    HelpStep,
    Result,
    ShieldSpell,
    SpellStep,
    WandQuestion,
    three_choices,
)
from wizardcastle.learning.facts import Fact
from wizardcastle.learning.rounds import Question

LINE = 'line'
QUESTION = 'question'  # the fact asked: "six times seven"
ANSWER = 'answer'  # the fact and its answer: "six times seven is ..."
EXPLANATION = 'explanation'  # Help's last step, counting up
PAUSE = 'pause'  # a pause before a new message (RJC, Stage 4, Prompt 4)


@dataclass(frozen=True)
class Say:
    """Something for the friend to say: a line from config/script.toml,
    or a fact said the one fixed way."""

    kind: str
    line_id: str = ''
    fact: Fact | None = None
    typed: int | None = None  # the answer typed, for {digits}

    @classmethod
    def line(
        cls, line_id: str, fact: Fact | None = None, typed: int | None = None
    ) -> 'Say':
        return cls(LINE, line_id, fact, typed)

    @classmethod
    def question(cls, fact: Fact) -> 'Say':
        return cls(QUESTION, fact=fact)

    @classmethod
    def answer(cls, fact: Fact) -> 'Say':
        return cls(ANSWER, fact=fact)

    @classmethod
    def explanation(cls, fact: Fact) -> 'Say':
        return cls(EXPLANATION, fact=fact)

    @classmethod
    def pause(cls) -> 'Say':
        """A pause, before the friend goes on to something new."""
        return cls(PAUSE)


# A right answer gets a cheer, and an answer found with Help (or after a
# slip) gets "Good try! You got there.". Each line has several ways of
# saying it, and the narrator chooses one.
CHEER = Say.line('cheer.right')
GOOD_TRY = Say.line('cheer.good_try')
SWAPPED_LINE = 'wand.swapped'
# Swapped digits this many times on one question move Help on (Query 4).
SWAPS_BEFORE_HELP = 2
# A glow goes on and off once in this many seconds: slowly enough never
# to flash (Stage 4, Query 2).
GLOW_PERIOD = 2.0


def pulse(seconds: float, reduce_motion: bool) -> float:
    """How strongly something glows, from 0 to 1, ``seconds`` after it
    started: on and off gently, starting from nothing. With reduce
    motion on, it glows steadily instead."""
    if reduce_motion:
        return 1.0
    return 0.5 - 0.5 * math.cos(2 * math.pi * seconds / GLOW_PERIOD)


@dataclass
class Outcome:
    """What follows something the child did."""

    result: Result | None = None
    says: list[Say] = field(default_factory=list)
    finished: bool = False  # the question is done: the answer was right
    chime: bool = False  # the soft "well done" chime
    clear: bool = False  # the typed answer goes
    keep: bool = False  # the typed answer stays on show, as tried


def cheer(helped: bool) -> Say:
    return GOOD_TRY if helped else CHEER


def well_done(fact: Fact, helped: bool) -> list[Say]:
    """After a right answer: a cheer, then the fact with its answer, so
    the child hears the whole fact once more: "Well done! One times four
    is four." (RJC, Stage 4, Prompt 3). The screen adds "Next question."
    (or another way of saying it) when another question follows."""
    return [cheer(helped), Say.answer(fact)]


def swapped(typed: int) -> Say:
    """Swapped digits: "6 and 3 are the correct numbers to use, but
    what order should they be in?" (RJC, Stage 4, Prompt 4)."""
    return Say.line(SWAPPED_LINE, typed=typed)


class ShieldSpellFlow:
    """One shield spell: see it, copy it, remember it."""

    kind = 'shield'

    def __init__(self, question: Question, slipped: bool = False):
        self.question = question
        self.spell = ShieldSpell(question.fact, slipped=slipped)
        self.swaps = 0  # swapped digits while remembering it

    @property
    def fact(self) -> Fact:
        return self.question.fact

    @property
    def step(self) -> SpellStep:
        return self.spell.step

    @property
    def helped(self) -> bool:
        """A slip on the last step counts as needing help."""
        return self.spell.slipped

    @property
    def done(self) -> bool:
        return self.spell.done

    # --- What shows
    # -----------------------------------------------------

    @property
    def shows_model(self) -> bool:
        """The fact and its answer at the top, with their picture."""
        return self.step in (
            SpellStep.SEE,
            SpellStep.COPY,
            SpellStep.COPY_AGAIN,
        )

    shows_picture = shows_model

    @property
    def shows_question(self) -> bool:
        """``1 × 1 = ?``, for the child to answer."""
        return self.step != SpellStep.SEE

    shows_choices = False
    counting = False
    help_available = False

    @property
    def glows_answer(self) -> bool:
        """Whether the answer at the top is there to copy, so it can
        glow for a child who waits (Query 3)."""
        return self.step in (SpellStep.COPY, SpellStep.COPY_AGAIN)

    def waiting_says(self) -> list[Say]:
        """What the friend says once to a child who waits on this step
        (RJC, Stage 4, Query 3). There is no Help button in the shield
        round, so it is the step's own instruction again."""
        if self.glows_answer:
            return [Say.line('shield.take_your_time_copy')]
        if self.step == SpellStep.REMEMBER:
            return [Say.line('shield.take_your_time_remember')]
        return []

    def opening(self) -> list[Say]:
        """See it: "One times one is one. Now you try!" A fact seen
        before the other way round says so too (gameplay.md,
        "Order")."""
        says = [Say.answer(self.fact)]
        if self.question.hint:
            says.append(Say.line('shield.turn_around', self.fact))
        says.append(Say.line('shield.now_you_try'))
        return says

    def seen(self) -> None:
        """The friend has finished showing it: now copy it."""
        self.spell.seen()

    def well_done(self) -> list[Say]:
        return well_done(self.fact, self.helped)

    def answer(self, value: int) -> Outcome:
        # Typing before the friend finishes moves straight on to
        # copying.
        self.seen()
        before = self.step
        result = self.spell.answer(value)
        if result == Result.SWAPPED:
            if before == SpellStep.REMEMBER:
                self.swaps += 1
                if self.swaps >= SWAPS_BEFORE_HELP:
                    # The answer comes back to copy, as after a slip.
                    self.spell.slip()
                    return Outcome(
                        result,
                        [swapped(value), Say.line('shield.look_again')],
                        clear=True,
                    )
            return Outcome(result, [swapped(value)], keep=True)
        if before == SpellStep.COPY:
            if result == Result.RIGHT:
                # Remember it: the answer at the top goes.
                return Outcome(
                    result, [Say.line('shield.by_yourself')], clear=True
                )
            return Outcome(result, [Say.line('shield.copy_this')], clear=True)
        if before == SpellStep.REMEMBER and result != Result.RIGHT:
            # A slip: the answer comes back, to copy again.
            return Outcome(result, [Say.line('shield.look_again')], clear=True)
        if result == Result.RIGHT:
            return Outcome(
                result,
                self.well_done(),
                finished=True,
                chime=True,
            )
        return Outcome(result, [Say.line('shield.copy_this')], clear=True)

    def state(self) -> dict:
        """What to keep if the child stops in the middle of the spell.
        It starts again from "see it", remembering any slip."""
        return {'slipped': self.spell.slipped}


class WandQuestionFlow:
    """One wand question, from memory, with Help."""

    kind = 'wand'

    def __init__(self, question: Question, help_step: int = 0):
        self.question = question
        self.wand = WandQuestion(question.fact, help_step=HelpStep(help_step))
        # The explanation has reached the answer, which now shows at the
        # top, to copy.
        self.explained = self.wand.help_step == HelpStep.EXPLANATION
        self.seconds = 0.0  # time spent answering, leaving out pauses
        self.timing = False
        self.swaps = 0  # swapped digits on this question

    @property
    def fact(self) -> Fact:
        return self.question.fact

    @property
    def help_step(self) -> HelpStep:
        return self.wand.help_step

    @property
    def helped(self) -> bool:
        return self.wand.helped

    @property
    def done(self) -> bool:
        return self.wand.done

    # --- What shows
    # -----------------------------------------------------

    @property
    def shows_model(self) -> bool:
        return self.explained

    shows_question = True

    @property
    def shows_picture(self) -> bool:
        return self.help_step >= HelpStep.PICTURE

    @property
    def shows_choices(self) -> bool:
        return self.help_step == HelpStep.CHOICES and not self.done

    @property
    def counting(self) -> bool:
        return self.help_step == HelpStep.EXPLANATION

    @property
    def help_available(self) -> bool:
        return not self.done

    @property
    def choices(self) -> list[int]:
        """Three answers from the same times table, never tricks."""
        return three_choices(self.fact)

    glows_answer = False

    def waiting_says(self) -> list[Say]:
        """What the friend says once to a child who waits (RJC, Stage
        4, Query 2), while Help can still go further."""
        if self.help_step < HelpStep.EXPLANATION:
            return [Say.line('wand.take_your_time')]
        return []

    def opening(self) -> list[Say]:
        """The fact, spoken: "six times seven", and nothing more. A
        fact seen before the other way round gets RJC's hint with the
        first step of Help, if the child needs it (Stage 4, Prompt
        4)."""
        return [Say.question(self.fact)]

    # --- What the child does
    # ---------------------------------------------

    def well_done(self) -> list[Say]:
        return well_done(self.fact, self.helped)

    def begin_timing(self) -> None:
        """The friend has asked the question: the answer time starts."""
        self.timing = True

    def tick(self, dt: float) -> None:
        """Time passes on the question (never while paused, because the
        screen stops moving while the pause menu is open)."""
        if self.timing and not self.done:
            self.seconds += dt

    def press_help(self) -> Outcome:
        """One step further. At the last step, the explanation again."""
        before = self.help_step
        step = self.wand.press_help()
        if step == before and step != HelpStep.EXPLANATION:
            return Outcome()  # the question is done
        return Outcome(says=self._help_says(step))

    def _help_says(self, step: HelpStep) -> list[Say]:
        if step == HelpStep.PICTURE:
            # "Here is a picture to help.", or for a fact seen before
            # the other way round, "6 × 7 is the same as 7 × 6. Do you
            # remember that one?" Then "If you need more help, just
            # ask!" (RJC, Stage 4, Prompt 4).
            if self.question.hint:
                first = Say.line('help.turn_around', self.fact)
            else:
                first = Say.line('help.picture')
            return [first, Say.line('help.more')]
        if step == HelpStep.CHOICES:
            return [Say.line('help.choices')]
        return [Say.explanation(self.fact)]

    def answer(self, value: int) -> Outcome:
        self.begin_timing()
        before = self.help_step
        result = self.wand.answer(value)
        if result == Result.RIGHT:
            return Outcome(
                result,
                self.well_done(),
                finished=True,
                chime=True,
            )
        if result == Result.SWAPPED:
            self.swaps += 1
            if (
                self.swaps >= SWAPS_BEFORE_HELP
                and before < HelpStep.EXPLANATION
            ):
                # Not a mistake, but Help moves on: the picture first,
                # after a pause.
                step = self.wand.press_help()
                return Outcome(
                    result,
                    [swapped(value), Say.pause()] + self._help_says(step),
                    keep=True,
                )
            return Outcome(result, [swapped(value)], keep=True)
        if self.help_step != before:
            return Outcome(result, self._help_says(self.help_step), clear=True)
        # After the explanation, the answer is showing at the top: the
        # friend says it again, to copy.
        return Outcome(
            result,
            [Say.answer(self.fact), Say.line('help.type_it')],
            clear=True,
        )

    def finish_explanation(self) -> Outcome:
        """The friend has counted up to the answer: it shows at the top,
        and the child types it in."""
        self.explained = True
        return Outcome(says=[Say.line('help.type_it')])

    def state(self) -> dict:
        """What to keep if the child stops in the middle of the
        question, so they come back to the same Help step."""
        return {'help_step': int(self.help_step)}


class Counting:
    """Which rows of Help's picture are lit as the friend counts.

    The explanation is said as separate clips: "Six times seven means
    six groups of seven sparks.", "Let's count up in sevens!", then one
    clip for each row's running total, then the answer. Each row lights
    as its total starts to be said, so the counting is in step with the
    voice. If the friend can't be heard, the rows light at a steady
    pace instead, after time to read the caption.
    """

    FIRST_TOTAL = 2  # the clip that says the first row's total
    READING_SECONDS = 3.0  # without sound, before the first row lights
    ROW_SECONDS = 1.25  # without sound, between rows, unless told

    def __init__(
        self, rows: int, follows_voice: bool, row_seconds: float | None = None
    ):
        self.rows = rows
        self.follows_voice = follows_voice
        # With the voice, the narrator keeps the pace (the tuning
        # file's counting_seconds_per_number); without it, this does.
        self.row_seconds = row_seconds or self.ROW_SECONDS
        self.lit = 0
        self.done = False
        self._elapsed = 0.0

    def update(
        self, dt: float, part: int, playing: bool, finished: bool
    ) -> None:
        """Move on. ``part`` is the clip the friend is on, ``playing``
        whether it has started, and ``finished`` whether the friend has
        stopped saying the explanation."""
        if self.done:
            return
        if not self.follows_voice:
            self._elapsed += dt
            after = self._elapsed - self.READING_SECONDS
            rows = (
                math.floor(after / self.row_seconds) + 1 if after >= 0 else 0
            )
            self.lit = max(0, min(self.rows, rows))
            if after >= self.rows * self.row_seconds:
                self.done = True
            return
        if finished:
            self.lit = self.rows
            self.done = True
            return
        counted = part - self.FIRST_TOTAL + (1 if playing else 0)
        self.lit = max(0, min(self.rows, counted))
        if part >= self.FIRST_TOTAL + self.rows:
            # The friend is saying the answer.
            self.lit = self.rows
            self.done = True


class WaitPrompt:
    """When a child waits on a question (Stage 4, Query 2).

    After a quiet wait with nothing typed, the friend says once, "Take
    your time. You can press Help if you like.", and the Help button
    starts to glow on and off. The friend never says it again on the
    same question, but Help keeps glowing until it is pressed or the
    question ends. Waiting is never counted against the child.
    """

    def __init__(self, wait_seconds: float):
        self.wait_seconds = wait_seconds
        self.quiet = 0.0
        self.said = False
        self.glowing = False
        self._time = 0.0

    def update(self, dt: float, friend_speaking: bool) -> bool:
        """Move on. Returns True when the friend should speak."""
        self._time += dt
        if self.said or friend_speaking:
            return False
        self.quiet += dt
        if self.quiet >= self.wait_seconds:
            self.said = True
            self.glowing = True
            self._time = 0.0  # the glow starts softly, from nothing
            return True
        return False

    def something_happened(self) -> None:
        """The child did something: the wait starts again."""
        self.quiet = 0.0

    def help_pressed(self) -> None:
        self.glowing = False
        self.quiet = 0.0

    def glow(self, reduce_motion: bool) -> float:
        """How strongly Help glows now, from 0 to 1. With reduce motion
        on, the glow stays still instead of going on and off."""
        if not self.glowing:
            return 0.0
        return pulse(self._time, reduce_motion)
