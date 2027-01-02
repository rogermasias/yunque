"""Horizontal bar of buttons, each with an icon, an optional label and a function key."""

from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from typing import Final

from yunque.presentation.shared.input import FunctionKey, InputState
from yunque.presentation.shared.screen import Screen
from yunque_core.pixel_sprite import PixelSprite

# Pixels between each side of a button and its content.
_PADDING: Final = 2
# Pixels between the icon and the texts of a button.
_CONTENT_GAP: Final = 2
# Pixels between buttons, and between the rightmost one and the edge of the bar.
_BUTTON_GAP: Final = 2
# Frames that the flash of an activated button lasts: half a second.
_FLASH_FRAMES: Final = 15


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
    """A visible button with its horizontal position and size.

    ``texts`` holds each text to draw with its ``x``, from left to right.
    """

    item: ToolbarItem
    x: int
    width: int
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
        self._pointer: tuple[int, int] | None = None
        self._flash_id: str | None = None
        self._flash_left = 0
        # Position of the marked button in ``_buttons``.
        self._marked: int | None = None

    def show(
        self,
        visible: Collection[str],
        show_text: bool = False,
        show_shortcut: bool = True,
    ) -> None:
        """Choose the buttons to show, by ``item_id``, and what each one displays.

        The order of ``visible`` does not matter. ``show_text`` adds the labels and
        ``show_shortcut`` the function keys. Any flash and mark end. Raises ``ValueError`` if an
        identifier is unknown, and then what was shown does not change.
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
        self._flash_left = 0
        self._marked = None

    def update(self, input_state: InputState) -> None:
        """Advance one frame, reacting to the mouse and the function keys.

        Keeps the position of the pointer and activates the button clicked or whose
        function key was pressed, which starts its flash. A key wins over a click.
        """
        self._pointer = input_state.pointer
        self._flash_left = max(self._flash_left - 1, 0)
        button = self._pressed_button(input_state) or self._clicked_button(input_state)
        if button is not None:
            self._activate(button)

    @property
    def has_marked(self) -> bool:
        """Whether there is a marked button."""
        return self._marked is not None

    def mark_next(self) -> bool:
        """Mark the next visible button, from right to left.

        Without a mark, the rightmost one is marked. Returns ``False`` when there is no
        button left to mark: after the leftmost one, which removes the mark, or when no
        button is visible.
        """
        following = 0 if self._marked is None else self._marked + 1
        self._marked = following if following < len(self._buttons) else None
        return self.has_marked

    def activate_marked(self) -> None:
        """Activate the marked button, which stays marked. Without a mark, do nothing.

        It starts the same flash as a click or a function key. Call it after ``update``
        so that it wins over both in the same frame.
        """
        if self._marked is not None:
            self._activate(self._buttons[self._marked])

    def draw(self, screen: Screen) -> None:
        """Draw the bar, its visible buttons and, on top of them, the pointer."""
        style = self._style
        screen.rect(0, 0, style.width, style.height, style.background_color)
        hovered = self._button_under_pointer()
        for index, button in enumerate(self._buttons):
            self._draw_button(screen, button, button == hovered, index == self._marked)
        if self._pointer is not None:
            screen.sprite(*self._pointer, self._pointer_icon, 0, False)

    def _draw_button(
        self, screen: Screen, button: _PlacedButton, hovered: bool, marked: bool
    ) -> None:
        """Draw the background and the border of ``button``, if any, and then its content."""
        style = self._style
        color = self._background_of(button, hovered)
        if color is not None:
            screen.rect(button.x, 0, button.width, style.height, color)
        if marked:
            screen.rectb(button.x, 0, button.width, style.height, style.marked_color)
        icon = button.item.icon
        icon_y = (style.height - icon.height) // 2
        screen.sprite(button.x + _PADDING, icon_y, icon, button.item.frame, False)
        for x, text in button.texts:
            screen.text(x, style.text_y, text, style.text_color)

    def _background_of(self, button: _PlacedButton, hovered: bool) -> int | None:
        """Color behind ``button``: the flash wins over the hover."""
        if self._flash_left and button.item.item_id == self._flash_id:
            return self._style.flash_color
        return self._style.hover_color if hovered else None

    def _button_under_pointer(self) -> _PlacedButton | None:
        """Visible button whose rectangle contains the pointer."""
        if self._pointer is None:
            return None
        px, py = self._pointer
        if not 0 <= py < self._style.height:
            return None
        return next((b for b in self._buttons if b.x <= px < b.x + b.width), None)

    def _pressed_button(self, input_state: InputState) -> _PlacedButton | None:
        """Visible button whose function key was pressed."""
        keys = input_state.function_keys
        return next((b for b in self._buttons if b.item.key in keys), None)

    def _clicked_button(self, input_state: InputState) -> _PlacedButton | None:
        """Visible button that was clicked."""
        return self._button_under_pointer() if input_state.click else None

    def _activate(self, button: _PlacedButton) -> None:
        """Start the flash of ``button``, replacing any other one."""
        self._flash_id = button.item.item_id
        self._flash_left = _FLASH_FRAMES

    def _place(self, item: ToolbarItem, texts: Sequence[str], right: int) -> _PlacedButton:
        """Position a button that shows ``texts`` and ends just before ``right``."""
        offsets = []
        width = _PADDING + item.icon.width
        for text in texts:
            width += _CONTENT_GAP
            offsets.append(width)
            width += self._text_width(text)
        width += _PADDING
        x = right - width
        return _PlacedButton(
            item, x, width, tuple((x + o, t) for o, t in zip(offsets, texts, strict=True))
        )
