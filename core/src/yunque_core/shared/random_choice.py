"""Random choice with an injected source of randomness."""

from collections.abc import Callable, Sequence


def choose[T](items: Sequence[T], pick_index: Callable[[int], int]) -> T:
    """Return the item at the index given by pick_index(len(items)).

    pick_index receives the number of items and returns an index from 0 to n - 1.
    It is called exactly once. ValueError is raised for an empty sequence (without
    calling pick_index) and for an index out of range.
    """
    count = len(items)
    if not count:
        raise ValueError("cannot choose from an empty sequence")
    index = pick_index(count)
    if not 0 <= index < count:
        raise ValueError(f"index {index} is out of range for {count} items")
    return items[index]
