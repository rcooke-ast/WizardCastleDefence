"""Tests for the picture tool (Stage 1, Task 9)."""

import numpy as np
import pygame

from tools import svg_to_png
from wizardcastle import paths


def rgba(path):
    picture = pygame.image.load(path)
    rgb = pygame.surfarray.array3d(picture).astype(int)
    alpha = pygame.surfarray.array_alpha(picture).astype(int)
    return rgb, alpha


def test_an_svg_drawing_matches_its_png(pygame_ready, tmp_path):
    source = paths.IMAGES_DIR / 'baddies' / 'baddie_02.svg'
    made = svg_to_png.svg_to_png(
        source, tmp_path / 'baddie_02.png', width=1024
    )
    rgb, alpha = rgba(made)
    original_rgb, original_alpha = rgba(
        paths.IMAGES_DIR / 'baddies' / 'baddie_02.png'
    )
    assert alpha.shape == original_alpha.shape
    # The shapes match: almost every pixel is see-through in both or
    # solid in both.
    assert np.mean(np.abs(alpha - original_alpha) > 128) < 0.01
    # And the colours match where both are solid.
    solid = (alpha > 250) & (original_alpha > 250)
    assert np.mean(np.abs(rgb[solid] - original_rgb[solid])) < 6


def test_magenta_comes_out_cleanly(pygame_ready, tmp_path):
    # A navy circle with soft edges on a magenta background.
    big = pygame.Surface((400, 400))
    big.fill((255, 0, 255))
    pygame.draw.circle(big, (44, 59, 102), (200, 200), 120)
    picture = pygame.transform.smoothscale(big, (100, 100))
    source = tmp_path / 'circle_on_magenta.png'
    pygame.image.save(picture, source)

    made = svg_to_png.remove_magenta(source, tmp_path / 'circle.png')
    rgb, alpha = rgba(made)
    assert (
        alpha[0, 0] == 0 and alpha[99, 99] == 0
    )  # the corners are see-through
    assert alpha[50, 50] == 255  # the middle is solid
    assert tuple(rgb[50, 50]) == (44, 59, 102)
    # No pixel that can be seen is still magenta-ish, so there's no pink
    # fringe.
    seen = alpha > 64
    magenta_ish = (
        (rgb[..., 0] > 180) & (rgb[..., 1] < 80) & (rgb[..., 2] > 180)
    )
    assert not np.any(seen & magenta_ish)


def test_the_command_line(pygame_ready, tmp_path, capsys):
    out = tmp_path / 'spot.png'
    assert (
        svg_to_png.main(
            [
                str(paths.IMAGES_DIR / 'scene' / 'spot.svg'),
                '--width',
                '256',
                '--out',
                str(out),
            ]
        )
        == 0
    )
    assert pygame.image.load(out).get_width() == 256
    assert svg_to_png.main([str(tmp_path / 'nothing.svg')]) == 1
