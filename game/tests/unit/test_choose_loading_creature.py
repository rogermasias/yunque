"""Tests of the use case that chooses the creature of the loading screen."""

import logging
from collections.abc import Sequence

import pytest

from yunque.application.choose_loading_creature import ChooseLoadingCreature
from yunque.application.creature_catalog import (
    CatalogEntry,
    CatalogUnavailableError,
)
from yunque_core.creature import Creature
from yunque_core.pixel_sprite import PixelSprite


def build_entry(creature_id: str, name: str) -> CatalogEntry:
    sprite = PixelSprite(width=16, height=16, frames=(("0" * 16,) * 16,))
    return CatalogEntry(creature=Creature(creature_id=creature_id, name=name), sprite=sprite)


ENTRIES = (
    build_entry("green-slime", "Baba Verde"),
    build_entry("cave-bat", "Murciano"),
    build_entry("stone-golem", "Pedrusco"),
)
FALLBACK = build_entry("default-imp", "Trasgo Comodin")


class FakeCatalogSource:
    """In-memory fake of the CreatureCatalogSource port that counts its loads."""

    def __init__(
        self, entries: Sequence[CatalogEntry] = (), error: Exception | None = None
    ) -> None:
        self._entries = entries
        self._error = error
        self.load_count = 0

    def load(self) -> Sequence[CatalogEntry]:
        self.load_count += 1
        if self._error is not None:
            raise self._error
        return self._entries


class FakeRandomSource:
    """Fake of the RandomSource port that returns a fixed index and records each request."""

    def __init__(self, index: int = 0) -> None:
        self._index = index
        self.requests: list[int] = []

    def randrange(self, n: int) -> int:
        self.requests.append(n)
        return self._index


@pytest.mark.parametrize("index", [0, 1, 2], ids=["first", "middle", "last"])
def test_returns_the_entry_at_the_random_index(index: int) -> None:
    """pantalla-de-carga R3.1: every catalog entry can be chosen by the random index."""
    source = FakeCatalogSource(ENTRIES)
    random_source = FakeRandomSource(index)
    use_case = ChooseLoadingCreature(source, random_source, FALLBACK)

    chosen = use_case.execute()

    assert chosen == ENTRIES[index]
    assert random_source.requests == [len(ENTRIES)]
    assert source.load_count == 1


def test_returns_the_only_entry_of_the_catalog() -> None:
    """pantalla-de-carga R3.3: with a single creature, that one is chosen."""
    random_source = FakeRandomSource(0)
    use_case = ChooseLoadingCreature(FakeCatalogSource(ENTRIES[:1]), random_source, FALLBACK)

    chosen = use_case.execute()

    assert chosen == ENTRIES[0]
    assert random_source.requests == [1]


def test_returns_the_fallback_when_the_catalog_is_unavailable() -> None:
    """pantalla-de-carga R3.4: an unusable catalog gives the default creature, without chance."""
    source = FakeCatalogSource(error=CatalogUnavailableError("no entries"))
    random_source = FakeRandomSource()
    use_case = ChooseLoadingCreature(source, random_source, FALLBACK)

    chosen = use_case.execute()

    assert chosen == FALLBACK
    assert random_source.requests == []
    assert source.load_count == 1


@pytest.mark.parametrize("error_type", [RuntimeError, ValueError, OSError])
def test_propagates_other_catalog_errors(error_type: type[Exception]) -> None:
    """pantalla-de-carga R3.4: only an unusable catalog is replaced by the default creature."""
    error = error_type("boom")
    random_source = FakeRandomSource()
    use_case = ChooseLoadingCreature(FakeCatalogSource(error=error), random_source, FALLBACK)

    with pytest.raises(error_type) as raised:
        use_case.execute()

    assert raised.value is error
    assert random_source.requests == []


def test_logs_the_identifier_of_the_chosen_creature(caplog: pytest.LogCaptureFixture) -> None:
    """pantalla-de-carga R3.1: the chosen identifier is logged at INFO, and nothing else."""
    caplog.set_level(logging.DEBUG)
    use_case = ChooseLoadingCreature(FakeCatalogSource(ENTRIES), FakeRandomSource(1), FALLBACK)

    use_case.execute()

    info_messages = [r.getMessage() for r in caplog.records if r.levelno == logging.INFO]
    assert any("cave-bat" in message for message in info_messages)
    for entry in (*ENTRIES, FALLBACK):
        assert entry.creature.name not in caplog.text
    for other_id in ("green-slime", "stone-golem", "default-imp"):
        assert other_id not in caplog.text


def test_logs_the_identifier_of_the_fallback_without_the_reason(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """pantalla-de-carga R3.4: the default identifier is logged, not the discard reason."""
    caplog.set_level(logging.DEBUG)
    source = FakeCatalogSource(error=CatalogUnavailableError("duplicated identifier"))
    use_case = ChooseLoadingCreature(source, FakeRandomSource(), FALLBACK)

    use_case.execute()

    info_messages = [r.getMessage() for r in caplog.records if r.levelno == logging.INFO]
    assert any("default-imp" in message for message in info_messages)
    assert FALLBACK.creature.name not in caplog.text
    assert "duplicated identifier" not in caplog.text


@pytest.mark.parametrize("index", [-1, 3], ids=["negative", "past-the-end"])
def test_rejects_a_random_index_outside_the_catalog(index: int) -> None:
    """pantalla-de-carga R3.1: a broken random source never picks by wrapping around."""
    use_case = ChooseLoadingCreature(FakeCatalogSource(ENTRIES), FakeRandomSource(index), FALLBACK)

    with pytest.raises(ValueError, match="out of range"):
        use_case.execute()


def test_each_execution_draws_a_new_random_index() -> None:
    """pantalla-de-carga R3.1: the choice is made at random on every execution, not cached."""
    random_source = FakeRandomSource(2)
    use_case = ChooseLoadingCreature(FakeCatalogSource(ENTRIES), random_source, FALLBACK)

    first = use_case.execute()
    second = use_case.execute()

    assert (first, second) == (ENTRIES[2], ENTRIES[2])
    assert random_source.requests == [len(ENTRIES), len(ENTRIES)]
