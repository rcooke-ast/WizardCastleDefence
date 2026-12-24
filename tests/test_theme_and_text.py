"""Tests for the theme (Task 5) and the text helper (Task 6)."""

import re

import pygame
import pytest

from wizardcastle import paths, text, theme
from wizardcastle.canvas import Canvas


@pytest.mark.parametrize('palette', sorted(theme.PALETTES))
@pytest.mark.parametrize(
    'foreground, background, lowest', theme.CONTRAST_PAIRS
)
def test_every_colour_pair_has_enough_contrast(
    palette, foreground, background, lowest
):
    colours = theme.PALETTES[palette]
    ratio = theme.contrast_ratio(colours[foreground], colours[background])
    assert ratio >= lowest, (
        f'{palette}: {foreground} on {background} is {ratio:.2f}'
    )


def test_no_pure_white_backgrounds():
    for palette in theme.PALETTES.values():
        for name in ('background', 'panel', 'button'):
            assert palette[name] != (255, 255, 255)


def test_contrast_ratio_matches_known_values():
    assert theme.contrast_ratio((0, 0, 0), (255, 255, 255)) == pytest.approx(
        21
    )
    assert theme.contrast_ratio(
        (119, 119, 119), (255, 255, 255)
    ) == pytest.approx(4.48, abs=0.01)


def test_no_code_uses_a_raw_colour_or_loads_a_font_itself():
    """Colours and fonts come only from the theme (and placeholders)."""
    allowed = {'theme.py', 'placeholders.py'}
    colour = re.compile(r'\(\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}\s*\)')
    for path in (paths.PROJECT_ROOT / 'wizardcastle').rglob('*.py'):
        source = path.read_text()
        if path.name not in allowed:
            assert not colour.search(source), f'{path.name} has a raw colour'
        if path.name != 'text.py':
            assert 'font.Font(' not in source, (
                f'{path.name} loads a font itself'
            )


def test_both_fonts_have_the_signs_and_digits(pygame_ready):
    for family in theme.FONT_FILES:
        for bold in (False, True):
            font = pygame.font.Font(
                theme.Theme(font=family).font_path(bold), 40
            )
            assert all(m is not None for m in font.metrics('×÷0123456789'))


def canvas(scale=1.0):
    return Canvas(
        pygame.Surface((round(1920 * scale), round(1200 * scale))), scale
    )


@pytest.mark.parametrize('family', sorted(theme.FONT_FILES))
@pytest.mark.parametrize('size', sorted(theme.TEXT_SIZES))
def test_text_wraps_to_its_width(pygame_ready, family, size):
    style = theme.Theme(font=family, text_size=size)
    words = (
        'The trolls are coming down the path, so the wizards get their '
        'wands ready.'
    )
    width, height = text.measure(style, words, max_width=600)
    assert width <= 600
    block = text.make_block(canvas(), style, words, max_width=600)
    assert len(block.lines) >= 2
    assert ' '.join(block.lines) == words
    assert height == pytest.approx(
        len(block.lines) * style.text_px() * 1.5, rel=0.02
    )


def test_lines_stay_under_the_character_limit(pygame_ready):
    words = ' '.join(['wand'] * 60)
    block = text.make_block(canvas(), theme.Theme(), words)  # no width limit
    assert all(len(line) <= theme.MAX_LINE_CHARACTERS for line in block.lines)


def test_new_lines_are_kept(pygame_ready):
    block = text.make_block(canvas(), theme.Theme(), 'Keep going\nStop here')
    assert block.lines == ['Keep going', 'Stop here']


def ink_gaps(font):
    metrics = [font.metrics(c)[0] for c in text.LOWERCASE]
    ink = sum(m[1] - m[0] for m in metrics) / len(metrics)
    built_in = sum(m[4] for m in metrics) / len(metrics) - ink
    return ink, built_in


@pytest.mark.parametrize('family', sorted(theme.FONT_FILES))
def test_spacing_follows_the_dyslexia_style_guide(pygame_ready, family):
    font = pygame.font.Font(theme.Theme(font=family).font_path(), 100)
    letter, word = text.FONTS.spacing(font)
    ink, built_in = ink_gaps(font)
    letter_gap = built_in + letter
    # The gap between letters is about 35% of a letter, or more if the
    # font already leaves more (OpenDyslexic does), and nothing is ever
    # taken away.
    assert letter >= 0
    assert letter_gap >= 0.35 * ink - 0.5
    if built_in < 0.35 * ink:
        assert letter_gap == pytest.approx(0.35 * ink, abs=0.5)
    # The gap between words is at least 3.5 times the gap between
    # letters.
    assert built_in + word >= 3.5 * letter_gap - 0.5


def test_text_is_drawn_at_the_screen_resolution(pygame_ready):
    style = theme.Theme()
    sharp = canvas(scale=1.8)
    drawn = text.draw_text(sharp, style, 'Six times seven', (100, 100))
    # The logical size is the same at any scale; only the pixels change.
    plain = text.draw_text(canvas(), style, 'Six times seven', (100, 100))
    assert drawn.width == pytest.approx(plain.width, rel=0.05)
    assert drawn.height == pytest.approx(plain.height, rel=0.05)
