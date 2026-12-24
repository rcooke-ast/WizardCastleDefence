"""The scenery the play screens share.

The field, the strip of steps, the castle with its shield, and the
wand's row of sparks.

The shield grows over the castle as shield spells are finished, and the
wand's empty sparks fill one by one as wand questions are answered
(gameplay.md). The wand's row shows progress, not a quantity, so it is
kept clearly apart from any fact's picture, in size and in place (the
quantity-visuals skill).
"""

import pygame

from wizardcastle.canvas import CANVAS_WIDTH, Canvas
from wizardcastle.theme import Theme
from wizardcastle.ui import layout

SHIELD = 'effects/shield'
SPARK = 'effects/spark'
EMPTY_SPARK = 'effects/spark_empty'
WAND = 'icons/icon_step_wand'
CASTLE = 'scene/castle'
# The shield starts this big, as a share of its full size, and grows to
# full size as the round's spells are finished.
SMALLEST_SHIELD = 0.4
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


def shield_rect(full: pygame.FRect, level: float) -> pygame.FRect | None:
    """The shield at ``level`` (0 to 1) of the way to full: none at 0,
    then growing from SMALLEST_SHIELD of its size, from the ground up,
    so it always sits over the castle."""
    if level <= 0:
        return None
    share = SMALLEST_SHIELD + (1 - SMALLEST_SHIELD) * min(1.0, level)
    rect = pygame.FRect(0, 0, full.width * share, full.height * share)
    rect.midbottom = full.midbottom
    return rect


def draw_castle(
    canvas: Canvas,
    theme: Theme,
    assets,
    castle: pygame.FRect,
    full_shield: pygame.FRect,
    shield_level: float,
) -> None:
    """The castle, with the shield over it at ``shield_level``."""
    picture(
        canvas,
        assets,
        CASTLE,
        castle.midbottom,
        castle.width,
        castle.height,
        anchor='midbottom',
    )
    rect = shield_rect(full_shield, shield_level)
    if rect is not None:
        picture(
            canvas,
            assets,
            SHIELD,
            rect.topleft,
            rect.width,
            rect.height,
        )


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
    spark = theme.size('wand_spark')
    gap = theme.spacing('xs')
    wand_size = row.height - 2 * gap
    left = row.x + theme.spacing('s')
    picture(
        canvas,
        assets,
        WAND,
        (left, row.centery),
        wand_size,
        anchor='midleft',
    )
    start = left + wand_size + theme.spacing('s')
    room = row.right - theme.spacing('s') - start
    step = min(spark + gap, room / max(total, 1))
    size = min(spark, step - gap)
    empty = assets.image(EMPTY_SPARK, canvas.px(size), canvas.px(size))
    full = assets.image(SPARK, canvas.px(size), canvas.px(size))
    for number in range(total):
        centre = (start + number * step + size / 2, row.centery)
        canvas.blit(empty, centre, anchor='center')
        share = max(0.0, min(1.0, filled - number))
        if share >= 1:
            canvas.blit(full, centre, anchor='center')
        elif share > 0:
            filling = full.copy()
            filling.set_alpha(round(255 * share))
            canvas.blit(filling, centre, anchor='center')
