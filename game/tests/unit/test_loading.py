"""Tests for the loading: steps run one by one and progress from an injected clock."""

from collections.abc import Callable

import pytest

from yunque.application.shared.loading import Loading, LoadingStep


class FakeClock:
    """Clock whose instant is set by the test."""

    def __init__(self, instant: float = 0.0) -> None:
        self.instant = instant

    def now(self) -> float:
        return self.instant


def _steps(log: list[str], *names: str) -> list[LoadingStep]:
    def recorder(name: str) -> Callable[[], None]:
        return lambda: log.append(name)

    return [LoadingStep(name, recorder(name)) for name in names]


def _update(loading: Loading, times: int) -> None:
    for _ in range(times):
        loading.update()


def test_no_step_runs_before_the_first_update() -> None:
    """pantalla-de-carga R2.1: creating the loading runs no step."""
    log: list[str] = []

    Loading(_steps(log, "a", "b"), 1.0, FakeClock())

    assert log == []


def test_each_update_runs_only_the_next_step_in_order() -> None:
    """pantalla-de-carga R2.1: one step per update, in the defined order."""
    log: list[str] = []
    loading = Loading(_steps(log, "c", "a", "b"), 1.0, FakeClock())

    loading.update()
    assert log == ["c"]

    loading.update()
    assert log == ["c", "a"]

    loading.update()
    assert log == ["c", "a", "b"]


def test_extra_updates_do_not_repeat_any_step() -> None:
    """pantalla-de-carga R2.1: more updates than steps run each step exactly once."""
    log: list[str] = []
    clock = FakeClock()
    loading = Loading(_steps(log, "a", "b"), 1.0, clock)

    _update(loading, 5)
    clock.instant = 2.0
    _update(loading, 5)

    assert log == ["a", "b"]


def test_steps_are_copied_when_the_loading_is_created() -> None:
    """pantalla-de-carga R2.1: the defined steps do not change with the caller's list."""
    log: list[str] = []
    steps = _steps(log, "a", "b")
    loading = Loading(steps, 0.0, FakeClock())

    steps.reverse()
    steps.extend(_steps(log, "late"))
    _update(loading, 4)

    assert log == ["a", "b"]


def test_exception_of_a_step_is_propagated() -> None:
    """pantalla-de-carga R2.1: a failing step is not swallowed and later steps do not run."""

    def fail() -> None:
        raise RuntimeError("broken step")

    log: list[str] = []
    steps = [LoadingStep("broken", fail), *_steps(log, "next")]
    loading = Loading(steps, 1.0, FakeClock())

    with pytest.raises(RuntimeError, match="broken step"):
        loading.update()

    assert log == []
    assert not loading.finished


def test_progress_is_zero_and_not_finished_before_the_first_update() -> None:
    """pantalla-de-carga R2.2: nothing is done or elapsed before the first update."""
    loading = Loading(_steps([], "a"), 1.0, FakeClock(50.0))

    assert loading.progress == 0
    assert not loading.finished


def test_progress_follows_the_steps_when_they_are_behind_the_time() -> None:
    """pantalla-de-carga R2.2: the fraction of finished steps wins when it is the lowest."""
    clock = FakeClock()
    loading = Loading(_steps([], "a", "b", "c", "d"), 1.0, clock)
    loading.update()

    clock.instant = 8.0
    loading.update()

    assert loading.progress == 50


def test_progress_follows_the_time_when_it_is_behind_the_steps() -> None:
    """pantalla-de-carga R2.2: the fraction of elapsed time wins when it is the lowest."""
    clock = FakeClock()
    loading = Loading(_steps([], "a", "b"), 8.0, clock)
    loading.update()

    clock.instant = 2.0
    loading.update()

    assert loading.progress == 25


def test_progress_of_the_steps_is_rounded_down() -> None:
    """pantalla-de-carga R2.2: one and two thirds of the steps give 33 and 66."""
    loading = Loading(_steps([], "a", "b", "c"), 0.0, FakeClock())

    loading.update()
    assert loading.progress == 33

    loading.update()
    assert loading.progress == 66


def test_progress_of_the_time_is_rounded_down() -> None:
    """pantalla-de-carga R2.2: an eighth of the minimum duration gives 12, not 13."""
    clock = FakeClock()
    loading = Loading([], 8.0, clock)
    loading.update()

    clock.instant = 1.0
    loading.update()

    assert loading.progress == 12


def test_time_elapsed_during_a_step_counts_in_the_same_update() -> None:
    """pantalla-de-carga R2.2: the clock is read before the first step and after each one."""
    clock = FakeClock(10.0)

    def slow() -> None:
        clock.instant += 1.0

    loading = Loading([LoadingStep("slow", slow)], 4.0, clock)

    loading.update()

    assert loading.progress == 25


def test_not_finished_just_before_the_minimum_duration() -> None:
    """pantalla-de-carga R2.2: just before the minimum duration the progress is below 100."""
    clock = FakeClock()
    loading = Loading(_steps([], "a"), 2.0, clock)
    loading.update()

    clock.instant = 2.0 - 1 / 256
    loading.update()

    assert loading.progress == 99
    assert not loading.finished


def test_finished_exactly_at_the_minimum_duration() -> None:
    """pantalla-de-carga R2.3: all steps done and the exact minimum duration end the loading."""
    clock = FakeClock(100.0)
    loading = Loading(_steps([], "a", "b"), 2.0, clock)
    _update(loading, 2)
    assert not loading.finished

    clock.instant = 102.0
    loading.update()

    assert loading.finished
    assert loading.progress == 100


def test_not_finished_while_a_step_is_pending_even_with_time_to_spare() -> None:
    """pantalla-de-carga R2.3: a pending step prevents the end."""
    clock = FakeClock()
    loading = Loading(_steps([], "a", "b", "c"), 1.0, clock)
    loading.update()

    clock.instant = 16.0
    loading.update()

    assert not loading.finished
    assert loading.progress == 66

    loading.update()

    assert loading.finished
    assert loading.progress == 100


def test_time_counts_from_the_first_update() -> None:
    """pantalla-de-carga R2.3: the time between creation and first update does not count."""
    clock = FakeClock()
    loading = Loading(_steps([], "a"), 2.0, clock)

    clock.instant = 64.0
    loading.update()
    assert loading.progress == 0
    assert not loading.finished

    clock.instant = 66.0
    loading.update()
    assert loading.finished


@pytest.mark.parametrize("min_duration", [0.0, -1.0])
def test_without_minimum_duration_the_last_step_ends_the_loading(min_duration: float) -> None:
    """pantalla-de-carga R2.3: a zero or negative minimum duration is already elapsed."""
    loading = Loading(_steps([], "a", "b"), min_duration, FakeClock())

    loading.update()
    assert loading.progress == 50
    assert not loading.finished

    loading.update()
    assert loading.progress == 100
    assert loading.finished


def test_progress_does_not_decrease_when_the_clock_goes_back() -> None:
    """pantalla-de-carga R2.4: an earlier instant keeps the progress already shown."""
    clock = FakeClock(10.0)
    loading = Loading([], 8.0, clock)
    loading.update()
    clock.instant = 14.0
    loading.update()
    assert loading.progress == 50

    clock.instant = 12.0
    loading.update()

    assert loading.progress == 50
    assert not loading.finished


def test_progress_is_kept_when_the_clock_goes_before_the_start() -> None:
    """pantalla-de-carga R2.4: an instant before the initial one does not lower the progress."""
    clock = FakeClock(10.0)
    loading = Loading(_steps([], "a", "b"), 4.0, clock)
    loading.update()
    clock.instant = 11.0
    loading.update()
    assert loading.progress == 25

    clock.instant = 2.0
    loading.update()

    assert loading.progress == 25
    assert not loading.finished


def test_a_finished_loading_stays_finished_when_the_clock_goes_back() -> None:
    """pantalla-de-carga R2.4: going back in time does not undo the end."""
    clock = FakeClock(10.0)
    loading = Loading(_steps([], "a"), 2.0, clock)
    loading.update()
    clock.instant = 12.0
    loading.update()
    assert loading.finished

    clock.instant = 0.0
    loading.update()

    assert loading.finished
    assert loading.progress == 100


@pytest.mark.parametrize(
    ("elapsed", "progress", "finished"),
    [(0.0, 0, False), (1.0, 50, False), (2.0, 100, True)],
)
def test_without_steps_progress_depends_only_on_time(
    elapsed: float, progress: int, finished: bool
) -> None:
    """pantalla-de-carga R2.5: with no steps the progress is the fraction of elapsed time."""
    clock = FakeClock(10.0)
    loading = Loading([], 2.0, clock)
    loading.update()

    clock.instant = 10.0 + elapsed
    loading.update()

    assert loading.progress == progress
    assert loading.finished is finished


def test_current_step_name_is_the_next_pending_step() -> None:
    """pantalla-de-carga R1.3: before starting and between steps it names the next one."""
    loading = Loading(_steps([], "a", "b", "c"), 1.0, FakeClock())
    assert loading.current_step_name == "a"

    loading.update()
    assert loading.current_step_name == "b"

    loading.update()
    assert loading.current_step_name == "c"


def test_current_step_name_is_the_last_one_until_finished_and_then_none() -> None:
    """pantalla-de-carga R1.3: all steps done keeps the last name until the loading ends."""
    clock = FakeClock()
    loading = Loading(_steps([], "a", "b"), 2.0, clock)
    _update(loading, 2)
    assert loading.current_step_name == "b"

    clock.instant = 2.0
    loading.update()

    assert loading.current_step_name is None


def test_current_step_name_is_none_without_steps() -> None:
    """pantalla-de-carga R1.3: with no steps there is no name to show."""
    loading = Loading([], 2.0, FakeClock())
    assert loading.current_step_name is None

    loading.update()

    assert loading.current_step_name is None


def test_float_rounding_does_not_complete_the_time_too_early() -> None:
    """pantalla-de-carga R2.3: one float step before the minimum duration does not end it."""
    clock = FakeClock()
    # For this pair, elapsed * 100 / duration rounds to 100.0 although elapsed < duration.
    loading = Loading([], 0.003, clock)
    loading.update()

    clock.instant = 0.0029999999999999996
    loading.update()

    assert loading.progress == 99
    assert not loading.finished


def test_more_than_a_hundred_steps_do_not_reach_100_before_the_last_one() -> None:
    """pantalla-de-carga R2.2: the fraction of finished steps is rounded down with many steps."""
    loading = Loading(_steps([], *(str(index) for index in range(1000))), 0.0, FakeClock())

    _update(loading, 999)
    assert loading.progress == 99
    assert not loading.finished

    loading.update()
    assert loading.finished


def test_progress_recovers_and_finishes_after_the_clock_went_back() -> None:
    """pantalla-de-carga R2.4: after going back the progress holds and then grows again."""
    clock = FakeClock(10.0)
    loading = Loading([], 8.0, clock)
    loading.update()

    shown = []
    for instant in (14.0, 3.0, 12.0, 16.0, 18.0):
        clock.instant = instant
        loading.update()
        shown.append(loading.progress)

    assert shown == [50, 50, 50, 75, 100]
    assert loading.finished


def test_a_failing_step_keeps_the_progress_already_shown() -> None:
    """pantalla-de-carga R2.1: a failing step is not counted as finished."""

    def fail() -> None:
        raise RuntimeError("broken step")

    steps = [*_steps([], "first"), LoadingStep("broken", fail)]
    loading = Loading(steps, 0.0, FakeClock())
    loading.update()

    with pytest.raises(RuntimeError, match="broken step"):
        loading.update()

    assert loading.progress == 50
    assert not loading.finished
    assert loading.current_step_name == "broken"
