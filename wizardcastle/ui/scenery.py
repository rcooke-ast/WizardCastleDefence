"""The scenery the play screens share.

The field, the strip of steps, the castle with its shield, and the
wand's row of sparks.

The shield grows over the castle as shield spells are finished, and the
wand's empty sparks fill one by one as wand questions are answered
(gameplay.md). The wand's row shows progress, not a quantity, so it is
kept clearly apart from any fact's picture, in size and in place (the
quantity-visuals skill).
"""

import math

import pygame

from wizardcastle.canvas import CANVAS_WIDTH, Canvas
from wizardcastle.theme import Theme
from wizardcastle.ui import layout

SHIELD = 'effects/shield'
SPARK = 'effects/spark'  # gold: the wand's sparks
SHIELD_SPARK = 'effects/spark_shield'  # blue: a spark for the shield
EMPTY_SPARK = 'effects/spark_empty'
# How far up the shield's edge a flying spark meets it, in degrees from
# the ground (RJC, Stage 4, Prompt 6).
LANDING_ANGLE = 45
WAND = 'icons/icon_step_wand'
CASTLE = 'scene/castle'
SPOT = 'scene/spot'
# The child's own wizard, until the wizard designer comes (Stage 8):
# the template every wizard is built from.
GATE_WIZARD = 'wizard_parts/wizard_base'
# The steps in the strip, by number.
SHIELD_STEP = 0
WAND_STEP = 1
PLACE_STEP = 2
BATTLE_STEP = 3


def picture(
    canvas: Canvas,
    assets,
    name,
    position,
    width,
    height=None,
    anchor='topleft',
):
    image = assets.image(
        name, canvas.px(width), canvas.px(height) if height else None
    )
    return canvas.blit(image, position, anchor)


def draw_field(canvas: Canvas, theme: Theme, assets) -> None:
    """The field, with its strip of plain sky above."""
    canvas.draw_rect(
        theme.colour('sky'), (0, 0, CANVAS_WIDTH, layout.SKY_STRIP)
    )
    picture(
        canvas,
        assets,
        'scene/field',
        layout.FIELD.topleft,
        layout.FIELD.width,
    )


def draw_steps(canvas: Canvas, theme: Theme, assets, current: int) -> None:
    """The strip of four steps, with the current step lit."""
    for number, step in enumerate(layout.STEPS):
        rect = layout.step_rect(number)
        if number == current:
            canvas.draw_circle(
                theme.colour('highlight'), rect.center, rect.width * 0.62
            )
        picture(
            canvas,
            assets,
            f'icons/icon_step_{step}',
            rect.center,
            rect.width,
            anchor='center',
        )


def shield_rect(
    smallest: pygame.FRect, full: pygame.FRect, level: float
) -> pygame.FRect:
    """The shield at ``level`` (0 to 1): from its smallest, which still
    covers the castle and the wizards, to fully charged. It grows from
    the castle's side, out towards the forest and the sky."""
    level = max(0.0, min(1.0, level))
    width = smallest.width + (full.width - smallest.width) * level
    height = smallest.height + (full.height - smallest.height) * level
    rect = pygame.FRect(0, 0, width, height)
    rect.midbottom = full.midbottom
    return rect


class _Scaled:
    """The shield picture at the size it is drawn now.

    The picture is drawn once at full size, and shrunk from that, so a
    growing shield never draws the picture again each frame. The latest
    size is kept, so a shield that isn't growing costs nothing.
    """

    def __init__(self):
        self.key = None
        self.image = None

    def get(self, full_image: pygame.Surface, size) -> pygame.Surface:
        if size == full_image.get_size():
            return full_image
        key = (full_image, size)
        if key != self.key:
            self.key = key
            self.image = pygame.transform.smoothscale(full_image, size)
        return self.image


_SCALED = _Scaled()


def draw_castle(
    canvas: Canvas, theme: Theme, assets, lay, shield_level: float
) -> None:
    """The stone spots, the castle, the shield at ``shield_level`` over
    them, and the child's wizard at the gate. The wizard is drawn in
    front of the shield, so it stays bright (gameplay.md, "The
    battle")."""
    castle = lay.castle
    picture(
        canvas,
        assets,
        CASTLE,
        castle.midbottom,
        castle.width,
        castle.height,
        anchor='midbottom',
    )
    for spot in lay.spots:  # on the ground in front of the castle
        picture(canvas, assets, SPOT, spot.topleft, spot.width, spot.height)
    full = lay.shield_full
    rect = shield_rect(lay.shield_smallest, full, shield_level)
    full_image = assets.image(
        SHIELD, canvas.px(full.width), canvas.px(full.height)
    )
    image = _SCALED.get(
        full_image, (canvas.px(rect.width), canvas.px(rect.height))
    )
    canvas.blit(image, rect.topleft)
    wizard = lay.gate_wizard
    picture(
        canvas,
        assets,
        GATE_WIZARD,
        wizard.midbottom,
        wizard.width,
        wizard.height,
        anchor='midbottom',
    )


def shield_landing(shield: pygame.FRect) -> tuple[float, float]:
    """Where a spark flying from the answer meets the shield: on its
    edge, halfway up, on the side that faces the number pad.

    The shield is a dome over the castle, standing on the ground, so
    this is a point on the half ellipse inside its rectangle. It is just
    inside the shield picture, which is fuller than the half ellipse.
    """
    across = math.cos(math.radians(LANDING_ANGLE))
    up = math.sin(math.radians(LANDING_ANGLE))
    return (
        shield.centerx - shield.width / 2 * across,
        shield.bottom - shield.height * up,
    )


def wand_sparks(
    theme: Theme, row: pygame.FRect, total: int
) -> tuple[float, list[tuple[float, float]]]:
    """The size of each spark in the wand's row, and where each one's
    centre is, from the first to fill to the last."""
    spark = theme.size('wand_spark')
    gap = theme.spacing('xs')
    wand_size = row.height - 2 * gap
    left = row.x + theme.spacing('s')
    start = left + wand_size + theme.spacing('s')
    room = row.right - theme.spacing('s') - start
    step = min(spark + gap, room / max(total, 1))
    size = min(spark, step - gap)
    centres = [
        (start + number * step + size / 2, row.centery)
        for number in range(total)
    ]
    return size, centres


def draw_wand(
    canvas: Canvas,
    theme: Theme,
    assets,
    row: pygame.FRect,
    filled: float,
    total: int,
) -> None:
    """The wand's row of sparks: ``filled`` of ``total`` are full. A
    spark part of the way to full is filling, and shows faintly."""
    radius = theme.size('corner_radius')
    canvas.draw_rect(theme.colour('panel'), row, radius=radius)
    canvas.draw_rect(
        theme.colour('outline'),
        row,
        width=theme.size('outline'),
        radius=radius,
    )
    wand_size = row.height - 2 * theme.spacing('xs')
    picture(
        canvas,
        assets,
        WAND,
        (row.x + theme.spacing('s'), row.centery),
        wand_size,
        anchor='midleft',
    )
    size, centres = wand_sparks(theme, row, total)
    empty = assets.image(EMPTY_SPARK, canvas.px(size), canvas.px(size))
    full = assets.image(SPARK, canvas.px(size), canvas.px(size))
    for number, centre in enumerate(centres):
        canvas.blit(empty, centre, anchor='center')
        share = max(0.0, min(1.0, filled - number))
        if share >= 1:
            canvas.blit(full, centre, anchor='center')
        elif share > 0:
            filling = full.copy()
            filling.set_alpha(round(255 * share))
            canvas.blit(filling, centre, anchor='center')
