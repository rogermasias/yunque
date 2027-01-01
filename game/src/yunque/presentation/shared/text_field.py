"""Single-line text field."""

from dataclasses import dataclass
from typing import Final

from yunque.presentation.shared.screen import Screen

# Pixels from the corner of the box to the content; the same margin is kept on the right.
_PADDING_X: Final = 3
_PADDING_Y: Final = 2

_MASK: Final = "*"
_CURSOR: Final = "_"


class TextField:
    """Text that the player types and erases at its end, up to a maximum length.

    The content is never part of ``repr``, since it may be a password.
    """

    def __init__(self, max_length: int, masked: bool = False) -> None:
        """Start empty.

        ``max_length`` is the largest number of characters that the field holds. A
        ``masked`` field is drawn without showing what has been typed.
        """
        self._max_length = max_length
        self._masked = masked
        self._text = ""

    @property
    def text(self) -> str:
        """What has been typed, without masking."""
        return self._text

    @property
    def masked(self) -> bool:
        """Whether the content is hidden when drawn."""
        return self._masked

    def type(self, text: str) -> None:
        """Add the printable characters of ``text`` at the end, in order.

        Characters that are not printable, or that do not fit in the maximum length,
        are discarded.
        """
        printable = "".join(character for character in text if character.isprintable())
        self._text = (self._text + printable)[: self._max_length]

    def erase(self) -> None:
        """Delete the last character. It does nothing if the field is empty."""
        self._text = self._text[:-1]

    def clear(self) -> None:
        """Delete the whole content."""
        self._text = ""


@dataclass(frozen=True)
class TextFieldStyle:
    """Palette indexes used to draw a text field.

    Attributes:
        text_color: Color of the content and of the cursor.
        border_color: Color of the border when the field is not the active one.
        active_border_color: Color of the border of the active field.
    """

    text_color: int
    border_color: int
    active_border_color: int


def _visible_end(screen: Screen, content: str, cursor: str, width: int) -> str:
    """Longest end of ``content`` that, followed by ``cursor``, fits in ``width`` pixels."""
    for start in range(len(content)):
        if screen.text_width(content[start:] + cursor) <= width:
            return content[start:]
    return ""


def draw_text_field(
    screen: Screen,
    field: TextField,
    x: int,
    y: int,
    width: int,
    height: int,
    active: bool,
    style: TextFieldStyle,
) -> None:
    """Draw ``field`` in a box of ``width`` by ``height`` pixels with its corner at ``(x, y)``.

    A masked field shows one asterisk per character. The active field has a cursor after
    the content. When the content does not fit, its final part is shown.
    """
    border_color = style.active_border_color if active else style.border_color
    screen.rectb(x, y, width, height, border_color)
    content = _MASK * len(field.text) if field.masked else field.text
    cursor = _CURSOR if active else ""
    line = _visible_end(screen, content, cursor, width - 2 * _PADDING_X) + cursor
    screen.text(x + _PADDING_X, y + _PADDING_Y, line, style.text_color)
