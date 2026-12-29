"""Tests of ``PyxelScreen``, reading back the pixels of a headless Pyxel screen."""

import pytest
import pyxel

from yunque.presentation.shared.progress_bar import draw_progress_bar
from yunque.presentation.shared.screen import PyxelScreen, Screen
from yunque.presentation.shared.text_layout import CHAR_WIDTH

pytestmark = pytest.mark.usefixtures("headless_pyxel")

BACKGROUND = 1
# Region of 4 x 2 pixels without horizontal symmetry. Color 0 is used as transparent.
PATTERN = ["2304", "5006"]
PATTERN_U = 8
PATTERN_V = 16


@pytest.fixture
def screen() -> Screen:
    """Adapter under test, over a screen already filled with the background color."""
    pyxel.cls(BACKGROUND)
    return PyxelScreen()


@pytest.fixture
def pattern_bank() -> int:
    """Load the pattern in image bank 1 and return the bank."""
    pyxel.images[1].cls(0)
    pyxel.images[1].set(PATTERN_U, PATTERN_V, PATTERN)
    return 1


def pixels(x: int, y: int, width: int, height: int) -> list[list[int]]:
    """Colors of a region of the screen, by rows."""
    return [
        [pyxel.screen.pget(column, row) for column in range(x, x + width)]
        for row in range(y, y + height)
    ]


def painted(color: int) -> set[tuple[int, int]]:
    """Coordinates of every pixel of the screen that has ``color``."""
    return {
        (x, y)
        for x in range(pyxel.width)
        for y in range(pyxel.height)
        if pyxel.screen.pget(x, y) == color
    }


def test_clear_fills_the_whole_screen(screen: Screen) -> None:
    """pantalla-de-carga R1.2: clearing fills every pixel with the color."""
    screen.clear(5)

    assert len(painted(5)) == pyxel.width * pyxel.height


def test_text_is_written_at_the_given_position(screen: Screen) -> None:
    """pantalla-de-carga R1.2: the text is drawn with the built-in font."""
    pyxel.text(10, 20, "Ab", 7)
    expected = painted(7)
    pyxel.cls(BACKGROUND)

    screen.text(10, 20, "Ab", 7)

    assert expected
    assert painted(7) == expected


def test_rect_is_filled(screen: Screen) -> None:
    """pantalla-de-carga R1.2: the fill of the bar is a filled rectangle."""
    screen.rect(3, 4, 5, 3, 9)

    assert painted(9) == {(x, y) for x in range(3, 8) for y in range(4, 7)}


def test_rectb_draws_only_the_border(screen: Screen) -> None:
    """pantalla-de-carga R1.2: the border of the bar leaves the inside untouched."""
    screen.rectb(3, 4, 5, 4, 9)

    assert painted(9) == {
        (x, y) for x in range(3, 8) for y in range(4, 8) if x in (3, 7) or y in (4, 7)
    }
    assert pyxel.screen.pget(5, 5) == BACKGROUND


def test_sprite_draws_the_region_of_the_bank_without_the_transparent_color(
    screen: Screen, pattern_bank: int
) -> None:
    """pantalla-de-carga R1.2: the image is drawn and its transparent color is not."""
    screen.sprite(10, 12, pattern_bank, PATTERN_U, PATTERN_V, 4, 2, 0)

    assert pixels(10, 12, 4, 2) == [[2, 3, BACKGROUND, 4], [5, BACKGROUND, BACKGROUND, 6]]


def test_sprite_uses_the_given_transparent_color(screen: Screen, pattern_bank: int) -> None:
    """pantalla-de-carga R1.2: any color of the palette can be the transparent one."""
    screen.sprite(10, 12, pattern_bank, PATTERN_U, PATTERN_V, 4, 2, 3)

    assert pixels(10, 12, 4, 2) == [[2, BACKGROUND, 0, 4], [5, 0, 0, 6]]


def test_sprite_with_negative_width_is_flipped(screen: Screen, pattern_bank: int) -> None:
    """pantalla-de-carga R5.2: the creature is drawn facing the other way."""
    screen.sprite(10, 12, pattern_bank, PATTERN_U, PATTERN_V, -4, 2, 0)

    assert pixels(10, 12, 4, 2) == [[4, BACKGROUND, 3, 2], [6, BACKGROUND, BACKGROUND, 5]]


@pytest.mark.parametrize("height", [1, 2])
def test_bar_without_inner_height_paints_no_fill(screen: Screen, height: int) -> None:
    """pantalla-de-carga R1.2: a bar as thin as its border only shows the border."""
    draw_progress_bar(screen, 3, 4, 10, height, 100, 9, 7)

    assert painted(9) == set()


def test_progress_bar_is_painted_with_a_one_pixel_border(screen: Screen) -> None:
    """pantalla-de-carga R1.2: the bar on screen is a border and a partial fill inside."""
    draw_progress_bar(screen, 3, 4, 12, 5, 50, 9, 7)

    assert painted(9) == {(x, y) for x in range(4, 9) for y in range(5, 8)}
    assert painted(7) == {
        (x, y) for x in range(3, 15) for y in range(4, 9) if x in (3, 14) or y in (4, 8)
    }


def test_char_width_is_the_width_of_the_built_in_font(screen: Screen) -> None:
    """pantalla-de-carga R1.2: the centering uses the real width of each character."""
    assert CHAR_WIDTH == pyxel.FONT_WIDTH
    screen.text(0, 0, "MMMM", 7)

    assert 3 * CHAR_WIDTH <= max(x for x, _ in painted(7)) < 4 * CHAR_WIDTH
