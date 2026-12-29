"""Creature catalog read from a JSON file of the assets folder."""

import logging
from collections.abc import Sequence
from pathlib import Path
from typing import Final

from yunque.application.creature_catalog import (
    CatalogEntry,
    CatalogUnavailableError,
    InvalidSpriteError,
    SpriteFrames,
)
from yunque.infrastructure import game_assets
from yunque.infrastructure.shared.json_files import JsonFileError, read_json
from yunque.infrastructure.shared.safe_paths import UnsafePathError, resolve_inside
from yunque_core.creature import Creature, InvalidCreatureError

_MAX_FILE_BYTES: Final = 64 * 1024
_FORMAT_VERSION: Final = 1
_MIN_CREATURES: Final = 1
_MAX_CREATURES: Final = 100
_ROOT_KEYS: Final = ("version", "creatures")
_CREATURE_KEYS: Final = ("id", "name", "sprite")
_SPRITE_KEYS: Final = ("bank", "u", "v", "width", "height", "frames")

_logger: Final = logging.getLogger(__name__)


class _SchemaError(Exception):
    """The content breaks a catalog rule. The message never includes file content."""


class JsonCreatureCatalog:
    """CreatureCatalogSource that reads and validates a JSON catalog."""

    def __init__(self, assets_dir: Path) -> None:
        """Use the catalog file inside ``assets_dir``."""
        self._assets_dir = assets_dir

    def load(self) -> Sequence[CatalogEntry]:
        """Return the catalog entries in file order.

        The whole file is validated, and rejected at the first rule it breaks.

        Raises:
            CatalogUnavailableError: If the file cannot be used. The reason is
                logged once, without file content or disk paths.
        """
        try:
            path = resolve_inside(self._assets_dir, game_assets.CATALOG_FILE)
            return _parse_catalog(read_json(path, _MAX_FILE_BYTES))
        except (UnsafePathError, JsonFileError, _SchemaError) as error:
            reason = str(error)
            # No traceback: the causes can carry disk paths.
            _logger.warning("Creature catalog discarded: %s", reason)
            raise CatalogUnavailableError(reason) from None


def _parse_catalog(document: object) -> tuple[CatalogEntry, ...]:
    root = _exact_object(document, _ROOT_KEYS, "catalog")
    version = root["version"]
    # type() rather than isinstance(): true is not a number of the format.
    if type(version) is not int or version != _FORMAT_VERSION:
        raise _SchemaError(f"version: must be the integer {_FORMAT_VERSION}")
    return _parse_creatures(root["creatures"])


def _parse_creatures(value: object) -> tuple[CatalogEntry, ...]:
    if not isinstance(value, list) or not _MIN_CREATURES <= len(value) <= _MAX_CREATURES:
        raise _SchemaError(
            f"creatures: must be a list of {_MIN_CREATURES} to {_MAX_CREATURES} elements"
        )
    entries: dict[str, CatalogEntry] = {}
    for index, element in enumerate(value):
        path = f"creatures[{index}]"
        entry = _parse_entry(element, path)
        if entry.creature.creature_id in entries:
            raise _SchemaError(f"{path}.id: repeats the identifier of an earlier creature")
        entries[entry.creature.creature_id] = entry
    return tuple(entries.values())


def _parse_entry(value: object, path: str) -> CatalogEntry:
    data = _exact_object(value, _CREATURE_KEYS, path)
    return CatalogEntry(
        creature=_parse_creature(data, path),
        sprite=_parse_sprite(data["sprite"], f"{path}.sprite"),
    )


def _parse_creature(data: dict[str, object], path: str) -> Creature:
    creature_id = _text(data, "id", path)
    name = _text(data, "name", path)
    try:
        return Creature(creature_id=creature_id, name=name)
    except InvalidCreatureError as error:
        raise _SchemaError(f"{path}: {error}") from None


def _parse_sprite(value: object, path: str) -> SpriteFrames:
    data = _exact_object(value, _SPRITE_KEYS, path)
    numbers = {key: _integer(data, key, path) for key in _SPRITE_KEYS}
    try:
        return SpriteFrames(
            bank=numbers["bank"],
            u=numbers["u"],
            v=numbers["v"],
            width=numbers["width"],
            height=numbers["height"],
            frame_count=numbers["frames"],
        )
    except InvalidSpriteError as error:
        raise _SchemaError(f"{path}: {error}") from None


def _exact_object(value: object, keys: tuple[str, ...], path: str) -> dict[str, object]:
    if not isinstance(value, dict) or value.keys() != set(keys):
        raise _SchemaError(f"{path}: must be an object with exactly the keys {', '.join(keys)}")
    return value


def _text(data: dict[str, object], key: str, path: str) -> str:
    value = data[key]
    if not isinstance(value, str):
        raise _SchemaError(f"{path}.{key}: must be text")
    return value


def _integer(data: dict[str, object], key: str, path: str) -> int:
    value = data[key]
    if type(value) is not int:
        raise _SchemaError(f"{path}.{key}: must be an integer")
    return value
