"""The game itself: the window, the main loop, the screens, and saving.

The loop moves the game on in fixed steps of 1/60 of a second, whatever
the frame rate, so a slow frame never changes how the game plays. Pause
opens from every screen, and every way of leaving the game saves first.
The friend speaks through the narrator, and its captions are drawn over
every screen (Stage 3). The game opens straight into the child's current
step of the loop, and everything is saved after every answer (Stage 4).
"""

import logging
from datetime import date

import pygame

from wizardcastle import config, text
from wizardcastle.assets import Assets
from wizardcastle.audio import Audio
from wizardcastle.display import Display
from wizardcastle.play.journey import Journey
from wizardcastle.saves import Profile, SaveStore
from wizardcastle.scenes.manager import SceneManager
from wizardcastle.scenes.pause import PauseMenu
from wizardcastle.speech import names, script as scripts, voice as voices
from wizardcastle.speech.narrator import Narrator
from wizardcastle.ui import caption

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
# After "Stop here", the game closes once the friend has said goodbye,
# or after this many seconds at most.
LONGEST_GOODBYE = 8.0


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
        script: scripts.Script | None = None,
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
        self.script = script or scripts.load_script()
        self.narrator = self._make_narrator()
        # Where the child is in the loop, with the learning engine.
        today = date.today()
        self.journey = Journey(
            tuning, today, self.profile.progress, self.profile.play
        )
        self.journey.start_session(today)
        self.scenes = SceneManager()
        self.running = False
        self.closing = False
        self._closing_time = 0.0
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
        script = scripts.load_script()
        pygame.init()
        display = display or Display.open(windowed=windowed, hidden=hidden)
        app = cls(
            display, tuning, characters, SaveStore(), Assets(), script=script
        )
        # Until the title screens come (Stage 8), the game opens
        # straight into the child's current step.
        app.journey.resume()
        app.show_current_step()
        # Make any missing clips in the background, so the friend rarely
        # keeps a child waiting.
        app.narrator.warm_up(app.everything_to_say())
        return app

    # --- The friend's voice
    # ---------------------------------------------

    @property
    def friend(self) -> config.Friend:
        """The child's friend. Until the child chooses one (Stage 8),
        the first friend in config/characters.toml."""
        return self.characters.approved_friends()[0]

    def friend_picture(self) -> str:
        return self.assets.character_picture('friend', self.friend.picture)

    def _make_narrator(self) -> Narrator:
        friend = self.friend
        return Narrator(
            self.script,
            voices.ClipMaker(),
            self.audio,
            self._choose_voice(),
            self.tuning.voice_words_per_minute,
            captions=self.settings.captions,
            gaps=names.player_gaps(friend),
            between_sentences=self.tuning.between_sentences_seconds,
            between_messages=self.tuning.between_messages_seconds,
        )

    def _choose_voice(self) -> str | None:
        return voices.choose_voice(
            self.settings.voice,
            self.tuning.voice_default,
            self.tuning.voice_fall_back,
            voices.installed_voices(),
        )

    def everything_to_say(self) -> list[scripts.Speech]:
        """Every line, fact, and number, in the order to make their
        clips: the plain lines first, then the facts, then the lines
        filled in for every level and fact."""
        script = self.script
        player = self.narrator.gaps
        plain = [
            i for i in script.lines if script.line(i).gaps() <= player.keys()
        ]
        others = [i for i in script.lines if i not in plain]
        return (
            names.every_line(script, self.characters, player, plain)
            + scripts.every_fact_speech()
            + names.every_line(script, self.characters, player, others)
        )

    def apply_settings(self) -> None:
        """Use the current settings everywhere straight away."""
        self.theme = self.settings.theme()
        self.audio.set_volumes(self.settings)
        self.narrator.voice = self._choose_voice()
        self.narrator.captions = self.settings.captions

    # --- The play loop
    # --------------------------------------------------

    def show_current_step(self) -> None:
        """Show the screen for the child's step in the loop."""
        from wizardcastle.scenes.play import screen_for_step

        self.scenes.switch(screen_for_step(self))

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
                self.tick()
                waiting -= STEP
            if self.running:
                self.draw()
            frames += 1
            if max_frames is not None and frames >= max_frames:
                break

    def tick(self, dt: float = STEP) -> None:
        """Move the game on by one step, without drawing. Tests use this
        to play quickly."""
        self.scenes.update(dt)
        self.narrator.update(dt)
        self.game_time += dt
        if self.closing:
            self._closing_time += dt
            if not self.narrator.busy or self._closing_time >= LONGEST_GOODBYE:
                self.running = False

    def handle_event(self, event) -> None:
        if event.type in (pygame.QUIT, pygame.WINDOWCLOSE):
            # Closing the game any other way, such as with Cmd+Q, saves
            # first too, and closes straight away.
            self.save()
            self.running = False
            return
        if self.closing:
            return  # the friend is saying goodbye
        if event.type in MOUSE_EVENTS:
            event = pygame.event.Event(
                event.type,
                dict(event.dict, pos=self.display.to_canvas(event.pos)),
            )
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if not isinstance(self.scenes.top, PauseMenu):
                self.pause()
                return
        top = self.scenes.top
        if (
            event.type == pygame.KEYDOWN
            and event.key == pygame.K_s
            and not (top is not None and top.uses_letter_keys)
        ):
            self.narrator.repeat()  # the same as the speaker button
            return
        self.scenes.handle_event(event)

    def draw(self) -> None:
        self.display.fill_gaps(self.theme.colour('background'))
        canvas = self.display.canvas
        self.scenes.draw(canvas)
        words = self.narrator.caption
        if words:
            caption.draw_caption(
                canvas, self.theme, self.assets, words, self.friend_picture()
            )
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
        """Save the settings, progress, and place in the loop."""
        self.profile.progress = self.journey.progress()
        self.profile.play = self.journey.to_dict()
        self.store.save_profile(self.profile)
        self.store.save_last_profile(self.profile.id)

    def stop_here(self) -> None:
        """Save, and close the game after the friend says goodbye."""
        self.save()
        if self.closing:
            return
        self.narrator.say_line('pause.goodbye')
        if self.narrator.busy:
            self.closing = True
            self._closing_time = 0.0
        else:
            self.running = False

    def close(self) -> None:
        self.narrator.close()
        self.audio.stop()
        self.display.close()
        text.FONTS.clear()
        pygame.quit()
