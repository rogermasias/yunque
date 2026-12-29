"""Actions of the player, read from the keyboard."""

from dataclasses import dataclass
from typing import Final

import pyxel

_CONFIRM_KEYS: Final = (pyxel.KEY_RETURN, pyxel.KEY_KP_ENTER, pyxel.KEY_SPACE)


@dataclass(frozen=True)
class InputState:
    """What the player has asked for on the current frame.

    Attributes:
        confirm: Whether the confirm action has just been pressed.
    """

    confirm: bool


def read_input() -> InputState:
    """Read the keys of the current Pyxel frame.

    ``confirm`` is true on the frame in which Enter (main or numeric keypad) or Space
    is pressed; holding the key does not repeat it.
    """
    return InputState(confirm=any(pyxel.btnp(key) for key in _CONFIRM_KEYS))
