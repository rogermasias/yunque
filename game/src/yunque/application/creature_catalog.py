"""Creature catalog: how each creature is drawn and how the catalog is loaded."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from yunque_core.creature import Creature
from yunque_core.pixel_sprite import PixelSprite


class InvalidCatalogError(ValueError):
    """The catalog entries break a catalog rule. The message names the field, not its value."""


class CatalogUnavailableError(Exception):
    """The creature catalog cannot be used. The message gives the reason."""


@dataclass(frozen=True)
class CatalogEntry:
    """A creature together with its drawing."""

    creature: Creature
    sprite: PixelSprite


class CreatureCatalogSource(Protocol):
    """Port that provides the creature catalog."""

    def load(self) -> Sequence[CatalogEntry]:
        """Return the catalog entries, or raise CatalogUnavailableError."""
