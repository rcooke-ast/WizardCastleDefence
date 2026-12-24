"""Sound for speech, effects, and music, each at its own volume.

The volumes come from the child's settings (each from 0, off, to 100).
If the computer has no sound device, or a sound file is missing, the
game carries on silently: sound must never stop a child playing (the
audio-cues skill).
"""

import logging
from pathlib import Path

import pygame

from wizardcastle import paths, sounds
from wizardcastle.settings import Settings

log = logging.getLogger(__name__)

SAMPLE_RATE = 44100
EFFECT_CHANNELS = 6


class Audio:
    """Plays speech, effects, and music, each at its own volume."""

    def __init__(
        self, settings: Settings, sounds_dir: Path = paths.AUDIO_DIR / 'sfx'
    ):
        self.sounds_dir = Path(sounds_dir)
        self.enabled = False
        self._sounds = {}
        self._volumes = {'speech': 1.0, 'effects': 1.0, 'music': 1.0}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(
                    frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512
                )
            pygame.mixer.set_num_channels(1 + EFFECT_CHANNELS)
            self.speech_channel = pygame.mixer.Channel(0)
            self.effect_channels = [
                pygame.mixer.Channel(n) for n in range(1, 1 + EFFECT_CHANNELS)
            ]
            self.enabled = True
        except pygame.error as error:
            log.warning('No sound device, so the game is silent: %s', error)
        self.set_volumes(settings)

    def set_volumes(self, settings: Settings) -> None:
        self._volumes = {
            'speech': settings.speech_volume / 100,
            'effects': settings.effects_volume / 100,
            'music': settings.music_volume / 100,
        }
        if not self.enabled:
            return
        self.speech_channel.set_volume(self._volumes['speech'])
        for channel in self.effect_channels:
            channel.set_volume(self._volumes['effects'])
        pygame.mixer.music.set_volume(self._volumes['music'])

    def volume(self, kind: str) -> float:
        return self._volumes[kind]

    def sound(self, name: str) -> pygame.mixer.Sound | None:
        """An effect by name, from assets/audio/sfx/ or made in code."""
        if not self.enabled:
            return None
        if name not in self._sounds:
            self._sounds[name] = self._load(name)
        return self._sounds[name]

    def _load(self, name: str) -> pygame.mixer.Sound | None:
        for ending in ('.wav', '.ogg'):
            path = self.sounds_dir / f'{name}{ending}'
            if path.exists():
                try:
                    return pygame.mixer.Sound(path)
                except pygame.error as error:
                    log.warning(
                        'The sound %s could not be loaded: %s', path, error
                    )
        if name in sounds.NOTES:
            frequency, _, channels = pygame.mixer.get_init()
            wave = sounds.make_wave(name, frequency)
            return pygame.sndarray.make_sound(
                sounds.to_samples(wave, channels)
            )
        log.warning('There is no sound called %s.', name)
        return None

    def play_effect(self, name: str) -> None:
        sound = self.sound(name)
        if sound is None or self._volumes['effects'] == 0:
            return
        channel = next(
            (c for c in self.effect_channels if not c.get_busy()),
            self.effect_channels[0],
        )
        channel.play(sound)

    @property
    def speech_on(self) -> bool:
        """Whether spoken words can be heard."""
        return self.enabled and self._volumes['speech'] > 0

    def load_clip(self, path: Path) -> pygame.mixer.Sound | None:
        """A voice clip from a file, or None if it can't be played."""
        if not self.enabled:
            return None
        try:
            return pygame.mixer.Sound(path)
        except (pygame.error, FileNotFoundError) as error:
            log.warning('The clip %s could not be loaded: %s', path, error)
            return None

    def play_speech(self, sound: pygame.mixer.Sound) -> None:
        """Play a spoken clip, stopping any clip already playing."""
        if self.speech_on and sound is not None:
            self.speech_channel.play(sound)

    def stop_speech(self) -> None:
        if self.enabled:
            self.speech_channel.stop()

    def stop(self) -> None:
        if self.enabled:
            pygame.mixer.stop()
            pygame.mixer.music.stop()
