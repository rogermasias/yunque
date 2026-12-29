"""Creature catalog: where each creature is drawn and how the catalog is loaded."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Final, Protocol

from yunque_core.creature import Creature

_IMAGE_BANK_COUNT: Final = 3
_IMAGE_BANK_SIZE: Final = 256
_MIN_FRAME_SIDE: Final = 16
_MAX_FRAME_SIDE: Final = 64
_FRAME_SIDE_STEP: Final = 8
_MIN_FRAME_COUNT: Final = 1
_MAX_FRAME_COUNT: Final = 2


class InvalidSpriteError(ValueError):
    """Sprite frames do not fit the image bank rules."""


class CatalogUnavailableError(Exception):
    """The creature catalog cannot be used. The message gives the reason."""


@dataclass(frozen=True)
class SpriteFrames:
    """Animation frames of a creature inside an image bank.

    Frames are laid out horizontally, one after another, starting at ``(u, v)``.
    """

    bank: int
    u: int
    v: int
    width: int
    height: int
    frame_count: int

    def __post_init__(self) -> None:
        """Validate the frames, or raise InvalidSpriteError.

        The message names the field and the rule, never the received value.
        """
        _check_range("bank", self.bank, 0, _IMAGE_BANK_COUNT - 1)
        _check_side("width", self.width)
        _check_side("height", self.height)
        _check_range("frame_count", self.frame_count, _MIN_FRAME_COUNT, _MAX_FRAME_COUNT)
        _check_inside_bank("u", self.u, "width * frame_count", self.width * self.frame_count)
        _check_inside_bank("v", self.v, "height", self.height)


@dataclass(frozen=True)
class CatalogEntry:
    """A creature together with the frames that draw it."""

    creature: Creature
    sprite: SpriteFrames


class CreatureCatalogSource(Protocol):
    """Port that provides the creature catalog."""

    def load(self) -> Sequence[CatalogEntry]:
        """Return the catalog entries, or raise CatalogUnavailableError."""


def _check_range(field: str, value: int, minimum: int, maximum: int) -> None:
    if not minimum <= value <= maximum:
        raise InvalidSpriteError(f"{field} must be from {minimum} to {maximum}")


def _check_side(field: str, value: int) -> None:
    _check_range(field, value, _MIN_FRAME_SIDE, _MAX_FRAME_SIDE)
    if value % _FRAME_SIDE_STEP:
        raise InvalidSpriteError(f"{field} must be a multiple of {_FRAME_SIDE_STEP}")


def _check_inside_bank(field: str, start: int, length_name: str, length: int) -> None:
    if start < 0:
        raise InvalidSpriteError(f"{field} must be 0 or greater")
    if start + length > _IMAGE_BANK_SIZE:
        raise InvalidSpriteError(f"{field} + {length_name} must be <= {_IMAGE_BANK_SIZE}")
