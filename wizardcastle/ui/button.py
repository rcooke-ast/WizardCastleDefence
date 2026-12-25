"""Big, forgiving buttons, and a group for the mouse and keyboard.

Every button works with a click and with the keyboard (the
input-navigation skill): Tab moves between buttons in order, the arrow
keys move between them (or, in a group laid out as a grid such as the
number pad, to the nearest button that way), and Enter or Space presses
the one with the focus ring. A click counts only if the mouse is let go
on the same button it went down on, so a slip of the hand doesn't press
the wrong thing.

A button can be hidden (such as the number keys while Help's three
choices show) or switched off (such as the tick before a digit is
typed). A button that is switched off looks faded and does nothing.

While the friend is speaking, the child waits (RJC, Stage 4, Prompt 4):
a group told to wait for the friend fades its buttons and takes no
presses until the friend has finished, so the fading says "listen
first", and the buttons brighten when it is the child's turn. The
speaker, pause, and settings buttons never wait.
"""

from collections.abc import Callable

import pygame

from wizardcastle import text, theme as theme_tokens
from wizardcastle.canvas import Canvas
from wizardcastle.theme import Theme

NEXT_KEYS = (pygame.K_TAB, pygame.K_RIGHT, pygame.K_DOWN)
PREVIOUS_KEYS = (pygame.K_LEFT, pygame.K_UP)
PRESS_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
# For moving by the arrow keys in a grid: the direction of each key.
DIRECTIONS = {
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
}
# How faded a button that is switched off looks (0 to 255).
OFF_ALPHA = 150
# Resting on a button this many seconds says what it is: long enough
# that passing over it says nothing, and short enough to feel at once
# (RJC, Stage 4, Prompt 4).
POINT_SECONDS = 0.25


def ink(theme: Theme, name: str, fade: bool) -> tuple[int, int, int]:
    """A theme colour, or as it looks on a faded button: mixed with the
    panel colour, as if seen through it."""
    colour, panel = theme.colour(name), theme.colour('panel')
    if not fade:
        return colour
    share = OFF_ALPHA / 255
    return tuple(
        round(c * (1 - share) + p * share) for c, p in zip(colour, panel)
    )


def label_room(theme: Theme, button_width: float) -> float:
    """How wide a label under a picture can be in a button."""
    return button_width - 2 * theme.spacing('s')


def label_size(
    theme: Theme, label: str, button_width: float
) -> tuple[float, float]:
    """The size of a label under a picture, wrapped to fit."""
    width, height = text.measure(
        theme,
        label,
        role='button',
        bold=True,
        max_width=label_room(theme, button_width),
    )
    # At least one full line, so buttons with short labels match.
    return width, max(
        height, theme.text_px('button') * theme_tokens.LINE_SPACING
    )


class Button:
    """A button with a picture, and words below if it has a label.

    ``text`` is drawn large in the middle instead of a picture, such as
    a digit on the number pad. ``glow`` says how strongly the button
    glows now, from 0 to 1 (True is 1), such as the speaker button while
    the friend is speaking. ``visible`` and ``enabled`` say whether the
    button is showing, and whether it can be pressed. ``waits`` says
    whether it waits for the friend to finish speaking, in a group that
    waits; the speaker, pause, and settings buttons don't.
    ``glow_reach`` makes the glow reach further, such as for the upgrade
    the friend suggests, which must stand out on a gold button (RJC,
    Stage 4, Prompt 4).
    """

    def __init__(
        self,
        rect,
        icon: str | None,
        action: Callable[[], None],
        label: str | None = None,
        sound: str | None = 'tap',
        hit_area=None,
        glow: Callable[[], float | bool] | None = None,
        text: str | None = None,
        text_role: str = 'key',
        visible: Callable[[], bool] | None = None,
        enabled: Callable[[], bool] | None = None,
        waits: bool = True,
        glow_reach: float = 1.0,
    ):
        self.rect = pygame.FRect(rect)
        self.icon = icon
        self.label = label
        self.action = action
        self.sound = sound
        # Where a click counts, if bigger than the button itself.
        self.hit_area = pygame.FRect(hit_area) if hit_area else self.rect
        self.glow = glow
        self.text = text
        self.text_role = text_role
        self._visible = visible
        self._enabled = enabled
        self.waits = waits
        self.glow_reach = glow_reach
        self._faded_icon = None  # (the picture, its faded copy)

    @property
    def visible(self) -> bool:
        return self._visible is None or self._visible()

    @property
    def enabled(self) -> bool:
        return self.visible and (self._enabled is None or self._enabled())

    def glow_strength(self) -> float:
        if self.glow is None:
            return 0.0
        return max(0.0, min(1.0, float(self.glow())))

    def contains(self, position) -> bool:
        return self.visible and self.hit_area.collidepoint(position)

    def draw(
        self,
        canvas: Canvas,
        theme: Theme,
        assets,
        focused: bool = False,
        hovered: bool = False,
        resting: bool = False,
    ) -> None:
        """Draw the button. ``resting`` fades it while the friend
        speaks, as a button switched off is faded."""
        corner = theme.size('corner_radius') * min(1.0, self.rect.height / 160)
        strength = self.glow_strength()
        if strength > 0:
            # A soft glow. The speaker button's glow is still. Help's
            # glows gently on and off after a long wait (Stage 4,
            # Query 2), slowly enough never to flash.
            reach = theme.size('glow') * self.glow_reach
            if focused:
                # Outside the focus ring, so both can be seen.
                reach += 2 * theme.size('focus_ring') + 4
            glow_rect = self.rect.inflate(2 * reach, 2 * reach)
            if strength >= 1:
                canvas.draw_rect(
                    theme.colour('highlight'),
                    glow_rect,
                    radius=corner + reach,
                )
            else:
                canvas.draw_soft_rect(
                    theme.colour('highlight'),
                    glow_rect,
                    round(255 * strength),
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
        enabled = self.enabled and not resting
        # A faded button is drawn in faded colours, with its picture
        # see-through, which is quicker than covering the whole button.
        fade = not enabled
        fill = ink(
            theme, 'button_hover' if hovered and enabled else 'button', fade
        )
        canvas.draw_rect(fill, self.rect, radius=corner)
        canvas.draw_rect(
            ink(theme, 'outline', fade),
            self.rect,
            width=theme.size('outline'),
            radius=corner,
        )
        if self.icon:
            self._draw_icon(canvas, theme, assets, fade)
        if self.text:
            text.draw_text(
                canvas,
                theme,
                self.text,
                self.rect.center,
                role=self.text_role,
                colour=ink(theme, 'text', fade),
                bold=True,
                anchor='center',
            )

    def _blit_icon(self, canvas: Canvas, image, centre, anchor, fade) -> None:
        if fade:
            image = self._faded(image)
        canvas.blit(image, centre, anchor=anchor)

    def _faded(self, image: pygame.Surface) -> pygame.Surface:
        """The picture, see-through, made once and kept."""
        kept = self._faded_icon
        if kept is None or kept[0] is not image:
            copy = image.copy()
            copy.set_alpha(255 - OFF_ALPHA)
            self._faded_icon = kept = (image, copy)
        return kept[1]

    def _draw_icon(
        self, canvas: Canvas, theme: Theme, assets, fade: bool = False
    ) -> None:
        padding = min(self.rect.width, self.rect.height) * 0.12
        if self.label and self.rect.width >= 2 * self.rect.height:
            self._draw_side_by_side(canvas, theme, assets, padding, fade)
            return
        if self.label:
            # A long label wraps onto more lines, so it always fits.
            label_height = label_size(theme, self.label, self.rect.width)[1]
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
        self._blit_icon(canvas, image, icon_centre, 'center', fade)
        if self.label:
            text.draw_text(
                canvas,
                theme,
                self.label,
                (self.rect.centerx, self.rect.bottom - padding * 0.6),
                role='button',
                colour=ink(theme, 'text', fade),
                bold=True,
                anchor='midbottom',
                max_width=label_room(theme, self.rect.width),
            )

    def _draw_side_by_side(
        self, canvas: Canvas, theme: Theme, assets, padding: float, fade
    ) -> None:
        """A wide button, such as Help: the picture, then the word
        beside it, together in the middle."""
        icon_size = self.rect.height - 2 * padding
        gap = theme.spacing('s')
        width = text.measure_text(
            canvas, theme, self.label, role='button', bold=True
        )[0]
        left = self.rect.centerx - (icon_size + gap + width) / 2
        image = assets.image(
            self.icon, canvas.px(icon_size), canvas.px(icon_size)
        )
        self._blit_icon(
            canvas, image, (left, self.rect.centery), 'midleft', fade
        )
        text.draw_text(
            canvas,
            theme,
            self.label,
            (left + icon_size + gap, self.rect.centery),
            role='button',
            colour=ink(theme, 'text', fade),
            bold=True,
            anchor='midleft',
        )


class ButtonGroup:
    """The buttons on one screen, with focus and hover.

    With ``grid`` on, the arrow keys move to the nearest button in that
    direction, as on the number pad, and Tab still goes in order.
    ``waits_for`` says whether the friend is speaking: while it does,
    the buttons that wait are faded and do nothing. The focus ring
    still moves, so the child can look around.
    """

    def __init__(
        self,
        buttons: list[Button],
        audio=None,
        focus: int | None = None,
        grid: bool = False,
        waits_for: Callable[[], bool] | None = None,
    ):
        self.buttons = buttons
        self.audio = audio
        self.focus = focus
        self.grid = grid
        self.waits_for = waits_for
        # Whether the focus was moved with the keyboard (and not by a
        # click), so Enter means "press this button".
        self.focus_from_keys = False
        # Whether the mouse or the keyboard moved last: what the child
        # is pointing at is whichever they used last.
        self.moved_by_keys = False
        self.hover = None
        self._pressed = None

    @property
    def focused(self) -> Button | None:
        if self.focus is None or not self.buttons[self.focus].visible:
            return None
        return self.buttons[self.focus]

    def button_at(self, position) -> int | None:
        return next(
            (n for n, b in enumerate(self.buttons) if b.contains(position)),
            None,
        )

    def handle_event(self, event) -> bool:
        """React to an event. Returns True if a button used it."""
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.button_at(event.pos)
            self.moved_by_keys = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._pressed = self.button_at(event.pos)
            return self._pressed is not None
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            released = self.button_at(event.pos)
            pressed, self._pressed = self._pressed, None
            if released is not None and released == pressed:
                self.focus = released
                self.focus_from_keys = False
                self.press(released)
                return True
        elif event.type == pygame.KEYDOWN and self.buttons:
            backwards = (
                event.key == pygame.K_TAB and event.mod & pygame.KMOD_SHIFT
            )
            if self.grid and event.key in DIRECTIONS:
                self._move_in_grid(DIRECTIONS[event.key])
                self.focus_from_keys = self.moved_by_keys = True
                return True
            if event.key in PREVIOUS_KEYS or backwards:
                self._move_focus(-1)
                self.focus_from_keys = self.moved_by_keys = True
                return True
            if event.key in NEXT_KEYS:
                self._move_focus(1)
                self.focus_from_keys = self.moved_by_keys = True
                return True
            if event.key in PRESS_KEYS and self.focused is not None:
                self.press(self.focus)
                return True
        return False

    def _move_focus(self, step: int) -> None:
        showing = [n for n, b in enumerate(self.buttons) if b.visible]
        if not showing:
            return
        if self.focused is None:
            self.focus = showing[0] if step > 0 else showing[-1]
            return
        place = showing.index(self.focus)
        self.focus = showing[(place + step) % len(showing)]

    def _move_in_grid(self, direction: tuple[int, int]) -> None:
        """Move to the nearest button that way, if there is one."""
        current = self.focused
        if current is None:
            self._move_focus(1)
            return
        across, down = direction
        here = pygame.Vector2(current.rect.center)
        best, best_score = None, None
        for number, button in enumerate(self.buttons):
            if button is current or not button.visible:
                continue
            offset = pygame.Vector2(button.rect.center) - here
            ahead = offset.x * across + offset.y * down
            if ahead <= 1:
                continue
            aside = abs(offset.x * down) + abs(offset.y * across)
            score = ahead + 2 * aside
            if best_score is None or score < best_score:
                best, best_score = number, score
        if best is not None:
            self.focus = best

    @property
    def waiting(self) -> bool:
        """Whether the buttons that wait are waiting for the friend."""
        return self.waits_for is not None and self.waits_for()

    def resting(self, button: Button) -> bool:
        """Whether ``button`` is waiting for the friend to finish."""
        return button.waits and self.waiting

    def press(self, number: int) -> None:
        button = self.buttons[number]
        if not button.enabled or self.resting(button):
            return
        if self.audio is not None and button.sound:
            self.audio.play_effect(button.sound)
        button.action()

    def draw(self, canvas: Canvas, theme: Theme, assets) -> None:
        waiting = self.waiting
        for number, button in enumerate(self.buttons):
            if not button.visible:
                continue
            button.draw(
                canvas,
                theme,
                assets,
                focused=number == self.focus,
                hovered=number == self.hover,
                resting=waiting and button.waits,
            )


class Dwell:
    """Notices when the child rests on a button, to say what it is.

    Resting the mouse on a button, or moving to it with the keyboard,
    for ``seconds`` says it once, so a child who can't read a label can
    hear it. Passing over a button quickly says nothing.
    """

    def __init__(self, seconds: float = POINT_SECONDS):
        self.seconds = seconds
        self.pointed = None
        self.time = 0.0
        self.said = None

    def update(self, dt: float, pointed):
        """Move on, with ``pointed`` the button pointed at now (or
        None). Returns it at the moment to say it, or else None."""
        if pointed != self.pointed:
            self.pointed, self.time = pointed, 0.0
            return None
        if pointed is None:
            return None
        self.time += dt
        if self.time >= self.seconds and pointed != self.said:
            self.said = pointed
            return pointed
        return None


def pointed_at(group: ButtonGroup, buttons: list[Button]) -> int | None:
    """Which of ``buttons`` the mouse rests on, or the keyboard has
    moved to, by its place in ``buttons``."""
    keyboard = group.focus if group.focus_from_keys else None
    order = (keyboard, group.hover)
    if not group.moved_by_keys:
        order = (group.hover, keyboard)
    for number in order:
        if number is None:
            continue
        button = group.buttons[number]
        if button in buttons and button.visible:
            return buttons.index(button)
    return None
