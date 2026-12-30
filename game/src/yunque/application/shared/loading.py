"""Loading: runs the loading steps one by one and computes the progress."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from yunque.application.shared.clock import Clock

_COMPLETE = 100


@dataclass(frozen=True)
class LoadingStep:
    """A named unit of work of a loading."""

    name: str
    run: Callable[[], None]


class Loading:
    """A loading made of ordered steps and a minimum duration."""

    def __init__(self, steps: Sequence[LoadingStep], min_duration: float, clock: Clock) -> None:
        """Create a loading of ``steps`` lasting at least ``min_duration`` seconds."""
        self._steps = tuple(steps)
        self._min_duration = min_duration
        self._clock = clock
        self._started_at: float | None = None
        self._done = 0
        self._progress = 0

    def update(self) -> None:
        """Run the next pending step, if any, and refresh the progress."""
        if self._started_at is None:
            self._started_at = self._clock.now()
        if self._done < len(self._steps):
            self._steps[self._done].run()
            self._done += 1
        elapsed = self._clock.now() - self._started_at
        reached = min(self._steps_percentage(), self._time_percentage(elapsed))
        # The maximum keeps the progress from decreasing if the clock goes back.
        self._progress = max(self._progress, reached)

    @property
    def progress(self) -> int:
        """Return the progress, from 0 to 100."""
        return self._progress

    @property
    def finished(self) -> bool:
        """Return whether the loading is over."""
        return self._progress == _COMPLETE

    @property
    def current_step_name(self) -> str | None:
        """Return the name of the step to show, or ``None`` if there is none."""
        if self.finished or not self._steps:
            return None
        return self._steps[min(self._done, len(self._steps) - 1)].name

    def _steps_percentage(self) -> int:
        if not self._steps:
            return _COMPLETE
        return self._done * _COMPLETE // len(self._steps)

    def _time_percentage(self, elapsed: float) -> int:
        if self._min_duration <= 0 or elapsed >= self._min_duration:
            return _COMPLETE
        # Capped so that float rounding never completes the time too early.
        return min(int(elapsed * _COMPLETE / self._min_duration), _COMPLETE - 1)
