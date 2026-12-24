"""A fact, written the one way: ``6 × 7 = 42`` (quantity-visuals).

The real multiplication sign is used, never the letter x. The parts of a
fact are spaced like a sum, closer than the wide word spacing used for
reading sentences, so ``6 × 7 =`` reads as one thing.
"""

from wizardcastle import text
from wizardcastle.canvas import Canvas
from wizardcastle.theme import Theme

TIMES = '×'
EQUALS = '='
# The gap between the parts of a fact, as a share of the text size.
PART_GAP = 0.3


def question_parts(first: int, second: int) -> list[str]:
    """``6 × 7 =``, in parts."""
    return [str(first), TIMES, str(second), EQUALS]


def measure_fact(
    theme: Theme, parts: list[str], px: float, canvas: Canvas | None = None
) -> float:
    """How wide the parts are, with their gaps, in logical units."""
    widths = [
        (
            text.measure_text(canvas, theme, part, bold=True, px=px)
            if canvas is not None
            else text.measure(theme, part, bold=True, px=px)
        )[0]
        for part in parts
    ]
    return sum(widths) + PART_GAP * px * (len(parts) - 1)


def draw_fact(
    canvas: Canvas,
    theme: Theme,
    parts: list[str],
    position,
    px: float,
    colour: str = 'text',
) -> float:
    """Draw the parts left to right, with ``position`` at the middle of
    their left edge. Returns where they end, in logical units."""
    x, y = position
    for number, part in enumerate(parts):
        if number:
            x += PART_GAP * px
        text.draw_text(
            canvas,
            theme,
            part,
            (x, y),
            colour=colour,
            bold=True,
            anchor='midleft',
            px=px,
        )
        x += text.measure_text(canvas, theme, part, bold=True, px=px)[0]
    return x
