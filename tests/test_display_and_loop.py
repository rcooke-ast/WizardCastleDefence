"""Tests for the window, the canvas, and the main loop (Task 3)."""

import time

import pygame
import pytest

from tests.helpers import make_app
from wizardcastle.app import App
from wizardcastle.display import Display


@pytest.mark.parametrize(
    'size, scale, gap_top',
    [
        ((3456, 2234), 1.8, 37),  # this Mac's Retina screen, full screen
        ((2880, 1800), 1.5, 0),  # the --window window on a Retina screen
        ((1920, 1200), 1.0, 0),
    ],
)
def test_canvas_fits_and_is_centred(pygame_ready, size, scale, gap_top):
    display = Display.offscreen(size)
    assert display.scale == pytest.approx(scale)
    assert display.canvas_rect.width == round(1920 * scale)
    assert display.canvas_rect.top == gap_top
    assert display.canvas.surface.get_size() == display.canvas_rect.size


def test_mouse_positions_become_logical_positions(pygame_ready):
    display = Display.offscreen((3456, 2234))
    # A point at the very centre of the canvas is the centre of the 1920
    # by 1200 canvas.
    centre_x = display.canvas_rect.centerx
    centre_y = display.canvas_rect.centery
    x, y = display.to_canvas((centre_x, centre_y))
    assert (x, y) == pytest.approx((960, 600), abs=1)


def test_the_loop_runs_for_three_seconds_of_game_time(pygame_ready):
    app = make_app()
    app.run(max_frames=180, realtime=False)
    assert app.game_time == pytest.approx(3.0)


def test_the_loop_runs_in_real_time(pygame_ready):
    app = make_app()
    start = time.perf_counter()
    app.run(max_frames=30)
    elapsed = time.perf_counter() - start
    # 30 frames at 60 frames a second take about half a second.
    assert 0.3 < elapsed < 2.0
    assert app.game_time == pytest.approx(elapsed, abs=0.3)


def test_the_game_starts_from_its_own_start_up(pygame_ready, monkeypatch):
    # Closing the game stops pygame, which the other tests still need.
    monkeypatch.setattr(pygame, 'quit', lambda: None)
    app = App.create(windowed=True, hidden=True)
    app.run(max_frames=5, realtime=False)
    assert app.scenes.top is not None
    app.close()
    assert app.display.window is None


def test_a_long_frame_does_not_race_ahead(pygame_ready):
    app = make_app()
    steps = []
    app.scenes.top.update = steps.append
    app.running = True

    class SlowClock:
        def tick(self, frames_per_second=0):
            return 10_000  # this frame took ten seconds

    # A frame that took ten seconds only moves the game on by a quarter
    # of a second.
    app.make_clock = SlowClock
    app.run(max_frames=1)
    assert sum(steps) == pytest.approx(0.25, abs=1 / 60)
