"""Tests for SeededRandom, the real adapter of the RandomSource port."""

import logging
import os
import random
import secrets
import subprocess
import sys
from collections import Counter
from collections.abc import Iterator, Sequence

import pytest

from yunque.application.choose_loading_creature import ChooseLoadingCreature
from yunque.application.creature_catalog import CatalogEntry
from yunque.infrastructure.seeded_random import SeededRandom
from yunque_core.creature import Creature
from yunque_core.pixel_sprite import PixelSprite

SEED = 1234


@pytest.fixture(autouse=True)
def restore_global_random_state() -> Iterator[None]:
    """Some tests reseed the global generator; leave it as it was."""
    state = random.getstate()
    yield
    random.setstate(state)


class FakeCatalogSource:
    """In-memory fake of the CreatureCatalogSource port."""

    def __init__(self, entries: Sequence[CatalogEntry]) -> None:
        self._entries = entries

    def load(self) -> Sequence[CatalogEntry]:
        return self._entries


def build_entry(index: int) -> CatalogEntry:
    sprite = PixelSprite(width=16, height=16, frames=(("0" * 16,) * 16,))
    creature = Creature(creature_id=f"creature-{index}", name=f"Creature {index}")
    return CatalogEntry(creature=creature, sprite=sprite)


def draw(source: SeededRandom, count: int = 50, n: int = 1000) -> list[int]:
    return [source.randrange(n) for _ in range(count)]


@pytest.mark.parametrize("n", [2, 6, 17])
def test_covers_every_index_without_leaving_the_range(n: int) -> None:
    """pantalla-de-carga R3.1: every index from 0 to n-1 comes out, and nothing else."""
    source = SeededRandom(SEED)

    values = draw(source, count=100 * n, n=n)

    assert set(values) == set(range(n))


def test_spreads_the_indexes_evenly_for_a_fixed_seed() -> None:
    """pantalla-de-carga R3.1: all indexes have a similar share of the draws."""
    source = SeededRandom(SEED)

    counts = Counter(draw(source, count=6000, n=6))

    assert sorted(counts) == list(range(6))
    assert all(850 <= count <= 1150 for count in counts.values())


def test_returns_zero_when_there_is_a_single_option() -> None:
    """pantalla-de-carga R3.1: with n = 1 the only index is 0."""
    source = SeededRandom(SEED)

    assert draw(source, count=20, n=1) == [0] * 20


@pytest.mark.parametrize("n", [0, -1, -100])
def test_rejects_an_empty_or_negative_range(n: int) -> None:
    """pantalla-de-carga R3.1: n <= 0 has no index to choose and raises ValueError."""
    source = SeededRandom(SEED)

    with pytest.raises(ValueError):
        source.randrange(n)


@pytest.mark.parametrize("seed", [0, 1, SEED, 2**64 - 1])
def test_same_seed_gives_the_same_sequence(seed: int) -> None:
    """pantalla-de-carga R3.2: two instances with the same seed repeat the sequence."""
    assert draw(SeededRandom(seed)) == draw(SeededRandom(seed))


@pytest.mark.parametrize(("first", "second"), [(0, 1), (SEED, SEED + 1)])
def test_different_seeds_give_different_sequences(first: int, second: int) -> None:
    """pantalla-de-carga R3.2: the sequence depends on the seed."""
    assert draw(SeededRandom(first)) != draw(SeededRandom(second))


def test_seed_zero_is_respected_and_not_replaced(monkeypatch: pytest.MonkeyPatch) -> None:
    """pantalla-de-carga R3.2: seed 0 is a valid seed, so no new seed is requested."""
    requests: list[int] = []

    def fake_randbits(bits: int) -> int:
        requests.append(bits)
        return 999

    monkeypatch.setattr(secrets, "randbits", fake_randbits)

    first = draw(SeededRandom(0))
    second = draw(SeededRandom(0))

    assert requests == []
    assert first == second


def test_global_random_does_not_alter_the_sequence() -> None:
    """pantalla-de-carga R3.2: the source uses its own generator, not the global one."""
    expected = draw(SeededRandom(SEED))
    source = SeededRandom(SEED)
    values: list[int] = []

    for index in range(len(expected)):
        random.seed(index)
        random.random()
        values.append(source.randrange(1000))

    assert values == expected


def test_does_not_alter_the_global_random_generator() -> None:
    """pantalla-de-carga R3.2: creating and using the source leaves the global state."""
    random.seed(SEED)
    state = random.getstate()

    draw(SeededRandom(SEED))

    assert random.getstate() == state


@pytest.mark.parametrize("seed", [0, 1, 2, SEED, 2**40])
def test_same_seed_chooses_the_same_creature(seed: int) -> None:
    """pantalla-de-carga R3.2: same seed and same catalog choose the same creature."""
    entries = tuple(build_entry(index) for index in range(6))
    fallback = build_entry(99)

    first = ChooseLoadingCreature(FakeCatalogSource(entries), SeededRandom(seed), fallback)
    second = ChooseLoadingCreature(FakeCatalogSource(entries), SeededRandom(seed), fallback)

    chosen = first.execute()
    assert chosen in entries
    assert second.execute() == chosen


def test_without_seed_asks_secrets_for_a_64_bit_one(monkeypatch: pytest.MonkeyPatch) -> None:
    """pantalla-de-carga R3.1: without a seed, a new 64-bit one comes from secrets."""
    requests: list[int] = []

    def fake_randbits(bits: int) -> int:
        requests.append(bits)
        return SEED

    monkeypatch.setattr(secrets, "randbits", fake_randbits)

    values = draw(SeededRandom())

    assert requests == [64]
    assert values == draw(SeededRandom(SEED))


def test_logs_the_new_seed_at_debug_level_so_it_can_be_repeated(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """pantalla-de-carga R3.2: the generated seed is logged and repeats the sequence."""
    new_seed = 2**63 + 12345
    monkeypatch.setattr(secrets, "randbits", lambda bits: new_seed)

    with caplog.at_level(logging.DEBUG):
        source = SeededRandom()

    records = [record for record in caplog.records if str(new_seed) in record.getMessage()]
    assert [record.levelno for record in records] == [logging.DEBUG]
    assert draw(source) == draw(SeededRandom(new_seed))


@pytest.mark.parametrize("seed", [0, 987654321])
def test_logs_a_given_seed_at_debug_level(seed: int, caplog: pytest.LogCaptureFixture) -> None:
    """pantalla-de-carga R3.2: the seed in use is logged also when it is given."""
    with caplog.at_level(logging.DEBUG):
        SeededRandom(seed)

    records = [record for record in caplog.records if str(seed) in record.getMessage()]
    assert [record.levelno for record in records] == [logging.DEBUG]


def test_first_draw_spreads_evenly_across_seeds() -> None:
    """pantalla-de-carga R3.1: the game draws once per seed, and no creature is favoured."""
    counts = Counter(SeededRandom(seed).randrange(6) for seed in range(6000))

    assert sorted(counts) == list(range(6))
    assert all(850 <= count <= 1150 for count in counts.values())


def test_without_seed_does_not_depend_on_the_global_random_generator() -> None:
    """pantalla-de-carga R3.1: reseeding the global generator does not fix the choice."""
    random.seed(SEED)
    first = draw(SeededRandom())
    random.seed(SEED)
    second = draw(SeededRandom())

    assert first != second


@pytest.mark.parametrize("hash_seed", ["1", "2"])
def test_same_seed_repeats_the_sequence_in_another_process(hash_seed: str) -> None:
    """pantalla-de-carga R3.2: a seed taken from the log repeats the choice in a new run."""
    seed = 2**63 + 12345
    script = (
        "from yunque.infrastructure.seeded_random import SeededRandom;"
        f"source = SeededRandom({seed});"
        "print([source.randrange(1000) for _ in range(50)])"
    )

    result = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        check=True,
        text=True,
        env={**os.environ, "PYTHONHASHSEED": hash_seed},
    )

    assert result.stdout.strip() == str(draw(SeededRandom(seed)))
