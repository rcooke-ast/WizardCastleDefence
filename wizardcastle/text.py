"""The one text helper. Every word in the game is drawn through it.

pygame has no letter spacing, so text is drawn one letter at a time,
with:
- a gap between letters of about 35% of the average letter width, and
  between words of at least 3.5 times that (British Dyslexia Association
  style guide), topping up each font's own spacing rather than adding to
  it;
- line spacing of about 1.5, left-aligned, never justified;
- wrapping to a width, and lines no longer than about 65 characters.

Emphasis uses bold or size, never italics or capitals, so this helper
has no italics. Text is drawn at the canvas's real pixel size, so it
stays sharp on the Retina screen.
"""

from dataclasses import dataclass

import pygame

from wizardcastle import theme as theme_tokens
from wizardcastle.canvas import Canvas
from wizardcastle.theme import Theme

LOWERCASE = 'abcdefghijklmnopqrstuvwxyz'


class Fonts:
    """Loaded fonts and drawn letters, each made only once."""

    def __init__(self):
        # The caches use the font itself as the key, which keeps it
        # alive. (A font's id could be reused by a new font once it is
        # gone.)
        self._fonts = {}
        self._glyphs = {}
        self._spacing = {}

    def clear(self) -> None:
        """Forget every font (pygame's fonts close when pygame does)."""
        self._fonts.clear()
        self._glyphs.clear()
        self._spacing.clear()

    def font(self, path, pixel_size: int) -> pygame.font.Font:
        key = (str(path), pixel_size)
        if key not in self._fonts:
            self._fonts[key] = pygame.font.Font(path, pixel_size)
        return self._fonts[key]

    def glyph(
        self, font: pygame.font.Font, character: str, colour
    ) -> pygame.Surface:
        key = (font, character, tuple(colour))
        if key not in self._glyphs:
            self._glyphs[key] = font.render(character, True, colour)
        return self._glyphs[key]

    def advance(self, font: pygame.font.Font, character: str) -> int:
        metrics = font.metrics(character)[0]
        return metrics[4] if metrics else font.size(character)[0]

    def spacing(self, font: pygame.font.Font) -> tuple[float, float]:
        """Letter and word spacing for a font, in pixels.

        The British Dyslexia Association asks for a gap between letters
        of about 35% of the average letter width, and a gap between
        words of at least 3.5 times that. Every font already leaves some
        gap of its own (Andika about 17% of a letter, OpenDyslexic about
        58%), so the spacing only tops it up: OpenDyslexic, which is
        already spaced out, gets nothing added.
        """
        if font not in self._spacing:
            metrics = [font.metrics(c)[0] for c in LOWERCASE]
            ink = sum(m[1] - m[0] for m in metrics) / len(metrics)
            built_in = sum(m[4] for m in metrics) / len(metrics) - ink
            letter = max(0.0, theme_tokens.LETTER_SPACING * ink - built_in)
            # Across a space, the gap is the font's own gap plus the
            # word spacing.
            word_gap = theme_tokens.WORD_SPACING * (built_in + letter)
            word = max(self.advance(font, ' '), word_gap - built_in)
            self._spacing[font] = (letter, word)
        return self._spacing[font]


FONTS = Fonts()


@dataclass
class TextBlock:
    """Wrapped text ready to draw: its lines and its size, in pixels."""

    lines: list[str]
    font: pygame.font.Font
    letter_spacing: float
    word_spacing: float
    line_height: float
    width: float
    height: float


def line_width(
    text: str, font, letter_spacing: float, word_spacing: float
) -> float:
    """The width of a line in pixels, with the game's spacing."""
    width = 0.0
    for word_number, word in enumerate(text.split(' ')):
        if word_number:
            width += word_spacing
        for letter_number, character in enumerate(word):
            if letter_number:
                width += letter_spacing
            width += FONTS.advance(font, character)
    return width


def layout(
    text: str,
    font,
    max_width: float | None = None,
    max_characters: int = theme_tokens.MAX_LINE_CHARACTERS,
) -> TextBlock:
    """Wrap text into lines that fit a width and a character limit."""
    letter, word = FONTS.spacing(font)
    lines = []
    for paragraph in text.split('\n'):
        current = ''
        for next_word in paragraph.split():
            trial = f'{current} {next_word}' if current else next_word
            too_wide = (
                max_width is not None
                and line_width(trial, font, letter, word) > max_width
            )
            if current and (too_wide or len(trial) > max_characters):
                lines.append(current)
                current = next_word
            else:
                current = trial
        lines.append(current)
    line_height = _line_height(font)
    width = max(
        (line_width(line, font, letter, word) for line in lines), default=0
    )
    return TextBlock(
        lines, font, letter, word, line_height, width, line_height * len(lines)
    )


def _line_height(font) -> float:
    """Line height: 1.5 times the font's size, as the theme asks."""
    return font.point_size * theme_tokens.LINE_SPACING


def make_block(
    canvas: Canvas,
    theme: Theme,
    text: str,
    role: str = 'body',
    bold: bool = False,
    max_width: float | None = None,
    px: float | None = None,
) -> TextBlock:
    """Lay out text at pixel size (``max_width`` is logical).

    ``px`` sets a logical text size in place of the role's, for text
    that must fit a space, such as a fact on a question screen.
    """
    size = px if px is not None else theme.text_px(role)
    pixel_size = max(canvas.px(size), 1)
    font = FONTS.font(theme.font_path(bold), pixel_size)
    return layout(text, font, canvas.px(max_width) if max_width else None)


def draw_text(
    canvas: Canvas,
    theme: Theme,
    text: str,
    position,
    role: str = 'body',
    colour: str | tuple[int, int, int] = 'text',
    bold: bool = False,
    max_width: float | None = None,
    anchor: str = 'topleft',
    px: float | None = None,
) -> pygame.Rect:
    """Draw text, and return the logical rectangle it covers.

    ``position`` is where the ``anchor`` point of the whole block goes,
    in logical units. Lines are always left-aligned within the block.
    ``colour`` is the name of a theme colour, or a colour worked out
    from one, such as a faded button's words.
    """
    block = make_block(canvas, theme, text, role, bold, max_width, px)
    pixel_rect = pygame.Rect(0, 0, round(block.width), round(block.height))
    setattr(pixel_rect, anchor, canvas.point(position))
    ink = theme.colour(colour) if isinstance(colour, str) else colour
    glyph_offset = (block.line_height - block.font.get_height()) / 2
    for number, line in enumerate(block.lines):
        x = pixel_rect.x
        y = pixel_rect.y + number * block.line_height + glyph_offset
        for word_number, word in enumerate(line.split(' ')):
            if word_number:
                x += block.word_spacing
            for letter_number, character in enumerate(word):
                if letter_number:
                    x += block.letter_spacing
                canvas.surface.blit(
                    FONTS.glyph(block.font, character, ink),
                    (round(x), round(y)),
                )
                x += FONTS.advance(block.font, character)
    return pygame.Rect(
        round(pixel_rect.x / canvas.scale),
        round(pixel_rect.y / canvas.scale),
        round(pixel_rect.width / canvas.scale),
        round(pixel_rect.height / canvas.scale),
    )


def measure_text(
    canvas: Canvas,
    theme: Theme,
    text: str,
    role: str = 'body',
    bold: bool = False,
    max_width: float | None = None,
    px: float | None = None,
) -> tuple[float, float]:
    """The logical width and height of text, without drawing it."""
    block = make_block(canvas, theme, text, role, bold, max_width, px)
    return block.width / canvas.scale, block.height / canvas.scale


class _Ruler:
    """A stand-in canvas at logical size, for measuring text."""

    scale = 1.0

    @staticmethod
    def px(value: float) -> int:
        pixels = round(value)
        return max(pixels, 1) if value > 0 else pixels


def measure(
    theme: Theme,
    text: str,
    role: str = 'body',
    bold: bool = False,
    max_width: float | None = None,
    px: float | None = None,
) -> tuple[float, float]:
    """The logical size of text, for laying out a screen."""
    return measure_text(_Ruler(), theme, text, role, bold, max_width, px)
