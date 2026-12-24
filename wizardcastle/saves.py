"""Saving and loading player profiles, safely.

Files live in the save folder (``~/.WizardCastleDefence/``, Stage 1,
Query 1):

- ``profiles/<id>.json``: one file for each player, readable by a
  grown-up;
- ``game.json``: which player played last.

Every write goes to a temporary file first and then replaces the old
one, so a crash mid-save never leaves a half-written file. A missing,
empty, or damaged file never crashes the game: the damaged file is kept
as a copy for a grown-up to look at, and the game carries on with the
defaults.
"""

import json
import logging
import os
import secrets
import shutil
import time
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from wizardcastle import paths
from wizardcastle.settings import Settings

log = logging.getLogger(__name__)

PROFILE_VERSION = 3
GAME_VERSION = 1


class DamagedFile(Exception):
    """A saved file exists but cannot be read."""


def write_json(path: Path, data: dict) -> None:
    """Write JSON safely, to a temporary file that then replaces it."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f'.{path.name}.saving')
    with temporary.open('w', encoding='utf-8') as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
        file.write('\n')
        file.flush()
        os.fsync(file.fileno())
    os.replace(temporary, path)


def read_json(path: Path) -> dict | None:
    """Read JSON: None if missing, DamagedFile if it can't be read."""
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise DamagedFile(f'{path} could not be read: {error}') from None
    if not isinstance(data, dict):
        raise DamagedFile(f'{path} does not hold the right kind of data')
    return data


def keep_damaged_copy(path: Path) -> Path:
    """Move a damaged file aside, so nothing is lost."""
    stamp = time.strftime('%Y%m%d-%H%M%S')
    copy = path.with_name(f'{path.stem}.damaged-{stamp}{path.suffix}')
    shutil.move(path, copy)
    log.warning('A damaged save file was kept as %s.', copy)
    return copy


@dataclass
class Profile:
    """One player: their settings, and their learning progress."""

    id: str
    created: str = field(default_factory=lambda: date.today().isoformat())
    settings: Settings = field(default_factory=Settings)
    # The learning engine's progress (wizardcastle/learning/learner.py):
    # the heatmap, and where the child is, down to the question.
    progress: dict = field(default_factory=dict)
    # Where the child is in the loop, and the upgrades chosen this level
    # (wizardcastle/play/journey.py).
    play: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            'version': PROFILE_VERSION,
            'id': self.id,
            'created': self.created,
            'settings': self.settings.to_dict(),
            'progress': self.progress,
            'play': self.play,
        }

    @classmethod
    def from_dict(cls, data: dict, profile_id: str) -> 'Profile':
        data = _upgrade(dict(data), profile_id)
        created = data.get('created')
        progress = data.get('progress')
        play = data.get('play')
        return cls(
            id=profile_id,
            created=created
            if isinstance(created, str)
            else date.today().isoformat(),
            settings=Settings.from_dict(data.get('settings')),
            progress=progress if isinstance(progress, dict) else {},
            play=play if isinstance(play, dict) else {},
        )


def _upgrade(data: dict, profile_id: str) -> dict:
    """Bring an older profile up to date, losing nothing."""
    version = data.get('version')
    if version == 1:
        # Version 2 (Stage 2) added learning progress, empty to begin
        # with.
        data['progress'] = {}
        data['version'] = version = 2
    if version == 2:
        # Version 3 (Stage 4) added where the child is in the loop.
        data['play'] = {}
        data['version'] = version = 3
    if version != PROFILE_VERSION:
        log.warning(
            'Profile %s has version %r; reading what can be read.',
            profile_id,
            version,
        )
    return data


class SaveStore:
    """All the saved players, and which one played last."""

    def __init__(self, folder: Path | None = None):
        self.folder = Path(folder) if folder else paths.save_dir()
        self.profiles_folder = self.folder / 'profiles'
        self.game_file = self.folder / 'game.json'

    def _profile_file(self, profile_id: str) -> Path:
        return self.profiles_folder / f'{profile_id}.json'

    def profile_ids(self) -> list[str]:
        """Every saved player, in a fixed order (until Stage 8)."""
        if not self.profiles_folder.exists():
            return []
        return sorted(
            p.stem
            for p in self.profiles_folder.glob('*.json')
            if '.damaged-' not in p.name
        )

    def new_profile(self) -> Profile:
        """Make and save a new player with the default settings."""
        profile_id = secrets.token_hex(4)
        while self._profile_file(profile_id).exists():
            profile_id = secrets.token_hex(4)
        profile = Profile(id=profile_id)
        self.save_profile(profile)
        return profile

    def load_profile(self, profile_id: str) -> Profile:
        """Load a player, or the defaults if their file is damaged."""
        path = self._profile_file(profile_id)
        try:
            data = read_json(path)
        except DamagedFile as error:
            log.warning('%s', error)
            keep_damaged_copy(path)
            data = None
        if data is None:
            profile = Profile(id=profile_id)
            self.save_profile(profile)
            return profile
        return Profile.from_dict(data, profile_id)

    def save_profile(self, profile: Profile) -> None:
        write_json(self._profile_file(profile.id), profile.to_dict())

    def last_profile_id(self) -> str | None:
        try:
            data = read_json(self.game_file)
        except DamagedFile as error:
            log.warning('%s', error)
            keep_damaged_copy(self.game_file)
            return None
        if not data:
            return None
        last = data.get('last_profile')
        return last if isinstance(last, str) else None

    def save_last_profile(self, profile_id: str) -> None:
        write_json(
            self.game_file,
            {'version': GAME_VERSION, 'last_profile': profile_id},
        )

    def current_profile(self) -> Profile:
        """The player who played last, or the first, or a new one.

        Choosing between players comes with the "Who is playing?" screen
        (Stage 8).
        """
        ids = self.profile_ids()
        last = self.last_profile_id()
        if last in ids:
            return self.load_profile(last)
        if ids:
            return self.load_profile(ids[0])
        return self.new_profile()
