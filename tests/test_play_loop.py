"""Tests for the first playable loop (Stage 4, Task 8).

A simulated child plays a whole level through the real screens, without
a window, and the game is stopped and started again in the middle of a
question.
"""

import random
from datetime import date

import pygame

from tests.helpers import key
from tests.play_helpers import (
    STEP,
    advance,
    answer_right,
    answering,
    click_button,
    friend_finished,
    press_when_ready,
    start_game,
    to_wand_round,
    type_answer,
    until,
    wait_to_answer,
)
from wizardcastle import config
from wizardcastle.learning.answers import HelpStep, SpellStep
from wizardcastle.learning.facts import look_alike
from wizardcastle.play import upgrades
from wizardcastle.play.journey import Journey, Step
from wizardcastle.saves import SaveStore
from wizardcastle.scenes.pause import PauseMenu
from wizardcastle.scenes.round import RoundScreen
from wizardcastle.scenes.stand_in import CELEBRATE, BattleStandIn
from wizardcastle.scenes.upgrade import UpgradeScreen
from wizardcastle.speech import script as scripts

TUNING = config.load_tuning()
DAY = date(2027, 1, 4)


# --- The journey, as plain logic -------------------------------------


def test_a_new_journey_starts_with_a_shield_round():
    journey = Journey(TUNING, DAY)
    assert journey.step == Step.NEXT_BATTLE
    journey.begin_battle()
    assert journey.step == Step.SHIELD
    assert journey.learner.round_kind == 'shield'
    assert journey.current_question() is not None


def test_the_steps_follow_the_loop():
    journey = Journey(TUNING, DAY)
    journey.begin_battle()
    while journey.step == Step.SHIELD:
        journey.finish_spell(slipped=False)
    assert journey.step == Step.WAND
    assert journey.learner.round_kind == 'wand'
    while journey.step == Step.WAND:
        journey.finish_wand_question(helped=False, seconds=3.0)
    assert journey.step == Step.UPGRADE
    assert journey.choose_upgrade(upgrades.FURTHER)
    assert journey.step == Step.BATTLE
    assert not journey.finish_battle()
    assert journey.step == Step.AFTER_BATTLE
    journey.keep_going()
    assert journey.step == Step.NEXT_BATTLE


def test_saved_steps_agree_with_the_learning_engine():
    journey = Journey(TUNING, DAY)
    journey.begin_battle()
    data = journey.to_dict()
    progress = journey.progress()
    again = Journey(TUNING, DAY, progress, data)
    assert again.step == Step.SHIELD
    # A step that says "wand" with no round under way starts afresh.
    confused = Journey(TUNING, DAY, {}, {'step': 'wand'})
    assert confused.step == Step.NEXT_BATTLE
    # Damaged play data never stops the game.
    for damaged in ({'step': 'dancing'}, {'upgrades': 'many'}, 'oops'):
        assert Journey(TUNING, DAY, {}, damaged).step == Step.NEXT_BATTLE


def test_after_a_battle_the_child_comes_back_to_the_next_battle():
    journey = Journey(TUNING, DAY, play={'step': 'after_battle'})
    assert journey.resume() == Step.NEXT_BATTLE


# --- The real screens ------------------------------------------------


class Child:
    """A simulated child, who is often right, and sometimes needs Help,
    slips, or swaps digits."""

    def __init__(self, seed: int, accuracy: float = 0.7):
        self.rng = random.Random(seed)
        self.accuracy = accuracy

    def wrong(self, answer: int) -> int:
        value = answer + 1
        while look_alike(value, answer):
            value += 1
        return value

    def act(self, app, screen: RoundScreen) -> None:
        fact = screen.flow.fact
        chance = self.rng.random()
        if screen.kind == 'shield':
            value = fact.answer if chance < 0.85 else self.wrong(fact.answer)
            type_answer(app, value)
            return
        swapped = int(str(fact.answer)[::-1])
        if chance < self.accuracy:
            type_answer(app, fact.answer)
        elif chance < self.accuracy + 0.08 and look_alike(
            swapped, fact.answer
        ):
            type_answer(app, swapped)
        elif chance < self.accuracy + 0.18 and screen.flow.help_available:
            click_button(app, screen.help_button)
        elif screen.flow.shows_choices:
            click_button(app, self.rng.choice(screen.choice_buttons))
            key(app, pygame.K_RETURN)
        else:
            type_answer(app, self.wrong(fact.answer))


def play_level(app, child: Child, most_seconds: float = 4000):
    """Play until the level's celebration, through the real screens.
    Returns what happened."""
    finished = {'spells': 0, 'questions': 0, 'battles': 0}
    journey = app.journey
    finish_spell = journey.finish_spell
    finish_question = journey.finish_wand_question

    def counted_spell(slipped):
        finished['spells'] += 1
        return finish_spell(slipped)

    def counted_question(helped, seconds):
        # Every wand question ends with the right answer: a question is
        # only finished by a right answer on the screen.
        screen = app.scenes.top
        assert (
            screen.flow.done and screen.entry.value == screen.flow.fact.answer
        )
        finished['questions'] += 1
        return finish_question(helped, seconds)

    journey.finish_spell = counted_spell
    journey.finish_wand_question = counted_question
    time = 0.0
    while time < most_seconds:
        screen = app.scenes.top
        # The child acts only once the friend has finished speaking
        # (RJC, Stage 4, Prompt 4), as the screens take nothing before.
        if answering(app):
            child.act(app, screen)
            advance(app, 0.4)
            time += 0.4
        elif isinstance(screen, UpgradeScreen) and screen.chosen is None:
            advance(app, 2)
            time += 2
            open_choices = [b for b in screen.choice_buttons if b.enabled]
            press_when_ready(app, child.rng.choice(open_choices))
        elif isinstance(screen, BattleStandIn):
            finished['battles'] += 1
            if screen.mode == CELEBRATE:
                return finished, screen
            # Progress is already saved before the choice.
            saved = app.store.load_profile(app.profile.id)
            assert saved.progress == journey.progress()
            press_when_ready(app, screen.buttons.buttons[0])  # keep going
            assert app.scenes.top is not screen
        else:
            app.tick(STEP)
            time += STEP
    raise AssertionError(f'the level never ended: {finished}')


def test_a_simulated_child_plays_a_whole_level(pygame_ready):
    app = start_game()
    journey = app.journey
    assert journey.level == 1
    finished, screen = play_level(app, Child(seed=3))
    battles = finished['battles']
    # The learning engine planned each battle, and ended the level by
    # its rules. The 1 times table level takes at least 4 battles in
    # one sitting: three shield rounds teach its 12 facts, 4 at a time,
    # and the last 4 need one more wand round after that.
    assert journey.level == 2
    assert 4 <= battles <= TUNING.ends_anyway_after_battles
    assert finished['spells'] == battles * TUNING.shield_spells
    assert finished['questions'] == battles * TUNING.wand_questions
    # The celebration, then the next level's first battle.
    assert screen.mode == CELEBRATE
    assert until(app, lambda: not app.narrator.waiting)
    celebrations = [
        words for words, _ in app.script.line('level.celebrate').ways
    ]
    assert app.narrator.caption.startswith(tuple(celebrations))
    assert journey.upgrades.to_dict() == dict.fromkeys(upgrades.KINDS, 0)
    press_when_ready(app, screen.buttons.buttons[0])
    top = app.scenes.top
    assert isinstance(top, RoundScreen) and top.kind == 'shield'
    assert journey.table == TUNING.level_order[1]


def test_a_child_who_always_needs_help_still_finishes_rounds(pygame_ready):
    app = start_game()
    to_wand_round(app)
    for _ in range(TUNING.wand_questions):
        screen = wait_to_answer(app)
        # Wrong every time: Help goes one step at a time, by itself.
        for _ in range(3):
            wait_to_answer(app)
            type_answer(app, screen.flow.fact.answer + 100)
        assert screen.flow.help_step == HelpStep.EXPLANATION
        assert until(app, lambda: screen.flow.shows_model)
        answer_right(app)
        until(
            app,
            lambda: (
                not isinstance(app.scenes.top, RoundScreen)
                or app.scenes.top is not screen
                or answering(app)
            ),
        )
    assert until(app, lambda: isinstance(app.scenes.top, UpgradeScreen))


def test_stopping_and_starting_again_mid_question(pygame_ready):
    app = start_game()
    to_wand_round(app)
    answer_right(app)
    screen = wait_to_answer(app)
    fact = screen.flow.fact
    index = app.journey.question_number
    assert index == 1
    screen.press_help()
    friend_finished(app)
    screen.press_help()  # the three choices
    friend_finished(app)
    key(app, pygame.K_4)  # typed, but not confirmed
    assert screen.entry.digits == '4'
    # Closing the window saves first.
    app.handle_event(pygame.event.Event(pygame.QUIT))
    assert not app.running

    again = start_game(SaveStore())
    screen = again.scenes.top
    assert isinstance(screen, RoundScreen) and screen.kind == 'wand'
    assert screen.flow.fact == fact
    assert again.journey.question_number == index
    assert screen.finished == index  # the wand has its spark
    assert screen.flow.help_step == HelpStep.CHOICES
    # The friend asks the same question again, after "Now let's charge
    # your wands!"
    asked = scripts.fact(fact.first, fact.second).spoken
    assert until(again, lambda: not again.narrator.waiting)
    assert again.narrator.current.speeches[-1].spoken == asked
    answer_right(again)
    assert again.journey.question_number == index + 1


def test_stopping_mid_spell_comes_back_to_the_same_spell(pygame_ready):
    app = start_game()
    screen = wait_to_answer(app)
    fact = screen.flow.fact
    type_answer(app, fact.answer)  # copied
    wait_to_answer(app)
    type_answer(app, fact.answer + 1)  # a slip
    assert screen.flow.helped
    app.pause()
    assert isinstance(app.scenes.top, PauseMenu)
    app.scenes.top.stop_here()  # "Stop here" saves, then says goodbye
    assert until(app, lambda: not app.running, most=10)

    again = start_game(SaveStore())
    screen = again.scenes.top
    assert screen.flow.fact == fact
    # The spell starts again from "see it", remembering the slip.
    assert screen.flow.step == SpellStep.SEE
    assert screen.flow.helped


def test_stopping_after_a_battle(pygame_ready):
    app = start_game()
    to_wand_round(app)
    while not isinstance(app.scenes.top, UpgradeScreen):
        if answering(app):
            answer_right(app)
        app.tick(STEP)
    press_when_ready(app, app.scenes.top.choice_buttons[0])
    assert until(app, lambda: isinstance(app.scenes.top, BattleStandIn))
    stand_in = app.scenes.top
    assert app.journey.step == Step.AFTER_BATTLE
    assert until(
        app,
        lambda: (app.narrator.caption or '').startswith(
            'The battle is coming soon.'
        ),
    )
    press_when_ready(app, stand_in.buttons.buttons[1])  # stop here
    assert app.closing
    battle = app.journey.learner.battle.number

    again = start_game(SaveStore())
    screen = again.scenes.top
    assert isinstance(screen, RoundScreen) and screen.kind == 'shield'
    assert again.journey.learner.battle.number == battle + 1
    assert again.journey.upgrades.times(upgrades.STRONGER) == 1


def test_the_celebration_comes_back_if_the_window_closes(pygame_ready):
    app = start_game()
    finished, screen = play_level(app, Child(seed=5, accuracy=0.95))
    assert screen.mode == CELEBRATE
    app.handle_event(pygame.event.Event(pygame.QUIT))

    again = start_game(SaveStore())
    screen = again.scenes.top
    assert isinstance(screen, BattleStandIn) and screen.mode == CELEBRATE
    assert again.journey.level == 2
