"""Game loop: runs the current scene and switches between scenes."""

import logging
from collections.abc import Callable
from typing import Final

import pyxel

from yunque.presentation.shared.capture import block_capture
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.scene import PrivateScene, Scene
from yunque.presentation.shared.screen import Screen

_logger: Final = logging.getLogger(__name__)


class App:
    """Run one scene at a time, showing a generic error screen if it fails."""

    def __init__(
        self,
        first_scene: Scene,
        screen: Screen,
        read_input: Callable[[], InputState],
        error_scene: Scene,
        block_capture: Callable[[], None] = block_capture,
    ) -> None:
        """Start on ``first_scene``.

        Args:
            first_scene: Scene shown first.
            screen: Surface on which the scenes are drawn.
            read_input: Source of the actions of the player on each frame.
            error_scene: Scene shown after an unexpected error. It may also be
                ``first_scene``.
            block_capture: Called before each update of a private scene.
        """
        self._scene = first_scene
        self._screen = screen
        self._read_input = read_input
        self._error_scene = error_scene
        self._block_capture = block_capture

    def update(self) -> None:
        """Read the input, update the current scene and switch if it asks to.

        On a private scene the captures are blocked before anything else.
        An ``Exception`` is logged and replaces the scene with the error scene. Once
        the error scene is shown, exceptions are not caught.
        """
        try:
            # Before reading the input, so that a failure there leaves nothing recorded.
            self._protect_scene()
            following = self._scene.update(self._read_input())
        except Exception:
            if self._showing_error():
                raise
            self._show_error()
            return
        if following is not None:
            self._scene = following

    def draw(self) -> None:
        """Draw the current scene.

        An ``Exception`` is logged and replaces the scene with the error scene, which
        is drawn on the same frame. Once the error scene is shown, exceptions are not
        caught.
        """
        try:
            self._scene.draw(self._screen)
        except Exception:
            if self._showing_error():
                raise
            self._show_error()
            self._scene.draw(self._screen)

    def run(self) -> None:
        """Hand ``update`` and ``draw`` over to the Pyxel loop."""
        pyxel.run(self.update, self.draw)

    def _protect_scene(self) -> None:
        """Block the screen captures if the current scene is private."""
        if isinstance(self._scene, PrivateScene) and self._scene.private:
            self._block_capture()

    def _showing_error(self) -> bool:
        return self._scene is self._error_scene

    def _show_error(self) -> None:
        """Log the exception being handled and switch to the error scene."""
        _logger.exception("Unexpected error in the game loop")
        self._scene = self._error_scene
