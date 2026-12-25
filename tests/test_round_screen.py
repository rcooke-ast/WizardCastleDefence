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
    friend_finished,
    press_when_ready,
    start_game,
    to_wand_round,
    type_answer,
    until,
    wait_to_answer,
)
from wizardcastle import text as text_module, theme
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
from wizardcastle.speech.script import Speech
from wizardcastle.text import _Ruler
from wizardcastle.ui import caption, round_layout, scenery
from wizardcastle.ui.flight import FLIGHT_SECONDS


def said(app):
    """Record every caption and spoken words the friend says."""
    record = []
    original = app.narrator.say

    def say(*speeches, **options):
        record.extend(s for s in speeches if isinstance(s, Speech))
        return original(*speeches, **options)

    app.narrator.say = say
    return record


def captions(record):
    return [speech.caption for speech in record if speech.caption]


def ways(app, line_id, **gaps):
    """Every way the friend can say a line, as captions."""
    return [s.caption for s in app.script.speeches(line_id, **gaps)]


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
    narrator = app.narrator
    # "Let's charge the shield! Are you ready?" first, as a message of
    # its own.
    assert narrator.caption in ways(app, 'shield.start')
    opening = narrator.waiting[0]
    while narrator.current is not opening:
        app.tick(1 / 60)
    assert (
        opening.speeches[0].spoken
        == scripts.answer(flow.fact.first, flow.fact.second).spoken
    )
    # The fact is on the screen, so it is not in the caption.
    assert '×' not in narrator.caption
    assert narrator.caption == 'Now you try!'


def test_the_first_fact_comes_a_moment_after_are_you_ready(pygame_ready):
    """RJC, Stage 4, Prompt 4: a pause of about a second between "Are
    you ready?" and "One times one is one."."""
    app = start_game()
    narrator = app.narrator
    start = narrator.current
    while narrator.current is start and narrator.state != 'lingering':
        app.tick(1 / 60)
    quiet = 0.0
    while narrator.current is start or narrator.state != 'playing':
        app.tick(1 / 60)
        quiet += 1 / 60
    assert quiet == pytest.approx(
        app.tuning.between_messages_seconds, abs=0.05
    )
    assert app.tuning.between_messages_seconds >= 1.0


def test_nothing_can_be_answered_while_the_friend_speaks(pygame_ready):
    """RJC, Stage 4, Prompt 4: the child can't answer until the friend
    has finished. The keys are faded meanwhile, and the speaker and
    pause buttons still work."""
    app = start_game()
    screen = app.scenes.top
    narrator = app.narrator
    assert narrator.holding and not screen.accepting()
    key(app, pygame.K_1)
    assert screen.entry.empty  # typing does nothing yet
    one = next(b for b in screen.pad.buttons if b.text == '1')
    click_button(app, one)
    assert screen.entry.empty
    group = screen.buttons
    assert group.resting(one) and group.resting(screen.help_button)
    speaker, pause = group.buttons[0], group.buttons[-2]
    assert not group.resting(speaker) and not group.resting(pause)
    click_button(app, speaker)  # said again, once the friend finishes
    assert narrator.waiting[-1] is narrator.last
    click_button(app, pause)
    assert isinstance(app.scenes.top, PauseMenu)
    friend_finished(app)  # the pause menu waits for the friend too
    key(app, pygame.K_ESCAPE)
    # Once the friend has finished, the keys brighten and work.
    screen = wait_to_answer(app)
    assert not group.resting(one)
    key(app, pygame.K_1)
    assert screen.entry.digits == '1'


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


def test_a_right_answer_says_the_fact_and_next_question(pygame_ready):
    """RJC, Stage 4, Prompt 3: "Well done! One times four is four. Next
    question." The fact is on the screen, so it isn't captioned."""
    app = start_game()
    screen = wait_to_answer(app)
    fact = screen.flow.fact
    type_answer(app, fact.answer)
    wait_to_answer(app)
    record = said(app)
    type_answer(app, fact.answer)
    spoken = [speech.spoken for speech in record]
    assert record[0].caption in ways(app, 'cheer.right')
    assert spoken[1] == scripts.answer(fact.first, fact.second).spoken
    assert record[1].caption == ''
    # "Next question.", or another way of saying it (RJC, Stage 4,
    # Prompt 4).
    assert captions(record)[-1] in ways(app, 'shield.next')


def test_the_last_question_leads_on_instead(pygame_ready):
    app = start_game()
    to_wand_round(app)
    screen = app.scenes.top
    app.journey.learner.index = app.journey.round_length - 1
    screen._start_question(first=False)
    screen = wait_to_answer(app)
    record = said(app)
    type_answer(app, screen.flow.fact.answer)
    following = set(ways(app, 'wand.next'))
    assert not following & {speech.caption for speech in record}
    assert (
        record[1].spoken
        == scripts.answer(
            screen.flow.fact.first, screen.flow.fact.second
        ).spoken
    )
    assert until(app, lambda: isinstance(app.scenes.top, UpgradeScreen))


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
    assert set(ways(app, 'shield.done')) & set(captions(record))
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
    # RJC's words (Stage 4, Prompts 4 and 5), or another way, with the
    # digits as typed.
    assert len(captions(record)) == 1
    assert captions(record)[0] in ways(
        app, 'wand.swapped', digits=scripts.digits(24)
    )
    assert captions(record)[0].count('2 and 4') == 1
    assert screen.entry.digits == '24' and screen.entry.tried
    assert screen.flow.help_step == HelpStep.NONE
    wait_to_answer(app)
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
    click_button(app, help_button)  # the friend is speaking: not yet
    assert not screen.flow.shows_choices
    press_when_ready(app, help_button)
    assert screen.flow.shows_choices
    # The three choices take the number keys' place.
    assert all(b.visible for b in screen.choice_buttons)
    assert [b.text for b in screen.choice_buttons] == ['36', '42', '48']
    assert not screen.pad.buttons[0].visible
    press_when_ready(app, screen.choice_buttons[0])
    assert screen.entry.digits == '36'  # it goes in the box, to confirm
    # After a click, Enter is the tick, not the choice again.
    key(app, pygame.K_RETURN)
    # Not right: the explanation, by itself.
    assert screen.flow.help_step == HelpStep.EXPLANATION
    assert not screen.choice_buttons[0].visible
    assert screen.counting is not None
    assert app.profile.play['question'] == {'help_step': 3}


@pytest.mark.parametrize('font', theme.FONT_FILES)
@pytest.mark.parametrize('size', theme.TEXT_SIZES)
def test_the_help_word_fits_beside_its_picture(pygame_ready, font, size):
    """The word on Help fits beside its picture at every text size and
    font. (A longer word, such as "More help", doesn't: Stage 4, Query
    5.)"""
    chosen = theme.Theme(font=font, text_size=size)
    rect = round_layout.for_theme(chosen).help_button
    words = scripts.load_script().line('help.button').words
    width = text_module.measure(chosen, words, role='button', bold=True)[0]
    padding = rect.height * 0.12
    icon = rect.height - 2 * padding
    assert width <= rect.width - 2 * padding - icon - chosen.spacing('s')


def test_a_turned_around_fact_gets_its_hint_with_help(pygame_ready):
    """RJC, Stage 4, Prompt 4: the question is just the fact, and the
    hint comes with the picture, if the child needs Help."""
    app = start_game()
    to_wand_round(app)
    screen = app.scenes.top
    learner = app.journey.learner
    learner.round[learner.index] = Question(Fact(7, 11), hint=True)
    record = said(app)
    screen._start_question(first=False)
    screen = wait_to_answer(app)
    assert [s.spoken for s in record] == ['seven times eleven']
    record.clear()
    screen.press_help()
    assert screen.flow.shows_picture
    assert captions(record) == [
        '7 × 11 is the same as 11 × 7. Do you remember that one?',
        'If you need more help, press Help again.',
    ]


def test_resting_on_a_choice_says_its_number(pygame_ready):
    app = start_game()
    to_wand_round(app)
    screen = set_wand_question(app, Fact(6, 7))
    screen.press_help()
    friend_finished(app)
    screen.press_help()
    assert until(app, lambda: not app.narrator.busy)
    point_at(app, screen.choice_buttons[2].rect.center)
    advance(app, 0.2)
    assert not app.narrator.speaking  # passing over says nothing
    # Said straight away after that (RJC, Stage 4, Prompt 4).
    advance(app, 0.1)
    assert app.narrator.speaking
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
    # Saying a number never holds the child up: the choice can be made
    # while it is said, and the speaker button repeats the question.
    key(app, pygame.K_TAB)
    advance(app, 0.3)
    assert app.narrator.current.aside and not app.narrator.holding
    key(app, pygame.K_RETURN)
    assert screen.entry.digits == '42'
    assert app.narrator.last.caption in ways(app, 'help.choices')


def test_the_rows_light_in_step_with_the_counting(pygame_ready):
    app = start_game()
    to_wand_round(app)
    screen = set_wand_question(app, Fact(4, 3))
    record = said(app)
    narrator = app.narrator
    screen.press_help()
    friend_finished(app)
    screen.press_help()
    assert until(
        app, lambda: narrator.state == 'lingering' and not narrator.waiting
    )
    # Pressed just after the friend finished: the explanation waits for
    # the pause, and no row lights before it starts.
    screen.press_help()
    explanation = screen._explanation
    assert narrator.is_waiting(explanation)
    while narrator.current is not explanation:
        app.tick(1 / 60)
        assert screen.counting.lit == 0
    # The running totals and the answer are written on the screen as
    # they are said, so only the first two sentences are captioned.
    assert narrator.caption == (
        "4 × 3 means 4 groups of 3 sparks. Let's count up in threes!"
    )
    seen = []
    previous = None
    lit_at = {}
    time = 0.0
    while narrator.current is explanation:
        app.tick(1 / 60)
        time += 1 / 60
        # The screen catches up with the friend within one frame (a
        # sixtieth of a second), so compare them once both have moved.
        now = (narrator.part, narrator.state)
        if now == previous and narrator.state == narration.PLAYING:
            seen.append((narrator.part, screen.counting.lit))
        previous = now
        lit_at.setdefault(screen.counting.lit, time)
    assert {part for part, _ in seen} >= {2, 3, 4, 5}
    for part, lit in seen:
        if 2 <= part < 6:
            assert lit == part - 1  # "Three..." lights the first row
    # No faster than one number a second (RJC, Stage 4, Prompt 4).
    pace = app.tuning.counting_seconds_per_number
    assert pace >= 1.0
    for row in (2, 3, 4):
        between = lit_at[row] - lit_at[row - 1]
        assert between == pytest.approx(pace, abs=0.05)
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
    assert len(captions(record)) == 1
    assert captions(record)[0] in ways(app, 'wand.take_your_time')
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


def test_a_child_who_waits_while_copying(pygame_ready):
    """Query 3: the friend says the step's words once, and the answer
    to copy glows on and off."""
    app = start_game()
    screen = wait_to_answer(app)
    assert screen.flow.step == SpellStep.COPY
    record = said(app)
    wait = app.tuning.friend_first_wait_seconds
    advance(app, wait + 1)
    assert len(captions(record)) == 1
    assert captions(record)[0] in ways(app, 'shield.take_your_time_copy')
    glows = []
    for _ in range(90):
        app.tick(1 / 30)
        glows.append(screen.answer_glow())
    assert max(glows) > 0.9 and min(glows) < 0.1
    advance(app, 60)
    assert len(captions(record)) == 1  # said once
    app.run(max_frames=1, realtime=False)  # it draws
    # Copied: remembering is a new step, with its own wait.
    type_answer(app, screen.flow.fact.answer)
    assert screen.answer_glow() == 0
    until(app, lambda: not app.narrator.busy)
    record.clear()
    advance(app, wait + 1)
    assert len(captions(record)) == 1
    assert captions(record)[0] in ways(app, 'shield.take_your_time_remember')


def test_two_swaps_bring_the_picture_on_the_screen(pygame_ready):
    app = start_game()
    to_wand_round(app)
    screen = set_wand_question(app, Fact(6, 7))
    record = said(app)
    type_answer(app, 24)
    assert not screen.flow.shows_picture
    wait_to_answer(app)
    type_answer(app, 24)
    assert screen.flow.shows_picture
    assert screen.entry.digits == '24' and screen.entry.tried
    # The friend says exactly how to get more help (RJC, Query 5).
    assert captions(record)[-2:] == [
        'Here is a picture to help.',
        'If you need more help, press Help again.',
    ]
    assert app.profile.play['question'] == {'help_step': 1}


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
    friend_finished(app)  # "Keep going, or stop here?"
    key(app, pygame.K_ESCAPE)
    screen = wait_to_answer(app)
    type_answer(app, screen.flow.fact.answer)
    wait_to_answer(app)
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
    gaps = player | {
        'fact': scripts.fact(12, 11),
        'turned': scripts.fact(11, 12),
        'digits': scripts.digits(108),
    }
    # The longest wizard and baddie names, for the celebration.
    gaps |= max(
        (names.level_gaps(characters, table) for table in range(1, 13)),
        key=lambda level: len(
            level['wizard'].caption + level['baddies'].caption
        ),
    )

    def longest(line_id):
        return max(
            (s.caption for s in app_script.speeches(line_id, **gaps)), key=len
        )

    # Every way of every line, and the longest messages of several
    # lines. The caption shows one message at a time.
    captions_ = [longest(line_id) for line_id in lines] + [
        ' '.join(longest(line_id) for line_id in together)
        for together in (
            ('cheer.right', 'wand.next'),
            ('cheer.good_try', 'shield.next'),
            ('help.turn_around', 'help.more'),
            ('help.picture', 'help.more'),
        )
    ]
    for words in captions_:
        bubble = caption.bubble_rect(_Ruler(), chosen, words)
        for thing in things:
            assert not bubble.colliderect(thing), (words, thing)
        assert bubble.top >= lay.content.bottom, words


@pytest.mark.parametrize('font', theme.FONT_FILES)
@pytest.mark.parametrize('size', theme.TEXT_SIZES)
def test_the_stand_in_captions_never_hide_the_choices(
    pygame_ready, font, size
):
    """The celebration's longest message, with the longest names, fits
    below "Keep going" and "Stop here" (RJC's order, Stage 4, Prompt
    4)."""
    app = start_game()
    app.settings.font, app.settings.text_size = font, size
    app.apply_settings()
    screen = BattleStandIn(app)
    choices = [b.rect for b in screen.buttons.buttons if b.label]
    lowest = max(rect.bottom for rect in choices)
    lowest += app.theme.spacing('l')  # the panel around them
    script = app.script
    level_gaps = [
        names.level_gaps(app.characters, table) for table in range(1, 13)
    ]
    messages = []
    for gaps in level_gaps:
        for first in script.speeches('level.celebrate'):
            for second in script.speeches('level.next_baddies', **gaps):
                messages.append(f'{first.caption} {second.caption}')
        messages += [
            s.caption for s in script.speeches('level.new_wizard', **gaps)
        ]
    messages.append(script.speech('stand_in.battle').caption)
    messages += [s.caption for s in script.speeches('battle.after')]
    for words in messages:
        bubble = caption.bubble_rect(_Ruler(), app.theme, words)
        assert bubble.top > lowest, words


def inside_dome(dome, x, y):
    """Whether a point is under the shield: inside the half ellipse
    that fits inside the shield picture."""
    across = (x - dome.centerx) / (dome.width / 2)
    up = (dome.bottom - y) / dome.height
    return y <= dome.bottom and across**2 + up**2 <= 1


@pytest.mark.parametrize(
    'chosen',
    [
        theme.Theme(font=font, text_size=size)
        for font in theme.FONT_FILES
        for size in theme.TEXT_SIZES
    ],
    ids=str,
)
def test_the_smallest_shield_covers_the_castle_and_the_wizards(
    pygame_ready, chosen
):
    """RJC, Stage 4, Prompt 3: even at its smallest, the shield covers
    the castle, the child's wizard, and the stone spots, and charging
    makes it bigger still."""
    lay = round_layout.round_layout(chosen)
    smallest, full = lay.shield_smallest, lay.shield_full
    for thing in (lay.castle, lay.gate_wizard, *lay.spots):
        for x, y in (thing.topleft, thing.topright):
            assert inside_dome(smallest, x, y), thing
    assert full.width > smallest.width and full.height > smallest.height * 1.5
    assert full.midbottom == smallest.midbottom
    # Fully charged, it stays clear of the pad, Help, and the wand.
    for rect in (*lay.keys.values(), lay.help_button, lay.wand_row):
        assert full.left > rect.right or full.bottom <= rect.top, rect
    assert full.top >= lay.content.top
    # It grows steadily from its smallest to full.
    half = scenery.shield_rect(smallest, full, 0.5)
    assert smallest.width < half.width < full.width
    assert half.midbottom == full.midbottom
    assert scenery.shield_rect(smallest, full, 0).size == smallest.size
    assert scenery.shield_rect(smallest, full, 1).size == full.size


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
    answer_right(app)
    app.run(max_frames=10, realtime=False)  # the spark, as it flies
    assert screen.flight is not None


# --- The spark that flies from the answer (Prompt 6) ------------------


def test_a_blue_spark_flies_to_the_shield_before_it_grows(pygame_ready):
    """RJC, Stage 4, Prompt 6: a blue spark travels from the answer's
    box to the shield, and the shield doesn't grow until it arrives."""
    app = start_game()
    screen = wait_to_answer(app)
    type_answer(app, screen.flow.fact.answer)  # copied
    answer_right(app)  # remembered: the shield spell is finished
    flight = screen.flight
    assert flight is not None and flight.fades_out  # into the shield
    lay = screen.layout
    assert screen._answer_box(lay).collidepoint(flight.start)
    smallest = lay.shield_smallest
    across = (flight.end.x - smallest.centerx) / (smallest.width / 2)
    up = (smallest.bottom - flight.end.y) / smallest.height
    assert across**2 + up**2 == pytest.approx(1)  # on its edge
    assert lay.castle_zone.collidepoint(flight.end)
    advance(app, FLIGHT_SECONDS * 0.8)
    assert screen.charged == 0 and screen.shown == 0  # not yet
    advance(app, FLIGHT_SECONDS * 0.3)
    assert screen.flight is None and screen.charged == 1
    advance(app, 0.5)
    assert screen.shown > 0  # now the shield grows


def test_a_gold_spark_flies_to_the_next_empty_wand_spark(pygame_ready):
    """RJC, Stage 4, Prompt 6: a gold spark travels from the answer's
    box to the next empty spark on the wand, and becomes it."""
    app = start_game()
    screen = to_wand_round(app)
    answer_right(app)
    flight = screen.flight
    assert flight is not None and not flight.fades_out
    assert screen._answer_box(screen.layout).collidepoint(flight.start)
    centres = scenery.wand_sparks(
        screen.theme, screen.layout.wand_row, screen.total
    )[1]
    assert flight.end == pygame.Vector2(centres[0])
    advance(app, FLIGHT_SECONDS * 0.8)
    assert screen.shown == 0  # the wand's spark is still empty
    advance(app, FLIGHT_SECONDS * 0.3)
    assert screen.flight is None
    assert screen.shown == 1  # full at once: the flying spark became it
    answer_right(app)
    assert screen.flight.end == pygame.Vector2(centres[1])


def test_with_reduce_motion_no_spark_flies(pygame_ready):
    app = start_game()
    app.settings.reduce_motion = True
    screen = to_wand_round(app)
    answer_right(app)
    assert screen.flight is None
    app.tick(1 / 60)
    assert screen.shown == 1  # the wand's spark is full at once


def test_turning_on_reduce_motion_lands_the_spark(pygame_ready):
    app = start_game()
    screen = to_wand_round(app)
    answer_right(app)
    assert screen.flight is not None
    app.settings.reduce_motion = True
    app.tick(1 / 60)
    assert screen.flight is None and screen.shown == 1


def test_the_next_question_waits_for_the_spark(pygame_ready):
    """The spark flies while the friend cheers, so it adds no waiting.
    But a spark still flying would hold the next question back."""
    app = start_game()
    screen = to_wand_round(app)
    answer_right(app)
    screen.flight.seconds = 60.0  # a very slow spark, for the test
    friend_finished(app)
    advance(app, 3.0)
    assert screen.phase == CHEERING
    screen.flight.land()
    wait_to_answer(app)
    assert screen.finished == screen.charged == 1


@pytest.mark.parametrize(
    'chosen',
    [
        theme.Theme(font=font, text_size=size)
        for font in theme.FONT_FILES
        for size in theme.TEXT_SIZES
    ],
    ids=str,
)
def test_the_spark_lands_in_the_castle_corner(pygame_ready, chosen):
    """At every text size, the spark lands on the shield's edge inside
    the castle's corner, or on a spark in the wand's row."""
    lay = round_layout.round_layout(chosen)
    for level in (0, 0.25, 0.5, 0.75):
        shield = scenery.shield_rect(
            lay.shield_smallest, lay.shield_full, level
        )
        landing = scenery.shield_landing(shield)
        assert lay.castle_zone.collidepoint(landing), (level, landing)
        assert not any(key.collidepoint(landing) for key in lay.keys.values())
    size, centres = scenery.wand_sparks(chosen, lay.wand_row, 6)
    assert size > 0 and len(centres) == 6
    for centre in centres:
        assert lay.wand_row.collidepoint(centre)


# --- The upgrade ------------------------------------------------------


def to_upgrade(app):
    """Play to the upgrade, until the friend has started saying "Your
    wand is full!", after the pause."""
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
    until(app, lambda: not app.narrator.waiting)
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
    # It glows on and off, as Help does, so it stands out on its gold
    # button (RJC, Stage 4, Prompt 4).
    glows = []
    for _ in range(90):
        app.tick(1 / 30)
        glows.append(stronger.glow_strength())
    assert max(glows) > 0.9 and min(glows) < 0.1
    assert screen.choice_buttons[1].glow_strength() == 0


def test_with_reduce_motion_the_suggestion_glows_steadily(pygame_ready):
    app = start_game()
    app.settings.reduce_motion = True
    screen = to_upgrade(app)
    advance(app, app.tuning.friend_second_wait_seconds + 10)
    glows = set()
    for _ in range(60):
        app.tick(1 / 30)
        glows.add(screen.choice_buttons[0].glow_strength())
    assert glows == {1.0}


def test_choosing_an_upgrade_is_saved(pygame_ready):
    app = start_game()
    screen = to_upgrade(app)
    press_when_ready(app, screen.choice_buttons[1])
    assert app.journey.upgrades.times(upgrades.FURTHER) == 1
    assert app.profile.play['upgrades'][upgrades.FURTHER] == 1
    assert until(
        app, lambda: app.narrator.caption == 'Further: spells reach further.'
    )
    assert until(app, lambda: isinstance(app.scenes.top, BattleStandIn))


def test_no_upgrade_can_be_chosen_while_the_friend_speaks(pygame_ready):
    """RJC's example (Stage 4, Prompt 4): the child hears "Your wand is
    full! Choose an upgrade." before choosing."""
    app = start_game()
    screen = to_upgrade(app)
    assert app.narrator.caption == 'Your wand is full! Choose an upgrade.'
    for button in screen.choice_buttons:
        assert screen.buttons.resting(button)
    click_button(app, screen.choice_buttons[1])
    # The click puts the focus ring on it, and Enter presses it: neither
    # chooses while the friend is speaking.
    assert screen.buttons.focused is screen.choice_buttons[1]
    key(app, pygame.K_RETURN)
    assert screen.chosen is None
    assert app.journey.upgrades.times(upgrades.FURTHER) == 0
    friend_finished(app)
    assert not screen.buttons.resting(screen.choice_buttons[1])
    click_button(app, screen.choice_buttons[1])
    assert screen.chosen == upgrades.FURTHER


def test_resting_on_a_choice_never_cuts_off_the_instructions(pygame_ready):
    """RJC's playtest: with the mouse already on a choice as the upgrade
    screen opened, its words cut off "Your wand is full! Choose an
    upgrade." Now they wait until the friend has finished."""
    app = start_game()
    to_wand_round(app)
    lay = round_layout.for_theme(app.theme)
    # The mouse rests where the first upgrade will be.
    point_at(app, (lay.panel.centerx, lay.content.centery))
    screen = to_upgrade(app)
    point_at(app, screen.choice_buttons[0].rect.center)
    record = said(app)
    full = app.narrator.current
    assert full.caption == 'Your wand is full! Choose an upgrade.'
    while app.narrator.current is full:
        assert captions(record) == []  # nothing else starts meanwhile
        app.tick(1 / 60)
    assert until(
        app,
        lambda: (
            app.narrator.caption == 'Stronger: each spell pops more bubbles.'
        ),
    )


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


# --- The stand-ins ----------------------------------------------------


def to_battle_stand_in(app):
    screen = to_upgrade(app)
    press_when_ready(app, screen.choice_buttons[0])
    assert until(app, lambda: isinstance(app.scenes.top, BattleStandIn))
    until(app, lambda: not app.narrator.waiting)
    return app.scenes.top


def test_keep_going_waits_for_the_friend(pygame_ready):
    app = start_game()
    screen = to_battle_stand_in(app)
    keep_going = screen.buttons.buttons[0]
    assert screen.buttons.resting(keep_going)
    click_button(app, keep_going)
    assert app.scenes.top is screen  # not yet: the friend is speaking
    # The battle's words, a pause, then "Well done! Keep going, or stop
    # here?", all one message for the speaker button.
    words = app.narrator.current
    assert words.caption.startswith('The battle is coming soon.')
    assert words.caption.endswith('Keep going, or stop here?')
    friend_finished(app)
    click_button(app, keep_going)
    assert isinstance(app.scenes.top, RoundScreen)


def test_the_celebration_praises_then_warns_then_reassures(pygame_ready):
    """RJC, Stage 4, Prompt 4: "You did it! The castle is safe! Wait a
    moment, it looks like some trolls are coming to attack the castle!"
    Then: "Don't worry, Tam is here to help you!" """
    app = start_game()
    journey = app.journey
    journey.begin_battle()
    journey.learner.battle.last = True
    journey.step = Step.BATTLE
    app.narrator.stop()
    record = said(app)
    app.scenes.switch(BattleStandIn(app))
    assert journey.step == Step.CELEBRATE
    gaps = names.level_gaps(app.characters, journey.table)
    words = captions(record)
    assert words[0] in ways(app, 'level.celebrate')
    assert words[1] in ways(app, 'level.next_baddies', **gaps)
    assert words[2] in ways(app, 'level.new_wizard', **gaps)
    # A pause before the reassurance: a new message.
    pauses = app.narrator.current.pauses
    assert pauses[1] == narration.BREAK
