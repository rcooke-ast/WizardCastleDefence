"""Helpers for playing the real screens in tests, with no window.

The game is moved on with ``App.tick``, which does everything a frame
does except drawing, so a test can play many minutes of the game in a
moment. The friend speaks with the pretend voice (tests/conftest.py).
"""

import pygame

from tests.helpers import click, key
from wizardcastle import config
from wizardcastle.app import App
from wizardcastle.assets import Assets
from wizardcastle.display import Display
from wizardcastle.saves import SaveStore
from wizardcastle.scenes.round import ANSWERING, RoundScreen

STEP = 1 / 30


def start_game(store: SaveStore | None = None) -> App:
    """Start the game as ``App.create`` does: straight into the child's
    current step."""
    app = App(
        Display.offscreen((1920, 1200)),
        config.load_tuning(),
        config.load_characters(),
        store or SaveStore(),
        Assets(),
    )
    app.journey.resume()
    app.show_current_step()
    return app


def advance(app: App, seconds: float, step: float = STEP) -> None:
    for _ in range(round(seconds / step)):
        app.tick(step)


def until(app: App, condition, most: float = 60.0) -> bool:
    """Move on until ``condition()`` is true, for ``most`` seconds."""
    for _ in range(round(most / STEP)):
        if condition():
            return True
        app.tick(STEP)
    return condition()


def answering(app: App) -> bool:
    """Whether the child can answer now: the friend has finished
    speaking (RJC, Stage 4, Prompt 4)."""
    screen = app.scenes.top
    return (
        isinstance(screen, RoundScreen)
        and screen.phase == ANSWERING
        and screen.accepting()
    )


def friend_finished(app: App) -> bool:
    """Wait until the friend has finished speaking, so the child can
    press things again."""
    return until(app, lambda: not app.narrator.holding)


def wait_to_answer(app: App) -> RoundScreen:
    assert until(app, lambda: answering(app)), app.scenes.top
    return app.scenes.top


def type_answer(app: App, value: int) -> None:
    for digit in str(value):
        key(app, getattr(pygame, f'K_{digit}'))
    key(app, pygame.K_RETURN)


def answer_right(app: App) -> None:
    screen = wait_to_answer(app)
    type_answer(app, screen.flow.fact.answer)


def to_wand_round(app: App) -> RoundScreen:
    """Answer every shield spell right, until the wand round starts."""
    while True:
        screen = wait_to_answer(app)
        if screen.kind == 'wand':
            return screen
        answer_right(app)


def click_button(app: App, button) -> None:
    click(app, button.rect.center)


def press_when_ready(app: App, button) -> None:
    """Wait for the friend to finish, then click ``button``."""
    friend_finished(app)
    click_button(app, button)
