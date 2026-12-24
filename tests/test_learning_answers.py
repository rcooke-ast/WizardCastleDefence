"""Tests for checking answers and the steps of Help (Task 6)."""

import pytest

from wizardcastle.learning.answers import (
    CHARGE_PER_QUESTION,
    HelpStep,
    Result,
    ShieldSpell,
    SpellStep,
    WandQuestion,
    check,
    three_choices,
)
from wizardcastle.learning.facts import TABLES, Fact, look_alike


def test_checking_an_answer():
    assert check(Fact(6, 7), 42) == Result.RIGHT
    assert check(Fact(6, 7), 24) == Result.SWAPPED
    assert check(Fact(12, 11), 123) == Result.SWAPPED
    assert check(Fact(6, 7), 41) == Result.NOT_YET
    assert check(Fact(2, 3), 6) == Result.RIGHT


@pytest.mark.parametrize('first', TABLES)
@pytest.mark.parametrize('second', TABLES)
def test_three_choices_for_every_fact(first, second):
    fact = Fact(first, second)
    choices = three_choices(fact)
    assert len(set(choices)) == 3
    assert fact.answer in choices
    assert choices == sorted(choices)
    # All from the same times table, and never a trick.
    assert all(choice % first == 0 for choice in choices)
    assert not any(look_alike(choice, fact.answer) for choice in choices)


def test_the_choices_gameplay_md_gives():
    assert three_choices(Fact(6, 7)) == [36, 42, 48]
    assert three_choices(Fact(9, 6)) == [36, 54, 63]  # 45 is skipped
    assert three_choices(Fact(6, 1)) == [6, 12, 18]
    assert three_choices(Fact(6, 12)) == [60, 66, 72]


def test_help_goes_one_step_at_a_time():
    question = WandQuestion(Fact(6, 7))
    assert question.help_step == HelpStep.NONE
    assert question.press_help() == HelpStep.PICTURE
    assert question.answer(41) == Result.NOT_YET  # a mistake moves on
    assert question.help_step == HelpStep.CHOICES
    assert question.press_help() == HelpStep.EXPLANATION
    assert question.press_help() == HelpStep.EXPLANATION  # the last step
    assert question.answer(42) == Result.RIGHT
    assert question.done and question.helped


def test_swapped_digits_are_not_a_mistake():
    question = WandQuestion(Fact(6, 7))
    assert question.answer(24) == Result.SWAPPED
    assert question.help_step == HelpStep.NONE
    assert question.answer(42) == Result.RIGHT
    assert not question.helped


def test_a_shield_spell_sees_copies_and_remembers():
    spell = ShieldSpell(Fact(1, 1))
    spell.seen()
    assert spell.step == SpellStep.COPY
    assert spell.answer(1) == Result.RIGHT
    assert spell.step == SpellStep.REMEMBER
    assert spell.answer(1) == Result.RIGHT
    assert spell.done and not spell.slipped


def test_a_slip_brings_the_answer_back_to_copy():
    spell = ShieldSpell(Fact(3, 4))
    spell.seen()
    spell.answer(5)  # copying: try again, nothing lost
    assert spell.step == SpellStep.COPY
    spell.answer(12)
    spell.answer(21)  # swapped: look again, not a slip
    assert spell.step == SpellStep.REMEMBER and not spell.slipped
    spell.answer(13)  # a slip
    assert spell.step == SpellStep.COPY_AGAIN and spell.slipped
    spell.answer(12)
    assert spell.done


def test_every_question_adds_the_same_charge():
    assert CHARGE_PER_QUESTION == 1
