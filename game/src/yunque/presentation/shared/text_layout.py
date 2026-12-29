"""Placement of text written with the built-in font of Pyxel."""

from typing import Final

CHAR_WIDTH: Final = 4
"""Width in pixels of each character of the built-in Pyxel font."""


def centered_x(text: str, area_width: int) -> int:
    """Return the ``x`` that centers ``text`` in an area that starts at 0.

    The result is rounded down and is negative if the text is wider than the area.
    """
    return (area_width - len(text) * CHAR_WIDTH) // 2
