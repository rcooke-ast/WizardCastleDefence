"""Load pictures by name, cached, with safe fallbacks (asset-pipeline).

A picture's name is its folder and file name without the ending, such as
'scene/castle' for ``assets/images/scene/castle.svg``. The folders
themselves are the list of what exists, so there is no second list to
keep in step (see ``assets/README.md``).

SVG drawings are drawn by resvg at exactly the size needed, so they are
sharp on the Retina screen at any size; pygame's own SVG loader cannot
draw the shading in RJC's pictures. A picture with only a PNG is scaled
from the PNG. A missing picture gets a temporary one
(``placeholders.py``), and the game carries on.
"""

import io
import logging
import re
from pathlib import Path

import pygame
import resvg_py

from wizardcastle import paths
from wizardcastle.placeholders import make_placeholder

log = logging.getLogger(__name__)

# The usual size of each kind of picture, used for a temporary picture.
DEFAULT_SIZES = {
    'wizards': (1024, 1024),
    'baddies': (1024, 1024),
    'friends': (1024, 1024),
    'wizard_parts': (1024, 1024),
    'icons': (512, 512),
    'effects': (512, 512),
    'scene': (1024, 1024),
}
# The folder for each kind of character in config/characters.toml.
CHARACTER_FOLDERS = {
    'wizard': 'wizards',
    'baddie': 'baddies',
    'friend': 'friends',
}


class MissingPicture(Exception):
    """Raised in strict mode, instead of using a temporary picture."""


class Assets:
    """Every picture the game can show, by name and at any size."""

    def __init__(
        self, images_dir: Path = paths.IMAGES_DIR, strict: bool = False
    ):
        self.images_dir = Path(images_dir)
        self.strict = strict
        self._files = self._find_files()
        self._sources = {}
        self._sized = {}
        self._reported = set()

    def _find_files(self) -> dict[str, dict[str, Path]]:
        files = {}
        for path in sorted(self.images_dir.glob('*/*')):
            if path.suffix in ('.png', '.svg'):
                name = f'{path.parent.name}/{path.stem}'
                files.setdefault(name, {})[path.suffix[1:]] = path
        return files

    def names(self) -> list[str]:
        return sorted(self._files)

    def has(self, name: str) -> bool:
        return name in self._files

    @staticmethod
    def character_picture(kind: str, file_name: str) -> str:
        """The picture name for a file in config/characters.toml."""
        return f'{CHARACTER_FOLDERS[kind]}/{Path(file_name).stem}'

    def natural_size(self, name: str) -> tuple[int, int]:
        """The size a picture was drawn at, or its usual size."""
        files = self._files.get(name, {})
        if 'svg' in files:
            size = _svg_size(files['svg'])
            if size:
                return size
        if 'png' in files:
            return self._load_png(name, files['png']).get_size()
        return DEFAULT_SIZES.get(name.split('/')[0], (512, 512))

    def image(
        self, name: str, width: int | None = None, height: int | None = None
    ) -> pygame.Surface:
        """A picture at a pixel size; one side alone keeps its shape."""
        natural_width, natural_height = self.natural_size(name)
        if width is None and height is None:
            width, height = natural_width, natural_height
        elif height is None:
            height = round(width * natural_height / natural_width)
        elif width is None:
            width = round(height * natural_width / natural_height)
        size = (max(int(width), 1), max(int(height), 1))
        key = (name, size)
        if key not in self._sized:
            self._sized[key] = self._make(name, size)
        return self._sized[key]

    def _make(self, name: str, size: tuple[int, int]) -> pygame.Surface:
        files = self._files.get(name, {})
        if 'svg' in files:
            try:
                return _draw_svg(files['svg'], size)
            except (
                Exception
            ) as error:  # a damaged drawing must never stop the game
                self._report(
                    name, f'its SVG drawing could not be drawn ({error})'
                )
        if 'png' in files:
            try:
                source = self._load_png(name, files['png'])
                return pygame.transform.smoothscale(source, size)
            except Exception as error:
                self._report(name, f'its PNG could not be loaded ({error})')
        elif not files:
            self._report(name, 'there is no picture with this name yet')
        return make_placeholder(name, size)

    def _load_png(self, name: str, path: Path) -> pygame.Surface:
        if name not in self._sources:
            self._sources[name] = pygame.image.load(path).convert_alpha()
        return self._sources[name]

    def _report(self, name: str, reason: str) -> None:
        if self.strict:
            raise MissingPicture(f'{name}: {reason}')
        if name not in self._reported:
            self._reported.add(name)
            log.warning('Using a temporary picture for %s: %s.', name, reason)


def _svg_size(path: Path) -> tuple[int, int] | None:
    """Read an SVG's own size from its width and height, or viewBox."""
    head = path.read_text(encoding='utf-8', errors='replace')[:4000]
    tag = re.search(r'<svg\b[^>]*>', head, re.S)
    if not tag:
        return None
    attributes = tag.group(0)
    width = re.search(r'\bwidth="([\d.]+)(?:px)?"', attributes)
    height = re.search(r'\bheight="([\d.]+)(?:px)?"', attributes)
    if width and height:
        return round(float(width.group(1))), round(float(height.group(1)))
    box = re.search(r'\bviewBox="[\d.\s-]+?([\d.]+)\s+([\d.]+)"', attributes)
    if box:
        return round(float(box.group(1))), round(float(box.group(2)))
    return None


def _draw_svg(path: Path, size: tuple[int, int]) -> pygame.Surface:
    png = resvg_py.svg_to_bytes(
        svg_path=str(path), width=size[0], height=size[1]
    )
    surface = pygame.image.load(io.BytesIO(bytes(png))).convert_alpha()
    if surface.get_size() != size:
        surface = pygame.transform.smoothscale(surface, size)
    return surface
