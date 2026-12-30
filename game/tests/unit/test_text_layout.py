"""Tests of the placement of text."""

import pytest
from recording_screen import RecordingScreen

from yunque.presentation.shared.text_layout import centered_x, draw_centered_text


@pytest.mark.parametrize(
    ("text", "area_width", "expected"),
    [
        ("abcd", 160, 72),
        ("a", 160, 78),
        ("abcdefgh", 32, 0),
    ],
)
def test_centers_the_text_in_the_area(text: str, area_width: int, expected: int) -> None:
    """pantalla-de-carga R1.2: the text is shown centered."""
    assert centered_x(text, area_width) == expected


def test_empty_text_is_placed_in_the_middle() -> None:
    """pantalla-de-carga R1.2: an empty text starts at half of the area."""
    assert centered_x("", 160) == 80


@pytest.mark.parametrize(("text", "area_width", "expected"), [("ab", 161, 76), ("", 7, 3)])
def test_odd_free_space_is_rounded_down(text: str, area_width: int, expected: int) -> None:
    """pantalla-de-carga R1.2: the spare pixel stays on the right."""
    assert centered_x(text, area_width) == expected


@pytest.mark.parametrize(("area_width", "expected"), [(10, -5), (11, -5)])
def test_text_wider_than_the_area_gives_a_negative_x(area_width: int, expected: int) -> None:
    """pantalla-de-carga R1.2: a text that does not fit overflows both sides."""
    assert centered_x("abcde", area_width) == expected


@pytest.mark.parametrize(
    ("text", "y", "area_width", "color", "x"),
    [("abcd", 93, 160, 7, 72), ("", 0, 7, 3, 3), ("abcde", 5, 10, 11, -5)],
)
def test_draw_centered_text_writes_once_at_the_centered_x(
    text: str, y: int, area_width: int, color: int, x: int
) -> None:
    """pantalla-de-carga R1.2: the text is written centered, on the given line."""
    screen = RecordingScreen()

    draw_centered_text(screen, text, y, area_width, color)

    assert screen.calls == [("text", x, y, text, color)]
