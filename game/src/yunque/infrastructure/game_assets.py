"""Layout of the game assets: their folder, file names and built-in default creature."""

from pathlib import Path
from typing import Final

from yunque.application.creature_catalog import CatalogEntry, SpriteFrames
from yunque_core.creature import Creature

# This file is game/src/yunque/infrastructure/game_assets.py.
_GAME_DIR: Final = Path(__file__).resolve().parents[3]

ASSETS_DIR: Final[Path] = _GAME_DIR / "assets"
CATALOG_FILE: Final = "creatures.json"
RESOURCES_FILE: Final = "yunque.pyxres"

DEFAULT_CREATURE: Final[CatalogEntry] = CatalogEntry(
    creature=Creature(creature_id="default", name="Default"),
    sprite=SpriteFrames(bank=0, u=0, v=0, width=32, height=32, frame_count=2),
)
