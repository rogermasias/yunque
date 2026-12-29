"""Isolation rules of core that the import contracts do not fully cover.

The checks read the files (tomllib and ast), so no module is executed.
"""

import ast
import tomllib
from pathlib import Path

import pytest

CORE_ROOT = Path(__file__).resolve().parents[1]
SOURCES = CORE_ROOT / "src"
SHARED = SOURCES / "yunque_core" / "shared"


def find_imports_outside_shared(source: str, package: str) -> list[str]:
    """Return what source, a module of package, takes from core outside core.shared."""
    targets: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            targets.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            parts = package.split(".")
            base = parts[: len(parts) - node.level + 1] if node.level else []
            module = ".".join(base + ([node.module] if node.module else []))
            targets.extend(f"{module}.{alias.name}" for alias in node.names)
    return [
        target
        for target in targets
        if target.split(".")[0] == "yunque_core"
        and target.split(".")[:2] != ["yunque_core", "shared"]
    ]


def test_core_declares_no_dependencies() -> None:
    """decision 0026: core has no external dependencies, not even declared ones."""
    config = tomllib.loads((CORE_ROOT / "pyproject.toml").read_text(encoding="utf-8"))

    assert config["project"]["dependencies"] == []
    assert "optional-dependencies" not in config["project"]


def test_shared_takes_nothing_from_the_rest_of_core() -> None:
    """decision 0032: not even a name re-exported by the root package of core."""
    files = sorted(SHARED.rglob("*.py"))
    assert files, f"no sources found in {SHARED}"

    offenders = {
        str(path.relative_to(SOURCES)): found
        for path in files
        if (
            found := find_imports_outside_shared(
                path.read_text(encoding="utf-8"),
                ".".join(path.parent.relative_to(SOURCES).parts),
            )
        )
    }

    assert offenders == {}


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("import yunque_core", ["yunque_core"]),
        ("from yunque_core import Creature", ["yunque_core.Creature"]),
        ("from yunque_core.creature import Creature", ["yunque_core.creature.Creature"]),
        ("from .. import Creature", ["yunque_core.Creature"]),
        ("from ..creature import Creature", ["yunque_core.creature.Creature"]),
    ],
)
def test_shared_check_detects_imports_of_the_rest_of_core(source: str, expected: list[str]) -> None:
    """decision 0032: absolute and relative imports that leave shared are reported."""
    assert find_imports_outside_shared(source, "yunque_core.shared") == expected


@pytest.mark.parametrize(
    "source",
    [
        "import re",
        "from collections.abc import Sequence",
        "from yunque_core.shared.random_choice import choose",
        "from yunque_core import shared",
        "from .random_choice import choose",
        "from . import random_choice",
    ],
)
def test_shared_check_accepts_stdlib_and_shared_imports(source: str) -> None:
    """decision 0032: the stdlib and shared itself are allowed."""
    assert find_imports_outside_shared(source, "yunque_core.shared") == []
