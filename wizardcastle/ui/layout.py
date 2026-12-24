"""Where things sit on every screen, on the 1920 by 1200 canvas.

The speaker button is in the top left corner, where reading starts, and
pause and settings are in the top right. The strip of four steps is in
the top centre (Stage 1, Query 3). They never move, so a child always
knows where to find them. The caption, the friend's words in a speech
bubble, is in the bottom left corner (Stage 3, Query 2).
"""

import pygame

from wizardcastle import theme
from wizardcastle.canvas import CANVAS_HEIGHT, CANVAS_WIDTH

MARGIN = theme.SIZES['margin']
CORNER = theme.SIZES['corner_button']

SPEAKER_BUTTON = pygame.FRect(MARGIN, MARGIN, CORNER, CORNER)
# A click anywhere in the top left corner presses the speaker button,
# right up to the edges of the screen, so the mouse can hardly miss it
# (Stage 3, Query 2). It reaches past the canvas, to cover the gaps at
# the screen's edges on screens of another shape.
_REACH = 500
SPEAKER_HIT_AREA = pygame.FRect(
    -_REACH,
    -_REACH,
    _REACH + 2 * MARGIN + CORNER,
    _REACH + 2 * MARGIN + CORNER,
)
SETTINGS_BUTTON = pygame.FRect(
    CANVAS_WIDTH - MARGIN - CORNER, MARGIN, CORNER, CORNER
)
PAUSE_BUTTON = pygame.FRect(
    SETTINGS_BUTTON.x - MARGIN - CORNER, MARGIN, CORNER, CORNER
)

STEPS = ('shield', 'wand', 'hat', 'castle')
STEP_ICON = theme.SIZES['step_icon']
STEP_GAP = theme.SIZES['step_gap']
_STRIP_WIDTH = len(STEPS) * STEP_ICON + (len(STEPS) - 1) * STEP_GAP
STEP_STRIP = pygame.FRect(
    (CANVAS_WIDTH - _STRIP_WIDTH) / 2,
    MARGIN + (CORNER - STEP_ICON) / 2,
    _STRIP_WIDTH,
    STEP_ICON,
)

# The field and map pictures are 16:9. The game adds a strip of plain
# sky above them to fill the 16:10 screen (gameplay.md, "Wizard
# pictures, built from parts").
SKY_STRIP = theme.SIZES['sky_strip']
FIELD = pygame.FRect(0, SKY_STRIP, CANVAS_WIDTH, CANVAS_HEIGHT - SKY_STRIP)

CAPTION_FRIEND_SIZE = theme.SIZES['caption_friend']
CAPTION_FRIEND = pygame.FRect(
    MARGIN,
    CANVAS_HEIGHT - MARGIN - CAPTION_FRIEND_SIZE,
    CAPTION_FRIEND_SIZE,
    CAPTION_FRIEND_SIZE,
)
# The caption's words are as wide as 36 times the text size, up to this
# width, so bigger text wraps onto fewer lines.
CAPTION_WIDEST = theme.SIZES['caption_width']


def step_rect(number: int) -> pygame.FRect:
    """Where step ``number`` (0 to 3) sits in the strip of steps."""
    return pygame.FRect(
        STEP_STRIP.x + number * (STEP_ICON + STEP_GAP),
        STEP_STRIP.y,
        STEP_ICON,
        STEP_ICON,
    )
