"""Integration tests of the JSON creature catalog, with real files in tmp_path."""

import io
import json
import logging
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from yunque.application.choose_loading_creature import ChooseLoadingCreature
from yunque.application.creature_catalog import (
    CatalogEntry,
    CatalogUnavailableError,
    CreatureCatalogSource,
    SpriteFrames,
)
from yunque.infrastructure import game_assets
from yunque.infrastructure.json_creature_catalog import JsonCreatureCatalog
from yunque_core.creature import Creature

# Present in the assets folder name and in the hostile contents: it must never leak.
MARKER = "secretmarker"
MAX_BYTES = 65_536
BOM = b"\xef\xbb\xbf"
NUMERIC_SPRITE_FIELDS = ("bank", "u", "v", "width", "height", "frames")

Document = dict[str, Any]


@pytest.fixture
def assets(tmp_path: Path) -> Path:
    folder = tmp_path / f"{MARKER}-assets"
    folder.mkdir()
    return folder


def _creature(index: int = 0) -> Document:
    return {
        "id": f"creature-{index}",
        "name": f"Creature {index}",
        "sprite": {"bank": 0, "u": 0, "v": 0, "width": 32, "height": 32, "frames": 2},
    }


def _document(count: int = 4) -> Document:
    return {"version": 1, "creatures": [_creature(index) for index in range(count)]}


def _entry(index: int) -> CatalogEntry:
    return CatalogEntry(
        creature=Creature(creature_id=f"creature-{index}", name=f"Creature {index}"),
        sprite=SpriteFrames(bank=0, u=0, v=0, width=32, height=32, frame_count=2),
    )


def _encode(document: object) -> bytes:
    return json.dumps(document).encode("utf-8")


def _write(assets: Path, content: object) -> None:
    raw = content if isinstance(content, bytes) else _encode(content)
    (assets / "creatures.json").write_bytes(raw)


def _load(assets: Path) -> list[CatalogEntry]:
    source: CreatureCatalogSource = JsonCreatureCatalog(assets)
    return list(source.load())


def _rejected(assets: Path, caplog: pytest.LogCaptureFixture) -> str:
    """Load a catalog that must be rejected, check its log and return the reason."""
    caplog.clear()
    caplog.set_level(logging.DEBUG)
    catalog = JsonCreatureCatalog(assets)
    with pytest.raises(CatalogUnavailableError) as error:
        catalog.load()
    reason = str(error.value)
    warnings = [record for record in caplog.records if record.levelno >= logging.WARNING]
    assert len(warnings) == 1
    record = warnings[0]
    message = record.getMessage()
    assert record.levelno == logging.WARNING
    assert reason
    assert reason in message
    assert "\n" not in message
    assert record.exc_info is None
    assert record.exc_text is None
    assert record.stack_info is None
    for text in (reason, caplog.text):
        assert MARKER not in text.casefold()
        assert "Traceback" not in text
    return reason


# Valid catalogs


def test_valid_catalog_is_loaded_in_file_order(assets: Path) -> None:
    """pantalla-de-carga R6.1: the creatures and their frames are loaded in order."""
    document = _document(3)
    document["creatures"].reverse()
    document["creatures"][0]["sprite"] = {
        "bank": 2,
        "u": 8,
        "v": 16,
        "width": 24,
        "height": 40,
        "frames": 1,
    }
    _write(assets, document)

    entries = _load(assets)

    assert entries == [
        CatalogEntry(
            creature=Creature(creature_id="creature-2", name="Creature 2"),
            sprite=SpriteFrames(bank=2, u=8, v=16, width=24, height=40, frame_count=1),
        ),
        _entry(1),
        _entry(0),
    ]


@pytest.mark.parametrize("count", [1, 100])
def test_catalog_with_the_minimum_and_maximum_creatures_is_loaded(assets: Path, count: int) -> None:
    """pantalla-de-carga R6.1: 1 and 100 creatures are accepted."""
    _write(assets, _document(count))

    assert _load(assets) == [_entry(index) for index in range(count)]


def test_catalog_with_bom_is_loaded(assets: Path) -> None:
    """pantalla-de-carga R6.1: a UTF-8 byte order mark is accepted."""
    _write(assets, BOM + _encode(_document(1)))

    assert _load(assets) == [_entry(0)]


def test_catalog_of_exactly_the_size_limit_is_loaded(assets: Path) -> None:
    """pantalla-de-carga R6.1: a file of exactly 64 KB is accepted."""
    content = _encode(_document(1))
    _write(assets, content + b" " * (MAX_BYTES - len(content)))

    assert _load(assets) == [_entry(0)]


def test_texts_of_the_maximum_length_are_loaded(assets: Path) -> None:
    """pantalla-de-carga R6.1: an id of 32 and a name of 24 characters are accepted."""
    document = _document(1)
    document["creatures"][0]["id"] = "a" * 32
    document["creatures"][0]["name"] = "ñ" * 24
    _write(assets, document)

    assert _load(assets)[0].creature == Creature(creature_id="a" * 32, name="ñ" * 24)


@pytest.mark.parametrize(
    "sprite",
    [
        {"bank": 0, "u": 0, "v": 0, "width": 16, "height": 16, "frames": 1},
        {"bank": 2, "u": 128, "v": 192, "width": 64, "height": 64, "frames": 2},
    ],
    ids=["smallest", "touching-the-bank-edge"],
)
def test_frames_at_the_limits_are_loaded(assets: Path, sprite: dict[str, int]) -> None:
    """pantalla-de-carga R6.3: admitted sizes and frames up to the bank edge are accepted."""
    document = _document(1)
    document["creatures"][0]["sprite"] = sprite
    _write(assets, document)

    loaded = _load(assets)[0].sprite

    assert loaded.frame_count == sprite["frames"]
    assert (loaded.bank, loaded.u, loaded.v) == (sprite["bank"], sprite["u"], sprite["v"])
    assert (loaded.width, loaded.height) == (sprite["width"], sprite["height"])


def test_valid_catalog_logs_no_warning(assets: Path, caplog: pytest.LogCaptureFixture) -> None:
    """pantalla-de-carga R6.5: nothing is warned when the catalog is used."""
    caplog.set_level(logging.DEBUG)
    _write(assets, _document())

    _load(assets)

    assert [r for r in caplog.records if r.levelno >= logging.WARNING] == []


# Unreadable files


def test_missing_file_is_rejected(assets: Path, caplog: pytest.LogCaptureFixture) -> None:
    """pantalla-de-carga R6.2: a catalog that does not exist is discarded."""
    _rejected(assets, caplog)


def test_missing_assets_folder_is_rejected(assets: Path, caplog: pytest.LogCaptureFixture) -> None:
    """pantalla-de-carga R6.2: a catalog in a folder that does not exist is discarded."""
    _rejected(assets / "missing", caplog)


def test_folder_in_place_of_the_file_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """pantalla-de-carga R6.2: a catalog that cannot be read is discarded."""
    (assets / "creatures.json").mkdir()

    _rejected(assets, caplog)


@pytest.mark.parametrize(
    "content",
    [
        b"",
        f'{{"version": 1, "creatures": [{MARKER}'.encode(),
        b"\xff\xfe" + MARKER.encode(),
        f'{{"{MARKER}": 1, "{MARKER}": 2}}'.encode(),
        _encode(_document(1)).replace(b'"version": 1', b'"version": 1, "version": 1'),
        _encode(_document(1)).replace(b'"u": 0', b'"u": NaN'),
        _encode(_document(1)).replace(b'"u": 0', b'"u": Infinity'),
        _encode(_document(1)).replace(b'"u": 0', b'"u": 1e999'),
        _encode(_document(1)).replace(b'"u": 0', b'"u": ' + b"1" * 5000),
        b"[" * 30_000 + b"]" * 30_000,
    ],
    ids=[
        "empty",
        "broken",
        "not-utf8",
        "duplicate-marker-key",
        "duplicate-version",
        "nan",
        "infinity",
        "overflow",
        "too-many-digits",
        "deep-nesting",
    ],
)
def test_file_that_is_not_strict_json_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture, content: bytes
) -> None:
    """pantalla-de-carga R6.2: a file that is not valid JSON is discarded."""
    _write(assets, content)

    _rejected(assets, caplog)


def test_file_over_the_size_limit_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """pantalla-de-carga R6.2: a valid catalog of one byte over 64 KB is discarded."""
    content = _encode(_document(1))
    _write(assets, content + b" " * (MAX_BYTES + 1 - len(content)))

    _rejected(assets, caplog)


# Schema


@pytest.mark.parametrize(
    "root",
    [None, [], [_document(1)], MARKER, 1, True],
    ids=["null", "empty-list", "list", "text", "number", "bool"],
)
def test_root_that_is_not_an_object_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture, root: object
) -> None:
    """pantalla-de-carga R6.2: the root must be an object."""
    _write(assets, root)

    _rejected(assets, caplog)


def _level(document: Document, level: str) -> Document:
    target: Document = document
    if level != "root":
        target = document["creatures"][-1]
    if level == "sprite":
        target = target["sprite"]
    return target


@pytest.mark.parametrize(
    ("level", "key"),
    [
        ("root", "version"),
        ("root", "creatures"),
        ("creature", "id"),
        ("creature", "name"),
        ("creature", "sprite"),
        *[("sprite", field) for field in NUMERIC_SPRITE_FIELDS],
    ],
)
def test_missing_key_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture, level: str, key: str
) -> None:
    """pantalla-de-carga R6.2: every key is required at the three levels."""
    document = _document()
    del _level(document, level)[key]
    _write(assets, document)

    _rejected(assets, caplog)


@pytest.mark.parametrize("level", ["root", "creature", "sprite"])
def test_unknown_key_is_rejected_without_naming_it(
    assets: Path, caplog: pytest.LogCaptureFixture, level: str
) -> None:
    """pantalla-de-carga R6.2: no extra key is admitted, and R6.5 keeps its name out."""
    document = _document()
    _level(document, level)[MARKER] = MARKER
    _write(assets, document)

    _rejected(assets, caplog)


@pytest.mark.parametrize(
    "version",
    [0, 2, True, 1.0, 1.5, "1", None, MARKER],
    ids=["zero", "two", "true", "float-one", "decimal", "text", "null", "marker"],
)
def test_version_other_than_the_integer_one_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture, version: object
) -> None:
    """pantalla-de-carga R6.2: the version is the integer 1."""
    document = _document()
    document["version"] = version
    _write(assets, document)

    _rejected(assets, caplog)


@pytest.mark.parametrize("field", NUMERIC_SPRITE_FIELDS)
@pytest.mark.parametrize(
    "make_value",
    [
        lambda valid: True,
        lambda valid: False,
        float,
        lambda valid: valid + 0.5,
        str,
        lambda valid: None,
        lambda valid: [valid],
        lambda valid: MARKER,
    ],
    ids=["true", "false", "float", "decimal", "text", "null", "list", "marker"],
)
def test_sprite_field_that_is_not_an_integer_is_rejected_with_its_path(
    assets: Path,
    caplog: pytest.LogCaptureFixture,
    field: str,
    make_value: Callable[[int], object],
) -> None:
    """pantalla-de-carga R6.2: every number is an integer; R6.5 logs the field path."""
    document = _document()
    sprite = document["creatures"][3]["sprite"]
    sprite[field] = make_value(sprite[field])
    _write(assets, document)

    reason = _rejected(assets, caplog)

    assert f"creatures[3].sprite.{field}" in reason


@pytest.mark.parametrize("field", ["id", "name"])
@pytest.mark.parametrize(
    "value",
    [1, 1.5, True, None, [MARKER], {MARKER: MARKER}],
    ids=["int", "decimal", "bool", "null", "list", "object"],
)
def test_id_or_name_that_is_not_text_is_rejected_with_its_path(
    assets: Path, caplog: pytest.LogCaptureFixture, field: str, value: object
) -> None:
    """pantalla-de-carga R6.2: id and name are text; R6.5 logs the field path."""
    document = _document()
    document["creatures"][3][field] = value
    _write(assets, document)

    reason = _rejected(assets, caplog)

    assert f"creatures[3].{field}" in reason


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("id", ""),
        ("id", "a" * 33),
        ("id", MARKER.upper()),
        ("id", f"{MARKER} space"),
        ("id", f"../{MARKER}"),
        ("name", ""),
        ("name", "a" * 25),
        ("name", MARKER * 100),
        ("name", f"{MARKER}\n"),
        ("name", f"{MARKER}\ud800"),
    ],
    ids=[
        "empty-id",
        "long-id",
        "uppercase-id",
        "id-with-space",
        "id-like-a-path",
        "empty-name",
        "long-name",
        "very-long-name",
        "name-with-newline",
        "name-with-lone-surrogate",
    ],
)
def test_text_that_breaks_a_creature_rule_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture, field: str, value: str
) -> None:
    """pantalla-de-carga R6.2: texts out of the limits discard the whole catalog."""
    document = _document()
    document["creatures"][3][field] = value
    # json.dumps escapes the lone surrogate, so the file is still valid UTF-8.
    _write(assets, document)

    reason = _rejected(assets, caplog)

    assert "creatures[3]" in reason


@pytest.mark.parametrize(
    "creatures",
    [None, {}, {"0": _creature()}, MARKER, 1, []],
    ids=["null", "empty-object", "object", "text", "number", "empty-list"],
)
def test_creatures_that_is_not_a_list_with_elements_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture, creatures: object
) -> None:
    """pantalla-de-carga R6.2: creatures is a list with at least one element."""
    _write(assets, {"version": 1, "creatures": creatures})

    reason = _rejected(assets, caplog)

    assert "creatures" in reason


def test_more_than_100_creatures_are_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """pantalla-de-carga R6.2: 101 creatures are over the limit."""
    document = _document(101)
    assert len(_encode(document)) <= MAX_BYTES
    _write(assets, document)

    _rejected(assets, caplog)


@pytest.mark.parametrize("element", [None, [], 1, MARKER], ids=["null", "list", "number", "text"])
@pytest.mark.parametrize("level", ["creature", "sprite"])
def test_creature_or_sprite_that_is_not_an_object_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture, level: str, element: object
) -> None:
    """pantalla-de-carga R6.2: creatures and sprites are objects."""
    document = _document()
    if level == "creature":
        document["creatures"][3] = element
    else:
        document["creatures"][3]["sprite"] = element
    _write(assets, document)

    reason = _rejected(assets, caplog)

    assert "creatures[3]" in reason


# Catalog rules


def test_duplicated_identifier_discards_the_whole_catalog(
    assets: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """pantalla-de-carga R6.3: two creatures cannot share an identifier."""
    document = _document()
    document["creatures"][0]["id"] = MARKER
    document["creatures"][3]["id"] = MARKER
    _write(assets, document)

    reason = _rejected(assets, caplog)

    assert "creatures[3]" in reason


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("bank", -1),
        ("bank", 3),
        ("width", 8),
        ("width", 20),
        ("width", 72),
        ("height", 8),
        ("height", 20),
        ("height", 72),
        ("frames", 0),
        ("frames", 3),
        ("u", -1),
        ("v", -1),
        ("u", 193),
        ("v", 225),
        ("u", 987654),
    ],
)
def test_bad_frames_in_the_last_creature_discard_the_whole_catalog(
    assets: Path, caplog: pytest.LogCaptureFixture, field: str, value: int
) -> None:
    """pantalla-de-carga R6.3: sizes not admitted and frames outside the bank."""
    document = _document()
    document["creatures"][3]["sprite"][field] = value
    _write(assets, document)

    reason = _rejected(assets, caplog)

    assert "creatures[3].sprite" in reason
    assert "987654" not in reason


def test_only_the_first_broken_rule_is_logged(
    assets: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """pantalla-de-carga R6.5: one warning, for the first rule that the file breaks."""
    document = _document()
    document["creatures"][1]["sprite"]["width"] = "32"
    document["creatures"][3]["sprite"]["height"] = "32"
    _write(assets, document)

    reason = _rejected(assets, caplog)

    assert "creatures[1].sprite.width" in reason
    assert "creatures[3]" not in reason


# Catalog path


def _record_opened_files(monkeypatch: pytest.MonkeyPatch) -> list[Path]:
    """Record every path opened through io.open or Path.open."""
    opened: list[Path] = []
    real_io_open = io.open
    real_path_open = Path.open

    def io_open(file: Any, *args: Any, **kwargs: Any) -> Any:
        opened.append(Path(file))
        return real_io_open(file, *args, **kwargs)

    def path_open(self: Path, *args: Any, **kwargs: Any) -> Any:
        opened.append(self)
        return real_path_open(self, *args, **kwargs)

    monkeypatch.setattr("builtins.open", io_open)
    monkeypatch.setattr(io, "open", io_open)
    monkeypatch.setattr(Path, "open", path_open)
    return opened


@pytest.mark.parametrize("kind", ["parent", "nested-parent", "absolute"])
def test_catalog_path_outside_the_assets_folder_is_not_opened(
    assets: Path,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
    kind: str,
) -> None:
    """pantalla-de-carga R6.4: a path that leaves the folder is rejected without opening it."""
    outside = assets.parent / "outside.json"
    outside.write_bytes(_encode(_document(1)))
    _write(assets, _document(1))
    relative = {
        "parent": "../outside.json",
        "nested-parent": "sub/../../outside.json",
        "absolute": str(outside),
    }[kind]
    monkeypatch.setattr(game_assets, "CATALOG_FILE", relative)
    opened = _record_opened_files(monkeypatch)

    _rejected(assets, caplog)

    assert opened == []


def test_the_resolved_path_is_the_one_that_is_read(
    assets: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R6.4: the file read is the path that was checked."""
    _write(assets, _document(1))
    catalog = JsonCreatureCatalog(assets)
    monkeypatch.setattr(game_assets, "CATALOG_FILE", "sub/../creatures.json")
    opened = _record_opened_files(monkeypatch)

    assert list(catalog.load()) == [_entry(0)]
    assert set(opened) == {assets.resolve() / "creatures.json"}


def test_catalog_file_name_is_read_on_each_load(
    assets: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R6.1: the catalog is the file named by the assets layout."""
    (assets / "other.json").write_bytes(_encode(_document(2)))
    catalog = JsonCreatureCatalog(assets)
    monkeypatch.setattr(game_assets, "CATALOG_FILE", "other.json")

    assert list(catalog.load()) == [_entry(0), _entry(1)]


# Assets layout


def test_default_creature_is_the_built_in_one() -> None:
    """pantalla-de-carga R6.3: the default creature has admitted frames in bank 0."""
    assert (
        CatalogEntry(
            creature=Creature(creature_id="default", name="Default"),
            sprite=SpriteFrames(bank=0, u=0, v=0, width=32, height=32, frame_count=2),
        )
        == game_assets.DEFAULT_CREATURE
    )


def test_assets_layout_points_to_the_game_assets_folder() -> None:
    """pantalla-de-carga R6.1: the catalog lives in the assets folder of the game."""
    assert Path(__file__).resolve().parents[2] / "assets" == game_assets.ASSETS_DIR
    assert game_assets.CATALOG_FILE == "creatures.json"
    assert game_assets.RESOURCES_FILE == "yunque.pyxres"


# Verification: hostile contents and paths


def _node_locations(node: object, location: tuple[str | int, ...] = ()) -> list[Any]:
    """Return the location of every value of a JSON document, the root included."""
    locations: list[Any] = [location]
    if isinstance(node, dict):
        for key, value in node.items():
            locations += _node_locations(value, (*location, key))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            locations += _node_locations(value, (*location, index))
    return locations


@pytest.mark.parametrize(
    "hostile",
    [None, False, 10**4000, -(10**4000), 1e308, f"{MARKER}\x00", [[MARKER]], {}],
    ids=["null", "false", "huge", "huge-negative", "big-float", "nul-text", "list", "object"],
)
def test_hostile_value_at_any_position_only_discards_the_catalog(
    assets: Path, caplog: pytest.LogCaptureFixture, hostile: object
) -> None:
    """pantalla-de-carga R6.2: any wrong value discards the catalog, and R6.5 keeps it out."""
    for location in _node_locations(_document(2)):
        document: Any = _document(2)
        if location:
            parent = document
            for step in location[:-1]:
                parent = parent[step]
            parent[location[-1]] = hostile
        else:
            document = hostile
        _write(assets, document)

        reason = _rejected(assets, caplog)

        assert "0000000000" not in reason, location
        assert "0000000000" not in caplog.text, location


@pytest.mark.parametrize(("first", "second"), [(0, 1), (0, 99), (98, 99)])
def test_duplicated_identifier_is_found_at_any_distance(
    assets: Path, caplog: pytest.LogCaptureFixture, first: int, second: int
) -> None:
    """pantalla-de-carga R6.3: a repeated identifier is found in a full catalog."""
    document = _document(100)
    document["creatures"][second]["id"] = document["creatures"][first]["id"]
    _write(assets, document)

    assert f"creatures[{second}].id" in _rejected(assets, caplog)


def test_duplicated_key_written_with_an_escape_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """pantalla-de-carga R6.2: a key repeated through a unicode escape is still repeated."""
    content = _encode(_document(1)).replace(b'"version": 1', rb'"version": 1, "vers\u0069on": 1')
    _write(assets, content)

    _rejected(assets, caplog)


@pytest.mark.parametrize("name", ["", ".", "..", f"{MARKER}\x00.json"])
def test_file_name_that_names_no_file_inside_the_folder_is_rejected(
    assets: Path, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    """pantalla-de-carga R6.4: such a path is rejected with the catalog error."""
    monkeypatch.setattr(game_assets, "CATALOG_FILE", name)

    _rejected(assets, caplog)


def test_link_that_leaves_the_assets_folder_is_not_opened(
    assets: Path, caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R6.4: a junction or symlink pointing outside is rejected."""
    outside = assets.parent / "outside"
    outside.mkdir()
    _write(outside, _document(1))
    link = assets / "link"
    if sys.platform == "win32":
        import _winapi

        _winapi.CreateJunction(str(outside), str(link))
    else:
        link.symlink_to(outside, target_is_directory=True)
    monkeypatch.setattr(game_assets, "CATALOG_FILE", "link/creatures.json")
    opened = _record_opened_files(monkeypatch)

    _rejected(assets, caplog)

    assert opened == []


def test_discarded_catalog_ends_in_the_default_creature(assets: Path) -> None:
    """pantalla-de-carga R6.2: the use case goes on with the default creature."""

    class FirstIndex:
        def randrange(self, n: int) -> int:
            return 0

    _write(assets, b"{")
    use_case = ChooseLoadingCreature(
        JsonCreatureCatalog(assets), FirstIndex(), game_assets.DEFAULT_CREATURE
    )

    assert use_case.execute() == game_assets.DEFAULT_CREATURE
