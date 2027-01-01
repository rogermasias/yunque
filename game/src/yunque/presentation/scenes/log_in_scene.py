"""Screen where the player signs in with an email and a password."""

from collections.abc import Callable
from typing import Final

from yunque.application.log_in import (
    LoggedIn,
    LogIn,
    LogInResult,
    MissingData,
    MustWait,
    NoAccounts,
    WrongCredentials,
)
from yunque.application.password_hasher import MAX_PASSWORD_LENGTH
from yunque.application.translator import TextId, Translator
from yunque.presentation import layout
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import Screen
from yunque.presentation.shared.text_field import TextField, TextFieldStyle, draw_text_field
from yunque.presentation.shared.text_layout import draw_centered_text
from yunque_core.email_address import MAX_EMAIL_LENGTH

_FIELD_STYLE: Final = TextFieldStyle(
    text_color=layout.TEXT_COLOR,
    border_color=layout.FIELD_BORDER_COLOR,
    active_border_color=layout.ACTIVE_FIELD_BORDER_COLOR,
)


class LogInScene:
    """``Scene`` with the email and password form that guards the next screen."""

    private: bool = True

    def __init__(
        self,
        log_in: LogIn,
        translator: Translator,
        next_scene: Callable[[], Scene],
    ) -> None:
        """Build the form with the email as the active field.

        Args:
            log_in: Use case that checks the typed data.
            translator: Source of the texts of the scene.
            next_scene: Builds the following scene, only once the player is in.
        """
        self._log_in = log_in
        self._translator = translator
        self._next_scene = next_scene
        self._email = TextField(MAX_EMAIL_LENGTH)
        self._password = TextField(MAX_PASSWORD_LENGTH, masked=True)
        self._active = self._email
        self._last_result: LogInResult | None = None

    def update(self, input_state: InputState) -> Scene | None:
        """Apply the input of one frame to the form.

        Returns:
            The next scene if the player has signed in, or ``None`` to stay.
        """
        self._edit(input_state)
        if input_state.submit:
            return self._submit()
        return None

    def draw(self, screen: Screen) -> None:
        """Draw the title, the two fields, the current message and the help."""
        screen.clear(layout.BACKGROUND_COLOR)
        self._draw_centered(screen, self._translator.text(TextId.LOG_IN_TITLE), layout.TITLE_Y)
        self._draw_field(
            screen, TextId.EMAIL_LABEL, self._email, layout.EMAIL_LABEL_Y, layout.EMAIL_FIELD_Y
        )
        self._draw_field(
            screen,
            TextId.PASSWORD_LABEL,
            self._password,
            layout.PASSWORD_LABEL_Y,
            layout.PASSWORD_FIELD_Y,
        )
        message = self._message()
        if message is not None:
            self._draw_centered(screen, message, layout.FORM_MESSAGE_Y)
        self._draw_centered(screen, self._translator.text(TextId.LOG_IN_HELP), layout.HELP_Y)

    def _edit(self, input_state: InputState) -> None:
        if input_state.next_field:
            self._active = self._password if self._active is self._email else self._email
        if input_state.erase:
            self._active.erase()
        self._active.type(input_state.text)

    def _submit(self) -> Scene | None:
        result = self._log_in.execute(self._email.text, self._password.text)
        self._last_result = result
        # The password is emptied only when it has been checked.
        if isinstance(result, LoggedIn | WrongCredentials):
            self._password.clear()
        return self._next_scene() if isinstance(result, LoggedIn) else None

    def _message(self) -> str | None:
        """Return the only message to show under the form, if there is any."""
        if not self._log_in.has_accounts:
            return self._translator.text(TextId.NO_ACCOUNT)
        seconds = self._log_in.remaining_seconds()
        if seconds > 0:
            return f"{self._translator.text(TextId.TOO_MANY_ATTEMPTS)} {seconds}"
        # Without a catch-all case, mypy reports any result that is left out.
        match self._last_result:
            case MissingData():
                return self._translator.text(TextId.CREDENTIALS_REQUIRED)
            case WrongCredentials():
                return self._translator.text(TextId.WRONG_CREDENTIALS)
            case LoggedIn() | MustWait() | NoAccounts() | None:
                return None

    def _draw_field(
        self, screen: Screen, label: TextId, field: TextField, label_y: int, field_y: int
    ) -> None:
        screen.text(layout.FORM_X, label_y, self._translator.text(label), layout.TEXT_COLOR)
        draw_text_field(
            screen,
            field,
            layout.FORM_X,
            field_y,
            layout.FORM_WIDTH,
            layout.FIELD_HEIGHT,
            field is self._active,
            _FIELD_STYLE,
        )

    def _draw_centered(self, screen: Screen, text: str, y: int) -> None:
        draw_centered_text(screen, text, y, layout.SCREEN_WIDTH, layout.TEXT_COLOR)
