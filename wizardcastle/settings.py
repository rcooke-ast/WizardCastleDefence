"""A child's settings, with accessible defaults (settings-profiles).

Each player profile keeps its own settings. A value that is missing or
not allowed falls back to its default, so a damaged file can never put
the game into a hard-to-use state.
"""

import logging
from dataclasses import asdict, dataclass, fields

from wizardcastle import theme

log = logging.getLogger(__name__)

BATTLE_SPEEDS = ('slow', 'normal', 'quick')


@dataclass
class Settings:
    """Every setting, each with the kindest default."""

    font: str = theme.DEFAULT_FONT
    text_size: str = theme.DEFAULT_TEXT_SIZE
    colour_theme: str = theme.DEFAULT_PALETTE
    speech_volume: int = 100  # each volume is from 0 (off) to 100
    effects_volume: int = 70
    music_volume: int = 40
    reduce_motion: bool = False
    battle_speed: str = 'normal'
    school_check_practice: bool = False  # off by default (gameplay.md)
    # The friend's voice; empty means the default in config/tuning.toml
    # (Stage 3, Query 1).
    voice: str = ''
    captions: bool = True  # "words on screen" (Stage 3, Query 2)

    def theme(self) -> theme.Theme:
        return theme.Theme(
            palette=self.colour_theme, font=self.font, text_size=self.text_size
        )

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data) -> 'Settings':
        """Read saved settings, keeping defaults for bad values."""
        settings = cls()
        if not isinstance(data, dict):
            log.warning(
                'Settings were not readable, so the defaults are used.'
            )
            return settings
        for field in fields(cls):
            if field.name not in data:
                continue
            value = data[field.name]
            if _allowed(field.name, value):
                setattr(settings, field.name, value)
            else:
                log.warning(
                    'Setting %s=%r is not allowed; using the default %r.',
                    field.name,
                    value,
                    getattr(settings, field.name),
                )
        return settings


def _allowed(name: str, value) -> bool:
    choices = {
        'font': theme.FONT_FILES,
        'text_size': theme.TEXT_SIZES,
        'colour_theme': theme.PALETTES,
        'battle_speed': BATTLE_SPEEDS,
    }
    if name in choices:
        return isinstance(value, str) and value in choices[name]
    if name == 'voice':
        # Any voice name is kept: whether the voice is on this Mac is
        # checked when the game starts (wizardcastle/speech/voice.py).
        return (
            isinstance(value, str)
            and len(value) <= 100
            and not any(ord(character) < 32 for character in value)
        )
    if name.endswith('_volume'):
        return (
            isinstance(value, int)
            and not isinstance(value, bool)
            and 0 <= value <= 100
        )
    return isinstance(value, bool)
