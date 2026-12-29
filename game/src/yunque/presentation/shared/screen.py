"""Drawing surface used by the scenes, and its Pyxel adapter."""

from typing import Protocol

import pyxel

from yunque_core.pixel_sprite import TRANSPARENT_PIXEL, PixelSprite

# Index of an extra color added after the 16 of the palette, so that all of them can be painted.
_TRANSPARENT_COLOR = 16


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

    def rect(self, x: int, y: int, width: int, height: int, color: int) -> None:
        """Draw a filled rectangle."""
        ...

    def rectb(self, x: int, y: int, width: int, height: int, color: int) -> None:
        """Draw only the border of a rectangle."""
        ...

    def sprite(
        self,
        x: int,
        y: int,
        bank: int,
        u: int,
        v: int,
        width: int,
        height: int,
        transparent_color: int,
    ) -> None:
        """Draw at ``(x, y)`` the region at ``(u, v)`` of the image bank ``bank``.

        A negative ``width`` draws the image flipped horizontally. Pixels of
        ``transparent_color`` are not drawn.
        """
        ...

    def pixel_sprite(self, x: int, y: int, sprite: PixelSprite, frame: int, flipped: bool) -> None:
        """Draw frame ``frame`` of ``sprite`` with its top-left corner at ``(x, y)``.

        ``flipped`` mirrors it horizontally within the same rectangle. Transparent
        pixels are not drawn. Raises ``ValueError`` if ``frame`` is out of range.
        """
        ...


class PyxelScreen:
    """``Screen`` that draws on the Pyxel window."""

    def __init__(self) -> None:
        """Start with no frame images. It does not need ``pyxel.init`` yet."""
        # Keyed by the rows of the frame, so equal drawings share their image.
        self._images: dict[tuple[str, ...], pyxel.Image] = {}

    def clear(self, color: int) -> None:
        """Fill the whole screen with ``color``."""
        pyxel.cls(color)

    def text(self, x: int, y: int, text: str, color: int) -> None:
        """Write ``text`` with its top-left corner at ``(x, y)``."""
        pyxel.text(x, y, text, color)

    def rect(self, x: int, y: int, width: int, height: int, color: int) -> None:
        """Draw a filled rectangle."""
        pyxel.rect(x, y, width, height, color)

    def rectb(self, x: int, y: int, width: int, height: int, color: int) -> None:
        """Draw only the border of a rectangle."""
        pyxel.rectb(x, y, width, height, color)

    def sprite(
        self,
        x: int,
        y: int,
        bank: int,
        u: int,
        v: int,
        width: int,
        height: int,
        transparent_color: int,
    ) -> None:
        """Draw at ``(x, y)`` the region at ``(u, v)`` of the image bank ``bank``.

        A negative ``width`` draws the image flipped horizontally. Pixels of
        ``transparent_color`` are not drawn.
        """
        pyxel.blt(x, y, bank, u, v, width, height, transparent_color)

    def pixel_sprite(self, x: int, y: int, sprite: PixelSprite, frame: int, flipped: bool) -> None:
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
