"""Tests of ``ComingSoonScene`` and ``ErrorScene``, with a recording screen."""

import pytest
from recording_screen import RecordingScreen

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


def test_the_coming_soon_scene_shows_its_text_centered() -> None:
    """pantalla-de-carga R4.2: the next scene announces "Muy pronto", centered."""
    assert drawn(ComingSoonScene()) == centered_screen("Muy pronto")
    assert texts.COMING_SOON == "Muy pronto"


@pytest.mark.parametrize("confirm", [False, True])
def test_the_coming_soon_scene_never_changes(confirm: bool) -> None:
    """pantalla-de-carga R4.2: the next scene stays, whatever the player presses."""
    scene = ComingSoonScene()

    for _ in range(3):
        assert scene.update(InputState(confirm=confirm)) is None

    assert drawn(scene) == centered_screen(texts.COMING_SOON)


def test_the_error_scene_shows_only_the_generic_message() -> None:
    """pantalla-de-carga R7.2: a generic message, centered and without any detail."""
    message = "Ha ocurrido un error. Pulsa Esc para salir."

    assert drawn(ErrorScene()) == centered_screen(message)
    assert message == texts.UNEXPECTED_ERROR


@pytest.mark.parametrize("confirm", [False, True])
def test_the_error_scene_never_changes(confirm: bool) -> None:
    """pantalla-de-carga R7.2: the generic message stays on the screen."""
    scene = ErrorScene()

    for _ in range(3):
        assert scene.update(InputState(confirm=confirm)) is None

    assert drawn(scene) == centered_screen(texts.UNEXPECTED_ERROR)
