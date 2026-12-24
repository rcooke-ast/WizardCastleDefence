"""Test helpers: a game with no window, and events to send it."""

import pygame

from wizardcastle import config
from wizardcastle.app import App
from wizardcastle.assets import Assets
from wizardcastle.display import Display
from wizardcastle.saves import SaveStore
from wizardcastle.scenes.foundations import FoundationsScreen


def make_app(size=(1920, 1200), store=None) -> App:
    """A game on an off-screen canvas, showing the test screen."""
    display = Display.offscreen(size)
    app = App(
        display,
        config.load_tuning(),
        config.load_characters(),
        store or SaveStore(),
        Assets(),
    )
    app.scenes.switch(FoundationsScreen(app))
    return app


def key(app: App, key_code: int, mod: int = 0) -> None:
    app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key_code, mod=mod))


def click(app: App, logical_position) -> None:
    """Click at a logical position, sent as the window would send it."""
    display = app.display
    x = (
        logical_position[0] * display.scale + display.canvas_rect.x
    ) / display.pixels_per_point
    y = (
        logical_position[1] * display.scale + display.canvas_rect.y
    ) / display.pixels_per_point
    for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        app.handle_event(pygame.event.Event(kind, pos=(x, y), button=1))
