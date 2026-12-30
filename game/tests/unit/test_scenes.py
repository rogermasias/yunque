"""Tests of ``ComingSoonScene`` and ``ErrorScene``, with a recording screen."""

import pytest
from recording_screen import RecordingScreen
from translators import game_translator

from yunque.application.translator import TextId, Translation, Translator
from yunque.infrastructure.builtin_translations import LANGUAGES, SPANISH
from yunque.presentation import layout, texts
from yunque.presentation.scenes.coming_soon_scene import ComingSoonScene
from yunque.presentation.scenes.error_scene import ErrorScene
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import Screen
from yunque.presentation.shared.text_layout import centered_x

Call = tuple[str | int, ...]


def drawn(scene: Scene) -> list[Call]:
    screen: RecordingScreen = RecordingScreen()
    target: Screen = screen
    scene.draw(target)
    return screen.calls


def centered_screen(message: str) -> list[Call]:
    x = centered_x(RecordingScreen().text_width(message), layout.SCREEN_WIDTH)
    return [
        ("clear", layout.BACKGROUND_COLOR),
        ("text", x, layout.CENTER_Y, message, layout.TEXT_COLOR),
    ]


LANGUAGE_TEXTS = [
    ("es-ES", "Próximamente", "Ha ocurrido un error. Pulsa Esc para salir."),
    ("en-US", "Coming soon", "Something went wrong. Press Esc to quit."),
]


@pytest.mark.parametrize(("code", "coming_soon", "error"), LANGUAGE_TEXTS)
def test_the_coming_soon_scene_shows_its_text_centered(
    code: str, coming_soon: str, error: str
) -> None:
    """pantalla-de-carga R4.2: the next scene announces that it is coming, centered.

    Also textos-multiidioma R1.2: in the active language.
    """
    translator = game_translator(code)

    assert drawn(ComingSoonScene(translator)) == centered_screen(coming_soon)
    assert translator.text(TextId.COMING_SOON) == coming_soon


@pytest.mark.parametrize("confirm", [False, True])
def test_the_coming_soon_scene_never_changes(confirm: bool) -> None:
    """pantalla-de-carga R4.2: the next scene stays, whatever the player presses."""
    scene = ComingSoonScene(game_translator())

    for _ in range(3):
        assert scene.update(InputState(confirm=confirm)) is None

    assert drawn(scene) == centered_screen("Próximamente")


@pytest.mark.parametrize(("code", "coming_soon", "error"), LANGUAGE_TEXTS)
def test_the_error_scene_shows_only_the_generic_message(
    code: str, coming_soon: str, error: str
) -> None:
    """pantalla-de-carga R7.2: a generic message, centered and without any detail.

    Also textos-multiidioma R1.2: in the active language.
    """
    translator = game_translator(code)

    assert drawn(ErrorScene(translator)) == centered_screen(error)
    assert translator.text(TextId.UNEXPECTED_ERROR) == error


@pytest.mark.parametrize("confirm", [False, True])
def test_the_error_scene_never_changes(confirm: bool) -> None:
    """pantalla-de-carga R7.2: the generic message stays on the screen."""
    scene = ErrorScene(game_translator())

    for _ in range(3):
        assert scene.update(InputState(confirm=confirm)) is None

    assert drawn(scene) == centered_screen("Ha ocurrido un error. Pulsa Esc para salir.")


@pytest.mark.parametrize(
    ("scene_type", "text_id"),
    [(ComingSoonScene, TextId.COMING_SOON), (ErrorScene, TextId.UNEXPECTED_ERROR)],
)
def test_each_scene_asks_the_translator_for_its_text(
    scene_type: type[ComingSoonScene] | type[ErrorScene], text_id: TextId
) -> None:
    """textos-multiidioma R1.1: the text comes from the translator, not from the scene."""
    translator = Translator(LANGUAGES, [Translation(SPANISH, text_id, "Otro texto")], "es-ES")

    assert drawn(scene_type(translator)) == centered_screen("Otro texto")


def test_only_the_name_of_the_game_is_a_text_outside_the_translations() -> None:
    """textos-multiidioma R1.4: the name is not translated; every other text is."""
    constants = {name: value for name, value in vars(texts).items() if name.isupper()}

    assert constants == {"GAME_NAME": "Realmsmith"}
