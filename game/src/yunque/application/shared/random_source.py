"""Port that provides randomness to the use cases."""

from typing import Protocol


class RandomSource(Protocol):
    """Port that provides random numbers."""

    def randrange(self, n: int) -> int:
        """Return an integer from 0 to n - 1, all with the same probability."""
