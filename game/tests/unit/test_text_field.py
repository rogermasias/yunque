"""Tests of the text field, drawn on a recording screen."""

from typing import Final

import pytest
from recording_screen import RecordingScreen

from yunque.presentation.shared.text_field import TextField, TextFieldStyle, draw_text_field

X: Final = 10
Y: Final = 20
HEIGHT: Final = 14
TEXT_COLOR: Final = 7
BORDER_COLOR: Final = 5
ACTIVE_BORDER_COLOR: Final = 10
STYLE: Final = TextFieldStyle(
    text_color=TEXT_COLOR,
    border_color=BORDER_COLOR,
    active_border_color=ACTIVE_BORDER_COLOR,
)
# Pixels of the width that the content cannot use.
MARGIN: Final = 6
SECRET: Final = "S3cr3t ñ@Zq"


class ProportionalScreen(RecordingScreen):
    """``RecordingScreen`` with a font whose characters have different widths."""

    WIDTHS: Final = {"i": 2, "M": 9, "*": 3, "_": 4}

    def text_width(self, text: str) -> int:
        """Sum of the widths of the characters of ``text``."""
        return sum(self.WIDTHS.get(character, 10) for character in text)


def field_with(text: str, max_length: int = 254, masked: bool = False) -> TextField:
    """Create a field and type ``text`` in it."""
    field = TextField(max_length, masked=masked)
    field.type(text)
    return field


def draw(
    field: TextField, width: int, active: bool, screen: RecordingScreen | None = None
) -> RecordingScreen:
    """Draw ``field`` at ``(X, Y)`` and return the screen with the recorded calls."""
    screen = screen or RecordingScreen()
    draw_text_field(screen, field, X, Y, width, HEIGHT, active, STYLE)
    return screen


def shown(screen: RecordingScreen) -> str:
    """Line written inside the box, joining its pieces from left to right.

    It checks that the line starts at the text position and that its pieces are adjacent.
    """
    pieces = sorted(
        (call for call in screen.calls if call[0] == "text" and call[3]),
        key=lambda call: int(call[1]),
    )
    line = ""
    for _, x, y, text, color in pieces:
        assert (x, y, color) == (X + 3 + screen.text_width(line), Y + 2, TEXT_COLOR)
        line += text
    return line


def test_a_new_field_is_empty_and_not_masked() -> None:
    """inicio-de-sesion R2.2: a field starts with nothing written."""
    field = TextField(10)

    assert field.text == ""
    assert field.masked is False


def test_a_masked_field_says_so() -> None:
    """inicio-de-sesion R2.6: the password field is a masked one."""
    assert TextField(128, masked=True).masked is True


def test_typing_adds_at_the_end() -> None:
    """inicio-de-sesion R2.2: each batch of characters goes after the previous ones."""
    field = TextField(254)

    field.type("ho")
    field.type("la")
    field.type("")
    field.type("!")

    assert field.text == "hola!"


@pytest.mark.parametrize(
    "text",
    [" ", "@", "á", "É", "ü", "ñ", "Ñ", "a b@ñandú.es"],
    ids=["space", "at", "a_acute", "e_acute", "u_umlaut", "enye", "upper_enye", "mixed"],
)
def test_typing_accepts_spaces_at_signs_accents_and_enye(text: str) -> None:
    """inicio-de-sesion R2.2: space, ``@``, accented letters and ``ñ`` are written."""
    assert field_with(text).text == text


@pytest.mark.parametrize(
    "control",
    ["\t", "\n", "\r", "\0", "\b", "\x1b", "\x7f", "\u200b"],
    ids=["tab", "newline", "return", "null", "backspace", "escape", "delete", "zero_width"],
)
def test_typing_discards_characters_that_are_not_printable(control: str) -> None:
    """inicio-de-sesion R2.2: only the characters that can be written are added."""
    field = field_with(f"{control}a{control}{control}b{control}")

    assert field.text == "ab"


@pytest.mark.parametrize(("text", "left"), [("abc", "ab"), ("añ", "a"), ("a ", "a"), ("a", "")])
def test_erase_removes_the_last_character(text: str, left: str) -> None:
    """inicio-de-sesion R2.4: Backspace deletes the last character, also a two-byte one."""
    field = field_with(text)

    field.erase()

    assert field.text == left


def test_erasing_an_empty_field_does_nothing() -> None:
    """inicio-de-sesion R2.4: there is nothing to delete in an empty field."""
    field = TextField(5)

    field.erase()
    field.erase()
    field.type("a")

    assert field.text == "a"


def test_clear_empties_the_field_and_lets_it_be_written_again() -> None:
    """inicio-de-sesion R2.2: after emptying a field, writing starts from the beginning."""
    field = field_with("abc", max_length=3)

    field.clear()

    assert field.text == ""
    field.type("xyz")
    assert field.text == "xyz"


def test_clearing_an_empty_field_does_nothing() -> None:
    """inicio-de-sesion R2.2: emptying an empty field is not an error."""
    field = TextField(3)

    field.clear()

    assert field.text == ""


@pytest.mark.parametrize("maximum", [254, 128], ids=["email", "password"])
def test_a_field_holds_up_to_its_maximum_typing_one_by_one(maximum: int) -> None:
    """inicio-de-sesion R2.7: the last character that fits is added and the next one is not."""
    field = field_with("a" * (maximum - 1), max_length=maximum)

    field.type("b")
    assert field.text == "a" * (maximum - 1) + "b"

    field.type("c")
    assert field.text == "a" * (maximum - 1) + "b"


@pytest.mark.parametrize("maximum", [254, 128], ids=["email", "password"])
def test_a_single_batch_longer_than_the_maximum_is_cut(maximum: int) -> None:
    """inicio-de-sesion R2.7: one character over the maximum is discarded."""
    field = field_with("a" * maximum + "b", max_length=maximum)

    assert field.text == "a" * maximum


def test_a_batch_that_crosses_the_maximum_keeps_its_first_characters() -> None:
    """inicio-de-sesion R2.7: only the characters that fit are added, in order."""
    field = field_with("a" * 126, max_length=128)

    field.type("bcdef")

    assert field.text == "a" * 126 + "bc"


def test_discarded_characters_do_not_count_for_the_maximum() -> None:
    """inicio-de-sesion R2.7: the maximum counts only what is written."""
    assert field_with("\t\na\0b\tc", max_length=2).text == "ab"


def test_a_full_field_accepts_a_character_after_erasing() -> None:
    """inicio-de-sesion R2.7: the maximum limits the content, not the number of key presses."""
    field = field_with("abc", max_length=3)

    field.erase()
    field.type("de")

    assert field.text == "abd"


@pytest.mark.parametrize(
    ("active", "color"),
    [(True, ACTIVE_BORDER_COLOR), (False, BORDER_COLOR)],
    ids=["active", "inactive"],
)
def test_the_border_tells_which_field_is_the_active_one(active: bool, color: int) -> None:
    """inicio-de-sesion R2.8: the box of the field has the color of its state."""
    screen = draw(field_with("abc"), width=100, active=active)

    borders = [call for call in screen.calls if call[0] == "rectb"]
    assert borders == [("rectb", X, Y, 100, HEIGHT, color)]


@pytest.mark.parametrize(("active", "line"), [(True, "abc_"), (False, "abc")])
def test_the_content_is_written_inside_the_box_with_a_cursor_if_active(
    active: bool, line: str
) -> None:
    """inicio-de-sesion R2.2: what is written is seen, with the cursor at its end."""
    assert shown(draw(field_with("abc"), width=100, active=active)) == line


@pytest.mark.parametrize(("active", "line"), [(True, "_"), (False, "")])
def test_an_empty_field_shows_only_the_cursor_if_active(active: bool, line: str) -> None:
    """inicio-de-sesion R2.8: an empty field has no content to show."""
    assert shown(draw(TextField(10), width=100, active=active)) == line


@pytest.mark.parametrize("active", [True, False], ids=["active", "inactive"])
def test_a_masked_field_shows_one_asterisk_per_character(active: bool) -> None:
    """inicio-de-sesion R2.6: the password is seen as asterisks, but it is kept as written."""
    field = field_with(SECRET, max_length=128, masked=True)

    screen = draw(field, width=200, active=active)

    assert shown(screen) == "*" * len(SECRET) + ("_" if active else "")
    assert field.text == SECRET


@pytest.mark.parametrize("width", [31, 200], ids=["cut", "whole"])
def test_no_drawing_call_of_a_masked_field_carries_the_secret(width: int) -> None:
    """inicio-de-sesion R2.6: nothing of the password reaches the screen."""
    field = field_with(SECRET, max_length=128, masked=True)

    screen = draw(field, width=width, active=True)

    written = [call[3] for call in screen.calls if call[0] == "text"]
    assert written
    assert all(set(text) <= {"*", "_"} for text in written)


@pytest.mark.parametrize(
    ("text", "width", "active", "line"),
    [
        ("abcd", MARGIN + 25, True, "abcd_"),
        ("abcd", MARGIN + 24, True, "bcd_"),
        ("abcdefgh", MARGIN + 25, True, "efgh_"),
        ("abcde", MARGIN + 25, False, "abcde"),
        ("abcde", MARGIN + 24, False, "bcde"),
        ("abcdefgh", MARGIN + 25, False, "defgh"),
        ("abc", MARGIN + 5, True, "_"),
        ("abc", MARGIN + 5, False, "c"),
    ],
    ids=[
        "active_fits_exactly",
        "active_one_pixel_over",
        "active_long",
        "inactive_fits_exactly",
        "inactive_one_pixel_over",
        "inactive_long",
        "active_room_for_the_cursor_only",
        "inactive_room_for_one",
    ],
)
def test_a_long_content_shows_its_final_part(
    text: str, width: int, active: bool, line: str
) -> None:
    """inicio-de-sesion R2.8: the longest end that fits is shown, leaving room for the cursor."""
    field = field_with(text)

    assert shown(draw(field, width=width, active=active)) == line
    assert field.text == text


def test_the_final_part_is_measured_with_the_font_of_the_screen() -> None:
    """inicio-de-sesion R2.8: with characters of different widths, the pixels decide."""
    screen = draw(
        field_with("iiiMiii"), width=MARGIN + 19, active=True, screen=ProportionalScreen()
    )

    # "Miii_" is 19 pixels and "iMiii_" is 21.
    assert shown(screen) == "Miii_"


def test_a_masked_content_is_measured_as_asterisks() -> None:
    """inicio-de-sesion R2.6: what has to fit is what is shown, not the hidden text."""
    field = field_with("MMMMMM", masked=True)

    screen = draw(field, width=MARGIN + 16, active=True, screen=ProportionalScreen())

    # Four asterisks of 3 pixels and the cursor of 4.
    assert shown(screen) == "****_"


@pytest.mark.parametrize("width", [0, MARGIN, MARGIN + 4], ids=["zero", "margin", "under_a_char"])
@pytest.mark.parametrize("active", [True, False], ids=["active", "inactive"])
def test_a_box_where_no_character_fits_shows_no_content(width: int, active: bool) -> None:
    """inicio-de-sesion R2.8: with no room, none of the content is written."""
    screen = draw(field_with("abc"), width=width, active=active)

    assert shown(screen) in ({"", "_"} if active else {""})


@pytest.mark.parametrize("masked", [True, False], ids=["masked", "plain"])
def test_the_content_is_not_part_of_the_representation(masked: bool) -> None:
    """inicio-de-sesion R5.3: a field never writes its content in a log or an error."""
    field = field_with("marker-9f3k", masked=masked)

    assert "marker-9f3k" not in repr(field)
    assert "marker-9f3k" not in str(field)
