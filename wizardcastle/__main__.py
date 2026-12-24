"""Start the game: ``conda run -n py313 python -m wizardcastle``."""

import argparse
import logging
import logging.handlers
import os
import sys

os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

from wizardcastle import paths  # noqa: E402
from wizardcastle.config import ConfigError  # noqa: E402


def set_up_logging() -> None:
    """Log warnings to the screen, and everything to the save folder."""
    logs = paths.save_dir() / 'logs'
    logs.mkdir(parents=True, exist_ok=True)
    to_file = logging.handlers.RotatingFileHandler(
        logs / 'game.log', maxBytes=200_000, backupCount=3, encoding='utf-8'
    )
    to_file.setFormatter(
        logging.Formatter('%(asctime)s %(levelname)s %(name)s: %(message)s')
    )
    to_screen = logging.StreamHandler()
    to_screen.setLevel(logging.WARNING)
    logging.basicConfig(level=logging.INFO, handlers=[to_file, to_screen])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog='python -m wizardcastle',
        description='Wizard Castle Defence: a calm castle defence game '
        'for learning the times tables. It runs full screen; press Escape '
        'to pause.',
    )
    parser.add_argument(
        '--window',
        action='store_true',
        help='run in a window instead of full screen (for development)',
    )
    arguments = parser.parse_args(argv)
    set_up_logging()

    from wizardcastle.app import App

    try:
        app = App.create(windowed=arguments.window)
    except ConfigError as error:
        print(f'Wizard Castle Defence cannot start.\n{error}', file=sys.stderr)
        return 1
    try:
        app.run()
    finally:
        app.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
