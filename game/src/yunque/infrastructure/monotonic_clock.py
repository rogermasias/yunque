"""Real adapter of the Clock port, backed by the system monotonic clock."""

import time


class MonotonicClock:
    """Clock that reads the system monotonic clock."""

    def now(self) -> float:
        """Return the seconds of a monotonic clock."""
        return time.monotonic()
