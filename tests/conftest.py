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


@pytest.fixture(scope='session')
def pygame_started():
    """Start pygame once for all the tests, with a hidden window so
    pictures can be converted and drawn.

    pygame is started only once, as the game does. Stopping and starting
    it again between tests can leave windows behind that later crash
    the tests (found in Stage 2).
    """
    pygame.init()
    window = pygame.Window('test', (64, 40), hidden=True)
    window.get_surface()
    yield window
    window.destroy()
    text.FONTS.clear()
    pygame.quit()


@pytest.fixture
def pygame_ready(pygame_started):
    """pygame is running, with a hidden window."""
    return pygame_started


@pytest.fixture(autouse=True)
def pretend_voice(tmp_path, monkeypatch):
    """Every test pretends to have the voices, and makes silent clips
    straight away in its own folder, so no test uses the Mac's voice
    (Stage 3)."""
    from wizardcastle.speech import voice

    monkeypatch.setenv(voice.PRETEND_VARIABLE, '1')
    folder = tmp_path / 'voice'
    monkeypatch.setenv(paths.VOICE_DIR_VARIABLE, str(folder))
    return folder
