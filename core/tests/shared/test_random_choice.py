"""Tests of choose, the generic random choice of the domain."""

from collections.abc import Sequence

import pytest

from yunque_core.shared.random_choice import choose

ITEMS = ("slime", "bat", "wolf", "ghost")


class FakePickIndex:
    """Deterministic pick_index that returns a fixed index and records its calls."""

    def __init__(self, index: int) -> None:
        self.index = index
        self.calls: list[int] = []

    def __call__(self, count: int) -> int:
        self.calls.append(count)
        return self.index


@pytest.mark.parametrize("index", [0, 2, 3], ids=["first", "middle", "last"])
@pytest.mark.parametrize("items", [list(ITEMS), ITEMS], ids=["list", "tuple"])
def test_returns_the_item_at_the_picked_index(items: Sequence[str], index: int) -> None:
    """pantalla-de-carga R3.1: the chosen item is the one at the index given by pick_index."""
    assert choose(items, FakePickIndex(index)) == ITEMS[index]


def test_calls_pick_index_once_with_the_number_of_items() -> None:
    """pantalla-de-carga R3.1: pick_index is called exactly once, with len(items)."""
    pick_index = FakePickIndex(1)

    choose(ITEMS, pick_index)

    assert pick_index.calls == [len(ITEMS)]


def test_every_item_can_be_chosen_without_bias() -> None:
    """pantalla-de-carga R3.1: walking the indexes 0 to n-1 returns each item exactly once."""
    chosen = [choose(ITEMS, FakePickIndex(index)) for index in range(len(ITEMS))]

    assert chosen == list(ITEMS)


def test_single_item_is_chosen() -> None:
    """pantalla-de-carga R3.3: with a single item, that item is chosen."""
    pick_index = FakePickIndex(0)

    assert choose(["slime"], pick_index) == "slime"
    assert pick_index.calls == [1]


@pytest.mark.parametrize("items", [[], ()], ids=["list", "tuple"])
def test_empty_sequence_is_rejected_without_picking(items: Sequence[str]) -> None:
    """pantalla-de-carga R3.1: there is nothing to choose, so pick_index is not called."""
    pick_index = FakePickIndex(0)

    with pytest.raises(ValueError):
        choose(items, pick_index)

    assert pick_index.calls == []


@pytest.mark.parametrize(
    "index",
    [-1, -len(ITEMS), len(ITEMS)],
    ids=["minus-one", "minus-n", "n"],
)
def test_index_out_of_range_is_rejected(index: int) -> None:
    """pantalla-de-carga R3.1: an index outside 0 to n-1 is an error, never counted from the end."""
    with pytest.raises(ValueError):
        choose(ITEMS, FakePickIndex(index))
