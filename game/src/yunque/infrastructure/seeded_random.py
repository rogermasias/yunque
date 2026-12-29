"""Real adapter of the RandomSource port, with a reproducible seed."""

import logging
import random
import secrets

_SEED_BITS = 64

_logger = logging.getLogger(__name__)


class SeededRandom:
    """Random source backed by its own generator, reproducible from a seed.

    It has no security use: it only picks game content.
    """

    def __init__(self, seed: int | None = None) -> None:
        """Create the generator from the seed, or from a new 64-bit one if None."""
        used_seed = secrets.randbits(_SEED_BITS) if seed is None else seed
        _logger.debug("Random seed: %d", used_seed)
        # The choice has no security use and must be reproducible from the seed.
        self._generator = random.Random(used_seed)  # nosec B311

    def randrange(self, n: int) -> int:
        """Return an integer from 0 to n - 1, all with the same probability.

        Raise ValueError if n is zero or negative.
        """
        return self._generator.randrange(n)
