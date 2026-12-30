"""Placement of text written with the built-in font of Pyxel."""

from typing import Final

from yunque.presentation.shared.screen import Screen

CHAR_WIDTH: Final = 4
"""Width in pixels of each character of the built-in Pyxel font."""


def centered_x(text: str, area_width: int) -> int:
    """Return the ``x`` that centers ``text`` in an area that starts at 0.

    The result is rounded down and is negative if the text is wider than the area.
    """
    return (area_width - len(text) * CHAR_WIDTH) // 2


def draw_centered_text(screen: Screen, text: str, y: int, area_width: int, color: int) -> None:
    """Write ``text`` on line ``y``, centered in an area that starts at 0."""
    screen.text(centered_x(text, area_width), y, text, color)
