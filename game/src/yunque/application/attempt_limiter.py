"""Limiter that makes the player wait after several failed attempts in a row."""

import math

from yunque.application.shared.clock import Clock

_FAILURES_BEFORE_WAIT = 5
_FIRST_WAIT_SECONDS = 30
_MAX_WAIT_SECONDS = 300
_WAIT_GROWTH = 2


class AttemptLimiter:
    """Count consecutive failures and tell how long to wait before the next check.

    All failures are counted together: the limiter knows nothing about emails.
    Callers must not record a failure while a wait is in progress.
    """

    def __init__(self, clock: Clock) -> None:
        """Keep the monotonic clock used to measure the waits."""
        self._clock = clock
        self._failures = 0
        self._wait_seconds = 0
        self._wait_started_at: float | None = None

    def remaining_seconds(self) -> int:
        """Return the seconds left to wait, rounded up, or 0 if an attempt is allowed."""
        if self._wait_started_at is None:
            return 0
        # Subtracting the elapsed time, instead of comparing with a deadline, keeps
        # float error from adding a second to a wait that has just started.
        elapsed = self._clock.now() - self._wait_started_at
        return max(math.ceil(self._wait_seconds - elapsed), 0)

    def record_failure(self) -> None:
        """Count a failed attempt and start a wait if the failures call for one."""
        self._failures += 1
        if self._failures < _FAILURES_BEFORE_WAIT:
            return
        self._wait_seconds = self._next_wait_seconds()
        self._wait_started_at = self._clock.now()

    def reset(self) -> None:
        """Clear the failures and the wait duration, and end any wait in progress."""
        self._failures = 0
        self._wait_seconds = 0
        self._wait_started_at = None

    def _next_wait_seconds(self) -> int:
        if self._wait_seconds == 0:
            return _FIRST_WAIT_SECONDS
        return min(self._wait_seconds * _WAIT_GROWTH, _MAX_WAIT_SECONDS)
