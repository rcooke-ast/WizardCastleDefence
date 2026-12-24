"""Where the game's files live, in the project and the save folder.

Everything that needs a path asks this module, so no other module builds
paths by hand.
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = PROJECT_ROOT / 'assets'
IMAGES_DIR = ASSETS_DIR / 'images'
FONTS_DIR = ASSETS_DIR / 'fonts'
AUDIO_DIR = ASSETS_DIR / 'audio'
CONFIG_DIR = PROJECT_ROOT / 'config'
TUNING_FILE = CONFIG_DIR / 'tuning.toml'
CHARACTERS_FILE = CONFIG_DIR / 'characters.toml'

# Setting this environment variable moves the save folder, for tests and
# the screen-check tool, so they never touch a child's real progress.
SAVE_DIR_VARIABLE = 'WIZARDCASTLE_SAVE_DIR'


def save_dir() -> Path:
    """The folder for progress, settings, and logs (Stage 1, Query 1).

    It is ``~/.WizardCastleDefence/``: hidden, outside the project
    folder, so switching or reverting a git branch never touches a
    child's progress.
    """
    override = os.environ.get(SAVE_DIR_VARIABLE)
    if override:
        return Path(override)
    return Path.home() / '.WizardCastleDefence'
