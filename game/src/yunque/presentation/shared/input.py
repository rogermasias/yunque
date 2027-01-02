"""Actions of the player, read from the keyboard and the mouse."""

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Final

import pyxel

_CONFIRM_KEYS: Final = (pyxel.KEY_RETURN, pyxel.KEY_KP_ENTER, pyxel.KEY_SPACE)
_SUBMIT_KEYS: Final = (pyxel.KEY_RETURN, pyxel.KEY_KP_ENTER)

# Frames that Backspace has to be held before repeating, and frames between repetitions.
_ERASE_HOLD_FRAMES: Final = 15
_ERASE_REPEAT_FRAMES: Final = 2


class FunctionKey(StrEnum):
    """Function keys that the game listens to."""

    F2 = "F2"
    F3 = "F3"
    F4 = "F4"


_FUNCTION_KEYS: Final = (
    (pyxel.KEY_F2, FunctionKey.F2),
    (pyxel.KEY_F3, FunctionKey.F3),
    (pyxel.KEY_F4, FunctionKey.F4),
)


@dataclass(frozen=True)
class InputState:
    """What the player has asked for on the current frame.

    Attributes:
        confirm: Whether the confirm action has just been pressed.
        text: Characters typed on this frame. It may be part of a password, so it is
            left out of ``repr``.
        erase: Whether the last character has to be deleted.
        next_field: Whether the player has asked to move to the next field.
        submit: Whether the player has asked to send the form.
        pointer: Position of the mouse, or ``None`` when it is outside the window.
        click: Whether the left mouse button has just been pressed.
        function_keys: Function keys that have just been pressed.
    """

    confirm: bool
    text: str = field(default="", repr=False)
    erase: bool = False
    next_field: bool = False
    submit: bool = False
    pointer: tuple[int, int] | None = None
    click: bool = False
    function_keys: frozenset[FunctionKey] = frozenset()


def _read_pointer() -> tuple[int, int] | None:
    """Return the position of the mouse, or ``None`` when it is outside the window."""
    x, y = pyxel.mouse_x, pyxel.mouse_y
    if 0 <= x < pyxel.width and 0 <= y < pyxel.height:
        return x, y
    return None


def read_input() -> InputState:
    """Read the keys and the mouse of the current Pyxel frame.

    ``confirm`` is true on the frame in which Enter (main or numeric keypad) or Space
    is pressed; holding the key does not repeat it. ``submit`` is the same but only with
    Enter, ``next_field`` is Tab, and ``erase`` is Backspace, which does repeat while it
    is held. ``text`` holds the characters typed on this frame.

    ``pointer`` is the position of the mouse, ``None`` outside the window. ``click`` is
    true on the frame in which the left button is pressed, and ``function_keys`` holds
    F2, F3 and F4 on the frame in which they are pressed; neither repeats while held.
    """
    return InputState(
        confirm=any(pyxel.btnp(key) for key in _CONFIRM_KEYS),
        text=pyxel.input_text,
        erase=pyxel.btnp(pyxel.KEY_BACKSPACE, _ERASE_HOLD_FRAMES, _ERASE_REPEAT_FRAMES),
        next_field=pyxel.btnp(pyxel.KEY_TAB),
        submit=any(pyxel.btnp(key) for key in _SUBMIT_KEYS),
        pointer=_read_pointer(),
        click=pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT),
        function_keys=frozenset(name for key, name in _FUNCTION_KEYS if pyxel.btnp(key)),
    )
