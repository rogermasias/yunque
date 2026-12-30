"""Tests of the placement of text."""

import pytest
from recording_screen import RecordingScreen

from yunque.presentation.shared.text_layout import centered_x, draw_centered_text


@pytest.mark.parametrize(
    ("text_width", "area_width", "expected"),
    [
        (16, 160, 72),
        (4, 160, 78),
        (32, 32, 0),
    ],
)
def test_centers_the_text_in_the_area(text_width: int, area_width: int, expected: int) -> None:
    """pantalla-de-carga R1.2: the text is shown centered."""
    assert centered_x(text_width, area_width) == expected


def test_empty_text_is_placed_in_the_middle() -> None:
    """pantalla-de-carga R1.2: an empty text starts at half of the area."""
    assert centered_x(0, 160) == 80


@pytest.mark.parametrize(("text_width", "area_width", "expected"), [(8, 161, 76), (0, 7, 3)])
def test_odd_free_space_is_rounded_down(text_width: int, area_width: int, expected: int) -> None:
    """pantalla-de-carga R1.2: the spare pixel stays on the right."""
    assert centered_x(text_width, area_width) == expected


@pytest.mark.parametrize(("area_width", "expected"), [(10, -5), (11, -5)])
def test_text_wider_than_the_area_gives_a_negative_x(area_width: int, expected: int) -> None:
    """pantalla-de-carga R1.2: a text that does not fit overflows both sides."""
    assert centered_x(20, area_width) == expected


@pytest.mark.parametrize(
    ("text", "y", "area_width", "color", "x"),
    [("abcd", 93, 160, 7, 72), ("", 0, 7, 3, 3), ("abcde", 5, 10, 11, -5)],
)
def test_draw_centered_text_writes_once_at_the_centered_x(
    text: str, y: int, area_width: int, color: int, x: int
) -> None:
    """pantalla-de-carga R1.2: the text is written centered, on the given line."""
    screen = RecordingScreen(char_width=4)

    draw_centered_text(screen, text, y, area_width, color)

    assert screen.calls == [("text", x, y, text, color)]


@pytest.mark.parametrize(
    ("char_width", "text", "area_width", "x"),
    [
        (5, "abcd", 160, 70),
        (10, "abcd", 160, 60),
        (5, "abc", 160, 72),
        (5, "abcde", 10, -8),
    ],
    ids=["five-pixels", "ten-pixels", "odd-width", "wider-than-the-area"],
)
def test_draw_centered_text_uses_the_width_of_the_font_of_the_screen(
    char_width: int, text: str, area_width: int, x: int
) -> None:
    """textos-multiidioma R5.3: the text is centered with the width the screen gives."""
    screen = RecordingScreen(char_width=char_width)

    draw_centered_text(screen, text, 20, area_width, 7)

    assert screen.calls == [("text", x, 20, text, 7)]
