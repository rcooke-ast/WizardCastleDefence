"""The shared theme: every colour, font, size, and spacing, as tokens.

No other module uses a raw colour or size. Screens ask the theme for a
token, so the accessible defaults are the same everywhere and can be
changed in one place (the theme-tokens skill). Sizes are logical units
on the 1920 by 1200 canvas.
"""

from dataclasses import dataclass

from wizardcastle import paths

# --- Colours ----------------------------------------------------------
# The default colours come from RJC's pictures: the navy outline, the
# soft cream, and the sky and grass of the field. More colour themes can
# be added here (Stage 10). Every theme must pass the contrast checks in
# CONTRAST_PAIRS.

PALETTES = {
    'meadow': {
        'text': (44, 59, 102),  # navy, the outline colour of every picture
        'text_soft': (74, 87, 132),  # a lighter navy, for less important words
        'background': (251, 243, 224),  # soft cream; never pure white
        'panel': (253, 248, 236),  # a lighter cream, for boxes and menus
        'outline': (44, 59, 102),
        'button': (246, 211, 122),  # soft gold, from the trim in the pictures
        'button_hover': (250, 224, 156),
        'focus': (51, 135, 125),  # teal, from the hats; shows keyboard focus
        'highlight': (246, 203, 92),  # the glow behind the current step
        'shield': (143, 196, 223),  # the blue of the shield and its sparks
        'sky': (214, 237, 246),  # the sky of the field picture
        'grass': (211, 231, 188),  # the grass of the field picture
    },
}
DEFAULT_PALETTE = 'meadow'

# Each pair is (foreground, background, lowest contrast ratio). Text
# needs 4.5 to 1, and focus rings and outlines need 3 to 1 (WCAG 2.2,
# 1.4.3 and 1.4.11).
CONTRAST_PAIRS = (
    ('text', 'background', 4.5),
    ('text', 'panel', 4.5),
    ('text', 'button', 4.5),
    ('text', 'button_hover', 4.5),
    ('text', 'sky', 4.5),
    ('text', 'grass', 4.5),
    ('text_soft', 'background', 4.5),
    ('text_soft', 'panel', 4.5),
    ('focus', 'background', 3.0),
    ('focus', 'panel', 3.0),
    ('focus', 'sky', 3.0),
    ('focus', 'grass', 3.0),
    ('outline', 'button', 3.0),
    ('outline', 'panel', 3.0),
)

# --- Fonts ------------------------------------------------------------
# Andika by default, and OpenDyslexic as an option. Both are in
# assets/fonts/, and both have the × and ÷ signs and clear digits
# (checked in Prompt 9).
FONT_FILES = {
    'andika': ('Andika-Regular.ttf', 'Andika-Bold.ttf'),
    'opendyslexic': ('OpenDyslexic-Regular.otf', 'OpenDyslexic-Bold.otf'),
}
DEFAULT_FONT = 'andika'

# --- Text sizes -------------------------------------------------------
# The body text size for each text-size setting. Other text is a fixed
# multiple of it.
TEXT_SIZES = {'small': 30, 'medium': 36, 'large': 44, 'extra_large': 54}
DEFAULT_TEXT_SIZE = 'medium'
TEXT_ROLES = {
    'body': 1.0,
    'button': 1.0,
    'heading': 1.25,  # at least 20% bigger than body text
    'fact': 3.0,  # a times tables fact, up to SIZES['fact_largest']
    'key': 1.6,  # a digit on the number pad, and Help's three choices
}
LINE_SPACING = 1.5  # line height, as a multiple of the text size
LETTER_SPACING = (
    0.35  # the gap between letters, as a share of the average letter
)
# width (British Dyslexia Association), including the
# font's own gap
WORD_SPACING = 3.5  # the gap between words, at least this many letter gaps
MAX_LINE_CHARACTERS = 65  # lines stay under about 60 to 70 characters

# --- Spacing and sizes ------------------------------------------------
SPACING = {'xs': 8, 's': 16, 'm': 24, 'l': 40, 'xl': 64}
SIZES = {
    'margin': 24,  # from the edge of the screen to the corner buttons
    'corner_button': 96,  # the speaker, settings, and pause buttons
    'menu_button': 220,  # the big buttons in a menu, such as the pause menu
    'step_icon': 84,  # each picture in the strip of four steps
    'step_gap': 26,
    'outline': 4,  # the outline of buttons and boxes
    'focus_ring': 7,  # the ring that shows which button the keyboard is on
    'corner_radius': 28,
    'sky_strip': 120,  # the plain sky above the 16:9 field and map pictures
    'caption_friend': 150,  # the friend beside the caption's speech bubble
    'caption_width': 1500,  # the widest the caption's words can be
    'caption_letters': 36,  # its width, in text sizes, if narrower
    'glow': 12,  # how far the speaker button's glow reaches past it
    # The question screens (Stage 4).
    'fact_largest': 96,  # the largest a fact is written, at any text size
    'pad_key': 128,  # each key of the number pad
    'pad_gap': 18,  # the gap between the keys
    'castle': 230,  # the castle on the right of the round screen
    'gate_wizard': 125,  # the child's wizard at the castle gate
    'spot': 110,  # a stone spot, where a wizard stands
    'wand_spark': 54,  # each spark in the wand's row
    'flying_spark': 80,  # a spark flying from a right answer
    'upgrade_button': 300,  # each of the three upgrade buttons
}
WASH_ALPHA = (
    190  # how strongly the pause menu covers the screen behind it (0 to 255)
)


@dataclass(frozen=True)
class Theme:
    """The tokens for one colour theme, font, and text size."""

    palette: str = DEFAULT_PALETTE
    font: str = DEFAULT_FONT
    text_size: str = DEFAULT_TEXT_SIZE

    def __post_init__(self):
        if self.palette not in PALETTES:
            raise ValueError(f'unknown colour theme {self.palette!r}')
        if self.font not in FONT_FILES:
            raise ValueError(f'unknown font {self.font!r}')
        if self.text_size not in TEXT_SIZES:
            raise ValueError(f'unknown text size {self.text_size!r}')

    def colour(self, name: str) -> tuple[int, int, int]:
        return PALETTES[self.palette][name]

    def size(self, name: str) -> int:
        return SIZES[name]

    def spacing(self, name: str) -> int:
        return SPACING[name]

    def text_px(self, role: str = 'body') -> float:
        """The logical text size for a role, such as 'body'."""
        return TEXT_SIZES[self.text_size] * TEXT_ROLES[role]

    def font_path(self, bold: bool = False):
        regular, heavy = FONT_FILES[self.font]
        return paths.FONTS_DIR / (heavy if bold else regular)


def relative_luminance(colour) -> float:
    """The relative luminance of an sRGB colour (WCAG 2.2)."""

    def channel(value):
        value /= 255
        return (
            value / 12.92
            if value <= 0.04045
            else ((value + 0.055) / 1.055) ** 2.4
        )

    red, green, blue = (channel(value) for value in colour[:3])
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(first, second) -> float:
    """The WCAG contrast ratio of two colours, from 1 to 21."""
    lighter, darker = sorted(
        (relative_luminance(first), relative_luminance(second)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)
