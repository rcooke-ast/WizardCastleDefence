"""The canvas: the one surface every screen draws on, in logical units.

Screens always work on a 1920 by 1200 canvas, the shape of this Mac's
16:10 screen. The canvas maps those logical units onto real pixels, so
the game draws at the screen's full resolution and stays sharp on the
Retina screen (Stage 1, Task 3). A screen never needs to know how many
pixels there really are.
"""

import pygame

CANVAS_WIDTH = 1920
CANVAS_HEIGHT = 1200
CANVAS_SIZE = (CANVAS_WIDTH, CANVAS_HEIGHT)
# See-through shapes kept, ready to draw again, such as the fade over
# each button while the friend speaks (Stage 4, Prompt 4).
KEPT_SHAPES = 128


class Canvas:
    """Draw in logical units on a surface ``scale`` times bigger."""

    def __init__(self, surface: pygame.Surface, scale: float):
        self.surface = surface
        self.scale = scale
        self._washes = {}
        self._shapes = {}

    def px(self, value: float) -> int:
        """A logical length in whole pixels (at least 1 if not 0)."""
        pixels = round(value * self.scale)
        return max(pixels, 1) if value > 0 else pixels

    def point(self, position) -> tuple[int, int]:
        x, y = position
        return round(x * self.scale), round(y * self.scale)

    def rect(self, rect) -> pygame.Rect:
        """Turn a logical rectangle into a pixel rectangle."""
        rect = pygame.FRect(rect)
        left, top = self.point(rect.topleft)
        right, bottom = self.point(rect.bottomright)
        return pygame.Rect(left, top, right - left, bottom - top)

    def to_logical(self, pixel_position) -> tuple[float, float]:
        x, y = pixel_position
        return x / self.scale, y / self.scale

    def fill(self, colour) -> None:
        self.surface.fill(colour)

    def draw_rect(
        self, colour, rect, width: float = 0, radius: float = 0
    ) -> None:
        """Draw a filled or outlined rectangle, perhaps rounded."""
        pygame.draw.rect(
            self.surface,
            colour,
            self.rect(rect),
            self.px(width) if width else 0,
            border_radius=self.px(radius) if radius else 0,
        )

    def draw_soft_rect(
        self, colour, rect, alpha: int, radius: float = 0
    ) -> None:
        """Draw a see-through filled rectangle, perhaps rounded, such
        as a glow that fades in and out."""
        target = self.rect(rect)
        if target.width <= 0 or target.height <= 0 or alpha <= 0:
            return
        # The shape is drawn once and kept: only how see-through it is
        # changes, so drawing many of them every frame stays quick.
        corner = self.px(radius) if radius else 0
        key = (target.size, tuple(colour[:3]), corner)
        layer = self._shapes.get(key)
        if layer is None:
            if len(self._shapes) >= KEPT_SHAPES:
                self._shapes.clear()
            layer = pygame.Surface(target.size, pygame.SRCALPHA)
            pygame.draw.rect(
                layer,
                (*colour[:3], 255),
                layer.get_rect(),
                border_radius=corner,
            )
            self._shapes[key] = layer
        layer.set_alpha(max(0, min(255, alpha)))
        self.surface.blit(layer, target)

    def draw_circle(
        self, colour, centre, radius: float, width: float = 0
    ) -> None:
        pygame.draw.circle(
            self.surface,
            colour,
            self.point(centre),
            self.px(radius),
            self.px(width) if width else 0,
        )

    def draw_polygon(self, colour, points, width: float = 0) -> None:
        pygame.draw.polygon(
            self.surface,
            colour,
            [self.point(point) for point in points],
            self.px(width) if width else 0,
        )

    def wash(self, colour, alpha: int) -> None:
        """Lay a see-through colour over the canvas."""
        # The full-screen layer is made once and kept, because making it
        # every frame would slow the game down on the Retina screen.
        key = (tuple(colour[:3]), alpha)
        if key not in self._washes:
            layer = pygame.Surface(self.surface.get_size(), pygame.SRCALPHA)
            layer.fill((*colour[:3], alpha))
            self._washes[key] = layer
        self.surface.blit(self._washes[key], (0, 0))

    def blit(
        self, image: pygame.Surface, position, anchor: str = 'topleft'
    ) -> pygame.Rect:
        """Draw a pixel-sized picture at a logical position.

        ``anchor`` says which point of the picture sits at ``position``,
        for example 'midbottom' to stand a character on the ground.
        Returns the logical rectangle.
        """
        pixel_rect = image.get_rect(**{anchor: self.point(position)})
        self.surface.blit(image, pixel_rect)
        return pygame.Rect(
            round(pixel_rect.x / self.scale),
            round(pixel_rect.y / self.scale),
            round(pixel_rect.width / self.scale),
            round(pixel_rect.height / self.scale),
        )
