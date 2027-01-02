"""Horizontal bar of buttons, each with an icon, an optional label and a function key."""

from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from typing import Final

from yunque.presentation.shared.input import FunctionKey
from yunque.presentation.shared.screen import Screen
from yunque_core.pixel_sprite import PixelSprite

# Pixels between each side of a button and its content.
_PADDING: Final = 2
# Pixels between the icon and the texts of a button.
_CONTENT_GAP: Final = 2
# Pixels between buttons, and between the rightmost one and the edge of the bar.
_BUTTON_GAP: Final = 2


@dataclass(frozen=True)
class ToolbarItem:
    """A button of the bar.

    ``key`` is the function key of the button, and its value is what is shown.
    ``frame`` is the frame of ``icon`` that is drawn.
    """

    item_id: str
    icon: PixelSprite
    label: str
    key: FunctionKey
    frame: int = 0


@dataclass(frozen=True)
class ToolbarStyle:
    """Size and colors of the bar. Colors are palette indexes.

    ``width`` and ``height`` are the size of the bar, and ``text_y`` is the line of the
    texts, from the top of the screen.
    """

    width: int
    height: int
    text_y: int
    background_color: int
    text_color: int
    hover_color: int
    flash_color: int
    marked_color: int


@dataclass(frozen=True)
class _PlacedButton:
    """A visible button with its horizontal positions.

    ``texts`` holds each text to draw with its ``x``, from left to right.
    """

    item: ToolbarItem
    x: int
    texts: tuple[tuple[int, str], ...]


class Toolbar:
    """Bar of buttons at the top of the screen, laid out from right to left."""

    def __init__(
        self,
        items: Sequence[ToolbarItem],
        style: ToolbarStyle,
        pointer_icon: PixelSprite,
        text_width: Callable[[str], int],
    ) -> None:
        """Create the bar with no visible button.

        ``items`` starts with the rightmost button, and that order never changes.
        ``text_width`` returns the width in pixels of a text.
        """
        self._items = tuple(items)
        self._style = style
        self._pointer_icon = pointer_icon
        self._text_width = text_width
        self._buttons: tuple[_PlacedButton, ...] = ()

    def show(
        self,
        visible: Collection[str],
        show_text: bool = False,
        show_shortcut: bool = True,
    ) -> None:
        """Choose the buttons to show, by ``item_id``, and what each one displays.

        The order of ``visible`` does not matter. ``show_text`` adds the labels and
        ``show_shortcut`` the function keys. Raises ``ValueError`` if an identifier is
        unknown, and then what was shown does not change.
        """
        unknown = set(visible) - {item.item_id for item in self._items}
        if unknown:
            raise ValueError(f"unknown toolbar items: {sorted(unknown)}")
        buttons = []
        right = self._style.width - _BUTTON_GAP
        for item in self._items:
            if item.item_id not in visible:
                continue
            texts = [item.label] if show_text else []
            if show_shortcut:
                texts.append(item.key.value)
            button = self._place(item, texts, right)
            buttons.append(button)
            right = button.x - _BUTTON_GAP
        self._buttons = tuple(buttons)

    def draw(self, screen: Screen) -> None:
        """Draw the background of the bar and its visible buttons."""
        style = self._style
        screen.rect(0, 0, style.width, style.height, style.background_color)
        for button in self._buttons:
            icon = button.item.icon
            icon_y = (style.height - icon.height) // 2
            screen.sprite(button.x + _PADDING, icon_y, icon, button.item.frame, False)
            for x, text in button.texts:
                screen.text(x, style.text_y, text, style.text_color)

    def _place(self, item: ToolbarItem, texts: Sequence[str], right: int) -> _PlacedButton:
        """Position a button that shows ``texts`` and ends just before ``right``."""
        offsets = []
        width = _PADDING + item.icon.width
        for text in texts:
            width += _CONTENT_GAP
            offsets.append(width)
            width += self._text_width(text)
        x = right - width - _PADDING
        return _PlacedButton(
            item, x, tuple((x + o, t) for o, t in zip(offsets, texts, strict=True))
        )
