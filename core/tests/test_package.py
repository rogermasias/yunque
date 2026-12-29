"""Smoke test: the core package is installed and importable (task 4)."""

import importlib


def test_core_package_is_importable() -> None:
    assert importlib.import_module("yunque_core").__name__ == "yunque_core"
