"""Port of a scene: one screen of the game."""

from typing import Protocol, runtime_checkable

from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.screen import Screen


class Scene(Protocol):
    """A screen of the game, updated and drawn once per frame."""

    def update(self, input_state: InputState) -> "Scene | None":
        """Advance one frame and return the scene to switch to, or ``None`` to stay."""
        ...

    def draw(self, screen: Screen) -> None:
        """Draw the current state on ``screen``."""
        ...


@runtime_checkable
class PrivateScene(Protocol):
    """A scene that shows data that must not end up in a screen capture."""

    private: bool
