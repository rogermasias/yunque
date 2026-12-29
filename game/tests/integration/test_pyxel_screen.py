"""Tests of ``PyxelScreen``, reading back the pixels of a headless Pyxel screen."""

import subprocess
import sys

import pytest
import pyxel

from yunque.presentation.shared.progress_bar import draw_progress_bar
from yunque.presentation.shared.screen import PyxelScreen, Screen
from yunque.presentation.shared.text_layout import CHAR_WIDTH
from yunque_core.pixel_sprite import PIXEL_COLORS, TRANSPARENT_PIXEL, PixelSprite

pytestmark = pytest.mark.usefixtures("headless_pyxel")

BACKGROUND = 1
# Region of 4 x 2 pixels without horizontal symmetry. Color 0 is used as transparent.
PATTERN = ["2304", "5006"]
PATTERN_U = 8
PATTERN_V = 16


@pytest.fixture
def screen() -> Screen:
    """Adapter under test, over a screen already filled with the background color."""
    pyxel.cls(BACKGROUND)
    return PyxelScreen()


@pytest.fixture
def pattern_bank() -> int:
    """Load the pattern in image bank 1 and return the bank."""
    pyxel.images[1].cls(0)
    pyxel.images[1].set(PATTERN_U, PATTERN_V, PATTERN)
    return 1


def pixels(x: int, y: int, width: int, height: int) -> list[list[int]]:
    """Colors of a region of the screen, by rows."""
    return [
        [pyxel.screen.pget(column, row) for column in range(x, x + width)]
        for row in range(y, y + height)
    ]


def painted(color: int) -> set[tuple[int, int]]:
    """Coordinates of every pixel of the screen that has ``color``."""
    return {
        (x, y)
        for x in range(pyxel.width)
        for y in range(pyxel.height)
        if pyxel.screen.pget(x, y) == color
    }


def test_clear_fills_the_whole_screen(screen: Screen) -> None:
    """pantalla-de-carga R1.2: clearing fills every pixel with the color."""
    screen.clear(5)

    assert len(painted(5)) == pyxel.width * pyxel.height


def test_text_is_written_at_the_given_position(screen: Screen) -> None:
    """pantalla-de-carga R1.2: the text is drawn with the built-in font."""
    pyxel.text(10, 20, "Ab", 7)
    expected = painted(7)
    pyxel.cls(BACKGROUND)

    screen.text(10, 20, "Ab", 7)

    assert expected
    assert painted(7) == expected


def test_rect_is_filled(screen: Screen) -> None:
    """pantalla-de-carga R1.2: the fill of the bar is a filled rectangle."""
    screen.rect(3, 4, 5, 3, 9)

    assert painted(9) == {(x, y) for x in range(3, 8) for y in range(4, 7)}


def test_rectb_draws_only_the_border(screen: Screen) -> None:
    """pantalla-de-carga R1.2: the border of the bar leaves the inside untouched."""
    screen.rectb(3, 4, 5, 4, 9)

    assert painted(9) == {
        (x, y) for x in range(3, 8) for y in range(4, 8) if x in (3, 7) or y in (4, 7)
    }
    assert pyxel.screen.pget(5, 5) == BACKGROUND


def test_sprite_draws_the_region_of_the_bank_without_the_transparent_color(
    screen: Screen, pattern_bank: int
) -> None:
    """pantalla-de-carga R1.2: the image is drawn and its transparent color is not."""
    screen.sprite(10, 12, pattern_bank, PATTERN_U, PATTERN_V, 4, 2, 0)

    assert pixels(10, 12, 4, 2) == [[2, 3, BACKGROUND, 4], [5, BACKGROUND, BACKGROUND, 6]]


def test_sprite_uses_the_given_transparent_color(screen: Screen, pattern_bank: int) -> None:
    """pantalla-de-carga R1.2: any color of the palette can be the transparent one."""
    screen.sprite(10, 12, pattern_bank, PATTERN_U, PATTERN_V, 4, 2, 3)

    assert pixels(10, 12, 4, 2) == [[2, BACKGROUND, 0, 4], [5, 0, 0, 6]]


def test_sprite_with_negative_width_is_flipped(screen: Screen, pattern_bank: int) -> None:
    """pantalla-de-carga R5.2: the creature is drawn facing the other way."""
    screen.sprite(10, 12, pattern_bank, PATTERN_U, PATTERN_V, -4, 2, 0)

    assert pixels(10, 12, 4, 2) == [[4, BACKGROUND, 3, 2], [6, BACKGROUND, BACKGROUND, 5]]


@pytest.mark.parametrize("height", [1, 2])
def test_bar_without_inner_height_paints_no_fill(screen: Screen, height: int) -> None:
    """pantalla-de-carga R1.2: a bar as thin as its border only shows the border."""
    draw_progress_bar(screen, 3, 4, 10, height, 100, 9, 7)

    assert painted(9) == set()


def test_progress_bar_is_painted_with_a_one_pixel_border(screen: Screen) -> None:
    """pantalla-de-carga R1.2: the bar on screen is a border and a partial fill inside."""
    draw_progress_bar(screen, 3, 4, 12, 5, 50, 9, 7)

    assert painted(9) == {(x, y) for x in range(4, 9) for y in range(5, 8)}
    assert painted(7) == {
        (x, y) for x in range(3, 15) for y in range(4, 9) if x in (3, 14) or y in (4, 8)
    }


def test_char_width_is_the_width_of_the_built_in_font(screen: Screen) -> None:
    """pantalla-de-carga R1.2: the centering uses the real width of each character."""
    assert CHAR_WIDTH == pyxel.FONT_WIDTH
    screen.text(0, 0, "MMMM", 7)

    assert 3 * CHAR_WIDTH <= max(x for x, _ in painted(7)) < 4 * CHAR_WIDTH


Frame = tuple[str, ...]


def framed(*first_rows: str, width: int = 16, height: int = 16) -> Frame:
    """Frame that starts with ``first_rows``, padded with transparent pixels."""
    rows = [row.ljust(width, TRANSPARENT_PIXEL) for row in first_rows]
    rows += [TRANSPARENT_PIXEL * width] * (height - len(rows))
    return tuple(rows)


def drawing(*frames: Frame) -> PixelSprite:
    """Sprite made of the given frames."""
    return PixelSprite(width=len(frames[0][0]), height=len(frames[0]), frames=frames)


def expected_screen(
    x: int, y: int, frame: Frame, *, flipped: bool = False, background: int = BACKGROUND
) -> list[list[int]]:
    """Whole screen that results from painting ``frame`` at ``(x, y)`` on ``background``."""
    colors = [[background] * pyxel.width for _ in range(pyxel.height)]
    for row, pixels_of_row in enumerate(frame):
        ordered = pixels_of_row[::-1] if flipped else pixels_of_row
        for column, pixel in enumerate(ordered):
            if pixel != TRANSPARENT_PIXEL:
                colors[y + row][x + column] = int(pixel, 16)
    return colors


def whole_screen() -> list[list[int]]:
    """Colors of every pixel of the screen, by rows."""
    return pixels(0, 0, pyxel.width, pyxel.height)


def test_pixel_sprite_paints_the_sixteen_colors_with_their_index(screen: Screen) -> None:
    """pantalla-de-carga R1.4: every color of the drawing, black too, is painted."""
    frame = (PIXEL_COLORS,) * 16
    screen.clear(11)

    screen.pixel_sprite(10, 12, drawing(frame), 0, False)

    assert whole_screen() == expected_screen(10, 12, frame, background=11)


def test_pixel_sprite_leaves_what_is_below_the_transparent_pixels(screen: Screen) -> None:
    """pantalla-de-carga R1.4: a ``.`` pixel is not painted over what was there."""
    screen.rect(10, 12, 2, 1, 9)

    screen.pixel_sprite(10, 12, drawing(framed(".0.7")), 0, False)

    assert pixels(10, 12, 4, 2) == [[9, 0, BACKGROUND, 7], [BACKGROUND] * 4]


@pytest.mark.parametrize("index", [0, 1])
def test_pixel_sprite_paints_the_requested_frame(screen: Screen, index: int) -> None:
    """pantalla-de-carga R1.4: the frame asked for is the one on screen."""
    frames = (framed("23", "4"), framed("..56", ".7"))

    screen.pixel_sprite(3, 4, drawing(*frames), index, False)

    assert whole_screen() == expected_screen(3, 4, frames[index])


@pytest.mark.parametrize(("width", "height"), [(16, 24), (32, 16)])
def test_pixel_sprite_paints_a_drawing_that_is_not_square(
    screen: Screen, width: int, height: int
) -> None:
    """pantalla-de-carga R1.4: the drawing is painted whole at its real size."""
    rows = ["2" + "." * (width - 2) + "3"]
    rows += ["." * width] * (height - 2)
    rows += ["4" + "." * (width - 2) + "5"]
    frame = tuple(rows)

    screen.pixel_sprite(7, 9, drawing(frame), 0, False)

    assert whole_screen() == expected_screen(7, 9, frame)


@pytest.mark.parametrize("flipped", [False, True])
def test_pixel_sprite_is_mirrored_only_when_flipped(screen: Screen, flipped: bool) -> None:
    """pantalla-de-carga R5.2: the creature can face the other way in the same rectangle."""
    frame = framed("23.4", "5..6", "0" * 9)

    screen.pixel_sprite(10, 12, drawing(frame), 0, flipped)

    assert whole_screen() == expected_screen(10, 12, frame, flipped=flipped)


def test_pixel_sprite_changes_direction_between_two_paintings(screen: Screen) -> None:
    """pantalla-de-carga R5.2: a flipped painting does not stick to the next ones."""
    frame = framed("2345")
    sprite = drawing(frame)

    for flipped in (False, True, False):
        screen.clear(BACKGROUND)
        screen.pixel_sprite(10, 12, sprite, 0, flipped)

        assert whole_screen() == expected_screen(10, 12, frame, flipped=flipped)


def test_pixel_sprite_does_not_confuse_drawings_or_frames(screen: Screen) -> None:
    """pantalla-de-carga R1.4: each painting shows its own drawing and frame."""
    first = drawing(framed("22"), framed("33"))
    second = drawing(framed("44"), framed("55"))

    for sprite, index in [(first, 0), (second, 0), (first, 1), (second, 1), (first, 0)]:
        screen.clear(BACKGROUND)
        screen.pixel_sprite(10, 12, sprite, index, False)

        assert whole_screen() == expected_screen(10, 12, sprite.frames[index])


def test_pixel_sprite_creates_one_image_per_different_frame(
    screen: Screen, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R1.4: the image of a frame is reused, also by equal drawings."""
    created: list[tuple[int, int]] = []
    image_class = pyxel.Image

    def counting_image(width: int, height: int) -> pyxel.Image:
        created.append((width, height))
        return image_class(width, height)

    monkeypatch.setattr(pyxel, "Image", counting_image)
    frames = (framed("abcdef"), framed("fedcba"))

    screen.pixel_sprite(0, 0, drawing(*frames), 0, False)
    screen.pixel_sprite(0, 0, drawing(*frames), 0, True)
    screen.pixel_sprite(0, 0, drawing(*frames), 0, False)

    assert created == [(16, 16)]

    screen.pixel_sprite(0, 0, drawing(*frames), 1, False)
    screen.pixel_sprite(0, 0, drawing(*frames), 1, False)

    assert created == [(16, 16), (16, 16)]


@pytest.mark.parametrize("index", [-1, 2])
def test_pixel_sprite_rejects_a_frame_out_of_range(screen: Screen, index: int) -> None:
    """pantalla-de-carga R1.4: a frame that does not exist raises and paints nothing."""
    sprite = drawing(framed("22"), framed("33"))

    with pytest.raises(ValueError):
        screen.pixel_sprite(10, 12, sprite, index, False)

    assert painted(BACKGROUND) == {(x, y) for x in range(pyxel.width) for y in range(pyxel.height)}


# Run in its own process: the palette is global and ``pyxel.init`` can only be called once.
PALETTE_SCRIPT = """
import pyxel
from yunque.presentation.shared.screen import PyxelScreen
from yunque_core.pixel_sprite import PixelSprite

original = list(pyxel.colors)
first, second = PyxelScreen(), PyxelScreen()
assert list(pyxel.colors) == original, "building a PyxelScreen changed the palette"

pyxel.init(64, 64, headless=True)
original = list(pyxel.colors)
assert len(original) == 16, len(original)

sprite = PixelSprite(width=16, height=16, frames=(("0" * 16,) * 16, ("." * 15 + "f",) * 16))
for screen in (first, second, first):
    screen.pixel_sprite(0, 0, sprite, 0, False)
    screen.pixel_sprite(0, 0, sprite, 1, True)

assert len(pyxel.colors) == 17, len(pyxel.colors)
assert list(pyxel.colors)[:16] == original, "the first 16 colors changed"
"""


def test_the_palette_grows_only_once_and_only_when_painting() -> None:
    """pantalla-de-carga R1.4: one extra transparent color, the 16 others untouched."""
    result = subprocess.run(
        [sys.executable, "-c", PALETTE_SCRIPT],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )

    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(("width", "height"), [(32, 16), (16, 24), (64, 64)])
def test_pixel_sprite_mirrors_every_size_within_its_rectangle(
    screen: Screen, width: int, height: int
) -> None:
    """pantalla-de-carga R5.2: not square and maximum size drawings are mirrored whole."""
    rows = ["23" + "." * (width - 3) + "4"]
    rows += ["5" * (width // 2) + "." * (width - width // 2)] * (height - 2)
    rows += ["." * (width - 1) + "6"]
    frame = tuple(rows)
    x, y = (pyxel.width - width) // 2, (pyxel.height - height) // 2

    screen.pixel_sprite(x, y, drawing(frame), 0, True)

    assert whole_screen() == expected_screen(x, y, frame, flipped=True)


def test_pixel_sprite_mirrors_the_requested_frame_over_what_was_there(screen: Screen) -> None:
    """pantalla-de-carga R5.2: the flipped second frame keeps what is below its ``.``."""
    screen.clear(11)
    frames = (framed("22"), framed("3..0.4"))

    screen.pixel_sprite(10, 12, drawing(*frames), 1, True)

    assert whole_screen() == expected_screen(10, 12, frames[1], flipped=True, background=11)
