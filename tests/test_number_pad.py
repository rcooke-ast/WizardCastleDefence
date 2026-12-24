"""Tests for the number pad and the typed answer (Stage 4, Task 2)."""

import pygame
import pytest

from wizardcastle import theme
from wizardcastle.ui import layout, round_layout
from wizardcastle.ui.button import ButtonGroup
from wizardcastle.ui.number_pad import (
    KEYS,
    MOST_DIGITS,
    RUB_OUT,
    TICK,
    AnswerEntry,
    NumberPad,
    key_rects,
)


def make_pad(**options):
    entry = AnswerEntry()
    ticked = []
    rects = key_rects(pygame.FRect(0, 0, 500, 700), 128, 18)
    pad = NumberPad(
        rects, entry, lambda: ticked.append(entry.value), **options
    )
    return pad, entry, ticked


def test_typing_builds_the_answer():
    entry = AnswerEntry()
    assert entry.empty and entry.value is None
    entry.type('4')
    entry.type('2')
    assert entry.digits == '42' and entry.value == 42


def test_rubbing_out_takes_away_the_last_digit():
    entry = AnswerEntry()
    entry.type('1')
    entry.type('4')
    assert entry.rub_out()
    assert entry.digits == '1'
    assert entry.rub_out()
    assert not entry.rub_out()  # nothing left to rub out
    assert entry.empty


def test_an_answer_has_at_most_three_digits():
    entry = AnswerEntry()
    for digit in '1446':
        entry.type(digit)
    assert entry.digits == '144'
    assert len(entry.digits) == MOST_DIGITS


def test_no_answer_starts_with_zero():
    entry = AnswerEntry()
    entry.type('0')
    entry.type('7')
    assert entry.digits == '7'


def test_a_tried_answer_is_replaced_by_the_next_digit():
    entry = AnswerEntry()
    entry.type('2')
    entry.type('4')
    entry.mark_tried()  # such as swapped digits, kept on show
    entry.type('4')
    assert entry.digits == '4' and not entry.tried


def test_a_choice_fills_the_answer():
    entry = AnswerEntry()
    entry.type('9')
    entry.set(42)
    assert entry.digits == '42'


def test_the_tick_does_nothing_until_a_digit_is_typed():
    pad, entry, ticked = make_pad()
    tick = pad.buttons[-1]
    assert not tick.enabled
    pad.tick()
    assert ticked == []
    pad.type('5')
    assert tick.enabled
    pad.tick()
    assert ticked == [5]


def test_the_answer_can_be_changed_until_the_tick():
    pad, entry, ticked = make_pad()
    pad.type('2')
    pad.type('4')
    pad.rub_out()
    pad.rub_out()
    pad.type('4')
    pad.type('2')
    pad.tick()
    assert ticked == [42]


def test_the_keyboard_types_rubs_out_and_ticks():
    pad, entry, ticked = make_pad()
    assert pad.handle_key(pygame.K_4)
    assert pad.handle_key(pygame.K_KP2)  # the keyboard's number pad
    assert pad.handle_key(pygame.K_BACKSPACE)
    assert pad.handle_key(pygame.K_2)
    assert pad.handle_key(pygame.K_RETURN)
    assert ticked == [42]
    assert not pad.handle_key(pygame.K_a)


def test_the_pad_takes_nothing_while_not_accepting():
    accepting = [False]
    pad, entry, ticked = make_pad(accepting=lambda: accepting[0])
    pad.type('3')
    pad.handle_key(pygame.K_RETURN)
    assert entry.empty and ticked == []
    accepting[0] = True
    pad.type('3')
    assert entry.digits == '3'


def test_the_keys_are_laid_out_like_a_phone():
    rects = key_rects(pygame.FRect(0, 0, 500, 700), 128, 18)
    assert KEYS[0] == ('1', '2', '3')
    assert KEYS[-1] == (RUB_OUT, '0', TICK)
    # 1, 2, 3 along the top, left to right.
    assert rects['1'].y == rects['2'].y == rects['3'].y
    assert rects['1'].x < rects['2'].x < rects['3'].x
    assert rects['1'].y < rects['4'].y < rects['7'].y < rects['0'].y
    assert rects[TICK].x > rects['0'].x > rects[RUB_OUT].x


@pytest.mark.parametrize(
    'chosen',
    [
        theme.Theme(font=font, text_size=size)
        for font in theme.FONT_FILES
        for size in theme.TEXT_SIZES
    ],
    ids=str,
)
def test_the_keys_are_at_least_as_big_as_the_corner_buttons(
    pygame_ready, chosen
):
    lay = round_layout.round_layout(chosen)
    corner = layout.SPEAKER_BUTTON
    for rect in list(lay.keys.values()) + [lay.help_button, *lay.choices]:
        assert rect.width >= corner.width and rect.height >= corner.height
    # And no two keys touch.
    keys = list(lay.keys.values())
    for number, rect in enumerate(keys):
        for other in keys[number + 1 :]:
            assert not rect.colliderect(other)


def key(code):
    return pygame.event.Event(pygame.KEYDOWN, key=code, mod=0)


def test_the_arrow_keys_move_across_the_pad():
    pad, _, _ = make_pad()
    group = ButtonGroup(pad.buttons, grid=True, focus=4)  # the 5 key
    names = [k for row in KEYS for k in row]
    group.handle_event(key(pygame.K_UP))
    assert names[group.focus] == '2'
    group.handle_event(key(pygame.K_LEFT))
    assert names[group.focus] == '1'
    group.handle_event(key(pygame.K_LEFT))
    assert names[group.focus] == '1'  # nothing further left: it stays
    for _ in range(3):
        group.handle_event(key(pygame.K_DOWN))
    assert names[group.focus] == RUB_OUT
    group.handle_event(key(pygame.K_RIGHT))
    group.handle_event(key(pygame.K_RIGHT))
    assert names[group.focus] == TICK
    # Tab still goes through the keys in order.
    group.handle_event(key(pygame.K_TAB))
    assert names[group.focus] == '1'


def test_hidden_keys_are_skipped():
    showing = [True]
    pad, _, _ = make_pad(digits_showing=lambda: showing[0])
    group = ButtonGroup(pad.buttons, grid=True)
    showing[0] = False  # Help's three choices take the keys' place
    group.handle_event(key(pygame.K_TAB))
    names = [k for row in KEYS for k in row]
    assert names[group.focus] == RUB_OUT
    group.handle_event(key(pygame.K_TAB))
    assert names[group.focus] == TICK
    assert group.button_at(pad.buttons[0].rect.center) is None
