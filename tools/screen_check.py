"""Draw the game's screens to pictures, with no window (screen-check).

Each screen is drawn at set moments, in both fonts, at the smallest,
middle, and largest text sizes, and in every colour theme. The middle
settings are also shown as a child with each kind of colour blindness
would see them, and in grey. Every picture has to be looked at: tests
cannot see whether words fit or a screen is calm.

Run it from the project folder, in the py313 environment (put
``conda run -n py313`` in front of each command):

    python -m tools.screen_check            # the usual set
    python -m tools.screen_check --full     # every text size
    python -m tools.screen_check --retina   # at this Mac's resolution
    python -m tools.screen_check --only wand_question help_choices

The pictures go in screen_checks/ (which git ignores), with a contact
sheet for each moment, and overview.png: every moment at the usual
settings on one sheet. A throwaway save folder is used, so no real
progress is touched. The play screens' moments are in
tools/play_moments.py.
"""

import argparse
import os
import random
import sys
import tempfile
from pathlib import Path

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')
os.environ['WIZARDCASTLE_SAVE_DIR'] = tempfile.mkdtemp(
    prefix='wizardcastle-screens-'
)
# The friend speaks with a pretend voice here, making silent clips in a
# throwaway folder, so the pictures never wait for the Mac's voice.
os.environ['WIZARDCASTLE_PRETEND_VOICE'] = '1'
os.environ['WIZARDCASTLE_VOICE_DIR'] = tempfile.mkdtemp(
    prefix='wizardcastle-voice-'
)

import numpy as np  # noqa: E402
import pygame  # noqa: E402

from wizardcastle import config, paths, text, theme  # noqa: E402
from wizardcastle.app import App  # noqa: E402
from wizardcastle.assets import Assets  # noqa: E402
from wizardcastle.display import Display  # noqa: E402
from wizardcastle.saves import SaveStore  # noqa: E402
from wizardcastle.scenes.foundations import FoundationsScreen  # noqa: E402
from wizardcastle.speech import names  # noqa: E402
from tools import play_moments  # noqa: E402

OUT_DIR = paths.PROJECT_ROOT / 'screen_checks'
SIZES = {'standard': (1920, 1200), 'retina': (3456, 2234)}

# Colour-vision simulation matrices for linear RGB, at full severity
# (Machado, Oliveira, and Fernandes, 2009, IEEE Transactions on
# Visualization and Computer Graphics).
COLOUR_VISION = {
    'protanopia': np.array(
        [
            [0.152286, 1.052583, -0.204868],
            [0.114503, 0.786281, 0.099216],
            [-0.003882, -0.048116, 1.051998],
        ]
    ),
    'deuteranopia': np.array(
        [
            [0.367322, 0.860646, -0.227968],
            [0.280085, 0.672501, 0.047413],
            [-0.011820, 0.042940, 0.968881],
        ]
    ),
    'tritanopia': np.array(
        [
            [1.255528, -0.076749, -0.178779],
            [-0.078411, 0.930809, 0.147602],
            [0.004733, 0.691367, 0.303900],
        ]
    ),
}


# --- The moments ------------------------------------------------------
# Each moment sets up a screen as a child would see it at one point.


def test_screen(app: App) -> None:
    """The Stage 1 test screen, just opened: the friend is speaking, so
    the speaker button glows and the caption shows."""


def test_screen_quiet(app: App) -> None:
    """The test screen once the friend has finished speaking."""
    for _ in range(60 * 30):
        app.narrator.update(1 / 60)


def test_screen_keyboard_focus(app: App) -> None:
    """The test screen after Tab, with the focus ring on the speaker."""
    app.handle_event(
        pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB, mod=0)
    )


def pause_menu(app: App) -> None:
    """The pause menu over the test screen, with its caption. Its two
    choices are faded while the friend asks (RJC, Stage 4, Prompt 6)."""
    app.pause()


def pause_menu_ready(app: App) -> None:
    """The pause menu once the friend has asked: the choices bright."""
    app.pause()
    for _ in range(60 * 10):
        if not app.narrator.holding:
            break
        app.tick()


def goodbye(app: App) -> None:
    """After "Stop here", chosen once the friend has asked: the friend
    says goodbye before closing."""
    pause_menu_ready(app)
    app.stop_here()
    goodbyes = {words for words, _ in app.script.line('pause.goodbye').ways}
    for _ in range(60 * 10):
        if app.narrator.caption in goodbyes:
            break
        app.tick()


def long_caption(app: App) -> None:
    """The longest caption in the script, to check it wraps and fits."""
    characters = app.characters
    longest = max(
        (
            app.narrator.speech(
                'battle.mixed',
                **names.level_gaps(characters, table),
                **names.returning_gaps(characters, old),
            )
            for table in range(1, 13)
            for old in range(1, 13)
            if old != table
        ),
        key=lambda speech: len(speech.caption),
    )
    app.narrator.say(longest)


def pause_over_a_question(app: App) -> None:
    """The pause menu over the wand round."""
    play_moments.wand_question(app)
    app.pause()


MOMENTS = {
    'test_screen': test_screen,
    'test_screen_quiet': test_screen_quiet,
    'test_screen_focus': test_screen_keyboard_focus,
    'pause_menu': pause_menu,
    'pause_menu_ready': pause_menu_ready,
    'goodbye': goodbye,
    'long_caption': long_caption,
    **play_moments.MOMENTS,
    'pause_over_a_question': pause_over_a_question,
}


# --- The drawing ------------------------------------------------------


def variants(full: bool) -> list[dict]:
    """The settings to draw each moment with."""
    sizes = list(theme.TEXT_SIZES)
    if not full:
        sizes = [sizes[0], theme.DEFAULT_TEXT_SIZE, sizes[-1]]
    return [
        {'font': font, 'text_size': size, 'colour_theme': palette}
        for palette in theme.PALETTES
        for font in theme.FONT_FILES
        for size in sizes
    ]


def draw_moment(moment, settings: dict, size) -> pygame.Surface:
    # A new player for each picture, so one moment (such as the end of
    # a level) never changes where the next one starts.
    os.environ['WIZARDCASTLE_SAVE_DIR'] = tempfile.mkdtemp(
        prefix='wizardcastle-screens-'
    )
    display = Display.offscreen(size)
    app = App(
        display,
        config.load_tuning(),
        config.load_characters(),
        SaveStore(),
        Assets(),
    )
    for name, value in settings.items():
        setattr(app.settings, name, value)
    app.apply_settings()
    # The friend chooses the same ways of saying things every time, so
    # the pictures are the same from one run to the next.
    app.narrator.rng = random.Random(1)
    app.scenes.switch(FoundationsScreen(app))
    moment(app)
    app.run(max_frames=1, realtime=False)
    return display.canvas.surface.copy()


def simulate(surface: pygame.Surface, kind: str) -> pygame.Surface:
    """How a picture looks to a colour-blind child, or in grey."""
    rgb = pygame.surfarray.array3d(surface).astype(np.float64) / 255
    linear = np.where(
        rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4
    )
    if kind == 'greyscale':
        grey = linear @ np.array([0.2126, 0.7152, 0.0722])
        changed = np.repeat(grey[..., None], 3, axis=2)
    else:
        changed = np.clip(linear @ COLOUR_VISION[kind].T, 0, 1)
    srgb = np.where(
        changed <= 0.0031308,
        changed * 12.92,
        1.055 * changed ** (1 / 2.4) - 0.055,
    )
    out = pygame.Surface(surface.get_size())
    pygame.surfarray.blit_array(out, np.round(srgb * 255).astype(np.uint8))
    return out


def contact_sheet(
    pictures: list[tuple[str, pygame.Surface]], columns: int = 3
) -> pygame.Surface:
    width, label = 640, 34
    height = round(width * 1200 / 1920)
    rows = -(-len(pictures) // columns)
    sheet = pygame.Surface(
        (columns * (width + 12) + 12, rows * (height + label + 12) + 12)
    )
    sheet.fill((236, 233, 224))
    font = pygame.font.Font(None, 30)
    for number, (name, picture) in enumerate(pictures):
        x = 12 + (number % columns) * (width + 12)
        y = 12 + (number // columns) * (height + label + 12)
        sheet.blit(
            pygame.transform.smoothscale(picture, (width, height)),
            (x, y + label),
        )
        sheet.blit(font.render(name, True, (30, 30, 30)), (x, y + 6))
    return sheet


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog='python -m tools.screen_check',
        description=__doc__.split('\n\n')[0],
    )
    parser.add_argument(
        '--full', action='store_true', help='draw every text size'
    )
    parser.add_argument(
        '--retina',
        action='store_true',
        help="draw at this Mac's full resolution (3456 by 2234)",
    )
    parser.add_argument(
        '--out', type=Path, default=OUT_DIR, help='where to save'
    )
    parser.add_argument(
        '--only',
        nargs='+',
        choices=sorted(MOMENTS),
        metavar='MOMENT',
        help='draw only these moments',
    )
    arguments = parser.parse_args(argv)

    pygame.init()
    size = SIZES['retina' if arguments.retina else 'standard']
    saved = []
    overview = []
    chosen = arguments.only or list(MOMENTS)
    for moment_name in chosen:
        moment = MOMENTS[moment_name]
        folder = arguments.out / moment_name
        folder.mkdir(parents=True, exist_ok=True)
        pictures = []
        for settings in variants(arguments.full):
            label = ', '.join(
                settings[key] for key in ('font', 'text_size', 'colour_theme')
            )
            picture = draw_moment(moment, settings, size)
            path = folder / (label.replace(', ', '_') + '.png')
            pygame.image.save(picture, path)
            pictures.append((label, picture))
            if (
                settings['font'] == theme.DEFAULT_FONT
                and settings['text_size'] == theme.DEFAULT_TEXT_SIZE
            ):
                if settings['colour_theme'] == theme.DEFAULT_PALETTE:
                    overview.append((moment_name, picture))
                for kind in (*COLOUR_VISION, 'greyscale'):
                    seen = simulate(picture, kind)
                    pygame.image.save(
                        seen, folder / f'{kind}_{settings["colour_theme"]}.png'
                    )
                    pictures.append(
                        (f'{kind}, {settings["colour_theme"]}', seen)
                    )
        sheet = folder / 'contact_sheet.png'
        pygame.image.save(contact_sheet(pictures), sheet)
        saved.append(sheet)
        text.FONTS.clear()
    if len(overview) > 1:
        sheet = arguments.out / 'overview.png'
        pygame.image.save(contact_sheet(overview, columns=4), sheet)
        saved.append(sheet)
    for sheet in saved:
        print(f'Saved {sheet}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
