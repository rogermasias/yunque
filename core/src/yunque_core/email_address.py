"""Email address value object of the game domain."""

from dataclasses import dataclass, field
from typing import Final

MAX_EMAIL_LENGTH: Final = 254
_SEPARATOR: Final = "@"
_SPACE: Final = " "


class InvalidEmailError(ValueError):
    """An email address does not meet the domain rules."""


@dataclass(frozen=True)
class EmailAddress:
    """A normalised email address that identifies how a user signs in.

    The value is personal data, so it is left out of the representation.
    """

    value: str = field(repr=False)

    def __post_init__(self) -> None:
        """Check the domain rules when the address is built.

        Raises:
            InvalidEmailError: If the value is not a str, is not already normalised
                or breaks a rule. The error never includes the received value.
        """
        _check_is_str(self.value)
        _check_is_normalised(self.value)
        _check_length(self.value)
        _check_characters(self.value)
        _check_form(self.value)

    @classmethod
    def parse(cls, text: str) -> "EmailAddress":
        """Normalise the text and build an email address from it.

        Surrounding whitespace is removed and the result is lowercased.

        Args:
            text: The address as it was received.

        Returns:
            The normalised email address.

        Raises:
            InvalidEmailError: If the normalised text breaks a rule.
                The error never includes the received value.
        """
        return cls(_normalise(text))


def _normalise(text: str) -> str:
    return text.strip().lower()


def _check_is_str(value: object) -> None:
    if type(value) is not str:
        raise InvalidEmailError("email must be a str")


def _check_is_normalised(value: str) -> None:
    if value != _normalise(value):
        raise InvalidEmailError("email must be lowercase without surrounding whitespace")


def _check_length(value: str) -> None:
    if len(value) > MAX_EMAIL_LENGTH:
        raise InvalidEmailError(f"email must have at most {MAX_EMAIL_LENGTH} characters")


def _check_characters(value: str) -> None:
    # isprintable() admits the plain space, so it is checked apart.
    if _SPACE in value or not value.isprintable():
        raise InvalidEmailError("email must have only printable characters and no spaces")


def _check_form(value: str) -> None:
    parts = value.split(_SEPARATOR)
    if len(parts) != 2 or not all(parts):
        raise InvalidEmailError("email must have the form part@domain")
