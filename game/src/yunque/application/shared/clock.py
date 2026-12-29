"""Clock port: the source of time of the application layer."""

from typing import Protocol


class Clock(Protocol):
    """Source of time, injected so that use cases stay deterministic."""

    def now(self) -> float:
        """Return the seconds of a monotonic clock."""
