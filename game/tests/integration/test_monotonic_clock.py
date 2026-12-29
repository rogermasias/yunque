"""Tests for MonotonicClock, the real adapter of the Clock port."""

import time

import pytest

from yunque.infrastructure.monotonic_clock import MonotonicClock


def test_returns_the_value_of_the_system_monotonic_clock(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """pantalla-de-carga R2.2: the loading measures time with time.monotonic."""
    readings = iter([12.5, 13.25])
    monkeypatch.setattr(time, "monotonic", lambda: next(readings))
    clock = MonotonicClock()

    assert clock.now() == 12.5
    assert clock.now() == 13.25


def test_never_goes_backwards() -> None:
    """pantalla-de-carga R2.2: successive readings of the real clock never decrease."""
    clock = MonotonicClock()

    readings = [clock.now() for _ in range(1000)]

    assert readings == sorted(readings)
