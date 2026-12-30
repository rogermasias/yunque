"""Tests of the font of the game: its file, what it draws and what happens without it."""

import hashlib
import logging
from pathlib import Path

import pytest
import pyxel

import yunque
from yunque.infrastructure.builtin_translations import TRANSLATIONS
from yunque.main import FONT_PATH
from yunque.presentation import layout
from yunque.presentation.shared.screen import PyxelScreen
from yunque.presentation.shared.text_layout import draw_centered_text

FONT_NAME = "PixelMplus10-Regular.ttf"
FONT_SIZE = 10
FONT_SHA256 = "01b5e4aea5a3bbe80463c178e7868d5a34cd75e8ed7bc4d97097ebb1a71af7c7"
SPANISH_CHARACTERS = "áéíóúüñÁÉÍÓÚÜÑ¿¡"
# A character of the private use area: no font has it, so it shows what a missing one paints.
MISSING_CHARACTER = "\ue000"
BACKGROUND = 1
COLOR = 7

Pixels = set[tuple[int, int]]


def painted() -> Pixels:
    """Coordinates of every pixel of the screen that has the color of the text."""
    return {
        (x, y)
        for x in range(pyxel.width)
        for y in range(pyxel.height)
        if pyxel.screen.pget(x, y) == COLOR
    }


def written(screen: PyxelScreen, text: str, x: int = 5, y: int = 5) -> Pixels:
    """Pixels painted when ``screen`` writes ``text`` on a clean screen."""
    pyxel.cls(BACKGROUND)
    screen.text(x, y, text, COLOR)
    return painted()


def not_drawn(screen: PyxelScreen, characters: str) -> list[str]:
    """Characters that paint nothing, or the same as a character the font lacks."""
    missing = written(screen, MISSING_CHARACTER)
    return [character for character in characters if written(screen, character) in (set(), missing)]


@pytest.fixture
def game_screen(headless_pyxel: None, caplog: pytest.LogCaptureFixture) -> PyxelScreen:
    """Screen with the font of the game, checked not to have fallen back to the built-in one."""
    assert FONT_PATH.is_file(), "the font of the game is not in the package"
    screen = PyxelScreen(FONT_PATH)
    assert [record for record in caplog.records if record.levelno >= logging.WARNING] == []
    return screen


def test_the_font_is_loaded_from_a_fixed_path_inside_the_game() -> None:
    """textos-multiidioma R6.1: the font is in the ``assets`` of the ``yunque`` package."""
    package = Path(yunque.__file__).resolve().parent

    assert FONT_PATH.resolve() == package / "assets" / "fonts" / FONT_NAME


def test_the_font_file_is_the_expected_one() -> None:
    """textos-multiidioma R5.1: the game ships the font, byte by byte the reviewed one."""
    assert FONT_PATH.is_file()
    assert hashlib.sha256(FONT_PATH.read_bytes()).hexdigest() == FONT_SHA256


def test_the_font_goes_with_its_license() -> None:
    """textos-multiidioma R5.1: the font is shipped together with its license."""
    license_file = FONT_PATH.with_name("LICENSE.txt")

    assert license_file.is_file()
    content = license_file.read_text(encoding="utf-8")
    for line in (
        FONT_NAME,
        "Copyright (C) 2013 itouhiro",
        "Copyright (C) 2002-2013 M+ FONTS PROJECT",
        "M+ FONT LICENSE",
        "Unlimited permission is granted to use, copy, and distribute them",
        'THESE FONTS ARE PROVIDED "AS IS" WITHOUT WARRANTY.',
    ):
        assert line in content


def test_text_is_painted_with_the_font_of_the_game(game_screen: PyxelScreen) -> None:
    """textos-multiidioma R5.1: the screen writes with the font and measures with it."""
    font = pyxel.Font(str(FONT_PATH), FONT_SIZE)
    text = "Añ¿"
    pyxel.cls(BACKGROUND)
    pyxel.text(3, 4, text, COLOR, font)
    expected = painted()

    assert expected
    assert written(game_screen, text, 3, 4) == expected
    assert game_screen.text_width(text) == font.text_width(text)
    assert game_screen.text_width("") == 0


def test_the_font_draws_the_spanish_characters(game_screen: PyxelScreen) -> None:
    """textos-multiidioma R5.1: accents, ``ü``, ``ñ``, capitals and opening marks."""
    assert not_drawn(game_screen, SPANISH_CHARACTERS) == []


def test_the_font_draws_every_character_of_the_translations(game_screen: PyxelScreen) -> None:
    """textos-multiidioma R2.2: no translation has a character the font cannot draw."""
    characters = {character for translation in TRANSLATIONS for character in translation.text}
    assert characters

    assert not_drawn(game_screen, "".join(sorted(characters - {" "}))) == []


def test_every_translation_fits_in_the_width_of_the_screen(game_screen: PyxelScreen) -> None:
    """textos-multiidioma R2.3: every text fits in the screen with the font of the game."""
    widths = {
        translation.text: game_screen.text_width(translation.text) for translation in TRANSLATIONS
    }

    assert widths
    assert {text: width for text, width in widths.items() if width > layout.SCREEN_WIDTH} == {}


@pytest.mark.parametrize("font_path", [FONT_PATH, None], ids=["game-font", "built-in-font"])
@pytest.mark.parametrize("text", ["MMMM", "MMM"])
def test_centered_text_uses_the_width_of_the_font_in_use(
    font_path: Path | None, text: str, headless_pyxel: None
) -> None:
    """textos-multiidioma R5.3: each font centers the text with its own width."""
    if font_path is not None:
        assert font_path.is_file(), "the font of the game is not in the package"
    screen = PyxelScreen(font_path)
    font = [] if font_path is None else [pyxel.Font(str(font_path), FONT_SIZE)]
    width = font[0].text_width(text) if font else len(text) * pyxel.FONT_WIDTH
    pyxel.cls(BACKGROUND)
    pyxel.text((pyxel.width - width) // 2, 10, text, COLOR, *font)
    expected = painted()

    pyxel.cls(BACKGROUND)
    draw_centered_text(screen, text, 10, pyxel.width, COLOR)

    assert expected
    assert painted() == expected


@pytest.fixture(params=["absent", "damaged", "empty"])
def broken_font(request: pytest.FixtureRequest, tmp_path: Path) -> Path:
    """Path of a font that cannot be loaded."""
    path = tmp_path / f"{request.param}-font.ttf"
    if request.param == "damaged":
        path.write_bytes(b"not a font" * 100)
    elif request.param == "empty":
        path.write_bytes(b"")
    return path


def test_a_font_that_cannot_be_loaded_falls_back_to_the_built_in_one(
    broken_font: Path, headless_pyxel: None
) -> None:
    """textos-multiidioma R5.2: the screen keeps writing and measuring without the font."""
    text = "Cargando"
    pyxel.cls(BACKGROUND)
    pyxel.text(3, 4, text, COLOR)
    expected = painted()

    screen = PyxelScreen(broken_font)

    assert written(screen, text, 3, 4) == expected
    assert screen.text_width(text) == len(text) * pyxel.FONT_WIDTH


def test_a_font_that_cannot_be_loaded_is_logged_as_a_warning(
    broken_font: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """textos-multiidioma R5.2: the failure of the font is registered in the log."""
    caplog.set_level(logging.DEBUG)

    PyxelScreen(broken_font)

    assert [record.levelno for record in caplog.records] == [logging.WARNING]


def test_the_warning_names_the_font_file_without_its_path(
    broken_font: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """textos-multiidioma R6.2: the log gives the file name, never where it is on the computer."""
    caplog.set_level(logging.DEBUG)

    PyxelScreen(broken_font)

    assert len(caplog.records) == 1
    record = caplog.records[0]
    assert not record.exc_info
    assert not record.stack_info
    line = logging.Formatter().format(record)
    assert broken_font.name in line
    # The folder of the test is unique, so its name gives away any form of the path.
    assert broken_font.parent.name not in line
    assert str(broken_font.parent.parent) not in line
    assert "/" not in line
    assert "\\" not in line


def test_without_a_font_path_nothing_is_logged(caplog: pytest.LogCaptureFixture) -> None:
    """textos-multiidioma R5.2: not asking for a font is not a failure."""
    caplog.set_level(logging.DEBUG)

    PyxelScreen()

    assert caplog.records == []


def test_a_folder_in_place_of_the_font_falls_back_without_logging_its_path(
    tmp_path: Path, headless_pyxel: None, caplog: pytest.LogCaptureFixture
) -> None:
    """textos-multiidioma R5.2 and R6.2: a folder is not a font; only its name is logged."""
    folder = tmp_path / "folder-font.ttf"
    folder.mkdir()

    screen = PyxelScreen(folder)

    assert screen.text_width("Cargando") == len("Cargando") * pyxel.FONT_WIDTH
    assert [record.levelno for record in caplog.records] == [logging.WARNING]
    line = logging.Formatter().format(caplog.records[0])
    assert folder.name in line
    assert tmp_path.name not in line


def test_the_width_in_reserve_matches_what_the_built_in_font_advances(
    headless_pyxel: None,
) -> None:
    """textos-multiidioma R5.3: what follows a text starts at its width, with accents too."""
    screen = PyxelScreen()
    pyxel.cls(BACKGROUND)
    screen.text(0, 0, "áé|", COLOR)
    after_the_text = painted()
    pyxel.cls(BACKGROUND)
    screen.text(screen.text_width("áé"), 0, "|", COLOR)

    assert after_the_text == painted()


@pytest.mark.parametrize(
    "character",
    ["\t", "\r", "\x1f", " ", "~", "\x7f", "\x80", "\xa0", "ñ", "€", "\U0001f600"],
    ids=lambda character: f"U+{ord(character):04X}",
)
def test_the_width_in_reserve_is_right_at_the_limits_of_the_built_in_font(
    character: str, headless_pyxel: None
) -> None:
    """textos-multiidioma R5.3: every kind of character takes the room the font gives it."""
    screen = PyxelScreen()
    expected = written(screen, "|", screen.text_width(character), 0)

    assert expected
    assert written(screen, f"{character}|", 0, 0) - written(screen, character, 0, 0) == expected
