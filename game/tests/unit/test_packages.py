"""Smoke test: the workspace packages are installed and importable (task 4)."""

import importlib

import pytest


@pytest.mark.parametrize(
    "module",
    [
        "yunque",
        "yunque.application",
        "yunque.infrastructure",
        "yunque.presentation",
    ],
)
def test_package_is_importable(module: str) -> None:
    assert importlib.import_module(module).__name__ == module
