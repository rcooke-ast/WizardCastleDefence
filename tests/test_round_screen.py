"""Tests for the round screen and the upgrade (Stage 4, Tasks 3 to 7).

These play the real screens with keys and clicks, without a window.
"""

import pygame
import pytest

from tests.helpers import key, point_at
from tests.play_helpers import (
    advance,
    answer_right,
    click_button,
    start_game,
    to_wand_round,
    type_answer,
    until,
    wait_to_answer,
)
from wizardcastle import theme
from wizardcastle.learning.answers import HelpStep, SpellStep
from wizardcastle.learning.facts import Fact
from wizardcastle.learning.rounds import Question
from wizardcastle.play import upgrades
from wizardcastle.play.journey import Step
from wizardcastle.scenes.pause import PauseMenu
from wizardcastle.scenes.round import CHEERING, RoundScreen
from wizardcastle.scenes.stand_in import BattleStandIn
from wizardcastle.scenes.upgrade import UpgradeScreen
from wizardcastle.speech import narrator as narration
from wizardcastle.speech import names, script as scripts
from wizardcastle.text import _Ruler
from wizardcastle.ui import caption, round_layout, scenery


def said(app):
    """Record every caption and spoken words the friend says."""
    record = []
    original = app.narrator.say

    def say(*speeches, **options):
        record.extend(speeches)
        original(*speeches, **options)

    app.narrator.say = say
    return record


def captions(record):
    return [speech.caption for speech in record if speech.caption]


def set_wand_question(app, fact):
    """Put a chosen fact in front of the child, for a test."""
    screen = app.scenes.top
    learner = app.journey.learner
    learner.round[learner.index] = Question(fact)
    screen._start_question(first=False)
    return wait_to_answer(app)


# --- The shield round -------------------------------------------------


def test_the_game_opens_straight_into_the_shield_round(pygame_ready):
    app = start_game()
    screen = app.scenes.top
    assert isinstance(screen, RoundScreen) and screen.kind == 'shield'
    assert app.journey.step == Step.SHIELD
    # See it: the fact and its answer at the top, and the friend says
    # it.
    flow = screen.flow
    assert flow.step == SpellStep.SEE and flow.shows_model
    words = app.narrator.current
    assert (
        words.speeches[1].spoken
        == scripts.answer(flow.fact.first, flow.fact.second).spoken
    )
    # The fact is on the screen, so it is not in the caption.
    assert '×' not in app.narrator.caption
    assert app.narrator.caption == "Let's charge the shield! Now you try!"


def test_a_shield_spell_reaches_the_learning_engine(pygame_ready):
    app = start_game()
    screen = wait_to_answer(app)
    assert screen.flow.step == SpellStep.COPY
    fact = screen.flow.fact
    record = said(app)
    type_answer(app, fact.answer)
    assert screen.flow.step == SpellStep.REMEMBER
    assert captions(record) == ['Now try it by yourself!']
    assert not screen.flow.shows_model  # the answer at the top goes
    answer_right(app)
    assert screen.phase == CHEERING
    # The spell has reached the learning engine, and is saved.
    record_of_fact = app.journey.learner.heatmap.record(fact.place)
    assert record_of_fact.stage != record_of_fact.stage.NEW
    assert app.profile.progress['index'] == 1
    assert app.store.load_profile(app.profile.id).progress['index'] == 1
    # The shield grows.
    before = screen.shown
    advance(app, 1.0)
    assert screen.shown > before == 0


def test_a_slip_brings_the_answer_back(pygame_ready):
    app = start_game()
    screen = wait_to_answer(app)
    answer = screen.flow.fact.answer
    type_answer(app, answer)
    wait_to_answer(app)
    record = said(app)
    type_answer(app, answer + 1)
    assert screen.flow.step == SpellStep.COPY_AGAIN
    assert screen.flow.shows_model
    assert captions(record) == ['Here it is again. Copy it once more.']
    assert screen.entry.empty  # the slip is cleared away, never marked
    assert app.profile.play['question'] == {'slipped': True}


def test_the_shield_round_leads_into_the_wand_round(pygame_ready):
    app = start_game()
    record = said(app)
    screen = to_wand_round(app)
    assert screen.kind == 'wand'
    assert any(
        'You now have a protective shield!' in words
        for words in captions(record)
    )
    assert app.journey.step == Step.WAND
    # The friend has just said "Now let's charge your wands!"
    assert not screen.announce


# --- The wand round ---------------------------------------------------


def test_a_right_answer_chimes_and_fills_a_spark(pygame_ready):
    app = start_game()
    screen = to_wand_round(app)
    played = []
    app.audio.play_effect = played.append
    assert screen.flow.opening()[0].kind == 'question'
    answer_right(app)
    assert played == ['chime']
    assert screen.finished == 1
    advance(app, 1.5)
    assert screen.shown == 1  # one spark is full


def test_answer_time_leaves_out_pauses(pygame_ready):
    app = start_game()
    screen = to_wand_round(app)
    fact = screen.flow.fact
    advance(app, 1.0)
    app.pause()
    assert isinstance(app.scenes.top, PauseMenu)
    advance(app, 20.0)  # a long pause
    app.scenes.pop()
    advance(app, 1.0)
    seconds = screen.flow.seconds
    assert seconds < 5
    type_answer(app, fact.answer)
    times = app.journey.learner.heatmap.record(fact.place).times
    assert times[-1] == pytest.approx(seconds, abs=0.05)


def test_swapped_digits_get_a_kind_second_look(pygame_ready):
    app = start_game()
    screen = to_wand_round(app)
    screen = set_wand_question(app, Fact(6, 7))
    record = said(app)
    type_answer(app, 24)
    assert captions(record) == [
        'Those are the right numbers! Look at the order.'
    ]
    assert screen.entry.digits == '24' and screen.entry.tried
    assert screen.flow.help_step == HelpStep.NONE
    type_answer(app, 42)  # the next digit starts a fresh answer
    assert screen.phase == CHEERING
    record_of_fact = app.journey.learner.heatmap.record(Fact(6, 7).place)
    assert record_of_fact.with_help == 0  # not counted as a mistake


def test_help_goes_in_order_on_the_screen(pygame_ready):
    app = start_game()
    to_wand_round(app)
    screen = set_wand_question(app, Fact(6, 7))
    help_button = screen.help_button
    assert help_button.visible
    click_button(app, help_button)
    assert screen.flow.shows_picture
    click_button(app, help_button)
    assert screen.flow.shows_choices
    # The three choices take the number keys' place.
    assert all(b.visible for b in screen.choice_buttons)
    assert [b.text for b in screen.choice_buttons] == ['36', '42', '48']
    assert not screen.pad.buttons[0].visible
    click_button(app, screen.choice_buttons[0])
    assert screen.entry.digits == '36'  # it goes in the box, to confirm
    # After a click, Enter is the tick, not the choice again.
    key(app, pygame.K_RETURN)
    # Not right: the explanation, by itself.
    assert screen.flow.help_step == HelpStep.EXPLANATION
    assert not screen.choice_buttons[0].visible
    assert screen.counting is not None
    assert app.profile.play['question'] == {'help_step': 3}


def test_resting_on_a_choice_says_its_number(pygame_ready):
    app = start_game()
    to_wand_round(app)
    screen = set_wand_question(app, Fact(6, 7))
    screen.press_help()
    screen.press_help()
    advance(app, 3)
    point_at(app, screen.choice_buttons[2].rect.center)
    advance(app, 0.2)
    assert app.narrator.current.speeches[0].spoken != 'forty-eight'
    advance(app, 1)
    speech = app.narrator.current.speeches[0]
    # Said, but not captioned: the number is on the button.
    assert speech.spoken == 'forty-eight' and speech.caption == ''
    assert not app.narrator.caption  # nothing is drawn
    # Moving to one with the keyboard says it too: Tab goes to the
    # speaker, Help, then the first choice.
    for _ in range(3):
        key(app, pygame.K_TAB)
    advance(app, 1)
    assert app.narrator.current.speeches[0].spoken == 'thirty-six'


def test_the_rows_light_in_step_with_the_counting(pygame_ready):
    app = start_game()
    to_wand_round(app)
    screen = set_wand_question(app, Fact(4, 3))
    record = said(app)
    for _ in range(3):
        screen.press_help()
    narrator = app.narrator
    explanation = narrator.current
    # The running totals and the answer are written on the screen as
    # they are said, so only the first two sentences are captioned.
    assert narrator.caption == (
        "4 × 3 means 4 groups of 3 sparks. Let's count up in threes!"
    )
    seen = []
    previous = None
    while narrator.current is explanation:
        app.tick(1 / 60)
        # The screen catches up with the friend within one frame (a
        # sixtieth of a second), so compare them once both have moved.
        now = (narrator.part, narrator.state)
        if now == previous and narrator.state == narration.PLAYING:
            seen.append((narrator.part, screen.counting.lit))
        previous = now
    assert {part for part, _ in seen} >= {2, 3, 4, 5}
    for part, lit in seen:
        if 2 <= part < 6:
            assert lit == part - 1  # "Three..." lights the first row
    assert screen.counting.lit == 4 and screen.counting.done
    assert screen.flow.shows_model  # 4 × 3 = 12, to copy
    assert until(app, lambda: 'Now you type it in.' in captions(record))
    answer_right(app)
    assert screen.phase == CHEERING


def test_a_child_who_waits_is_helped_once(pygame_ready):
    app = start_game()
    screen = to_wand_round(app)
    record = said(app)
    advance(app, app.tuning.friend_first_wait_seconds + 1)
    assert captions(record) == [
        'Take your time. You can press Help if you like.'
    ]
    glows = []
    for _ in range(90):
        app.tick(1 / 30)
        glows.append(screen.help_button.glow_strength())
    assert max(glows) > 0.9 and min(glows) < 0.1  # on and off
    advance(app, 120)
    assert len(captions(record)) == 1  # said only once
    assert screen.help_button.glow_strength() >= 0  # still glowing
    screen.press_help()
    assert screen.help_button.glow_strength() == 0


def test_with_reduce_motion_help_glows_without_flashing(pygame_ready):
    app = start_game()
    app.settings.reduce_motion = True
    screen = to_wand_round(app)
    advance(app, app.tuning.friend_first_wait_seconds + 1)
    glows = set()
    for _ in range(60):
        app.tick(1 / 30)
        glows.add(screen.help_button.glow_strength())
    assert glows == {1.0}


def test_keyboard_focus_and_typing(pygame_ready):
    app = start_game()
    screen = to_wand_round(app)
    key(app, pygame.K_TAB)
    key(app, pygame.K_TAB)
    assert screen.buttons.focused is screen.help_button
    key(app, pygame.K_DOWN)  # into the pad, by the arrow keys
    focused = screen.buttons.focused
    assert focused in screen.pad.buttons
    key(app, pygame.K_RETURN)  # presses the key with the focus ring
    assert screen.entry.digits == focused.text
    key(app, pygame.K_BACKSPACE)
    # Typing on the keyboard hides the focus ring, so Enter is the tick.
    assert screen.buttons.focused is None
    type_answer(app, screen.flow.fact.answer)
    assert screen.phase == CHEERING


def test_pause_works_at_every_moment(pygame_ready):
    app = start_game()
    key(app, pygame.K_ESCAPE)  # while the friend is still speaking
    assert isinstance(app.scenes.top, PauseMenu)
    key(app, pygame.K_ESCAPE)
    screen = wait_to_answer(app)
    type_answer(app, screen.flow.fact.answer)
    type_answer(app, screen.flow.fact.answer)
    assert screen.phase == CHEERING
    app.pause()  # in the moment after a right answer
    advance(app, 5)
    assert screen.phase == CHEERING  # nothing moved underneath
    app.scenes.pop()
    assert until(app, lambda: screen.phase != CHEERING)


@pytest.mark.parametrize(
    'chosen',
    [
        theme.Theme(font=font, text_size=size)
        for font in theme.FONT_FILES
        for size in theme.TEXT_SIZES
    ],
    ids=str,
)
def test_the_caption_never_hides_anything(pygame_ready, chosen):
    """Every line the friend says on these screens fits in the caption's
    corner, below everything else (Query 1)."""
    lay = round_layout.round_layout(chosen)
    things = [
        lay.panel,
        lay.help_button,
        lay.wand_row,
        lay.castle,
        *lay.keys.values(),
        *lay.choices,
    ]
    app_script = scripts.load_script()
    lines = [
        line_id
        for line_id in app_script.lines
        if line_id.split('.')[0]
        in ('shield', 'wand', 'help', 'cheer', 'upgrade')
    ]
    from wizardcastle import config

    characters = config.load_characters()
    player = names.player_gaps(characters.approved_friends()[0])
    longest_fact = {
        'fact': scripts.fact(12, 11),
        'turned': scripts.fact(11, 12),
    }
    for line_id in lines:
        words = app_script.speech(line_id, **(player | longest_fact)).caption
        bubble = caption.bubble_rect(_Ruler(), chosen, words)
        for thing in things:
            assert not bubble.colliderect(thing), (line_id, thing)
        assert bubble.top >= lay.content.bottom


def test_the_shield_and_the_wand_are_drawn(pygame_ready):
    full = pygame.FRect(0, 0, 400, 300)
    assert scenery.shield_rect(full, 0) is None
    small = scenery.shield_rect(full, 0.25)
    assert small.width < full.width and small.midbottom == full.midbottom
    assert scenery.shield_rect(full, 1).size == full.size


@pytest.mark.parametrize('size', [(1920, 1200), (3456, 2234)])
def test_every_step_draws_at_both_sizes(pygame_ready, size):
    from wizardcastle import config
    from wizardcastle.app import App
    from wizardcastle.assets import Assets
    from wizardcastle.display import Display
    from wizardcastle.saves import SaveStore

    app = App(
        Display.offscreen(size),
        config.load_tuning(),
        config.load_characters(),
        SaveStore(),
        Assets(),
    )
    app.show_current_step()
    app.run(max_frames=2, realtime=False)
    screen = to_wand_round(app)
    for _ in range(3):
        screen.press_help()
        app.run(max_frames=2, realtime=False)


# --- The upgrade ------------------------------------------------------


def to_upgrade(app):
    to_wand_round(app)
    while isinstance(app.scenes.top, RoundScreen):
        answer_right(app)
        until(
            app,
            lambda: (
                not isinstance(app.scenes.top, RoundScreen)
                or app.scenes.top.phase != CHEERING
            ),
        )
    return app.scenes.top


def test_a_full_wand_leads_to_the_upgrade(pygame_ready):
    app = start_game()
    screen = to_upgrade(app)
    assert isinstance(screen, UpgradeScreen)
    assert app.journey.step == Step.UPGRADE
    assert app.narrator.caption == 'Your wand is full! Choose an upgrade.'


def test_the_friend_waits_then_explains_then_suggests(pygame_ready):
    app = start_game()
    screen = to_upgrade(app)
    record = said(app)
    first = app.tuning.friend_first_wait_seconds
    second = app.tuning.friend_second_wait_seconds
    advance(app, 3)
    assert captions(record) == []  # quiet at first
    advance(app, first)
    assert captions(record) == [
        'You can choose Stronger, Further, or More often. Any one is a '
        'good choice.'
    ]
    advance(app, second)
    assert captions(record)[-1] == 'How about Stronger?'
    stronger = screen.choice_buttons[0]
    assert stronger.glow_strength() == 1


def test_choosing_an_upgrade_is_saved(pygame_ready):
    app = start_game()
    screen = to_upgrade(app)
    click_button(app, screen.choice_buttons[1])
    assert app.journey.upgrades.times(upgrades.FURTHER) == 1
    assert app.profile.play['upgrades'][upgrades.FURTHER] == 1
    assert app.narrator.caption == 'Further: spells reach further.'
    assert until(app, lambda: isinstance(app.scenes.top, BattleStandIn))


def test_a_full_upgrade_cannot_be_chosen(pygame_ready):
    app = start_game()
    for _ in range(3):
        app.journey.upgrades.choose(upgrades.STRONGER)
    screen = to_upgrade(app)
    stronger = screen.choice_buttons[0]
    assert not stronger.enabled
    click_button(app, stronger)
    assert screen.chosen is None
    assert app.journey.upgrades.times(upgrades.STRONGER) == 3


def test_the_choice_is_skipped_when_all_are_full(pygame_ready):
    app = start_game()
    for kind in upgrades.KINDS:
        for _ in range(3):
            app.journey.upgrades.choose(kind)
    screen = to_upgrade(app)
    assert isinstance(screen, BattleStandIn)


def test_resting_on_a_choice_says_what_it_does(pygame_ready):
    app = start_game()
    screen = to_upgrade(app)
    advance(app, 3)
    point_at(app, screen.choice_buttons[2].rect.center)
    advance(app, 1)
    assert app.narrator.caption == 'More often: spells come more often.'
