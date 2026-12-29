"""Screen shown after an unexpected error."""

from yunque.presentation import layout, texts
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import Screen
from yunque.presentation.shared.text_layout import draw_centered_text


class ErrorScene:
    """``Scene`` with a generic message, without any detail of the error."""

    def update(self, input_state: InputState) -> Scene | None:
        """Return ``None``: this scene never switches to another one."""
        return None

    def draw(self, screen: Screen) -> None:
        """Clear the screen and write the generic error message, centered."""
        screen.clear(layout.BACKGROUND_COLOR)
        draw_centered_text(
            screen, texts.UNEXPECTED_ERROR, layout.CENTER_Y, layout.SCREEN_WIDTH, layout.TEXT_COLOR
        )
