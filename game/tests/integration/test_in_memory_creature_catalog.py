"""Tests of ``InMemoryCreatureCatalog``, the adapter of the CreatureCatalogSource port."""

import logging
from collections.abc import MutableSequence

import pytest

from yunque.application.choose_loading_creature import ChooseLoadingCreature
from yunque.application.creature_catalog import (
    CatalogEntry,
    CatalogUnavailableError,
    CreatureCatalogSource,
    InvalidCatalogError,
)
from yunque.infrastructure.in_memory_creature_catalog import InMemoryCreatureCatalog
from yunque_core.creature import Creature
from yunque_core.pixel_sprite import PixelSprite

MARKER = "secret-marker-id"


def build_entry(creature_id: str, name: str = "Baba", color: str = "3") -> CatalogEntry:
    sprite = PixelSprite(width=16, height=16, frames=((color * 16,) * 16,))
    return CatalogEntry(creature=Creature(creature_id=creature_id, name=name), sprite=sprite)


class UnusedRandomSource:
    """RandomSource that must not be asked."""

    def randrange(self, n: int) -> int:
        raise AssertionError("no random index is needed")


@pytest.mark.parametrize("count", [1, 3, 101])
def test_loads_the_entries_in_their_order(count: int) -> None:
    """pantalla-de-carga R3.1: every creature of the catalog can be chosen, in a stable order."""
    entries = [build_entry(f"creature-{index}") for index in reversed(range(count))]
    catalog: CreatureCatalogSource = InMemoryCreatureCatalog(entries)

    assert list(catalog.load()) == entries
    assert list(catalog.load()) == entries


def test_later_changes_of_the_received_list_do_not_reach_the_catalog() -> None:
    """pantalla-de-carga R6.4: a validated catalog cannot get a repeated creature afterwards."""
    first, second = build_entry("first"), build_entry("second")
    entries = [first, second]
    catalog = InMemoryCreatureCatalog(entries)

    entries.append(build_entry("first"))
    entries[1] = build_entry("other")

    assert list(catalog.load()) == [first, second]


def test_the_loaded_entries_cannot_be_modified() -> None:
    """pantalla-de-carga R6.4: whoever loads the catalog cannot alter it."""
    catalog = InMemoryCreatureCatalog([build_entry("first")])

    assert not isinstance(catalog.load(), MutableSequence)


def test_accepts_different_identifiers_with_the_same_name_and_drawing() -> None:
    """pantalla-de-carga R6.4: only the identifier has to be different."""
    entries = [build_entry(creature_id) for creature_id in ("slime", "slime-1", "slime_1", "slim")]

    assert list(InMemoryCreatureCatalog(entries).load()) == entries


@pytest.mark.parametrize(
    ("ids", "repeated"),
    [
        ((MARKER, MARKER), 1),
        (("a", MARKER, MARKER), 2),
        ((MARKER, "b", MARKER), 2),
        ((MARKER, "b", "c", "d", MARKER), 4),
        (("a", MARKER, "c", MARKER, "e"), 3),
    ],
    ids=["only-two", "adjacent", "separated", "far-apart", "in-the-middle"],
)
def test_rejects_a_repeated_identifier_naming_the_field(
    ids: tuple[str, ...], repeated: int
) -> None:
    """pantalla-de-carga R6.4 (R6.5): the field of the repeated entry, never the identifier."""
    entries = [
        build_entry(creature_id, name=f"Name {index}", color="0123456789"[index])
        for index, creature_id in enumerate(ids)
    ]

    with pytest.raises(InvalidCatalogError) as error:
        InMemoryCreatureCatalog(entries)

    message = str(error.value)
    assert f"entries[{repeated}].creature_id" in message
    assert MARKER not in message
    assert MARKER not in repr(error.value)


def test_rejects_the_same_entry_given_twice() -> None:
    """pantalla-de-carga R6.4: the very same object twice is also a repeated identifier."""
    entry = build_entry(MARKER)

    with pytest.raises(InvalidCatalogError, match=r"entries\[1\]\.creature_id") as error:
        InMemoryCreatureCatalog((entry, entry))

    assert MARKER not in str(error.value)


def test_an_empty_catalog_is_unavailable_and_warns(caplog: pytest.LogCaptureFixture) -> None:
    """pantalla-de-carga R3.4: a catalog without creatures cannot be used."""
    catalog = InMemoryCreatureCatalog(())

    with pytest.raises(CatalogUnavailableError) as error:
        catalog.load()

    assert str(error.value)
    assert [record.levelno for record in caplog.records] == [logging.WARNING]


def test_a_catalog_with_creatures_logs_no_warning(caplog: pytest.LogCaptureFixture) -> None:
    """pantalla-de-carga R3.4: nothing is warned when the catalog can be used."""
    InMemoryCreatureCatalog([build_entry("first")]).load()

    assert [record for record in caplog.records if record.levelno >= logging.WARNING] == []


def test_an_empty_catalog_ends_in_the_default_creature() -> None:
    """pantalla-de-carga R3.4: the use case goes on with the default creature."""
    fallback = build_entry("default-imp")
    use_case = ChooseLoadingCreature(InMemoryCreatureCatalog(()), UnusedRandomSource(), fallback)

    assert use_case.execute() == fallback
