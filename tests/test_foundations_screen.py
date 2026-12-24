"""Tests for the Stage 1 test screen and its buttons (Task 10)."""

import pygame
import pytest

from tests.helpers import click, key, make_app
from wizardcastle.canvas import CANVAS_HEIGHT, CANVAS_WIDTH
from wizardcastle.scenes.pause import PauseMenu
from wizardcastle.ui import layout


def test_the_corner_buttons_are_where_query_3_says():
    assert layout.SPEAKER_BUTTON.topleft == (24, 24)  # top left
    assert layout.SETTINGS_BUTTON.right == CANVAS_WIDTH - 24  # top right
    assert (
        layout.PAUSE_BUTTON.right < layout.SETTINGS_BUTTON.left
    )  # beside settings
    assert layout.STEP_STRIP.centerx == pytest.approx(
        CANVAS_WIDTH / 2
    )  # top centre
    for rect in (
        layout.SPEAKER_BUTTON,
        layout.PAUSE_BUTTON,
        layout.SETTINGS_BUTTON,
    ):
        # Big enough to hit easily: on this Mac, 96 logical units are
        # about 86 points, well over the 44 the guidelines ask for.
        assert rect.width >= 88 and rect.height >= 88
        assert not rect.colliderect(layout.STEP_STRIP)


def test_the_field_and_sky_fill_the_canvas():
    assert layout.FIELD.bottom == CANVAS_HEIGHT
    assert layout.FIELD.height / layout.FIELD.width == pytest.approx(
        1080 / 1920
    )
    assert layout.FIELD.top == layout.SKY_STRIP


@pytest.mark.parametrize('size', [(1920, 1200), (3456, 2234)])
def test_the_screen_draws_at_both_sizes(pygame_ready, size):
    app = make_app(size)
    app.run(max_frames=2, realtime=False)
    canvas = app.display.canvas.surface
    # The sky strip is the field's own sky colour, so it joins the
    # picture smoothly.
    sky = canvas.get_at((canvas.get_width() // 2, app.display.canvas.px(110)))
    assert tuple(sky)[:3] == app.theme.colour('sky')


def test_the_keyboard_reaches_every_button(pygame_ready):
    app = make_app()
    screen = app.scenes.top
    assert screen.buttons.focus is None
    key(app, pygame.K_TAB)
    assert screen.buttons.focus == 0  # the speaker button
    key(app, pygame.K_RIGHT)
    assert screen.buttons.focus == 1  # the pause button
    key(app, pygame.K_TAB, mod=pygame.KMOD_SHIFT)
    assert screen.buttons.focus == 0
    key(app, pygame.K_LEFT)
    assert screen.buttons.focus == 2  # it wraps round to the settings button
    key(app, pygame.K_LEFT)
    key(app, pygame.K_RETURN)  # press the pause button
    assert isinstance(app.scenes.top, PauseMenu)


def test_every_button_works_with_a_click(pygame_ready):
    app = make_app()
    played = []
    app.audio.play_effect = played.append
    repeated = []
    app.narrator.repeat = lambda: repeated.append(1)
    click(app, layout.SPEAKER_BUTTON.center)
    # The speaker button makes no tap: the friend's voice answers.
    assert repeated == [1]
    click(app, layout.SETTINGS_BUTTON.center)
    assert played == ['tap']
    click(app, layout.PAUSE_BUTTON.center)
    assert isinstance(app.scenes.top, PauseMenu)


def test_a_slip_off_the_button_does_not_press_it(pygame_ready):
    app = make_app()
    display = app.display
    start = layout.PAUSE_BUTTON.center
    away = (start[0], start[1] + 400)
    for kind, logical in (
        (pygame.MOUSEBUTTONDOWN, start),
        (pygame.MOUSEBUTTONUP, away),
    ):
        position = (logical[0] * display.scale, logical[1] * display.scale)
        app.handle_event(pygame.event.Event(kind, pos=position, button=1))
    assert not isinstance(app.scenes.top, PauseMenu)


def test_the_focus_ring_shows(pygame_ready):
    app = make_app()
    key(app, pygame.K_TAB)
    app.run(max_frames=1, realtime=False)
    canvas = app.display.canvas
    ring = layout.SPEAKER_BUTTON.inflate(22, 22)
    colour = canvas.surface.get_at(canvas.point((ring.centerx, ring.top + 3)))
    assert tuple(colour)[:3] == app.theme.colour('focus')
