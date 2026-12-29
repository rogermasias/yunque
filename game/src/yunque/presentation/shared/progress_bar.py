"""Horizontal progress bar."""

from typing import Final

from yunque.presentation.shared.screen import Screen

_MAX_PERCENT: Final = 100
_BORDER_WIDTH: Final = 1


def filled_width(width: int, percent: int) -> int:
    """Return how many of the ``width`` pixels are filled at ``percent``.

    ``percent`` is limited to the range from 0 to 100, and the result is rounded down.
    """
    return width * min(max(percent, 0), _MAX_PERCENT) // _MAX_PERCENT


def draw_progress_bar(
    screen: Screen,
    x: int,
    y: int,
    width: int,
    height: int,
    percent: int,
    fill_color: int,
    border_color: int,
) -> None:
    """Draw a bar of ``width`` by ``height`` pixels with its top-left corner at ``(x, y)``.

    The border takes the outer pixel and the fill goes inside it, proportional to
    ``percent``. No fill is drawn when its width is 0.
    """
    screen.rectb(x, y, width, height, border_color)
    fill_width = filled_width(width - 2 * _BORDER_WIDTH, percent)
    if fill_width > 0:
        screen.rect(
            x + _BORDER_WIDTH,
            y + _BORDER_WIDTH,
            fill_width,
            height - 2 * _BORDER_WIDTH,
            fill_color,
        )
