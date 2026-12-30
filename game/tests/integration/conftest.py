"""Shared fixtures of the integration tests."""

import pytest
import pyxel


@pytest.fixture(scope="session")
def headless_pyxel() -> None:
    """Start Pyxel without a window. ``pyxel.init`` can only be called once per process."""
    pyxel.init(64, 64, headless=True)
