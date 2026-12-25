"""Tests for the question flow, as plain logic (Stage 4, Tasks 4 to 7).

Every path through a shield spell and a wand question ends with the
right answer, Help goes in order, the counting keeps in step with the
friend, and a child who waits is helped once, gently.
"""

import itertools
import random

import pytest

from wizardcastle import config
from wizardcastle.learning.answers import HelpStep, Result, SpellStep
from wizardcastle.learning.facts import Fact
from wizardcastle.learning.rounds import Question
from wizardcastle.play import questions, upgrades
from wizardcastle.play.questions import (
    Counting,
    Say,
    ShieldSpellFlow,
    WaitPrompt,
    WandQuestionFlow,
)

SIX_SEVEN = Fact(6, 7)
RIGHT, SWAPPED, NOT_YET = 42, 24, 40
NEVER_SAID = ('wrong', 'hurry', 'quick')


def shield(fact=SIX_SEVEN, hint=False):
    return ShieldSpellFlow(Question(fact, hint=hint))


def wand(fact=SIX_SEVEN, hint=False):
    return WandQuestionFlow(Question(fact, hint=hint))


def lines(outcome):
    return [say.line_id for say in outcome.says if say.kind == questions.LINE]


# --- The shield round -------------------------------------------------


def test_see_it_says_the_answer_then_now_you_try():
    flow = shield()
    assert flow.step == SpellStep.SEE
    assert flow.opening() == [
        Say.answer(SIX_SEVEN),
        Say.line('shield.now_you_try'),
    ]
    # The fact and its answer show at the top, with the picture.
    assert flow.shows_model and flow.shows_picture
    assert not flow.shows_question
    assert not flow.help_available


def test_a_turned_around_fact_says_so_in_the_shield_round():
    flow = shield(hint=True)
    assert Say.line('shield.turn_around', SIX_SEVEN) in flow.opening()


def test_copy_it_then_remember_it():
    flow = shield()
    flow.seen()
    assert flow.step == SpellStep.COPY
    assert flow.shows_model and flow.shows_question
    outcome = flow.answer(RIGHT)
    assert lines(outcome) == ['shield.by_yourself'] and outcome.clear
    # Remember it: the answer at the top goes, and the picture too.
    assert flow.step == SpellStep.REMEMBER
    assert not flow.shows_model and not flow.shows_picture
    outcome = flow.answer(RIGHT)
    assert outcome.finished and outcome.chime
    assert lines(outcome)[0] == 'cheer.right'
    assert not flow.helped


def test_a_slip_brings_the_answer_back_to_copy_again():
    flow = shield()
    flow.seen()
    flow.answer(RIGHT)
    outcome = flow.answer(NOT_YET)
    assert lines(outcome) == ['shield.look_again']
    assert flow.step == SpellStep.COPY_AGAIN and flow.shows_model
    outcome = flow.answer(RIGHT)
    assert outcome.finished
    # It counts as needing help, and gets "Good try! You got there."
    assert flow.helped
    assert lines(outcome) == ['cheer.good_try']


def test_typing_while_seeing_it_moves_on_to_copying():
    flow = shield()
    flow.answer(RIGHT)
    assert flow.step == SpellStep.REMEMBER


def test_swapped_digits_in_the_shield_round_are_kind():
    flow = shield()
    flow.seen()
    outcome = flow.answer(SWAPPED)
    assert lines(outcome) == ['wand.swapped'] and outcome.keep
    # "2 and 4 are the correct numbers to use...": the digits typed.
    assert outcome.says[0].typed == SWAPPED
    assert flow.step == SpellStep.COPY


@pytest.mark.parametrize(
    'answers',
    list(itertools.product((RIGHT, SWAPPED, NOT_YET), repeat=4)),
)
def test_every_path_through_a_shield_spell_ends_right(answers):
    flow = shield()
    flow.seen()
    for value in answers:
        outcome = flow.answer(value)
        for say in outcome.says:
            assert not any(word in say.line_id for word in NEVER_SAID)
        if outcome.finished:
            assert value == RIGHT
            return
    # Not finished yet: right answers always finish it, at most two.
    for _ in range(2):
        if flow.answer(RIGHT).finished:
            return
    pytest.fail('the spell never finished')


# --- The wand round ---------------------------------------------------


def test_the_wand_question_is_spoken_with_no_picture():
    flow = wand()
    assert flow.opening() == [Say.question(SIX_SEVEN)]
    assert flow.shows_question
    assert not flow.shows_picture and not flow.shows_model
    assert flow.help_available


def test_a_turned_around_fact_gets_rjcs_hint_with_the_picture():
    """The hint comes with the first step of Help, only if the child
    needs it, so the question itself is short (RJC, Stage 4, Prompt
    4)."""
    flow = wand(hint=True)
    assert flow.opening() == [Say.question(SIX_SEVEN)]
    outcome = flow.press_help()
    assert outcome.says == [
        Say.line('help.turn_around', SIX_SEVEN),
        Say.line('help.more'),
    ]
    assert flow.shows_picture


def test_a_right_answer_gets_a_cheer_and_a_chime():
    flow = wand()
    outcome = flow.answer(RIGHT)
    assert outcome.finished and outcome.chime
    # One of the cheers: the narrator chooses which (RJC, Stage 4,
    # Prompt 4).
    assert outcome.says[0] == questions.CHEER
    # Then the fact with its answer (RJC, Stage 4, Prompt 3).
    assert outcome.says[1] == Say.answer(SIX_SEVEN)
    assert not flow.helped


def test_a_finished_spell_says_the_fact_with_its_answer():
    flow = shield()
    flow.seen()
    flow.answer(RIGHT)
    outcome = flow.answer(RIGHT)
    assert outcome.finished
    assert outcome.says[1:] == [Say.answer(SIX_SEVEN)]


def test_swapped_digits_are_not_a_mistake():
    flow = wand()
    outcome = flow.answer(SWAPPED)
    assert outcome.result == Result.SWAPPED
    assert lines(outcome) == ['wand.swapped']
    assert outcome.keep and not outcome.finished
    assert flow.help_step == HelpStep.NONE and not flow.helped
    assert flow.answer(RIGHT).finished
    assert not flow.helped


def test_help_goes_one_step_further_each_press():
    flow = wand()
    assert lines(flow.press_help()) == ['help.picture', 'help.more']
    assert flow.shows_picture and not flow.shows_choices
    assert lines(flow.press_help()) == ['help.choices']
    assert flow.shows_choices and flow.choices == [36, 42, 48]
    outcome = flow.press_help()
    assert outcome.says == [Say.explanation(SIX_SEVEN)]
    assert flow.counting and not flow.shows_choices
    # Pressing again at the last step says the explanation again.
    assert flow.press_help().says == [Say.explanation(SIX_SEVEN)]
    assert flow.helped


def test_a_wrong_answer_moves_to_the_next_step_by_itself():
    flow = wand()
    outcome = flow.answer(NOT_YET)
    assert flow.help_step == HelpStep.PICTURE
    assert lines(outcome) == ['help.picture', 'help.more'] and outcome.clear
    flow.answer(NOT_YET)
    assert flow.help_step == HelpStep.CHOICES
    outcome = flow.answer(36)
    assert flow.help_step == HelpStep.EXPLANATION
    assert outcome.says == [Say.explanation(SIX_SEVEN)]


def test_after_the_explanation_the_answer_shows_to_copy():
    flow = wand()
    for _ in range(3):
        flow.press_help()
    assert not flow.shows_model
    outcome = flow.finish_explanation()
    assert lines(outcome) == ['help.type_it']
    assert flow.shows_model
    outcome = flow.answer(NOT_YET)
    assert outcome.says == [Say.answer(SIX_SEVEN), Say.line('help.type_it')]
    outcome = flow.answer(RIGHT)
    assert outcome.finished
    assert lines(outcome) == ['cheer.good_try']


@pytest.mark.parametrize('seed', range(200))
def test_every_wand_question_ends_with_the_right_answer(seed):
    rng = random.Random(seed)
    fact = Fact(rng.randint(1, 12), rng.randint(1, 12))
    flow = WandQuestionFlow(Question(fact))
    wrong = [n for n in range(1, 145) if n != fact.answer]
    for _ in range(12):
        action = rng.choice(('right', 'wrong', 'help', 'swapped'))
        if action == 'help':
            flow.press_help()
            continue
        if action == 'right':
            value = fact.answer
        elif action == 'swapped' and fact.answer >= 10:
            value = int(str(fact.answer)[::-1])
        else:
            value = rng.choice(wrong)
        outcome = flow.answer(value)
        if outcome.finished:
            assert value == fact.answer
            return
        assert flow.help_step <= HelpStep.EXPLANATION
    # A child who has not got there yet always can: the answer is right.
    assert flow.answer(fact.answer).finished


def test_answer_time_counts_only_once_timing_starts():
    flow = wand()
    flow.tick(5.0)
    assert flow.seconds == 0
    flow.begin_timing()
    flow.tick(2.5)
    flow.tick(1.0)
    assert flow.seconds == pytest.approx(3.5)
    flow.answer(RIGHT)
    flow.tick(4.0)  # after the answer, time no longer counts
    assert flow.seconds == pytest.approx(3.5)


def test_a_question_keeps_its_help_step_to_come_back_to():
    flow = wand()
    flow.press_help()
    flow.press_help()
    assert flow.state() == {'help_step': 2}
    again = WandQuestionFlow(Question(SIX_SEVEN), help_step=2)
    assert again.shows_choices
    spell = shield()
    spell.seen()
    spell.answer(RIGHT)
    spell.answer(NOT_YET)
    assert spell.state() == {'slipped': True}


# --- Counting in step with the friend --------------------------------


def test_each_row_lights_as_its_total_starts_to_be_said():
    counting = Counting(rows=6, follows_voice=True)
    # "Six times seven means ..." and "Let's count up in sevens!"
    counting.update(0.1, part=0, playing=True, finished=False)
    counting.update(0.1, part=1, playing=True, finished=False)
    assert counting.lit == 0
    # Waiting for the clip for "Seven...": not lit yet.
    counting.update(0.1, part=2, playing=False, finished=False)
    assert counting.lit == 0
    counting.update(0.1, part=2, playing=True, finished=False)
    assert counting.lit == 1
    counting.update(0.1, part=4, playing=True, finished=False)
    assert counting.lit == 3 and not counting.done
    # "Six times seven is forty-two."
    counting.update(0.1, part=8, playing=True, finished=False)
    assert counting.lit == 6 and counting.done


@pytest.mark.parametrize('row_seconds', [None, 1.25, 2.0])
def test_without_sound_the_rows_light_at_a_steady_pace(row_seconds):
    counting = Counting(rows=3, follows_voice=False, row_seconds=row_seconds)
    pace = counting.row_seconds
    # No faster than one number a second (RJC, Stage 4, Prompt 4).
    assert pace >= 1.0 and pace == (row_seconds or Counting.ROW_SECONDS)
    counting.update(Counting.READING_SECONDS - 0.1, 0, False, False)
    assert counting.lit == 0
    counting.update(0.2, 0, False, False)
    assert counting.lit == 1
    counting.update(pace - 0.2, 0, False, False)
    assert counting.lit == 1  # not yet
    counting.update(0.2, 0, False, False)
    assert counting.lit == 2
    counting.update(2 * pace, 0, False, False)
    assert counting.lit == 3 and counting.done


def test_if_the_friend_stops_every_row_is_counted():
    counting = Counting(rows=6, follows_voice=True)
    counting.update(0.1, part=3, playing=True, finished=False)
    counting.update(0.1, part=0, playing=False, finished=True)
    assert counting.lit == 6 and counting.done


# --- A child who waits (Query 2) -------------------------------------


def test_the_friend_speaks_once_after_a_quiet_wait():
    wait = WaitPrompt(15)
    assert not wait.update(10, friend_speaking=False)
    # Time while the friend is speaking doesn't count.
    assert not wait.update(30, friend_speaking=True)
    assert not wait.glowing
    assert wait.update(5, friend_speaking=False)
    assert wait.glowing
    # Never again on the same question, however long the child waits.
    assert not wait.update(100, friend_speaking=False)
    assert wait.glowing


def test_typing_starts_the_wait_again():
    wait = WaitPrompt(15)
    wait.update(14, False)
    wait.something_happened()
    assert not wait.update(14, False)
    assert wait.update(1, False)


def test_help_glows_on_and_off_gently():
    wait = WaitPrompt(15)
    wait.update(15, False)
    strengths = []
    for _ in range(40):
        wait.update(0.1, False)
        strengths.append(wait.glow(reduce_motion=False))
    assert min(strengths) < 0.1 and max(strengths) > 0.9
    # Slow enough never to flash: no more than once a second.
    assert questions.GLOW_PERIOD >= 1.0
    # With reduce motion on, the glow is still.
    assert wait.glow(reduce_motion=True) == 1.0
    wait.help_pressed()
    assert wait.glow(reduce_motion=False) == 0.0


# --- Upgrades ---------------------------------------------------------


def test_each_upgrade_can_be_chosen_up_to_three_times():
    chosen = upgrades.Upgrades(limit=3)
    for _ in range(3):
        assert chosen.choose(upgrades.STRONGER)
    assert not chosen.choose(upgrades.STRONGER)
    assert chosen.full(upgrades.STRONGER)
    assert chosen.available() == [upgrades.FURTHER, upgrades.MORE_OFTEN]
    for kind in (upgrades.FURTHER, upgrades.MORE_OFTEN):
        for _ in range(3):
            chosen.choose(kind)
    assert chosen.all_full and chosen.suggestion() is None
    chosen.reset()
    assert chosen.available() == list(upgrades.KINDS)


def test_the_friend_suggests_an_upgrade_chosen_least():
    chosen = upgrades.Upgrades(limit=3)
    chosen.choose(upgrades.STRONGER)
    chosen.choose(upgrades.FURTHER)
    assert chosen.suggestion() == upgrades.MORE_OFTEN


def test_saved_upgrades_are_read_safely():
    read = upgrades.Upgrades.from_dict(
        {'stronger': 9, 'further': -2, 'more_often': 'lots'}, limit=3
    )
    assert read.to_dict() == {'stronger': 3, 'further': 0, 'more_often': 0}
    assert upgrades.Upgrades.from_dict(None, 3).to_dict() == dict.fromkeys(
        upgrades.KINDS, 0
    )


def test_the_friend_explains_after_a_wait_and_suggests_after_a_longer_one():
    tuning = config.load_tuning()
    first = tuning.friend_first_wait_seconds
    second = tuning.friend_second_wait_seconds
    helper = upgrades.UpgradeHelp(first, second)
    assert helper.update(first - 1, friend_speaking=False) is None
    assert helper.update(100, friend_speaking=True) is None
    assert helper.update(1, friend_speaking=False) == upgrades.EXPLAIN
    assert helper.update(second - first - 1, False) is None
    assert helper.update(1, False) == upgrades.SUGGEST
    assert helper.update(100, False) is None


def test_the_suggested_upgrade_glows_on_and_off():
    """RJC, Stage 4, Prompt 4: a steady outline on a gold button was
    hard to notice, so the suggestion glows on and off, as Help does."""
    helper = upgrades.UpgradeHelp(15, 30)
    assert helper.glow(reduce_motion=False) == 0.0
    helper.update(30, False)
    helper.update(30, False)
    assert helper.suggested
    strengths = []
    for _ in range(40):
        helper.update(0.1, False)
        strengths.append(helper.glow(reduce_motion=False))
    assert min(strengths) < 0.1 and max(strengths) > 0.9
    assert helper.glow(reduce_motion=True) == 1.0  # still, not flashing


# --- A child who waits in the shield round (Query 3) ------------------


def test_the_shield_round_has_its_own_words_for_a_child_who_waits():
    flow = shield()
    assert flow.waiting_says() == []  # see it: the friend is showing it
    flow.seen()
    assert flow.waiting_says() == [Say.line('shield.take_your_time_copy')]
    assert flow.glows_answer  # the answer to copy glows
    flow.answer(RIGHT)
    assert flow.waiting_says() == [Say.line('shield.take_your_time_remember')]
    assert not flow.glows_answer  # the answer has gone
    flow.answer(NOT_YET)  # a slip: the answer comes back to copy
    assert flow.waiting_says() == [Say.line('shield.take_your_time_copy')]
    assert flow.glows_answer


def test_the_wand_round_offers_help_to_a_child_who_waits():
    flow = wand()
    assert flow.waiting_says() == [Say.line('wand.take_your_time')]
    assert not flow.glows_answer
    for _ in range(3):
        flow.press_help()
    assert flow.waiting_says() == []  # Help can go no further


# --- Swapped digits again and again (Query 4) -------------------------


def test_a_second_swap_brings_the_picture():
    flow = wand()
    outcome = flow.answer(SWAPPED)
    assert lines(outcome) == ['wand.swapped']
    assert flow.help_step == HelpStep.NONE and not flow.helped
    outcome = flow.answer(SWAPPED)
    # The same kind words, then after a pause, the picture appears by
    # itself.
    assert lines(outcome) == ['wand.swapped', 'help.picture', 'help.more']
    assert outcome.says[1] == Say.pause()
    assert flow.help_step == HelpStep.PICTURE and flow.shows_picture
    assert outcome.keep and not outcome.finished
    assert flow.helped  # it counts as Help, so the fact comes back sooner
    outcome = flow.answer(SWAPPED)
    assert lines(outcome) == ['wand.swapped', 'help.choices']
    assert flow.help_step == HelpStep.CHOICES
    flow.answer(SWAPPED)
    assert flow.help_step == HelpStep.EXPLANATION
    # At the last step, the answer is showing to copy: just the words.
    outcome = flow.answer(SWAPPED)
    assert lines(outcome) == ['wand.swapped']
    assert flow.answer(RIGHT).finished


def test_a_second_swap_while_remembering_brings_the_answer_back():
    flow = shield()
    flow.seen()
    flow.answer(SWAPPED)  # copying: the answer is showing, so just words
    flow.answer(SWAPPED)
    assert flow.step == SpellStep.COPY and not flow.helped
    flow.answer(RIGHT)
    outcome = flow.answer(SWAPPED)
    assert lines(outcome) == ['wand.swapped']
    assert flow.step == SpellStep.REMEMBER
    outcome = flow.answer(SWAPPED)
    assert lines(outcome) == ['wand.swapped', 'shield.look_again']
    assert flow.step == SpellStep.COPY_AGAIN and flow.shows_model
    assert flow.helped  # as after a slip
    assert flow.answer(RIGHT).finished
