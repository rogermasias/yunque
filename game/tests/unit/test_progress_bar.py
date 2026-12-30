"""Tests of the progress bar, drawn on a recording screen."""

import pytest
from recording_screen import RecordingScreen

from yunque.presentation.shared.progress_bar import draw_progress_bar, filled_width

FILL = 11
BORDER = 7


def draw(percent: int, width: int = 102, height: int = 8) -> list[tuple[str | int, ...]]:
    """Draw a bar at (10, 20) and return the recorded calls."""
    screen = RecordingScreen()
    draw_progress_bar(screen, 10, 20, width, height, percent, FILL, BORDER)
    return screen.calls


@pytest.mark.parametrize(
    ("width", "percent", "expected"),
    [
        (100, 0, 0),
        (100, 1, 1),
        (100, 50, 50),
        (100, 99, 99),
        (100, 100, 100),
        (37, 100, 37),
        (0, 50, 0),
    ],
)
def test_filled_width_is_proportional_to_the_percent(
    width: int, percent: int, expected: int
) -> None:
    """pantalla-de-carga R1.2: the fill is proportional to the progress."""
    assert filled_width(width, percent) == expected


@pytest.mark.parametrize(
    ("width", "percent", "expected"),
    [(10, 99, 9), (10, 5, 0), (3, 50, 1), (150, 1, 1), (7, 33, 2)],
)
def test_filled_width_rounds_down(width: int, percent: int, expected: int) -> None:
    """pantalla-de-carga R1.2: a partial pixel is not filled."""
    assert filled_width(width, percent) == expected


@pytest.mark.parametrize(
    ("percent", "expected"),
    [(-1, 0), (-500, 0), (101, 40), (1000, 40)],
)
def test_filled_width_limits_the_percent_to_0_and_100(percent: int, expected: int) -> None:
    """pantalla-de-carga R1.2: the fill never leaves the bar."""
    assert filled_width(40, percent) == expected


@pytest.mark.parametrize(
    ("percent", "fill_width"),
    [(1, 1), (50, 50), (99, 99), (100, 100)],
)
def test_draws_the_border_and_the_fill_one_pixel_inside(percent: int, fill_width: int) -> None:
    """pantalla-de-carga R1.2: the bar is a border with the fill inside it."""
    assert draw(percent) == [
        ("rectb", 10, 20, 102, 8, BORDER),
        ("rect", 11, 21, fill_width, 6, FILL),
    ]


@pytest.mark.parametrize(("percent", "width"), [(0, 102), (-20, 102), (5, 12), (100, 2)])
def test_draws_only_the_border_when_the_fill_has_no_width(percent: int, width: int) -> None:
    """pantalla-de-carga R1.2: with a fill of width 0 no rectangle is filled."""
    assert draw(percent, width=width) == [("rectb", 10, 20, width, 8, BORDER)]


def test_fill_is_limited_to_the_inside_of_the_border_above_100() -> None:
    """pantalla-de-carga R1.2: a percent above 100 draws a full bar, not a longer one."""
    assert draw(250)[1:] == [("rect", 11, 21, 100, 6, FILL)]


@pytest.mark.parametrize("width", [0, 1])
def test_a_bar_narrower_than_its_border_draws_no_fill(width: int) -> None:
    """pantalla-de-carga R1.2: with no room inside the border nothing is filled."""
    assert draw(100, width=width) == [("rectb", 10, 20, width, 8, BORDER)]
