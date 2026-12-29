"""Drawing surface used by the scenes, and its Pyxel adapter."""

from typing import Protocol

import pyxel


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


class PyxelScreen:
    """``Screen`` that draws on the Pyxel window."""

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
