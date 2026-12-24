"""The one picture of a fact: rows of sparks (quantity-visuals).

``a × b`` is drawn as a rows of b sparks, so 6 × 7 is six rows of
seven, and 7 × 6 is seven rows of six. Every spark is the same picture,
the same size, in a straight grid. A slightly wider gap after every
fifth spark, and after every fifth row, shows groups of five without
counting. Groups are marked with space only, never with colour.

Each row has room on its right for its running total, which the
explanation in Help writes beside the row as the friend counts it.

``layout_sparks`` works out where everything goes, as plain logic that
tests can check without a window, and ``draw_sparks`` draws it. Every
screen uses these two, so the picture can never drift.
"""

from dataclasses import dataclass

import pygame

from wizardcastle import text
from wizardcastle.canvas import Canvas
from wizardcastle.theme import Theme

SPARK = 'effects/spark'
GROUP = 5  # a wider gap after every fifth spark and row
# Gaps, as a share of a spark's size: between sparks, the extra gap
# after each group of five, and between a row and its running total.
GAP = 0.2
GROUP_GAP = 0.6
TOTAL_GAP = 0.7
# A spark is never bigger than LARGEST, so small facts don't look
# enormous, and never smaller than SMALLEST, so it is easy to see
# (logical units on the 1920 by 1200 canvas).
LARGEST = 64
SMALLEST = 22
# How faint a row is before the counting reaches it (0 to 255).
UNLIT_ALPHA = 80
# How much a row grows for a moment as it lights, when motion is on.
POP = 0.15


@dataclass(frozen=True)
class SparkLayout:
    """Where every spark and running total of one fact goes."""

    rows: int
    columns: int
    size: float  # each spark's width and height
    sparks: tuple[tuple[pygame.FRect, ...], ...]  # by row, left to right
    totals: tuple[int, ...]  # each row's running total
    total_places: tuple[tuple[float, float], ...]  # each total's mid-left
    rect: pygame.FRect  # the sparks alone
    full_rect: pygame.FRect  # the sparks and the room for totals

    @property
    def pitch(self) -> float:
        """The distance from one row to the next, inside a group."""
        return self.size * (1 + GAP)


def groups_between(count: int) -> int:
    """How many wider gaps a line of ``count`` sparks has inside it:
    after the 5th and the 10th, but never after the last."""
    return max(0, (count - 1) // GROUP)


def length_in_sparks(count: int) -> float:
    """How long a line of ``count`` sparks is, in spark sizes."""
    if count <= 0:
        return 0.0
    return count + (count - 1) * GAP + groups_between(count) * GROUP_GAP


def offsets(count: int, size: float) -> list[float]:
    """Where each spark in a line starts, from the line's start."""
    places = []
    position = 0.0
    for number in range(count):
        if number:
            position += size * (1 + GAP)
            if number % GROUP == 0:
                position += size * GROUP_GAP
        places.append(position)
    return places


def running_totals(rows: int, columns: int) -> list[int]:
    """The total after each row: 7, 14, 21, ... for 6 × 7."""
    return [columns * row for row in range(1, rows + 1)]


def spark_size(
    rows: int,
    columns: int,
    width: float,
    height: float,
    totals_width: float,
    largest: float = LARGEST,
) -> float:
    """The biggest spark size at which the picture fits the space,
    with room for the totals, and no bigger than ``largest``."""
    across = length_in_sparks(columns) + TOTAL_GAP
    down = length_in_sparks(rows)
    return min(largest, (width - totals_width) / across, height / down)


def layout_sparks(
    rows: int,
    columns: int,
    area,
    totals_width: float,
    largest: float = LARGEST,
) -> SparkLayout:
    """Lay out ``rows`` rows of ``columns`` sparks in ``area``.

    The picture sits at the top left of the area, so it starts where
    reading starts, with the totals in a straight column on the right.
    ``totals_width`` is the room kept for the widest total.
    """
    area = pygame.FRect(area)
    size = spark_size(
        rows, columns, area.width, area.height, totals_width, largest
    )
    across = offsets(columns, size)
    down = offsets(rows, size)
    sparks = tuple(
        tuple(pygame.FRect(area.x + x, area.y + y, size, size) for x in across)
        for y in down
    )
    width = length_in_sparks(columns) * size
    height = length_in_sparks(rows) * size
    rect = pygame.FRect(area.x, area.y, width, height)
    totals_x = rect.right + TOTAL_GAP * size
    places = tuple((totals_x, area.y + y + size / 2) for y in down)
    full = pygame.FRect(
        area.x, area.y, totals_x + totals_width - area.x, height
    )
    return SparkLayout(
        rows,
        columns,
        size,
        sparks,
        tuple(running_totals(rows, columns)),
        places,
        rect,
        full,
    )


def totals_width(theme: Theme) -> float:
    """The room kept for the widest running total, 144."""
    return text.measure(theme, '144', role='body', bold=True)[0]


def totals_text_px(theme: Theme, layout: SparkLayout) -> float:
    """The size of the running totals: the body text size, but never
    taller than a row, so the totals never touch."""
    return min(theme.text_px('body'), layout.pitch * 1.1)


class _Faded:
    """Faint copies of a spark picture, made once."""

    def __init__(self):
        self._copies = {}

    def get(self, image: pygame.Surface, alpha: int) -> pygame.Surface:
        key = (image, alpha)
        if key not in self._copies:
            if len(self._copies) > 32:
                self._copies.clear()
            faded = image.copy()
            faded.set_alpha(alpha)
            self._copies[key] = faded
        return self._copies[key]


_FADED = _Faded()


def draw_sparks(
    canvas: Canvas,
    theme: Theme,
    assets,
    layout: SparkLayout,
    lit_rows: int | None = None,
    pop_row: int | None = None,
    pop: float = 0.0,
) -> None:
    """Draw the picture.

    With ``lit_rows`` None, every spark is bright and there are no
    totals (Help's picture). Otherwise the first ``lit_rows`` rows are
    bright with their running totals beside them, and the rest are
    faint, waiting to be counted (Help's explanation). ``pop`` (0 to 1)
    makes ``pop_row`` a little bigger for a moment as it lights; with
    reduce motion on, the screen leaves it at 0, so rows only brighten.
    """
    image = assets.image(SPARK, canvas.px(layout.size), canvas.px(layout.size))
    faint = _FADED.get(image, UNLIT_ALPHA)
    for number, row in enumerate(layout.sparks):
        bright = lit_rows is None or number < lit_rows
        picture = image if bright else faint
        if bright and number == pop_row and pop > 0:
            grown = layout.size * (1 + POP * pop)
            picture = assets.image(SPARK, canvas.px(grown), canvas.px(grown))
        for rect in row:
            canvas.blit(picture, rect.center, anchor='center')
    if lit_rows is None:
        return
    size = totals_text_px(theme, layout)
    for number in range(min(lit_rows, layout.rows)):
        text.draw_text(
            canvas,
            theme,
            str(layout.totals[number]),
            layout.total_places[number],
            bold=True,
            anchor='midleft',
            px=size,
        )
