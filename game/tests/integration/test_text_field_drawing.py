"""Tests of the text field drawn with the font of the game on a headless Pyxel."""

from typing import Final

import pytest
import pyxel

from yunque.main import FONT_PATH
from yunque.presentation.shared.screen import PyxelScreen
from yunque.presentation.shared.text_field import TextField, TextFieldStyle, draw_text_field

pytestmark = pytest.mark.usefixtures("headless_pyxel")

BACKGROUND: Final = 1
TEXT_COLOR: Final = 7
STYLE: Final = TextFieldStyle(text_color=TEXT_COLOR, border_color=5, active_border_color=10)
X: Final = 4
Y: Final = 10
WIDTH: Final = 50
HEIGHT: Final = 14


@pytest.mark.parametrize("active", [True, False], ids=["active", "inactive"])
@pytest.mark.parametrize(
    ("text", "masked"),
    [
        ("M" * 254, False),
        ("ana@example.com " * 8, False),
        ("ÁÉÍÓÚÜÑgjpqy|@_€" * 8, False),
        ("a" * 128, True),
    ],
    ids=["wide", "email_with_spaces", "tall_and_low", "masked"],
)
def test_a_long_content_is_painted_inside_its_box(text: str, masked: bool, active: bool) -> None:
    """inicio-de-sesion R2.8: with the font of the game, nothing is painted outside the field."""
    field = TextField(254, masked=masked)
    field.type(text)
    screen = PyxelScreen(FONT_PATH)
    pyxel.cls(BACKGROUND)

    draw_text_field(screen, field, X, Y, WIDTH, HEIGHT, active, STYLE)

    painted = {
        (x, y)
        for x in range(pyxel.width)
        for y in range(pyxel.height)
        if pyxel.screen.pget(x, y) != BACKGROUND
    }
    assert any(pyxel.screen.pget(x, y) == TEXT_COLOR for x, y in painted)
    assert all(X <= x < X + WIDTH and Y <= y < Y + HEIGHT for x, y in painted)


@pytest.mark.parametrize("maximum", [254, 128], ids=["email", "password"])
def test_the_maximum_counts_characters_and_not_bytes(maximum: int) -> None:
    """inicio-de-sesion R2.7: letters of two or four bytes count as one character each."""
    field = TextField(maximum)

    field.type("ñ" * (maximum - 1) + "😀ñ")

    assert field.text == "ñ" * (maximum - 1) + "😀"
