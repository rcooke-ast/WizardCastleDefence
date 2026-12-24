"""Simple temporary pictures, drawn in code, for any missing picture.

They have the right size and shape and no words, so the game always
works before a final picture exists (for example the twelve wizards,
until RJC chooses their parts in Stage 8). A missing wizard looks like a
plain wizard; anything else is a soft rounded square with a sparkle.
"""

import zlib

import pygame

NAVY = (44, 59, 102)
CREAM = (251, 243, 224)
# Soft colours from RJC's pictures, chosen by name so each placeholder
# keeps its colour.
SOFT_COLOURS = (
    (242, 148, 121),
    (77, 179, 166),
    (240, 187, 76),
    (138, 143, 181),
    (167, 180, 204),
    (185, 138, 94),
)


def colour_for(name: str) -> tuple[int, int, int]:
    return SOFT_COLOURS[zlib.crc32(name.encode()) % len(SOFT_COLOURS)]


def make_placeholder(name: str, size: tuple[int, int]) -> pygame.Surface:
    """A temporary picture for ``name``, such as 'wizards/wizard_03'."""
    width, height = max(size[0], 1), max(size[1], 1)
    # Draw at twice the size and shrink, which smooths the edges.
    big = pygame.Surface((width * 2, height * 2), pygame.SRCALPHA)
    if name.startswith('wizards/'):
        _draw_wizard(big, colour_for(name))
    else:
        _draw_card(big, colour_for(name))
    return pygame.transform.smoothscale(big, (width, height))


def _draw_wizard(surface: pygame.Surface, robe: tuple[int, int, int]) -> None:
    w, h = surface.get_size()
    line = max(round(min(w, h) * 0.02), 2)
    hat = (robe[2], robe[0], robe[1])
    body = [
        (w * 0.30, h * 0.92),
        (w * 0.70, h * 0.92),
        (w * 0.62, h * 0.52),
        (w * 0.38, h * 0.52),
    ]
    pygame.draw.polygon(surface, robe, body)
    pygame.draw.polygon(surface, NAVY, body, line)
    head_centre = (w * 0.5, h * 0.44)
    pygame.draw.circle(surface, (214, 164, 120), head_centre, w * 0.12)
    pygame.draw.circle(surface, NAVY, head_centre, w * 0.12, line)
    brim = pygame.Rect(w * 0.28, h * 0.30, w * 0.44, h * 0.06)
    pygame.draw.ellipse(surface, hat, brim)
    pygame.draw.ellipse(surface, NAVY, brim, line)
    cone = [(w * 0.36, h * 0.32), (w * 0.64, h * 0.32), (w * 0.52, h * 0.06)]
    pygame.draw.polygon(surface, hat, cone)
    pygame.draw.polygon(surface, NAVY, cone, line)


def _draw_card(surface: pygame.Surface, colour: tuple[int, int, int]) -> None:
    w, h = surface.get_size()
    line = max(round(min(w, h) * 0.02), 2)
    card = pygame.Rect(w * 0.06, h * 0.06, w * 0.88, h * 0.88)
    radius = round(min(card.width, card.height) * 0.18)
    pygame.draw.rect(surface, CREAM, card, border_radius=radius)
    pygame.draw.rect(surface, NAVY, card, line, border_radius=radius)
    cx, cy = w / 2, h / 2
    r = min(w, h) * 0.22
    sparkle = [
        (cx, cy - r),
        (cx + r * 0.25, cy - r * 0.25),
        (cx + r, cy),
        (cx + r * 0.25, cy + r * 0.25),
        (cx, cy + r),
        (cx - r * 0.25, cy + r * 0.25),
        (cx - r, cy),
        (cx - r * 0.25, cy - r * 0.25),
    ]
    pygame.draw.polygon(surface, colour, sparkle)
    pygame.draw.polygon(surface, NAVY, sparkle, line)
