"""core only imports the standard library and itself (decision 0026).

The check parses the sources with ast, so no module is executed.
"""

import ast
import sys
from pathlib import Path

import pytest

CORE_SOURCES = Path(__file__).resolve().parents[1] / "src"
CORE_PACKAGE = "yunque_core"
ALLOWED_PACKAGES = sys.stdlib_module_names | {CORE_PACKAGE}


def find_forbidden_imports(source: str) -> list[str]:
    """Return the absolute imports of source that are neither stdlib nor core."""
    imported: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            imported.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            imported.append(node.module)
    return [name for name in imported if name.split(".")[0] not in ALLOWED_PACKAGES]


def test_core_sources_only_import_stdlib_and_core() -> None:
    """decision 0026: no file of core/src imports a third party library or the client."""
    files = sorted(CORE_SOURCES.rglob("*.py"))
    assert files, f"no sources found in {CORE_SOURCES}"

    offenders = {
        str(path.relative_to(CORE_SOURCES)): forbidden
        for path in files
        if (forbidden := find_forbidden_imports(path.read_text(encoding="utf-8")))
    }

    assert offenders == {}


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("import requests", ["requests"]),
        ("from pyxel import btn", ["pyxel"]),
        ("import requests.adapters", ["requests.adapters"]),
        ("import re, requests as web", ["requests"]),
        ("from yunque.application import ports", ["yunque.application"]),
        ("def load() -> None:\n    import yaml", ["yaml"]),
        ("from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    import pyxel", ["pyxel"]),
    ],
    ids=[
        "third-party",
        "pyxel-from",
        "submodule",
        "mixed-line",
        "client",
        "inside-function",
        "type-checking",
    ],
)
def test_check_detects_forbidden_imports(source: str, expected: list[str]) -> None:
    """decision 0026: the check reports every import outside the stdlib and core."""
    assert find_forbidden_imports(source) == expected


@pytest.mark.parametrize(
    "source",
    [
        "import re",
        "from dataclasses import dataclass",
        "from collections.abc import Callable, Sequence",
        "from __future__ import annotations",
        "import yunque_core",
        "from yunque_core.shared.random_choice import choose",
        "from . import creature",
        "from .shared.random_choice import choose",
        "from .. import creature",
    ],
)
def test_check_accepts_stdlib_core_and_relative_imports(source: str) -> None:
    """decision 0026: the stdlib, core itself and relative imports are allowed."""
    assert find_forbidden_imports(source) == []
