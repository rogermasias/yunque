"""Tests of the ``Scene`` port, with test scenes that fulfil it."""

from recording_screen import RecordingScreen

from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import Screen


class NextScene:
    """Scene that stays forever."""

    def update(self, input_state: InputState) -> Scene | None:
        """Never switch."""
        return None

    def draw(self, screen: Screen) -> None:
        """Draw a marker."""
        screen.clear(2)


class ConfirmScene:
    """Scene that switches to another one on confirm."""

    def __init__(self, next_scene: Scene) -> None:
        """Remember the scene to switch to."""
        self._next_scene = next_scene

    def update(self, input_state: InputState) -> Scene | None:
        """Switch only on confirm."""
        return self._next_scene if input_state.confirm else None

    def draw(self, screen: Screen) -> None:
        """Draw a marker."""
        screen.clear(1)


def test_a_scene_stays_until_it_returns_the_new_one() -> None:
    """pantalla-de-carga R4.2: ``update`` gives ``None`` to stay and a scene to switch."""
    next_scene: Scene = NextScene()
    scene: Scene = ConfirmScene(next_scene)

    assert scene.update(InputState(confirm=False)) is None
    assert scene.update(InputState(confirm=True)) is next_scene
    assert next_scene.update(InputState(confirm=True)) is None


def test_a_scene_draws_on_the_given_screen() -> None:
    """pantalla-de-carga R1.2: a scene draws itself on the ``Screen`` it receives."""
    screen = RecordingScreen()
    scenes: list[Scene] = [ConfirmScene(NextScene()), NextScene()]

    for scene in scenes:
        scene.draw(screen)

    assert screen.calls == [("clear", 1), ("clear", 2)]
