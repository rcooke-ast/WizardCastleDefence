"""The number pad, and the answer being typed (input-navigation).

The pad is laid out like a phone, with 1, 2, 3 on the top row, and "rub
out", 0, and a tick on the bottom row. The typed answer shows large in
the question, and can be changed until the tick is pressed. Number
keys, Backspace, and Enter work too, and Tab and the arrow keys move
between the keys (gameplay.md, "A question").

``AnswerEntry`` is the answer being typed, as plain logic. ``NumberPad``
makes the keys as buttons for a screen.
"""

from collections.abc import Callable

import pygame

from wizardcastle.ui.button import Button

MOST_DIGITS = 3  # the biggest answer, 144, has three digits
RUB_OUT = 'rub_out'
TICK = 'tick'
# The keys, row by row, as on a phone.
KEYS = (
    ('1', '2', '3'),
    ('4', '5', '6'),
    ('7', '8', '9'),
    (RUB_OUT, '0', TICK),
)
ICONS = {RUB_OUT: 'icons/icon_rub_out', TICK: 'icons/icon_tick'}
# The number keys on the keyboard, and on its number pad.
DIGIT_KEYS = {
    **{getattr(pygame, f'K_{digit}'): str(digit) for digit in range(10)},
    **{getattr(pygame, f'K_KP{digit}'): str(digit) for digit in range(10)},
}
RUB_OUT_KEYS = (pygame.K_BACKSPACE, pygame.K_DELETE)
TICK_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)


class AnswerEntry:
    """The answer the child is typing.

    After an answer that wasn't right is kept on show (such as swapped
    digits, so the child can look at the order), it is marked as tried,
    and the next digit starts a fresh answer instead of adding to it.
    """

    def __init__(self):
        self.digits = ''
        self.tried = False

    @property
    def empty(self) -> bool:
        return not self.digits

    @property
    def value(self) -> int | None:
        return int(self.digits) if self.digits else None

    def type(self, digit: str) -> bool:
        """Add a digit. Returns False if there was no room for it."""
        if digit not in '0123456789' or len(digit) != 1:
            raise ValueError(f'{digit!r} is not a digit')
        if self.tried:
            self.clear()
        if self.digits == '0':
            self.digits = ''  # no answer starts with 0
        if len(self.digits) >= MOST_DIGITS:
            return False
        self.digits += digit
        return True

    def rub_out(self) -> bool:
        """Take away the last digit. Returns False if there was none."""
        self.tried = False
        if not self.digits:
            return False
        self.digits = self.digits[:-1]
        return True

    def set(self, value: int) -> None:
        """Put in a whole answer, such as one of Help's choices."""
        self.digits = str(value)
        self.tried = False

    def clear(self) -> None:
        self.digits = ''
        self.tried = False

    def mark_tried(self) -> None:
        self.tried = True


def key_rects(rect, key_size: float, gap: float) -> dict[str, pygame.FRect]:
    """Where each key goes, as on a phone, centred in ``rect``."""
    rect = pygame.FRect(rect)
    columns, rows = len(KEYS[0]), len(KEYS)
    width = columns * key_size + (columns - 1) * gap
    height = rows * key_size + (rows - 1) * gap
    left = rect.centerx - width / 2
    top = rect.y + (rect.height - height) / 2
    return {
        key: pygame.FRect(
            left + column * (key_size + gap),
            top + row * (key_size + gap),
            key_size,
            key_size,
        )
        for row, keys in enumerate(KEYS)
        for column, key in enumerate(keys)
    }


class NumberPad:
    """The pad's keys, as buttons, typing into ``entry``.

    ``on_tick`` is called when the tick is pressed with a digit typed.
    ``digits_showing`` says whether the number keys show: while Help's
    three choices show, they take the number keys' place, and "rub out"
    and the tick stay where they always are.
    """

    def __init__(
        self,
        rects: dict[str, pygame.FRect],
        entry: AnswerEntry,
        on_tick: Callable[[], None],
        digits_showing: Callable[[], bool] | None = None,
        on_change: Callable[[], None] | None = None,
        accepting: Callable[[], bool] | None = None,
    ):
        self.entry = entry
        self.on_tick = on_tick
        self.on_change = on_change
        # Whether the pad takes answers now: not in the moment after a
        # right answer, before the next question.
        self.accepting = accepting or (lambda: True)
        self.buttons = []
        for row in KEYS:
            for key in row:
                self.buttons.append(
                    self._button(key, rects[key], digits_showing)
                )

    def _button(self, key, rect, digits_showing) -> Button:
        if key == TICK:
            # The tick makes no tap: the friend answers straight away.
            return Button(
                rect,
                ICONS[TICK],
                self.tick,
                sound=None,
                enabled=lambda: not self.entry.empty,
            )
        if key == RUB_OUT:
            return Button(rect, ICONS[RUB_OUT], self.rub_out)
        return Button(
            rect,
            None,
            lambda: self.type(key),
            text=key,
            visible=digits_showing,
        )

    def type(self, digit: str) -> None:
        if not self.accepting():
            return
        if self.entry.type(digit) and self.on_change:
            self.on_change()

    def rub_out(self) -> None:
        if not self.accepting():
            return
        if self.entry.rub_out() and self.on_change:
            self.on_change()

    def tick(self) -> None:
        """Confirm the answer, if a digit has been typed."""
        if self.accepting() and not self.entry.empty:
            self.on_tick()

    def handle_key(self, key: int) -> bool:
        """Number keys, Backspace, and Enter. Returns True if used."""
        if key in DIGIT_KEYS:
            self.type(DIGIT_KEYS[key])
            return True
        if key in RUB_OUT_KEYS:
            self.rub_out()
            return True
        if key in TICK_KEYS:
            self.tick()
            return True
        return False
