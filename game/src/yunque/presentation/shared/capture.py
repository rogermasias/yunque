"""Protection against the screen captures of Pyxel."""

import pyxel


def block_capture() -> None:
    """Release the Alt key and discard the screen recording of Pyxel.

    Called on each frame of a private scene, so that its capture shortcuts do
    nothing and none of its images stay in the recording.
    """
    pyxel.set_btn(pyxel.KEY_ALT, False)
    pyxel.reset_screencast()
