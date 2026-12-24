"""The caption: the friend's words in a speech bubble, by the friend.

Captions show by default, and a player can turn them off (Stage 3,
Query 2). The bubble sits in the bottom left corner, with the friend
beside it, so it is always clear who is speaking. The words are
left-aligned, in the theme's font and text size, and wrap to fit.
"""

import pygame

from wizardcastle import text
from wizardcastle.canvas import Canvas
from wizardcastle.theme import Theme
from wizardcastle.ui import layout


def text_width(theme: Theme) -> float:
    """How wide the caption's words can be, growing with the text size,
    so big text needs fewer lines."""
    letters = theme.size('caption_letters')
    return min(layout.CAPTION_WIDEST, theme.text_px('body') * letters)


def bubble_rect(canvas: Canvas, theme: Theme, words: str) -> pygame.FRect:
    """Where the speech bubble goes, sized to fit the words."""
    padding = theme.spacing('m')
    width, height = text.measure_text(
        canvas, theme, words, max_width=text_width(theme)
    )
    friend = layout.CAPTION_FRIEND
    bubble_height = max(height + 2 * padding, friend.height * 0.6)
    return pygame.FRect(
        friend.right + theme.spacing('l'),
        friend.bottom - bubble_height,
        width + 2 * padding,
        bubble_height,
    )


def draw_caption(
    canvas: Canvas, theme: Theme, assets, words: str, friend_picture: str
) -> pygame.FRect:
    """Draw the friend and their words. Returns the bubble's place."""
    friend = layout.CAPTION_FRIEND
    image = assets.image(
        friend_picture, canvas.px(friend.width), canvas.px(friend.height)
    )
    canvas.blit(image, friend.center, anchor='center')

    bubble = bubble_rect(canvas, theme, words)
    outline = theme.size('outline')
    radius = theme.size('corner_radius')
    # The tail points from the bubble to the friend.
    tail = (
        (bubble.left + radius, bubble.bottom - radius * 0.4),
        (bubble.left + radius, bubble.bottom - radius * 1.8),
        (friend.right - theme.spacing('xs'), friend.centery + radius),
    )
    canvas.draw_polygon(theme.colour('panel'), tail)
    canvas.draw_polygon(theme.colour('outline'), tail, width=outline)
    canvas.draw_rect(theme.colour('panel'), bubble, radius=radius)
    canvas.draw_rect(
        theme.colour('outline'), bubble, width=outline, radius=radius
    )
    # Cover where the tail meets the bubble, so they look like one
    # shape: the tail again, a little smaller, over the bubble's edge.
    inner = (
        (tail[0][0], tail[0][1] - outline),
        (tail[1][0], tail[1][1] + outline),
        (tail[2][0] + 4 * outline, tail[2][1]),
    )
    canvas.draw_polygon(theme.colour('panel'), inner)
    padding = theme.spacing('m')
    text.draw_text(
        canvas,
        theme,
        words,
        (bubble.x + padding, bubble.centery),
        max_width=text_width(theme),
        anchor='midleft',
    )
    return bubble
