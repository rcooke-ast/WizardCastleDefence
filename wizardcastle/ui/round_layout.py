"""Where everything goes on the round screen (Stage 4, Query 1).

Both rounds share one screen shape, so nothing moves between them:

- **on the left,** a panel with the fact. At the top, the fact with its
  answer, to copy, when it shows. Below it, the question, with the box
  for the typed answer. Below that, the picture of sparks;
- **in the middle,** the Help button and the number pad, or Help's three
  choices in place of the number keys;
- **on the right,** the castle, with the child's wizard at the gate and
  the stone spots where the other wizards stand, all under the shield,
  and the wand's row of sparks beneath. At its smallest, the shield
  covers them all, and it grows bigger as it charges, towards the forest
  and the sky, as in the battle (RJC, Stage 4, Prompt 3);
- **along the top,** the speaker, the strip of steps, pause, and
  settings, as on every screen;
- **in the bottom left corner,** the friend and its caption. Everything
  else stays above the room the caption needs, at every text size, so
  the caption never hides anything.

The child's eyes move left to right: the question, then the pad, then
the reward.
"""

import math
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
PANEL_WIDTH = 780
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
    gate_wizard: pygame.FRect  # the child's own wizard, at the gate
    spots: tuple[pygame.FRect, ...]  # where the other wizards stand
    shield_smallest: pygame.FRect  # covering the castle and wizards
    shield_full: pygame.FRect  # fully charged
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
    # The castle, with the child's wizard at its gate, and the stone
    # spots just in front of it, towards the forest, close together, so
    # the shield has room to grow (as in the battle).
    ground = wand_row.top - theme.spacing('l')  # where the wizards stand
    size = theme.size('castle')
    castle = pygame.FRect(0, 0, size, size)
    castle.bottomright = (castle_zone.right, ground - theme.spacing('m'))
    wizard_size = theme.size('gate_wizard')
    gate_wizard = pygame.FRect(0, 0, wizard_size, wizard_size)
    gate_wizard.midbottom = (
        castle.centerx - size * 0.05,
        ground + theme.spacing('s'),
    )
    spot_width = theme.size('spot')
    spots = []
    for back, height in ((1.05, -theme.spacing('s')), (0.15, 0)):
        spot = pygame.FRect(0, 0, spot_width, spot_width / 2)
        spot.midbottom = (
            castle.x - spot_width * back,
            ground + height + theme.spacing('xs'),
        )
        spots.append(spot)
    smallest, full = shield_rects(
        castle_zone,
        ground + theme.spacing('m'),
        castle,
        gate_wizard,
        spots,
        theme.spacing('m'),
    )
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
        gate_wizard,
        tuple(spots),
        smallest,
        full,
        wand_row,
    )


def dome(centre_x: float, bottom: float, half_width: float, height: float):
    """The rectangle of a shield dome standing on ``bottom``."""
    return pygame.FRect(
        centre_x - half_width, bottom - height, 2 * half_width, height
    )


def dome_height(
    points, centre_x: float, bottom: float, half_width: float
) -> float:
    """How tall a dome must be to hold every point. A half ellipse fits
    inside the shield picture, which is fuller near the ground, so a
    point inside the half ellipse is under the shield."""
    needed = 0.0
    for x, y in points:
        across = abs(x - centre_x) / half_width
        needed = max(needed, (bottom - y) / math.sqrt(1 - across**2))
    return needed


def shield_rects(zone, bottom, castle, wizard, spots, margin):
    """The shield at its smallest and fully charged.

    Like the battle's shield (`assets/art_prompts/scene/
    check_shield_layout.png`), the dome is centred just past the
    castle's far side, so it reaches out towards the forest. At its
    smallest it holds the castle, the child's wizard, and the stone
    spots, with room to spare; fully charged, it fills the corner.
    """
    centre = zone.right + margin
    things = [castle, wizard, *spots]
    leftmost = min(thing.left for thing in things) - margin
    # A margin past the leftmost corner, so it is well inside.
    smallest_width = centre - leftmost + 2 * margin
    corners = [
        (x, thing.top - margin)
        for thing in things
        for x in (thing.left - margin, thing.right + margin)
    ]
    smallest_height = dome_height(corners, centre, bottom, smallest_width)
    # Fully charged, it keeps a gap from the number pad.
    full_width = max(centre - zone.left - margin, smallest_width)
    full_height = max(bottom - zone.top, smallest_height)
    return (
        dome(centre, bottom, smallest_width, smallest_height),
        dome(centre, bottom, full_width, full_height),
    )


_CACHE = {}


def for_theme(theme: Theme) -> RoundLayout:
    """The layout for a theme, worked out once."""
    if theme not in _CACHE:
        _CACHE[theme] = round_layout(theme)
    return _CACHE[theme]
