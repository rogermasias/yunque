"""Tests of the creature catalog value objects and port."""

from collections.abc import Sequence
from dataclasses import FrozenInstanceError

import pytest

from yunque.application.creature_catalog import (
    CatalogEntry,
    CatalogUnavailableError,
    CreatureCatalogSource,
    InvalidCatalogError,
)
from yunque_core.creature import Creature
from yunque_core.pixel_sprite import PixelSprite


def build_sprite(color: str = "0") -> PixelSprite:
    return PixelSprite(width=16, height=16, frames=((color * 16,) * 16,))


def build_entry() -> CatalogEntry:
    return CatalogEntry(creature=Creature(creature_id="slime", name="Slime"), sprite=build_sprite())


class FakeCatalogSource:
    """In-memory fake of the CreatureCatalogSource port."""

    def __init__(self, entries: Sequence[CatalogEntry] = (), error: str | None = None) -> None:
        self._entries = entries
        self._error = error

    def load(self) -> Sequence[CatalogEntry]:
        if self._error is not None:
            raise CatalogUnavailableError(self._error)
        return self._entries


def test_invalid_catalog_error_is_a_value_error() -> None:
    """pantalla-de-carga R6.4: a rejected catalog is reported as a ValueError."""
    assert issubclass(InvalidCatalogError, ValueError)


def test_catalog_entry_is_immutable_and_compared_by_value() -> None:
    """pantalla-de-carga R6.1: a catalog entry is a value object."""
    entry = build_entry()

    with pytest.raises(FrozenInstanceError):
        entry.sprite = build_sprite("7")  # type: ignore[misc]

    assert entry == build_entry()
    assert hash(entry) == hash(build_entry())
    assert entry != CatalogEntry(creature=entry.creature, sprite=build_sprite("7"))


def test_port_returns_the_catalog_entries() -> None:
    """pantalla-de-carga R3.1: a source of the port provides the catalog entries."""
    source: CreatureCatalogSource = FakeCatalogSource(entries=[build_entry()])

    assert source.load() == [build_entry()]


def test_port_reports_an_unusable_catalog_with_its_reason() -> None:
    """pantalla-de-carga R3.4: a discarded catalog is reported with the reason."""
    source: CreatureCatalogSource = FakeCatalogSource(error="catalog is not available")

    with pytest.raises(CatalogUnavailableError) as error:
        source.load()

    assert str(error.value) == "catalog is not available"
