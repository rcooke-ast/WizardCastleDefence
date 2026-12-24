"""The game itself: the window, the main loop, the screens, and saving.

The loop moves the game on in fixed steps of 1/60 of a second, whatever
the frame rate, so a slow frame never changes how the game plays. Pause
opens from every screen, and every way of leaving the game saves first.
"""

import logging

import pygame

from wizardcastle import config, text
from wizardcastle.assets import Assets
from wizardcastle.audio import Audio
from wizardcastle.display import Display
from wizardcastle.saves import Profile, SaveStore
from wizardcastle.scenes.manager import SceneManager
from wizardcastle.scenes.pause import PauseMenu

log = logging.getLogger(__name__)

FRAMES_PER_SECOND = 60
STEP = 1 / FRAMES_PER_SECOND
# After a very long frame (for example, the computer was busy), catch up
# at most this far, so the game never races to make up lost time.
LONGEST_CATCH_UP = 0.25
MOUSE_EVENTS = (
    pygame.MOUSEMOTION,
    pygame.MOUSEBUTTONDOWN,
    pygame.MOUSEBUTTONUP,
)


class App:
    """Everything the screens share, from the theme to saving."""

    # The clock that paces the loop. Tests can swap in a pretend clock.
    make_clock = pygame.time.Clock

    def __init__(
        self,
        display: Display,
        tuning: config.Tuning,
        characters: config.Characters,
        store: SaveStore,
        assets: Assets,
        profile: Profile | None = None,
        audio: Audio | None = None,
    ):
        self.display = display
        self.tuning = tuning
        self.characters = characters
        self.store = store
        self.assets = assets
        self.profile = profile or store.current_profile()
        self.store.save_last_profile(self.profile.id)
        self.settings = self.profile.settings
        self.theme = self.settings.theme()
        self.audio = audio or Audio(self.settings)
        self.scenes = SceneManager()
        self.running = False
        self.game_time = 0.0

    @classmethod
    def create(
        cls,
        windowed: bool = False,
        hidden: bool = False,
        display: Display | None = None,
    ) -> 'App':
        """Start the game, and show the first screen.

        It reads the config files and opens the window. Raises
        config.ConfigError if a config file has a mistake.
        """
        tuning = config.load_tuning()
        characters = config.load_characters()
        pygame.init()
        display = display or Display.open(windowed=windowed, hidden=hidden)
        app = cls(display, tuning, characters, SaveStore(), Assets())
        from wizardcastle.scenes.foundations import FoundationsScreen

        app.scenes.switch(FoundationsScreen(app))
        return app

    def apply_settings(self) -> None:
        """Use the current settings everywhere straight away."""
        self.theme = self.settings.theme()
        self.audio.set_volumes(self.settings)

    # --- The loop -----------------------------------------------------

    def run(
        self, max_frames: int | None = None, realtime: bool = True
    ) -> None:
        """Run until the game is stopped, or for ``max_frames`` frames.

        With ``realtime`` off, every frame counts as exactly one step
        and nothing waits, so tests can run several seconds of the game
        in a moment.
        """
        self.running = True
        clock = self.make_clock()
        waiting = 0.0
        frames = 0
        while self.running:
            elapsed = (
                clock.tick(FRAMES_PER_SECOND) / 1000 if realtime else STEP
            )
            for event in pygame.event.get():
                self.handle_event(event)
            waiting += min(elapsed, LONGEST_CATCH_UP)
            while waiting >= STEP and self.running:
                self.scenes.update(STEP)
                self.game_time += STEP
                waiting -= STEP
            if self.running:
                self.draw()
            frames += 1
            if max_frames is not None and frames >= max_frames:
                break

    def handle_event(self, event) -> None:
        if event.type in (pygame.QUIT, pygame.WINDOWCLOSE):
            # Closing the game any other way, such as with Cmd+Q, saves
            # first too.
            self.stop_here()
            return
        if event.type in MOUSE_EVENTS:
            event = pygame.event.Event(
                event.type,
                dict(event.dict, pos=self.display.to_canvas(event.pos)),
            )
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if not isinstance(self.scenes.top, PauseMenu):
                self.pause()
                return
        self.scenes.handle_event(event)

    def draw(self) -> None:
        self.display.fill_gaps(self.theme.colour('background'))
        self.scenes.draw(self.display.canvas)
        self.display.flip()

    # --- Pause, save, stop --------------------------------------------

    def pause(self) -> None:
        """Open the pause menu, if the screen in front allows it."""
        top = self.scenes.top
        if (
            top is not None
            and top.can_pause
            and not isinstance(top, PauseMenu)
        ):
            self.scenes.push(PauseMenu(self))

    def save(self) -> None:
        self.store.save_profile(self.profile)
        self.store.save_last_profile(self.profile.id)

    def stop_here(self) -> None:
        """Save, and close the game. (A goodbye comes in Stage 3.)"""
        self.save()
        self.running = False

    def close(self) -> None:
        self.audio.stop()
        self.display.close()
        text.FONTS.clear()
        pygame.quit()
