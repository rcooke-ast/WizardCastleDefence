"""Turn a picture into a PNG with a transparent background.

- An SVG drawing is drawn with resvg, which draws the shading in RJC's
  pictures exactly (pygame's own SVG loader cannot).
- A picture on a plain magenta background (#FF00FF) has the magenta
  taken out, including the soft edges where a shape fades into it.

Run it from the project folder, in the py313 environment (put
``conda run -n py313`` in front of each command):

    python -m tools.svg_to_png assets/images/scene/castle.svg
    python -m tools.svg_to_png drawing.svg --width 512 --out small.png
    python -m tools.svg_to_png friend_on_magenta.png --out friend.png

Without --out, the PNG is saved beside the original, with the same
name.
"""

import argparse
import os
import sys
from pathlib import Path

os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

import numpy as np  # noqa: E402
import resvg_py  # noqa: E402
import pygame  # noqa: E402

MAGENTA = np.array([255, 0, 255], dtype=np.float64)
# How different from magenta a pixel must be to count as part of the
# picture. Below CLEAR it is background; above SOLID it is picture;
# between, it is a soft edge.
CLEAR = 0.10
SOLID = 0.30


def svg_to_png(
    svg_path: Path,
    out_path: Path,
    width: int | None = None,
    height: int | None = None,
) -> Path:
    """Draw an SVG to a PNG, at its own size or the size asked for."""
    png = resvg_py.svg_to_bytes(
        svg_path=str(svg_path), width=width, height=height
    )
    out_path.write_bytes(bytes(png))
    return out_path


def remove_magenta(picture_path: Path, out_path: Path) -> Path:
    """Make a magenta background see-through, with clean soft edges."""
    picture = pygame.image.load(picture_path)
    rgb = pygame.surfarray.array3d(picture).astype(np.float64)
    # How far each pixel is from magenta, from 0 (magenta) to 1 (nothing
    # like it).
    difference = np.max(
        np.stack(
            [
                (255 - rgb[..., 0]) / 255,
                rgb[..., 1] / 255,
                (255 - rgb[..., 2]) / 255,
            ]
        ),
        axis=0,
    )
    alpha = np.clip((difference - CLEAR) / (SOLID - CLEAR), 0.0, 1.0)
    # At a soft edge, take the magenta back out of the colour.
    with np.errstate(divide='ignore', invalid='ignore'):
        unmixed = (rgb - (1 - alpha[..., None]) * MAGENTA) / alpha[..., None]
    colour = np.where(alpha[..., None] > 0, np.clip(unmixed, 0, 255), 0)

    result = pygame.Surface(picture.get_size(), pygame.SRCALPHA)
    pygame.surfarray.blit_array(result, colour.astype(np.uint8))
    pixels = pygame.surfarray.pixels_alpha(result)
    pixels[...] = np.round(alpha * 255).astype(np.uint8)
    del pixels  # let go of the surface, so it can be saved
    pygame.image.save(result, out_path)
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog='python -m tools.svg_to_png',
        description='Turn an SVG drawing, or a picture on a plain magenta '
        'background, '
        'into a PNG with a transparent background.',
    )
    parser.add_argument(
        'picture', type=Path, help='an .svg drawing, or a .png on magenta'
    )
    parser.add_argument('--out', type=Path, help='where to save the PNG')
    parser.add_argument(
        '--width', type=int, help='width for an SVG drawing, in pixels'
    )
    parser.add_argument(
        '--height', type=int, help='height for an SVG drawing, in pixels'
    )
    arguments = parser.parse_args(argv)

    source = arguments.picture
    if not source.exists():
        print(f'There is no file at {source}.', file=sys.stderr)
        return 1
    out = arguments.out or source.with_suffix('.png')
    if source.suffix.lower() == '.svg':
        svg_to_png(source, out, arguments.width, arguments.height)
    else:
        if out == source:
            out = source.with_name(f'{source.stem}_clear.png')
        pygame.init()
        remove_magenta(source, out)
    print(f'Saved {out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
