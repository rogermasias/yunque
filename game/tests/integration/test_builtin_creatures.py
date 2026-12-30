"""Tests of the creatures that come with the game."""

import importlib.util

import pytest

from yunque.infrastructure.builtin_creatures import ANVIL
from yunque.infrastructure.in_memory_creature_catalog import InMemoryCreatureCatalog
from yunque_core.creature import Creature
from yunque_core.pixel_sprite import TRANSPARENT_PIXEL


def test_anvil_is_the_anvil_creature() -> None:
    """pantalla-de-carga R1.4: the built-in creature has its identifier and its name."""
    assert ANVIL.creature == Creature("anvil", "Anvil")


def test_anvil_has_two_different_frames_of_32_by_32() -> None:
    """pantalla-de-carga R1.4: the drawing that is shown, with its animation (R5.3)."""
    sprite = ANVIL.sprite

    assert (sprite.width, sprite.height) == (32, 32)
    assert len(sprite.frames) == 2
    assert sprite.frames[0] != sprite.frames[1]


@pytest.mark.parametrize("index", [0, 1])
def test_anvil_stands_on_the_bottom_row(index: int) -> None:
    """pantalla-de-carga R1.4: the creature touches the line it walks on."""
    assert len(ANVIL.sprite.frames) == 2

    bottom_row = ANVIL.sprite.frames[index][-1]

    assert set(bottom_row) != {TRANSPARENT_PIXEL}


@pytest.mark.parametrize("index", [0, 1])
def test_anvil_has_transparent_top_corners(index: int) -> None:
    """pantalla-de-carga R1.4: the drawing is a figure, not a filled square."""
    assert len(ANVIL.sprite.frames) == 2

    top_row = ANVIL.sprite.frames[index][0]

    assert (top_row[0], top_row[-1]) == (TRANSPARENT_PIXEL, TRANSPARENT_PIXEL)


def test_anvil_is_the_same_every_time_it_is_built() -> None:
    """pantalla-de-carga R1.4: the drawing is fixed data, without chance or time."""
    spec = importlib.util.find_spec("yunque.infrastructure.builtin_creatures")
    assert spec is not None and spec.loader is not None
    other_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(other_module)

    assert other_module.ANVIL == ANVIL


def test_anvil_can_be_the_whole_catalog() -> None:
    """pantalla-de-carga R3.3: with only the built-in creature, the catalog serves it."""
    assert list(InMemoryCreatureCatalog([ANVIL]).load()) == [ANVIL]
