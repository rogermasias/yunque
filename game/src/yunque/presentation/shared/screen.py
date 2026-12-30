"""Drawing surface used by the scenes, and its Pyxel adapter."""

import logging
from pathlib import Path
from typing import Final, Protocol

import pyxel

from yunque_core.pixel_sprite import TRANSPARENT_PIXEL, PixelSprite

# Index of an extra color added after the 16 of the palette, so that all of them can be painted.
_TRANSPARENT_COLOR = 16

# Size in pixels at which the font file of the texts is drawn.
_FONT_SIZE: Final = 10

# First and last character that the built-in font of Pyxel advances with; it skips the rest.
_BUILT_IN_FIRST: Final = "\u0020"
_BUILT_IN_LAST: Final = "\u007f"

_logger: Final = logging.getLogger(__name__)


def _load_font(font_path: Path) -> pyxel.Font | None:
    """Load the font file, or return ``None`` and log its name if it cannot be loaded."""
    try:
        return pyxel.Font(str(font_path), _FONT_SIZE)
    except Exception:
        # Neither the traceback nor the message of Pyxel: both contain the full path.
        _logger.warning("Could not load the font %s; using the built-in one", font_path.name)
        return None


def _built_in_width(text: str) -> int:
    """Width in pixels of a line of ``text`` with the built-in font of Pyxel."""
    advancing = sum(_BUILT_IN_FIRST <= character <= _BUILT_IN_LAST for character in text)
    return advancing * pyxel.FONT_WIDTH


def _add_transparent_color() -> None:
    """Add the transparent color to the palette, only once. Requires ``pyxel.init``."""
    if len(pyxel.colors) <= _TRANSPARENT_COLOR:
        pyxel.colors.append(0)


def _build_image(rows: tuple[str, ...]) -> pyxel.Image:
    """Create an image with the pixels of a frame, given as rows of color indexes."""
    image = pyxel.Image(len(rows[0]), len(rows))
    for y, row in enumerate(rows):
        for x, pixel in enumerate(row):
            color = _TRANSPARENT_COLOR if pixel == TRANSPARENT_PIXEL else int(pixel, 16)
            image.pset(x, y, color)
    return image


class Screen(Protocol):
    """Surface on which a scene draws itself. Colors are palette indexes."""

    def clear(self, color: int) -> None:
        """Fill the whole screen with ``color``."""
        ...

    def text(self, x: int, y: int, text: str, color: int) -> None:
        """Write ``text`` with its top-left corner at ``(x, y)``."""
        ...

    def text_width(self, text: str) -> int:
        """Width in pixels of ``text`` with the font in use."""
        ...

    def rect(self, x: int, y: int, width: int, height: int, color: int) -> None:
        """Draw a filled rectangle."""
        ...

    def rectb(self, x: int, y: int, width: int, height: int, color: int) -> None:
        """Draw only the border of a rectangle."""
        ...

    def sprite(self, x: int, y: int, sprite: PixelSprite, frame: int, flipped: bool) -> None:
        """Draw frame ``frame`` of ``sprite`` with its top-left corner at ``(x, y)``.

        ``flipped`` mirrors it horizontally within the same rectangle. Transparent
        pixels are not drawn. Raises ``ValueError`` if ``frame`` is out of range.
        """
        ...


class PyxelScreen:
    """``Screen`` that draws on the Pyxel window."""

    def __init__(self, font_path: Path | None = None) -> None:
        """Start with no frame images. It does not need ``pyxel.init`` yet.

        ``font_path`` is the font file for the texts; without it, the built-in font of
        Pyxel is used, and also if the file cannot be loaded.
        """
        self._font = None if font_path is None else _load_font(font_path)
        # Keyed by the rows of the frame, so equal drawings share their image.
        self._images: dict[tuple[str, ...], pyxel.Image] = {}

    def clear(self, color: int) -> None:
        """Fill the whole screen with ``color``."""
        pyxel.cls(color)

    def text(self, x: int, y: int, text: str, color: int) -> None:
        """Write ``text`` with its top-left corner at ``(x, y)``."""
        pyxel.text(x, y, text, color, self._font)

    def text_width(self, text: str) -> int:
        """Width in pixels of ``text`` with the font in use."""
        if self._font is None:
            return _built_in_width(text)
        return self._font.text_width(text)

    def rect(self, x: int, y: int, width: int, height: int, color: int) -> None:
        """Draw a filled rectangle."""
        pyxel.rect(x, y, width, height, color)

    def rectb(self, x: int, y: int, width: int, height: int, color: int) -> None:
        """Draw only the border of a rectangle."""
        pyxel.rectb(x, y, width, height, color)

    def sprite(self, x: int, y: int, sprite: PixelSprite, frame: int, flipped: bool) -> None:
        """Draw frame ``frame`` of ``sprite`` with its top-left corner at ``(x, y)``.

        ``flipped`` mirrors it horizontally within the same rectangle. Transparent
        pixels are not drawn. Raises ``ValueError`` if ``frame`` is out of range.
        """
        if not 0 <= frame < len(sprite.frames):
            raise ValueError(f"frame {frame} is out of range for {len(sprite.frames)} frames")
        _add_transparent_color()
        image = self._frame_image(sprite.frames[frame])
        width = -sprite.width if flipped else sprite.width
        pyxel.blt(x, y, image, 0, 0, width, sprite.height, _TRANSPARENT_COLOR)

    def _frame_image(self, rows: tuple[str, ...]) -> pyxel.Image:
        """Image with the pixels of ``rows``, built the first time and then reused."""
        image = self._images.get(rows)
        if image is None:
            image = self._images[rows] = _build_image(rows)
        return image
