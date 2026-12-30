"""The built-in creature through the real adapters, the loading scene and Pyxel."""

import pytest
import pyxel
from recording_screen import RecordingScreen
from translators import game_translator

from yunque.application.choose_loading_creature import ChooseLoadingCreature
from yunque.application.creature_catalog import CatalogEntry
from yunque.infrastructure.builtin_creatures import ANVIL
from yunque.infrastructure.in_memory_creature_catalog import InMemoryCreatureCatalog
from yunque.infrastructure.monotonic_clock import MonotonicClock
from yunque.infrastructure.seeded_random import SeededRandom
from yunque.presentation import layout
from yunque.presentation.scenes.coming_soon_scene import ComingSoonScene
from yunque.presentation.scenes.loading_scene import LoadingScene
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.screen import PyxelScreen
from yunque_core.pixel_sprite import TRANSPARENT_PIXEL

BACKGROUND = 1


@pytest.mark.usefixtures("headless_pyxel")
@pytest.mark.parametrize("flipped", [False, True], ids=["right", "left"])
@pytest.mark.parametrize("index", [0, 1])
def test_pyxel_paints_every_pixel_of_the_anvil(index: int, flipped: bool) -> None:
    """pantalla-de-carga R1.4: the real drawing reaches the screen, facing either way (R5.2)."""
    screen = PyxelScreen()
    screen.clear(BACKGROUND)

    screen.sprite(0, 0, ANVIL.sprite, index, flipped)

    rows = [row[::-1] if flipped else row for row in ANVIL.sprite.frames[index]]
    expected = [
        [BACKGROUND if pixel == TRANSPARENT_PIXEL else int(pixel, 16) for pixel in row]
        for row in rows
    ]
    assert [[pyxel.screen.pget(x, y) for x in range(32)] for y in range(32)] == expected


@pytest.mark.parametrize("entries", [(ANVIL,), ()], ids=["catalog", "empty-catalog"])
def test_the_loading_scene_shows_the_anvil(entries: tuple[CatalogEntry, ...]) -> None:
    """pantalla-de-carga R3.4: with the anvil alone, or none, the anvil walks on the screen."""
    choose_creature = ChooseLoadingCreature(
        InMemoryCreatureCatalog(entries), SeededRandom(1234), ANVIL
    )
    translator = game_translator()
    scene = LoadingScene(
        choose_creature, MonotonicClock(), lambda: ComingSoonScene(translator), translator
    )
    screen = RecordingScreen()

    scene.update(InputState(confirm=False))
    scene.draw(screen)

    assert [call for call in screen.calls if call[0] == "sprite"] == [
        ("sprite", layout.WALK_LEFT, layout.CREATURE_BOTTOM_Y - 32, ANVIL.sprite, 0, False)
    ]
