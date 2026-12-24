"""Shared test set-up: no window, no sound, and a throwaway save folder.

The dummy SDL drivers let every test run without opening a window or
playing sound, and the save folder points at a temporary folder so no
test can touch real progress.
"""

import os

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

import pygame  # noqa: E402  (the drivers must be chosen before pygame starts)
import pytest  # noqa: E402

from wizardcastle import paths, text  # noqa: E402


@pytest.fixture(autouse=True)
def save_dir(tmp_path, monkeypatch):
    """Every test gets its own empty save folder."""
    folder = tmp_path / 'saves'
    monkeypatch.setenv(paths.SAVE_DIR_VARIABLE, str(folder))
    return folder


@pytest.fixture
def pygame_ready():
    """Start pygame with a hidden window, so pictures can be drawn."""
    pygame.init()
    window = pygame.Window('test', (64, 40), hidden=True)
    window.get_surface()
    yield window
    window.destroy()
    text.FONTS.clear()
    pygame.quit()
