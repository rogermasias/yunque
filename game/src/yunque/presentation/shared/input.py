"""Actions of the player, read from the keyboard."""

from dataclasses import dataclass, field
from typing import Final

import pyxel

_CONFIRM_KEYS: Final = (pyxel.KEY_RETURN, pyxel.KEY_KP_ENTER, pyxel.KEY_SPACE)
_SUBMIT_KEYS: Final = (pyxel.KEY_RETURN, pyxel.KEY_KP_ENTER)

# Frames that Backspace has to be held before repeating, and frames between repetitions.
_ERASE_HOLD_FRAMES: Final = 15
_ERASE_REPEAT_FRAMES: Final = 2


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
    """

    confirm: bool
    text: str = field(default="", repr=False)
    erase: bool = False
    next_field: bool = False
    submit: bool = False


def read_input() -> InputState:
    """Read the keys of the current Pyxel frame.

    ``confirm`` is true on the frame in which Enter (main or numeric keypad) or Space
    is pressed; holding the key does not repeat it. ``submit`` is the same but only with
    Enter, ``next_field`` is Tab, and ``erase`` is Backspace, which does repeat while it
    is held. ``text`` holds the characters typed on this frame.
    """
    return InputState(
        confirm=any(pyxel.btnp(key) for key in _CONFIRM_KEYS),
        text=pyxel.input_text,
        erase=pyxel.btnp(pyxel.KEY_BACKSPACE, _ERASE_HOLD_FRAMES, _ERASE_REPEAT_FRAMES),
        next_field=pyxel.btnp(pyxel.KEY_TAB),
        submit=any(pyxel.btnp(key) for key in _SUBMIT_KEYS),
    )
