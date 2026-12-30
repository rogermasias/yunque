"""Screen shown after an unexpected error."""

from yunque.application.translator import TextId, Translator
from yunque.presentation import layout
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import Screen
from yunque.presentation.shared.text_layout import draw_centered_text


class ErrorScene:
    """``Scene`` with a generic message, without any detail of the error."""

    def __init__(self, translator: Translator) -> None:
        """Take the texts of the scene from ``translator``."""
        self._translator = translator

    def update(self, input_state: InputState) -> Scene | None:
        """Return ``None``: this scene never switches to another one."""
        return None

    def draw(self, screen: Screen) -> None:
        """Clear the screen and write the generic error message, centered."""
        screen.clear(layout.BACKGROUND_COLOR)
        message = self._translator.text(TextId.UNEXPECTED_ERROR)
        draw_centered_text(screen, message, layout.CENTER_Y, layout.SCREEN_WIDTH, layout.TEXT_COLOR)
