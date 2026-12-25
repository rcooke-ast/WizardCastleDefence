"""Checking answers, and the steps of Help, for the question screens.

This is the logic the question screens (Stage 4) use. Every question
ends with the child giving the right answer, and every finished question
adds the same charge, whatever the size of the answer (gameplay.md).
"""

from dataclasses import dataclass, field
from enum import Enum, IntEnum

from wizardcastle.learning.facts import TABLES, Fact, look_alike

CHARGE_PER_QUESTION = 1


class Result(Enum):
    RIGHT = 'right'
    SWAPPED = 'swapped'  # the right digits in the wrong order: not a mistake
    NOT_YET = 'not yet'


def check(fact: Fact, answer: int) -> Result:
    if answer == fact.answer:
        return Result.RIGHT
    if look_alike(answer, fact.answer):
        return Result.SWAPPED
    return Result.NOT_YET


def three_choices(fact: Fact) -> list[int]:
    """The right answer and its neighbours in its times table.

    They come smallest first, such as 36, 42, and 48 for 6 × 7
    (gameplay.md, "Help"). A choice is never a trick, so an answer
    that looks like the right one (45 for 54) is skipped, and the next
    one out is used instead.
    """
    table, number = fact.first, fact.second
    choices = [fact.answer]
    # Neighbours, nearest first: one below, one above, two below, ...
    steps = [step for gap in range(1, 12) for step in (-gap, gap)]
    for step in steps:
        other = number + step
        if other not in TABLES:
            continue
        answer = table * other
        if answer in choices or look_alike(answer, fact.answer):
            continue
        choices.append(answer)
        if len(choices) == 3:
            break
    return sorted(choices)


class HelpStep(IntEnum):
    NONE = 0
    PICTURE = 1  # rows of sparks
    CHOICES = 2  # three answers in place of the number pad
    EXPLANATION = 3  # the friend counts up, row by row


@dataclass
class WandQuestion:
    """One question from memory, and how much Help it has needed.

    Each press of Help goes one step further, and a mistake moves on one
    step by itself. Swapped digits get a second look and don't count.
    """

    fact: Fact
    help_step: HelpStep = HelpStep.NONE
    done: bool = False
    answers: list[int] = field(default_factory=list)

    @property
    def helped(self) -> bool:
        return self.help_step > HelpStep.NONE

    def press_help(self) -> HelpStep:
        if not self.done and self.help_step < HelpStep.EXPLANATION:
            self.help_step = HelpStep(self.help_step + 1)
        return self.help_step

    def answer(self, value: int) -> Result:
        result = check(self.fact, value)
        self.answers.append(value)
        if result == Result.RIGHT:
            self.done = True
        elif result == Result.NOT_YET:
            self.press_help()
        return result


class SpellStep(IntEnum):
    SEE = 1  # the fact and its answer, with its picture
    COPY = 2  # type the answer while it is still showing
    REMEMBER = 3  # type it again with the answer hidden
    COPY_AGAIN = 4  # after a slip, the answer comes back to copy
    DONE = 5


@dataclass
class ShieldSpell:
    """One shield spell: see it, copy it, and remember it.

    A slip on the third step brings the answer back to copy again, and
    that finishes the spell (it counts as having needed help). Copying
    can never fail for good: the answer is showing.
    """

    fact: Fact
    step: SpellStep = SpellStep.SEE
    slipped: bool = False

    @property
    def done(self) -> bool:
        return self.step == SpellStep.DONE

    def seen(self) -> None:
        if self.step == SpellStep.SEE:
            self.step = SpellStep.COPY

    def answer(self, value: int) -> Result:
        result = check(self.fact, value)
        if self.step in (SpellStep.COPY, SpellStep.COPY_AGAIN):
            if result == Result.RIGHT:
                self.step = (
                    SpellStep.REMEMBER
                    if self.step == SpellStep.COPY
                    else SpellStep.DONE
                )
        elif self.step == SpellStep.REMEMBER:
            if result == Result.RIGHT:
                self.step = SpellStep.DONE
            elif result == Result.NOT_YET:
                self.slip()
        return result

    def slip(self) -> None:
        """A slip on the last step: the answer comes back, to copy
        again, and the spell counts as having needed help."""
        if self.step == SpellStep.REMEMBER:
            self.slipped = True
            self.step = SpellStep.COPY_AGAIN
