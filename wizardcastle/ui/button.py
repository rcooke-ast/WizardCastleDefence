"""Big, forgiving buttons, and a group for the mouse and keyboard.

Every button works with a click and with the keyboard (the
input-navigation skill): Tab or the arrow keys move between buttons, and
Enter or Space presses the one with the focus ring. A click counts only
if the mouse is let go on the same button it went down on, so a slip of
the hand doesn't press the wrong thing.
"""

from collections.abc import Callable

import pygame

from wizardcastle import text, theme as theme_tokens
from wizardcastle.canvas import Canvas
from wizardcastle.theme import Theme

NEXT_KEYS = (pygame.K_TAB, pygame.K_RIGHT, pygame.K_DOWN)
PREVIOUS_KEYS = (pygame.K_LEFT, pygame.K_UP)
PRESS_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)


class Button:
    """A button with a picture, and words below if it has a label."""

    def __init__(
        self,
        rect,
        icon: str | None,
        action: Callable[[], None],
        label: str | None = None,
        sound: str | None = 'tap',
        hit_area=None,
        glow: Callable[[], bool] | None = None,
    ):
        self.rect = pygame.FRect(rect)
        self.icon = icon
        self.label = label
        self.action = action
        self.sound = sound
        # Where a click counts, if bigger than the button itself.
        self.hit_area = pygame.FRect(hit_area) if hit_area else self.rect
        # Whether the button glows now, such as the speaker button
        # while the friend is speaking.
        self.glow = glow

    def contains(self, position) -> bool:
        return self.hit_area.collidepoint(position)

    def draw(
        self,
        canvas: Canvas,
        theme: Theme,
        assets,
        focused: bool = False,
        hovered: bool = False,
    ) -> None:
        corner = theme.size('corner_radius') * min(1.0, self.rect.height / 160)
        if self.glow is not None and self.glow():
            # A soft, still glow: it never pulses, so it never pulls
            # attention away while the child is thinking.
            reach = theme.size('glow')
            if focused:
                # Outside the focus ring, so both can be seen.
                reach += 2 * theme.size('focus_ring') + 4
            canvas.draw_rect(
                theme.colour('highlight'),
                self.rect.inflate(2 * reach, 2 * reach),
                radius=corner + reach,
            )
        if focused:
            ring = theme.size('focus_ring')
            gap = ring + 4
            canvas.draw_rect(
                theme.colour('focus'),
                self.rect.inflate(2 * gap, 2 * gap),
                width=ring,
                radius=corner + gap,
            )
        fill = theme.colour('button_hover' if hovered else 'button')
        canvas.draw_rect(fill, self.rect, radius=corner)
        canvas.draw_rect(
            theme.colour('outline'),
            self.rect,
            width=theme.size('outline'),
            radius=corner,
        )
        if self.icon:
            self._draw_icon(canvas, theme, assets)

    def _draw_icon(self, canvas: Canvas, theme: Theme, assets) -> None:
        padding = min(self.rect.width, self.rect.height) * 0.12
        if self.label:
            label_height = theme.text_px('button') * theme_tokens.LINE_SPACING
            icon_size = self.rect.height - 2 * padding - label_height
            icon_centre = (
                self.rect.centerx,
                self.rect.y + padding + icon_size / 2,
            )
        else:
            icon_size = self.rect.height - 2 * padding
            icon_centre = self.rect.center
        image = assets.image(
            self.icon, canvas.px(icon_size), canvas.px(icon_size)
        )
        canvas.blit(image, icon_centre, anchor='center')
        if self.label:
            text.draw_text(
                canvas,
                theme,
                self.label,
                (self.rect.centerx, self.rect.bottom - padding * 0.6),
                role='button',
                bold=True,
                anchor='midbottom',
            )


class ButtonGroup:
    """The buttons on one screen, with focus and hover."""

    def __init__(
        self, buttons: list[Button], audio=None, focus: int | None = None
    ):
        self.buttons = buttons
        self.audio = audio
        self.focus = focus
        self.hover = None
        self._pressed = None

    def button_at(self, position) -> int | None:
        return next(
            (n for n, b in enumerate(self.buttons) if b.contains(position)),
            None,
        )

    def handle_event(self, event) -> bool:
        """React to an event. Returns True if a button used it."""
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.button_at(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._pressed = self.button_at(event.pos)
            return self._pressed is not None
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            released = self.button_at(event.pos)
            pressed, self._pressed = self._pressed, None
            if released is not None and released == pressed:
                self.focus = released
                self.press(released)
                return True
        elif event.type == pygame.KEYDOWN and self.buttons:
            backwards = (
                event.key == pygame.K_TAB and event.mod & pygame.KMOD_SHIFT
            )
            if event.key in PREVIOUS_KEYS or backwards:
                self._move_focus(-1)
                return True
            if event.key in NEXT_KEYS:
                self._move_focus(1)
                return True
            if event.key in PRESS_KEYS and self.focus is not None:
                self.press(self.focus)
                return True
        return False

    def _move_focus(self, step: int) -> None:
        if self.focus is None:
            self.focus = 0 if step > 0 else len(self.buttons) - 1
        else:
            self.focus = (self.focus + step) % len(self.buttons)

    def press(self, number: int) -> None:
        button = self.buttons[number]
        if self.audio is not None and button.sound:
            self.audio.play_effect(button.sound)
        button.action()

    def draw(self, canvas: Canvas, theme: Theme, assets) -> None:
        for number, button in enumerate(self.buttons):
            button.draw(
                canvas,
                theme,
                assets,
                focused=number == self.focus,
                hovered=number == self.hover,
            )
