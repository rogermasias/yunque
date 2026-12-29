"""Tests of the creature catalog value objects and port."""

import re
from collections.abc import Sequence
from dataclasses import FrozenInstanceError

import pytest

from yunque.application.creature_catalog import (
    CatalogEntry,
    CatalogUnavailableError,
    CreatureCatalogSource,
    InvalidSpriteError,
    SpriteFrames,
)
from yunque_core.creature import Creature


def build_sprite(
    *,
    bank: int = 0,
    u: int = 0,
    v: int = 0,
    width: int = 16,
    height: int = 16,
    frame_count: int = 1,
) -> SpriteFrames:
    return SpriteFrames(bank=bank, u=u, v=v, width=width, height=height, frame_count=frame_count)


def build_entry() -> CatalogEntry:
    return CatalogEntry(creature=Creature(creature_id="slime", name="Slime"), sprite=build_sprite())


class FakeCatalogSource:
    """In-memory fake of the CreatureCatalogSource port."""

    def __init__(self, entries: Sequence[CatalogEntry] = (), error: str | None = None) -> None:
        self._entries = entries
        self._error = error

    def load(self) -> Sequence[CatalogEntry]:
        if self._error is not None:
            raise CatalogUnavailableError(self._error)
        return self._entries


@pytest.mark.parametrize("size", [16, 24, 64])
@pytest.mark.parametrize("side", ["width", "height"])
def test_accepts_admitted_frame_sizes(side: str, size: int) -> None:
    """pantalla-de-carga R6.3: sides of 16 to 64 in multiples of 8 are admitted."""
    sprite = build_sprite(**{side: size})

    assert getattr(sprite, side) == size


@pytest.mark.parametrize("size", [-16, -8, 0, 8, 15, 17, 20, 63, 65, 72])
@pytest.mark.parametrize("side", ["width", "height"])
def test_rejects_frame_sizes_not_admitted(side: str, size: int) -> None:
    """pantalla-de-carga R6.3: a side outside the admitted sizes is rejected."""
    with pytest.raises(InvalidSpriteError, match=side):
        build_sprite(**{side: size})


@pytest.mark.parametrize("bank", [0, 1, 2])
def test_accepts_existing_banks(bank: int) -> None:
    """pantalla-de-carga R6.3: the image banks 0 to 2 exist."""
    assert build_sprite(bank=bank).bank == bank


@pytest.mark.parametrize("bank", [-1, 3])
def test_rejects_missing_banks(bank: int) -> None:
    """pantalla-de-carga R6.3: frames in a bank that does not exist are rejected."""
    with pytest.raises(InvalidSpriteError, match="bank"):
        build_sprite(bank=bank)


@pytest.mark.parametrize("frame_count", [1, 2])
def test_accepts_one_or_two_frames(frame_count: int) -> None:
    """pantalla-de-carga R6.3: a creature has one or two animation frames."""
    assert build_sprite(frame_count=frame_count).frame_count == frame_count


@pytest.mark.parametrize("frame_count", [-1, 0, 3])
def test_rejects_other_frame_counts(frame_count: int) -> None:
    """pantalla-de-carga R6.3: any other number of frames is rejected."""
    with pytest.raises(InvalidSpriteError, match="frame_count"):
        build_sprite(frame_count=frame_count)


@pytest.mark.parametrize(
    ("u", "v", "width", "height", "frame_count"),
    [
        (0, 0, 16, 16, 1),
        (240, 0, 16, 16, 1),
        (0, 240, 16, 16, 1),
        (224, 0, 16, 16, 2),
        (192, 192, 64, 64, 1),
        (128, 192, 64, 64, 2),
    ],
    ids=["origin", "right-edge", "bottom-edge", "two-frames-edge", "corner", "largest-two-frames"],
)
def test_accepts_frames_up_to_the_bank_edges(
    u: int, v: int, width: int, height: int, frame_count: int
) -> None:
    """pantalla-de-carga R6.3: frames that end exactly at pixel 256 are inside the bank."""
    sprite = build_sprite(u=u, v=v, width=width, height=height, frame_count=frame_count)

    assert (sprite.u, sprite.v) == (u, v)


@pytest.mark.parametrize(
    ("u", "v", "width", "height", "frame_count"),
    [
        (241, 0, 16, 16, 1),
        (0, 241, 16, 16, 1),
        (225, 0, 16, 16, 2),
        (240, 0, 16, 16, 2),
        (129, 0, 64, 64, 2),
        (0, 193, 64, 64, 2),
        (256, 0, 16, 16, 1),
        (0, 256, 16, 16, 1),
    ],
    ids=[
        "one-pixel-right",
        "one-pixel-below",
        "second-frame-one-pixel-right",
        "only-second-frame-outside",
        "largest-second-frame-outside",
        "two-frames-below",
        "u-past-bank",
        "v-past-bank",
    ],
)
def test_rejects_frames_outside_the_bank(
    u: int, v: int, width: int, height: int, frame_count: int
) -> None:
    """pantalla-de-carga R6.3: a frame that leaves the 256 x 256 bank is rejected."""
    with pytest.raises(InvalidSpriteError):
        build_sprite(u=u, v=v, width=width, height=height, frame_count=frame_count)


@pytest.mark.parametrize("value", [-1, -16])
@pytest.mark.parametrize("coordinate", ["u", "v"])
def test_rejects_negative_coordinates(coordinate: str, value: int) -> None:
    """pantalla-de-carga R6.3: a frame starting before the bank is rejected."""
    with pytest.raises(InvalidSpriteError, match=rf"\b{coordinate}\b"):
        build_sprite(**{coordinate: value})


@pytest.mark.parametrize("value", [987654, -987654], ids=["positive", "negative"])
@pytest.mark.parametrize("field", ["bank", "u", "v", "width", "height", "frame_count"])
def test_error_message_never_includes_the_received_value(field: str, value: int) -> None:
    """pantalla-de-carga R6.3 (R6.5): the message names the field, never the value."""
    with pytest.raises(InvalidSpriteError) as error:
        build_sprite(**{field: value})

    message = str(error.value)
    assert re.search(rf"\b{field}\b", message)
    assert "987654" not in message
    assert "987654" not in repr(error.value)


def test_invalid_sprite_error_is_a_value_error() -> None:
    """pantalla-de-carga R6.3: the rejection is reported as a ValueError."""
    with pytest.raises(ValueError) as error:
        build_sprite(width=8)

    assert isinstance(error.value, InvalidSpriteError)


def test_sprite_frames_are_immutable_and_compared_by_value() -> None:
    """pantalla-de-carga R6.3: validated frames cannot change afterwards."""
    sprite = build_sprite()

    with pytest.raises(FrozenInstanceError):
        sprite.width = 8  # type: ignore[misc]

    assert sprite == build_sprite()
    assert hash(sprite) == hash(build_sprite())
    assert sprite != build_sprite(bank=1)


def test_catalog_entry_is_immutable_and_compared_by_value() -> None:
    """pantalla-de-carga R6.3: a catalog entry is a value object."""
    entry = build_entry()

    with pytest.raises(FrozenInstanceError):
        entry.sprite = build_sprite(bank=1)  # type: ignore[misc]

    assert entry == build_entry()
    assert hash(entry) == hash(build_entry())


def test_port_returns_the_catalog_entries() -> None:
    """pantalla-de-carga R6.3: a source of the port provides the catalog entries."""
    source: CreatureCatalogSource = FakeCatalogSource(entries=[build_entry()])

    assert source.load() == [build_entry()]


def test_port_reports_an_unusable_catalog_with_its_reason() -> None:
    """pantalla-de-carga R6.3: a discarded catalog is reported with the reason."""
    source: CreatureCatalogSource = FakeCatalogSource(error="duplicated identifier")

    with pytest.raises(CatalogUnavailableError) as error:
        source.load()

    assert str(error.value) == "duplicated identifier"


@pytest.mark.parametrize(
    ("u", "v", "width", "height", "frame_count"),
    [
        (192, 240, 64, 16, 1),
        (240, 192, 16, 64, 1),
        (128, 240, 64, 16, 2),
        (224, 192, 16, 64, 2),
    ],
    ids=["wide", "tall", "wide-two-frames", "tall-two-frames"],
)
def test_accepts_non_square_frames_up_to_the_bank_edges(
    u: int, v: int, width: int, height: int, frame_count: int
) -> None:
    """pantalla-de-carga R6.3: width limits the u axis and height limits the v axis."""
    sprite = build_sprite(u=u, v=v, width=width, height=height, frame_count=frame_count)

    assert (sprite.width, sprite.height) == (width, height)


@pytest.mark.parametrize(
    ("u", "v", "width", "height", "frame_count", "field"),
    [
        (193, 0, 64, 16, 1, "u"),
        (0, 193, 16, 64, 1, "v"),
        (129, 0, 64, 16, 2, "u"),
        (0, 193, 16, 64, 2, "v"),
    ],
    ids=["wide-right", "tall-below", "wide-two-frames-right", "tall-two-frames-below"],
)
def test_rejects_non_square_frames_outside_the_bank(
    u: int, v: int, width: int, height: int, frame_count: int, field: str
) -> None:
    """pantalla-de-carga R6.3: each axis is checked with its own side and is named."""
    with pytest.raises(InvalidSpriteError, match=rf"^{field} \+ "):
        build_sprite(u=u, v=v, width=width, height=height, frame_count=frame_count)


@pytest.mark.parametrize("value", [10**5000, -(10**5000)], ids=["huge", "huge-negative"])
@pytest.mark.parametrize("field", ["bank", "u", "v", "width", "height", "frame_count"])
def test_rejects_huge_numbers_with_the_sprite_error(field: str, value: int) -> None:
    """pantalla-de-carga R6.3 (R6.5): a huge number is rejected without formatting it."""
    with pytest.raises(InvalidSpriteError) as error:
        build_sprite(**{field: value})

    assert len(str(error.value)) < 80
