"""Where everything goes on the round screen (Stage 4, Query 1).

Both rounds share one screen shape, so nothing moves between them:

- **on the left,** a panel with the fact. At the top, the fact with its
  answer, to copy, when it shows. Below it, the question, with the box
  for the typed answer. Below that, the picture of sparks;
- **in the middle,** the Help button and the number pad, or Help's three
  choices in place of the number keys;
- **on the right,** the castle with its shield, and the wand's row of
  sparks beneath it;
- **along the top,** the speaker, the strip of steps, pause, and
  settings, as on every screen;
- **in the bottom left corner,** the friend and its caption. Everything
  else stays above the room the caption needs, at every text size, so
  the caption never hides anything.

The child's eyes move left to right: the question, then the pad, then
the reward.
"""

from dataclasses import dataclass

import pygame

from wizardcastle import text, theme as theme_tokens
from wizardcastle.canvas import CANVAS_HEIGHT, CANVAS_WIDTH
from wizardcastle.theme import Theme
from wizardcastle.ui import fact as facts, layout
from wizardcastle.ui.number_pad import KEYS, key_rects

SIDE = 40  # from the edge of the screen to the panel and the castle
COLUMN_GAP = 40  # between the panel, the pad, and the castle
CONTENT_TOP = 150  # below the corner buttons and the strip of steps
PANEL_WIDTH = 860
CAPTION_LINES = 3  # the most lines a caption on these screens needs
# A fact is never taller than this share of the panel, so the picture
# below it has room for 12 rows.
FACT_SHARE = 0.125
# The answer's box is this many times the fact's size, so even the tall
# question mark in OpenDyslexic fits inside it.
BOX_HEIGHT = 1.4
# The widest fact, with the widest answer, which every fact must fit.
WIDEST_FACT = facts.question_parts(12, 12)
WIDEST_ANSWER = '144'


@dataclass(frozen=True)
class RoundLayout:
    content: pygame.FRect  # the space above the caption's corner
    panel: pygame.FRect
    model_line: pygame.FRect  # the fact with its answer, to copy
    question_line: pygame.FRect  # the question and the answer box
    picture_area: pygame.FRect
    fact_px: float  # the size the fact is written at
    answer_box: tuple[float, float]  # its width and height
    help_button: pygame.FRect
    keys: dict[str, pygame.FRect]
    choices: tuple[pygame.FRect, ...]  # Help's three choices
    castle_zone: pygame.FRect
    castle: pygame.FRect
    shield: pygame.FRect  # the shield at its full size
    wand_row: pygame.FRect


def caption_room(theme: Theme) -> float:
    """The height kept free at the bottom for the caption: its friend,
    and up to three lines of words."""
    lines = CAPTION_LINES * theme.text_px('body') * theme_tokens.LINE_SPACING
    bubble = lines + 2 * theme.spacing('m')
    return max(bubble, layout.CAPTION_FRIEND_SIZE)


def content_rect(theme: Theme) -> pygame.FRect:
    bottom = (
        CANVAS_HEIGHT
        - layout.MARGIN
        - caption_room(theme)
        - theme.spacing('m')
    )
    return pygame.FRect(
        SIDE, CONTENT_TOP, CANVAS_WIDTH - 2 * SIDE, bottom - CONTENT_TOP
    )


def fact_size(theme: Theme, width: float, height: float) -> float:
    """The size the fact is written at: large, but never so large that
    the widest fact and answer don't fit ``width``, or leave too little
    of ``height`` for the picture. Every fact uses the same size, so
    1 × 1 never looks bigger than 12 × 12."""
    largest = min(
        theme.text_px('fact'),
        theme.size('fact_largest'),
        height * FACT_SHARE,
    )
    trial = 100.0
    needed = (
        facts.measure_fact(theme, WIDEST_FACT, trial)
        + theme.spacing('m')
        + answer_box_size(theme, trial)[0]
    )
    return min(largest, trial * width / needed)


def answer_box_size(theme: Theme, fact_px: float) -> tuple[float, float]:
    """The box for the answer: room for three digits."""
    digits = text.measure(theme, WIDEST_ANSWER, bold=True, px=fact_px)[0]
    return digits + 2 * theme.spacing('m'), fact_px * BOX_HEIGHT


def round_layout(theme: Theme) -> RoundLayout:
    content = content_rect(theme)
    padding = theme.spacing('m')

    # The panel on the left.
    panel = pygame.FRect(content.x, content.y, PANEL_WIDTH, content.height)
    inner = panel.inflate(-2 * padding, -2 * padding)
    fact_px = fact_size(theme, inner.width, panel.height)
    box = answer_box_size(theme, fact_px)
    line_height = box[1]
    model_line = pygame.FRect(inner.x, inner.y, inner.width, line_height)
    question_line = pygame.FRect(
        inner.x,
        model_line.bottom + theme.spacing('m'),
        inner.width,
        line_height,
    )
    picture_top = question_line.bottom + theme.spacing('m')
    picture_area = pygame.FRect(
        inner.x, picture_top, inner.width, inner.bottom - picture_top
    )

    # The pad in the middle, with Help above it, as big as a key. The
    # keys shrink a little only if the text is so big that the caption
    # needs more room.
    gap = theme.size('pad_gap')
    key = min(
        theme.size('pad_key'),
        (content.height - theme.spacing('m') - 3 * gap) / 5,
    )
    pad_width = 3 * key + 2 * gap
    pad_left = panel.right + COLUMN_GAP
    help_button = pygame.FRect(pad_left, content.y, pad_width, key)
    keys_area = pygame.FRect(
        pad_left,
        help_button.bottom + theme.spacing('m'),
        pad_width,
        4 * key + 3 * gap,
    )
    keys = key_rects(keys_area, key, gap)
    # Help's three choices take the place of the top three rows of keys.
    choices = tuple(
        pygame.FRect(pad_left, keys[row[0]].y, pad_width, key)
        for row in KEYS[:3]
    )

    # The castle on the right, with the wand's sparks beneath it.
    zone_left = pad_left + pad_width + COLUMN_GAP
    castle_zone = pygame.FRect(
        zone_left, content.y, content.right - zone_left, content.height
    )
    spark = theme.size('wand_spark')
    wand_height = spark + 2 * theme.spacing('s')
    wand_row = pygame.FRect(
        castle_zone.x,
        castle_zone.bottom - wand_height,
        castle_zone.width,
        wand_height,
    )
    size = theme.size('castle')
    castle = pygame.FRect(0, 0, size, size)
    castle.midbottom = (
        castle_zone.centerx,
        wand_row.top - theme.spacing('l'),
    )
    shield = pygame.FRect(0, 0, castle_zone.width * 0.98, size * 1.22)
    shield.midbottom = (castle.centerx, castle.bottom + theme.spacing('s'))
    return RoundLayout(
        content,
        panel,
        model_line,
        question_line,
        picture_area,
        fact_px,
        box,
        help_button,
        keys,
        choices,
        castle_zone,
        castle,
        shield,
        wand_row,
    )


_CACHE = {}


def for_theme(theme: Theme) -> RoundLayout:
    """The layout for a theme, worked out once."""
    if theme not in _CACHE:
        _CACHE[theme] = round_layout(theme)
    return _CACHE[theme]
