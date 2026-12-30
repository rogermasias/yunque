"""The drawing of a creature."""

from dataclasses import dataclass
from typing import Final

TRANSPARENT_PIXEL: Final = "."
PIXEL_COLORS: Final = "0123456789abcdef"

_MIN_SIDE: Final = 16
_MAX_SIDE: Final = 64
_SIDE_STEP: Final = 8
_MIN_FRAMES: Final = 1
_MAX_FRAMES: Final = 2
_ADMITTED_PIXELS: Final = frozenset(TRANSPARENT_PIXEL + PIXEL_COLORS)


class InvalidPixelSpriteError(ValueError):
    """A drawing does not meet the domain rules."""


@dataclass(frozen=True)
class PixelSprite:
    """An animated pixel drawing that can only exist if it meets the domain rules."""

    width: int
    height: int
    frames: tuple[tuple[str, ...], ...]

    def __post_init__(self) -> None:
        """Check the domain rules when the drawing is built.

        Only exact built-in types are admitted, so the drawing is immutable and
        hashable.

        Raises:
            InvalidPixelSpriteError: If a side or a frame breaks a rule. The
                message names the field and never includes the received value.
        """
        _check_side("width", self.width)
        _check_side("height", self.height)
        _check_frame_collection(self.frames)
        for index, frame in enumerate(self.frames):
            _check_frame(f"frames[{index}]", frame, self.width, self.height)


def _check_side(field: str, side: int) -> None:
    # An exact type check, because bool is a subclass of int.
    if type(side) is not int or not (_MIN_SIDE <= side <= _MAX_SIDE and side % _SIDE_STEP == 0):
        raise InvalidPixelSpriteError(
            f"{field} must be an integer from {_MIN_SIDE} to {_MAX_SIDE} "
            f"and a multiple of {_SIDE_STEP}"
        )


def _check_frame_collection(frames: tuple[tuple[str, ...], ...]) -> None:
    if type(frames) is not tuple or not _MIN_FRAMES <= len(frames) <= _MAX_FRAMES:
        raise InvalidPixelSpriteError(
            f"frames must be a tuple of {_MIN_FRAMES} to {_MAX_FRAMES} frames"
        )


def _check_frame(field: str, frame: tuple[str, ...], width: int, height: int) -> None:
    if type(frame) is not tuple or len(frame) != height:
        raise InvalidPixelSpriteError(f"{field} must be a tuple with one row per pixel of height")
    for index, row in enumerate(frame):
        _check_row(f"{field}[{index}]", row, width)
    if all(pixel == TRANSPARENT_PIXEL for row in frame for pixel in row):
        raise InvalidPixelSpriteError(f"{field} must have at least one painted pixel")


def _check_row(field: str, row: str, width: int) -> None:
    if type(row) is not str or len(row) != width or not _ADMITTED_PIXELS.issuperset(row):
        raise InvalidPixelSpriteError(
            f"{field} must be a text with one admitted pixel character per pixel of width"
        )
