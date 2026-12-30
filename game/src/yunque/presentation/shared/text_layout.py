"""Placement of text according to its width."""

from yunque.presentation.shared.screen import Screen


def centered_x(text_width: int, area_width: int) -> int:
    """Return the ``x`` that centers a text of ``text_width`` in an area that starts at 0.

    The result is rounded down and is negative if the text is wider than the area.
    """
    return (area_width - text_width) // 2


def draw_centered_text(screen: Screen, text: str, y: int, area_width: int, color: int) -> None:
    """Write ``text`` on line ``y``, centered in an area that starts at 0."""
    x = centered_x(screen.text_width(text), area_width)
    screen.text(x, y, text, color)
