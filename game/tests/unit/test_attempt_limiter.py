"""Tests of ``AttemptLimiter``, the waits after several failed attempts in a row."""

import pytest

from yunque.application.attempt_limiter import AttemptLimiter


class FakeClock:
    """Monotonic clock that only moves when the test says so."""

    def __init__(self, start: float = 0.0) -> None:
        """Start at ``start`` seconds."""
        self._now = start

    def now(self) -> float:
        """Return the current fake time."""
        return self._now

    def advance(self, seconds: float) -> None:
        """Move the time forward."""
        self._now += seconds


def fail(limiter: AttemptLimiter, times: int) -> None:
    """Record ``times`` failures in a row."""
    for _ in range(times):
        limiter.record_failure()


def fail_after_each_wait(limiter: AttemptLimiter, clock: FakeClock, waits: int) -> list[int]:
    """Start ``waits`` waits, letting each one end, and return their durations."""
    fail(limiter, 4)
    durations: list[int] = []
    for _ in range(waits):
        limiter.record_failure()
        durations.append(limiter.remaining_seconds())
        clock.advance(durations[-1])
    return durations


def test_there_is_no_wait_without_failures() -> None:
    """inicio-de-sesion R6.3: an attempt is allowed before any failure."""
    limiter = AttemptLimiter(FakeClock())

    assert limiter.remaining_seconds() == 0


@pytest.mark.parametrize("failures", [1, 2, 3, 4])
def test_fewer_than_five_failures_do_not_start_a_wait(failures: int) -> None:
    """inicio-de-sesion R6.3: up to four failures in a row do not make the player wait."""
    limiter = AttemptLimiter(FakeClock())

    fail(limiter, failures)

    assert limiter.remaining_seconds() == 0


def test_the_fifth_failure_starts_a_wait_of_thirty_seconds() -> None:
    """inicio-de-sesion R6.3: the fifth failure in a row starts a 30 second wait."""
    limiter = AttemptLimiter(FakeClock())

    fail(limiter, 5)

    assert limiter.remaining_seconds() == 30


def test_time_between_failures_does_not_clear_the_count() -> None:
    """inicio-de-sesion R6.3: five failures in a row count even if they are far apart."""
    clock = FakeClock()
    limiter = AttemptLimiter(clock)

    for _ in range(5):
        clock.advance(3600)
        limiter.record_failure()

    assert limiter.remaining_seconds() == 30


@pytest.mark.parametrize(
    ("elapsed", "remaining"),
    [
        (0.0, 30),
        (0.25, 30),
        (1.0, 29),
        (1.5, 29),
        (29.0, 1),
        (29.75, 1),
        (30.0, 0),
        (30.25, 0),
        (3600.0, 0),
    ],
)
def test_the_wait_counts_down_rounding_up_until_it_ends(elapsed: float, remaining: int) -> None:
    """inicio-de-sesion R6.3: the wait lasts 30 seconds, no less and no more."""
    clock = FakeClock(1000.0)
    limiter = AttemptLimiter(clock)
    fail(limiter, 5)

    clock.advance(elapsed)

    assert limiter.remaining_seconds() == remaining


@pytest.mark.parametrize("start", [0.1, 2.7, 4.2, 1000.1])
def test_the_wait_is_exactly_thirty_seconds_with_a_fractional_clock(start: float) -> None:
    """inicio-de-sesion R6.3: float error in the clock never turns 30 seconds into 31."""
    limiter = AttemptLimiter(FakeClock(start))

    fail(limiter, 5)

    assert limiter.remaining_seconds() == 30


def test_each_failure_after_a_wait_doubles_it_up_to_five_minutes() -> None:
    """inicio-de-sesion R6.4: the waits are 30, 60, 120, 240 and then always 300 seconds."""
    clock = FakeClock()
    limiter = AttemptLimiter(clock)

    durations = fail_after_each_wait(limiter, clock, 7)

    assert durations == [30, 60, 120, 240, 300, 300, 300]


def test_the_doubled_waits_are_exact_with_a_fractional_clock() -> None:
    """inicio-de-sesion R6.4: float error in the clock never lengthens a later wait."""
    clock = FakeClock(100.1)
    limiter = AttemptLimiter(clock)

    durations = fail_after_each_wait(limiter, clock, 6)

    assert durations == [30, 60, 120, 240, 300, 300]


def test_a_doubled_wait_lasts_its_whole_duration() -> None:
    """inicio-de-sesion R6.4: the second wait ends after 60 seconds and not before."""
    clock = FakeClock()
    limiter = AttemptLimiter(clock)
    fail(limiter, 5)
    clock.advance(30)
    limiter.record_failure()

    clock.advance(59.5)
    just_before = limiter.remaining_seconds()
    clock.advance(0.5)

    assert (just_before, limiter.remaining_seconds()) == (1, 0)


def test_waiting_long_after_a_wait_does_not_clear_the_failures() -> None:
    """inicio-de-sesion R6.4: one more failure, however late, starts a doubled wait."""
    clock = FakeClock()
    limiter = AttemptLimiter(clock)
    fail(limiter, 5)
    clock.advance(3600)

    limiter.record_failure()

    assert limiter.remaining_seconds() == 60


def test_reset_ends_a_wait_in_progress() -> None:
    """inicio-de-sesion R6.6: after the player enters there is nothing left to wait."""
    limiter = AttemptLimiter(FakeClock())
    fail(limiter, 5)

    limiter.reset()

    assert limiter.remaining_seconds() == 0


def test_after_reset_five_failures_are_needed_again_and_the_wait_is_thirty_seconds() -> None:
    """inicio-de-sesion R6.6: reset clears both the failures and the wait duration."""
    clock = FakeClock()
    limiter = AttemptLimiter(clock)
    fail_after_each_wait(limiter, clock, 3)

    limiter.reset()
    fail(limiter, 4)
    before_fifth = limiter.remaining_seconds()
    limiter.record_failure()

    assert (before_fifth, limiter.remaining_seconds()) == (0, 30)


def test_reset_clears_failures_that_had_not_started_a_wait() -> None:
    """inicio-de-sesion R6.6: earlier failures do not add up with those after entering."""
    limiter = AttemptLimiter(FakeClock())
    fail(limiter, 4)

    limiter.reset()
    fail(limiter, 4)

    assert limiter.remaining_seconds() == 0


def test_reset_without_failures_changes_nothing() -> None:
    """inicio-de-sesion R6.6: entering at the first attempt leaves the limiter clean."""
    limiter = AttemptLimiter(FakeClock())

    limiter.reset()
    allowed = limiter.remaining_seconds()
    fail(limiter, 5)

    assert (allowed, limiter.remaining_seconds()) == (0, 30)


def test_asking_for_the_remaining_time_changes_nothing() -> None:
    """inicio-de-sesion R6.3: asking during a wait neither shortens nor lengthens it."""
    clock = FakeClock()
    limiter = AttemptLimiter(clock)
    fail(limiter, 5)
    clock.advance(10)

    answers = [limiter.remaining_seconds() for _ in range(100)]
    clock.advance(20)

    assert (set(answers), limiter.remaining_seconds()) == ({20}, 0)


def test_the_wait_stays_at_five_minutes_after_very_many_failures() -> None:
    """inicio-de-sesion R6.4: no number of failures lengthens or shortens the maximum."""
    clock = FakeClock()
    limiter = AttemptLimiter(clock)

    durations = fail_after_each_wait(limiter, clock, 2000)

    assert set(durations[4:]) == {300}


def test_the_waits_double_from_thirty_seconds_again_after_reset() -> None:
    """inicio-de-sesion R6.6: once at the maximum, reset restarts the whole progression."""
    clock = FakeClock()
    limiter = AttemptLimiter(clock)
    fail_after_each_wait(limiter, clock, 6)

    limiter.reset()
    durations = fail_after_each_wait(limiter, clock, 3)

    assert durations == [30, 60, 120]
