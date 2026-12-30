"""Test double of ``Screen`` that records what a scene draws."""

from typing import Any

from yunque_core.pixel_sprite import PixelSprite


class RecordingScreen:
    """``Screen`` that records every call instead of drawing.

    Each entry of ``calls`` is the name of the method followed by its arguments, in the
    order of the signature.
    """

    def __init__(self) -> None:
        """Start with no recorded calls."""
        self.calls: list[tuple[Any, ...]] = []

    def clear(self, color: int) -> None:
        """Record a ``clear`` call."""
        self.calls.append(("clear", color))

    def text(self, x: int, y: int, text: str, color: int) -> None:
        """Record a ``text`` call."""
        self.calls.append(("text", x, y, text, color))

    def rect(self, x: int, y: int, width: int, height: int, color: int) -> None:
        """Record a ``rect`` call."""
        self.calls.append(("rect", x, y, width, height, color))

    def rectb(self, x: int, y: int, width: int, height: int, color: int) -> None:
        """Record a ``rectb`` call."""
        self.calls.append(("rectb", x, y, width, height, color))

    def sprite(self, x: int, y: int, sprite: PixelSprite, frame: int, flipped: bool) -> None:
        """Record a ``sprite`` call."""
        self.calls.append(("sprite", x, y, sprite, frame, flipped))
