"""Tests for switching screens, pausing, and stopping (Task 4)."""

import pygame

from tests.helpers import click, key, make_app
from tests.play_helpers import friend_finished
from wizardcastle.saves import SaveStore
from wizardcastle.scenes.base import Scene
from wizardcastle.scenes.foundations import FoundationsScreen
from wizardcastle.scenes.manager import SceneManager
from wizardcastle.scenes.pause import PauseMenu
from wizardcastle.ui import layout


class Recorder(Scene):
    """A screen that remembers what happened to it."""

    def __init__(self, app=None, overlay=False):
        super().__init__(app)
        self.overlay = overlay
        self.log = []

    def enter(self):
        self.log.append('enter')

    def exit(self):
        self.log.append('exit')

    def update(self, dt):
        self.log.append('update')

    def draw(self, canvas):
        self.log.append('draw')


def test_switch_push_and_pop():
    scenes = SceneManager()
    first, second, third = Recorder(), Recorder(), Recorder()
    scenes.switch(first)
    scenes.push(second)
    assert scenes.top is second
    scenes.pop()
    assert scenes.top is first
    scenes.push(second)
    scenes.switch(third)
    assert scenes.stack == [third]
    assert first.log == ['enter', 'exit']
    assert second.log == ['enter', 'exit', 'enter', 'exit']


def test_only_the_front_screen_moves_and_overlays_show_the_one_below():
    scenes = SceneManager()
    below, menu = Recorder(), Recorder(overlay=True)
    scenes.switch(below)
    scenes.push(menu)
    scenes.update(1 / 60)
    scenes.draw(canvas=None)
    assert below.log == ['enter', 'draw']
    assert menu.log == ['enter', 'update', 'draw']


def test_escape_opens_and_closes_the_pause_menu(pygame_ready):
    app = make_app()
    key(app, pygame.K_ESCAPE)
    assert isinstance(app.scenes.top, PauseMenu)
    app.run(max_frames=2, realtime=False)  # it draws over the test screen
    friend_finished(app)  # the child listens first (Prompt 6)
    key(app, pygame.K_ESCAPE)
    assert not isinstance(app.scenes.top, PauseMenu)


def test_the_pause_button_opens_the_pause_menu(pygame_ready):
    app = make_app()
    click(app, layout.PAUSE_BUTTON.center)
    assert isinstance(app.scenes.top, PauseMenu)


def test_the_pause_menu_waits_for_the_friend(pygame_ready):
    """RJC, Stage 4, Prompt 6: as everywhere else, the child hears "Keep
    going, or stop here?" before choosing. Opening the menu never waits,
    and the speaker button always works."""
    app = make_app()
    assert app.narrator.holding  # the test screen's friend is speaking
    key(app, pygame.K_ESCAPE)
    menu = app.scenes.top
    assert isinstance(menu, PauseMenu)  # opening never waits
    group = menu.buttons
    keep_going, stop_here, speaker = group.buttons
    assert group.resting(keep_going) and group.resting(stop_here)
    assert not group.resting(speaker)
    click(app, keep_going.rect.center)
    key(app, pygame.K_RETURN)
    key(app, pygame.K_ESCAPE)
    click(app, stop_here.rect.center)
    assert app.scenes.top is menu and not app.closing
    friend_finished(app)
    assert not group.resting(keep_going)
    key(app, pygame.K_ESCAPE)
    assert not isinstance(app.scenes.top, PauseMenu)


def test_keep_going_with_the_keyboard(pygame_ready):
    app = make_app()
    app.pause()
    friend_finished(app)
    key(app, pygame.K_RETURN)  # "keep going" has the focus when the menu opens
    assert isinstance(app.scenes.top, FoundationsScreen)


def test_nothing_moves_under_the_pause_menu(pygame_ready):
    app = make_app()
    below = app.scenes.top
    steps = []
    below.update = steps.append
    app.pause()
    app.run(max_frames=30, realtime=False)
    assert steps == []


def test_stop_here_saves_and_stops(pygame_ready, save_dir):
    app = make_app()
    app.settings.reduce_motion = True
    app.pause()
    menu = app.scenes.top
    stop_here = menu.buttons.buttons[1]
    friend_finished(app)
    click(app, stop_here.rect.center)
    assert app.running is False
    saved = SaveStore().load_profile(app.profile.id)
    assert saved.settings.reduce_motion is True
    assert SaveStore().last_profile_id() == app.profile.id


def test_closing_the_window_saves_too(pygame_ready):
    app = make_app()
    app.settings.text_size = 'large'
    app.running = True
    app.handle_event(pygame.event.Event(pygame.QUIT))
    assert app.running is False
    assert (
        SaveStore().load_profile(app.profile.id).settings.text_size == 'large'
    )


def test_the_same_player_comes_back(pygame_ready):
    first = make_app()
    first.stop_here()
    second = make_app()
    assert second.profile.id == first.profile.id


def test_the_screen_behind_the_pause_menu_is_drawn_only_once(pygame_ready):
    app = make_app()
    below = app.scenes.top
    drawn = []
    original_draw = below.draw
    below.draw = lambda canvas: (drawn.append(1), original_draw(canvas))
    app.pause()
    app.run(max_frames=10, realtime=False)
    assert len(drawn) == 1
