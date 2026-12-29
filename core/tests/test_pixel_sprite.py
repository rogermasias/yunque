"""Tests of the PixelSprite value object."""

import re
from dataclasses import FrozenInstanceError, replace

import pytest

from yunque_core.pixel_sprite import (
    PIXEL_COLORS,
    TRANSPARENT_PIXEL,
    InvalidPixelSpriteError,
    PixelSprite,
)

Frame = tuple[str, ...]

SIZE = 16
MARKER = "SECRETMARKER"


def make_frame(width: int = SIZE, height: int = SIZE, pixel: str = "7") -> Frame:
    """Build a frame fully painted with one pixel."""
    return (pixel * width,) * height


def blank_frame(width: int = SIZE, height: int = SIZE) -> Frame:
    """Build a frame with no painted pixel."""
    return make_frame(width, height, TRANSPARENT_PIXEL)


def with_row(frame: Frame, index: int, row: object) -> tuple[object, ...]:
    """Return a copy of the frame with one row replaced."""
    return (*frame[:index], row, *frame[index + 1 :])


def build(width: object = SIZE, height: object = SIZE, frames: object = None) -> PixelSprite:
    """Build a sprite from values of any type, to feed it invalid data."""
    if frames is None:
        frames = (make_frame(),)
    return PixelSprite(width=width, height=height, frames=frames)  # type: ignore[arg-type]


def assert_rejected(field: str, width: object, height: object, frames: object) -> str:
    """Check that the data is rejected naming exactly that field; return the message."""
    with pytest.raises(InvalidPixelSpriteError) as error:
        PixelSprite(width=width, height=height, frames=frames)  # type: ignore[arg-type]

    message = str(error.value)
    assert re.search(rf"(?<!\w){re.escape(field)}(?![\w\[])", message), message
    return message


def test_exposes_the_pixel_alphabet() -> None:
    """pantalla-de-carga R6.3: the admitted characters are the dot and 16 colours."""
    assert TRANSPARENT_PIXEL == "."
    assert PIXEL_COLORS == "0123456789abcdef"


def test_error_is_a_value_error() -> None:
    """pantalla-de-carga R6.3: a rejected drawing is reported as a value error."""
    assert issubclass(InvalidPixelSpriteError, ValueError)


@pytest.mark.parametrize("frame_count", [1, 2])
def test_accepts_one_or_two_frames(frame_count: int) -> None:
    """pantalla-de-carga R6.1: a valid drawing of 1 or 2 frames is built as given."""
    frames = (make_frame(), make_frame(pixel="a"))[:frame_count]

    sprite = PixelSprite(width=SIZE, height=SIZE, frames=frames)

    assert (sprite.width, sprite.height, sprite.frames) == (SIZE, SIZE, frames)


@pytest.mark.parametrize(
    ("width", "height"),
    [(16, 16), (64, 64), (16, 64), (64, 16), (24, 40)],
)
def test_accepts_admitted_sizes(width: int, height: int) -> None:
    """pantalla-de-carga R6.1: sizes from 16 to 64 in steps of 8 are valid, square or not."""
    sprite = PixelSprite(width=width, height=height, frames=(make_frame(width, height),))

    assert (sprite.width, sprite.height) == (width, height)


def test_accepts_every_colour_and_the_transparent_pixel() -> None:
    """pantalla-de-carga R6.1: the 16 colours and the dot are valid pixels."""
    frame = (PIXEL_COLORS, TRANSPARENT_PIXEL * SIZE) * (SIZE // 2)

    sprite = PixelSprite(width=SIZE, height=SIZE, frames=(frame,))

    assert sprite.frames == (frame,)


@pytest.mark.parametrize("position", [(0, 0), (15, 15)], ids=["first-pixel", "last-pixel"])
def test_accepts_frames_with_a_single_painted_pixel(position: tuple[int, int]) -> None:
    """pantalla-de-carga R6.1: one painted pixel is enough for a frame."""
    row_index, column = position
    row = "." * column + "0" + "." * (SIZE - column - 1)
    frame = with_row(blank_frame(), row_index, row)

    sprite = build(frames=(frame, frame))

    assert sprite.frames == (frame, frame)


def test_sprite_is_immutable() -> None:
    """pantalla-de-carga R6.1: a validated drawing cannot be changed afterwards."""
    sprite = build()

    with pytest.raises(FrozenInstanceError):
        sprite.width = 24  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        sprite.height = 24  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        sprite.frames = ()  # type: ignore[misc]


def test_sprites_with_the_same_data_are_equal_and_hashable() -> None:
    """pantalla-de-carga R6.1: equal drawings are the same value and the same dictionary key."""
    first = build()
    second = build()
    other = build(frames=(make_frame(pixel="1"),))

    assert first == second
    assert first != other
    assert {first: "drawing"}[second] == "drawing"


@pytest.mark.parametrize("size", [0, -16, 8, 15, 17, 63, 65, 72])
@pytest.mark.parametrize("field", ["width", "height"])
def test_rejects_sizes_that_are_not_admitted(field: str, size: int) -> None:
    """pantalla-de-carga R6.3: a side outside 16 to 64 or not a multiple of 8 is rejected."""
    width = size if field == "width" else SIZE
    height = size if field == "height" else SIZE
    frames = (make_frame(max(width, 0), max(height, 0)),)

    assert_rejected(field, width, height, frames)


@pytest.mark.parametrize(
    "size",
    [True, 16.0, "16", None],
    ids=["bool", "float", "str", "none"],
)
@pytest.mark.parametrize("field", ["width", "height"])
def test_rejects_sizes_that_are_not_integers(field: str, size: object) -> None:
    """pantalla-de-carga R6.3: a side of the wrong type is rejected with the domain error."""
    width = size if field == "width" else SIZE
    height = size if field == "height" else SIZE

    assert_rejected(field, width, height, (make_frame(),))


@pytest.mark.parametrize(
    "frames",
    [
        (),
        (make_frame(),) * 3,
        [make_frame()],
        None,
        1,
        "0" * SIZE,
    ],
    ids=["no-frames", "three-frames", "list", "none", "int", "str"],
)
def test_rejects_a_wrong_collection_of_frames(frames: object) -> None:
    """pantalla-de-carga R6.3: only a tuple of 1 or 2 frames is admitted."""
    assert_rejected("frames", SIZE, SIZE, frames)


@pytest.mark.parametrize(
    "frame",
    [list(make_frame()), None, 1, "0" * SIZE],
    ids=["list", "none", "int", "str"],
)
def test_rejects_a_frame_that_is_not_a_tuple(frame: object) -> None:
    """pantalla-de-carga R6.3: each frame must be a tuple of rows."""
    assert_rejected("frames[1]", SIZE, SIZE, (make_frame(), frame))


@pytest.mark.parametrize("row_count", [0, SIZE - 1, SIZE + 1])
def test_rejects_a_frame_with_a_wrong_number_of_rows(row_count: int) -> None:
    """pantalla-de-carga R6.3: each frame has exactly as many rows as the height."""
    frame = make_frame(height=row_count)

    assert_rejected("frames[1]", SIZE, SIZE, (make_frame(), frame))


@pytest.mark.parametrize(
    "row",
    ["", "0" * (SIZE - 1), "0" * (SIZE + 1)],
    ids=["empty", "short", "long"],
)
def test_rejects_a_row_with_a_wrong_length(row: str) -> None:
    """pantalla-de-carga R6.3: each row has exactly as many characters as the width."""
    frames = (make_frame(), with_row(make_frame(), 3, row))

    assert_rejected("frames[1][3]", SIZE, SIZE, frames)


@pytest.mark.parametrize(
    "row",
    [None, 1, b"0" * SIZE, ["0"] * SIZE, ("0",) * SIZE],
    ids=["none", "int", "bytes", "list-of-chars", "tuple-of-chars"],
)
def test_rejects_a_row_that_is_not_a_string(row: object) -> None:
    """pantalla-de-carga R6.3: a row of the wrong type is rejected with the domain error."""
    frames = (make_frame(), with_row(make_frame(), 3, row))

    assert_rejected("frames[1][3]", SIZE, SIZE, frames)


@pytest.mark.parametrize(
    "character",
    ["g", "A", "F", " ", "\n", "\x00", "#", "\u0661", "\uff11"],
    ids=[
        "letter-g",
        "capital-a",
        "capital-f",
        "space",
        "newline",
        "null",
        "hash",
        "arabic-digit",
        "fullwidth-digit",
    ],
)
@pytest.mark.parametrize("column", [0, SIZE - 1], ids=["first", "last"])
def test_rejects_forbidden_characters(character: str, column: int) -> None:
    """pantalla-de-carga R6.3: any character other than the dot or a colour is rejected."""
    row = "0" * column + character + "0" * (SIZE - column - 1)
    frames = (make_frame(), with_row(make_frame(), 3, row))

    assert_rejected("frames[1][3]", SIZE, SIZE, frames)


@pytest.mark.parametrize(
    ("field", "frames"),
    [
        ("frames[0]", (blank_frame(),)),
        ("frames[0]", (blank_frame(), make_frame())),
        ("frames[1]", (make_frame(), blank_frame())),
    ],
    ids=["only-frame", "first-of-two", "second-of-two"],
)
def test_rejects_a_frame_without_painted_pixels(field: str, frames: tuple[Frame, ...]) -> None:
    """pantalla-de-carga R6.3: every frame needs at least one painted pixel."""
    assert_rejected(field, SIZE, SIZE, frames)


@pytest.mark.parametrize(
    ("field", "width", "height", "frames", "value"),
    [
        ("width", 7777, SIZE, (make_frame(),), "7777"),
        ("width", MARKER, SIZE, (make_frame(),), MARKER),
        ("height", SIZE, 7777, (make_frame(),), "7777"),
        ("height", SIZE, MARKER, (make_frame(),), MARKER),
        ("frames", SIZE, SIZE, MARKER, MARKER),
        ("frames[1]", SIZE, SIZE, (make_frame(), MARKER), MARKER),
        ("frames[1][3]", SIZE, SIZE, (make_frame(), with_row(make_frame(), 3, MARKER)), MARKER),
        (
            "frames[1][3]",
            SIZE,
            SIZE,
            (make_frame(), with_row(make_frame(), 3, f"{MARKER}0000")),
            MARKER,
        ),
    ],
    ids=[
        "width-number",
        "width-text",
        "height-number",
        "height-text",
        "frames",
        "frame",
        "row-wrong-length",
        "row-wrong-characters",
    ],
)
def test_error_message_names_the_field_and_not_the_value(
    field: str, width: object, height: object, frames: object, value: str
) -> None:
    """pantalla-de-carga R6.5: the message says which field failed, never its value (A09)."""
    message = assert_rejected(field, width, height, frames)

    assert value.lower() not in message.lower()
    assert "\n" not in message


class LyingInt(int):
    """An int that claims to meet every size rule."""

    def __ge__(self, other: int) -> bool:
        return True

    def __le__(self, other: int) -> bool:
        return True

    def __mod__(self, other: int) -> int:
        return 0


class LyingStr(str):
    """A text that claims to have the right length."""

    def __len__(self) -> int:
        return SIZE


class UnhashableStr(str):
    """A text that cannot be part of a dictionary key."""

    __hash__ = None  # type: ignore[assignment]


class LyingTuple(tuple):  # type: ignore[type-arg]
    """A tuple that claims to have one item, whatever it holds."""

    def __len__(self) -> int:
        return 1


@pytest.mark.parametrize("field", ["width", "height"])
def test_rejects_a_size_that_disguises_itself_as_admitted(field: str) -> None:
    """pantalla-de-carga R6.3: an int subclass cannot smuggle in a forbidden size."""
    width = LyingInt(8) if field == "width" else SIZE
    height = LyingInt(8) if field == "height" else SIZE
    frames = (make_frame(int(width), int(height)),)

    assert_rejected(field, width, height, frames)


@pytest.mark.parametrize(
    "row",
    [LyingStr("0"), UnhashableStr("0" * SIZE)],
    ids=["lying-length", "unhashable"],
)
def test_rejects_a_string_subclass_as_a_row(row: str) -> None:
    """pantalla-de-carga R6.3: a row cannot fake its length or break the dictionary key."""
    frames = (make_frame(), with_row(make_frame(), 3, row))

    assert_rejected("frames[1][3]", SIZE, SIZE, frames)


def test_rejects_a_tuple_subclass_that_hides_frames() -> None:
    """pantalla-de-carga R6.3: the number of frames cannot be faked."""
    frames = LyingTuple((make_frame(),) * 3)

    assert_rejected("frames", SIZE, SIZE, frames)


def test_rejects_frames_with_width_and_height_swapped() -> None:
    """pantalla-de-carga R6.3: rows follow the height and characters follow the width."""
    transposed = make_frame(width=64, height=16)

    assert_rejected("frames[0]", 16, 64, (transposed,))


def test_replacing_a_field_validates_the_drawing_again() -> None:
    """pantalla-de-carga R6.1: a copy with other data is validated when it is created."""
    sprite = build()

    with pytest.raises(InvalidPixelSpriteError):
        replace(sprite, width=24)
