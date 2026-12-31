"""Development account built from environment variables."""

import logging
from collections.abc import Mapping
from typing import Final
from uuid import uuid4

from yunque.application.credential_store import Credential
from yunque.application.password_hasher import MAX_PASSWORD_LENGTH, PasswordHasher
from yunque_core.email_address import EmailAddress, InvalidEmailError
from yunque_core.user import User

EMAIL_VARIABLE: Final = "YUNQUE_DEV_EMAIL"
PASSWORD_VARIABLE: Final = "YUNQUE_DEV_PASSWORD"

_MISSING: Final = "is missing or empty"

_logger: Final = logging.getLogger(__name__)


def development_credentials(
    environment: Mapping[str, str], hasher: PasswordHasher
) -> Credential | None:
    """Return the credential of the development account, or None if it cannot be created.

    The account is not created when either variable is missing or empty, the email
    is not valid, the password is longer than the maximum or it cannot be encoded
    as UTF-8. A warning names each failing variable and the reason, never its value.

    Args:
        environment: The environment variables, by name.
        hasher: The hasher that protects the password.
    """
    # Both are read before deciding, so that every failing variable is reported.
    email = _read_email(environment)
    password = _read_password(environment)
    if email is None or password is None:
        return None
    return Credential(User(uuid4(), email), hasher.hash(password))


def _read_email(environment: Mapping[str, str]) -> EmailAddress | None:
    text = environment.get(EMAIL_VARIABLE)
    if not text:
        _warn(EMAIL_VARIABLE, _MISSING)
        return None
    try:
        return EmailAddress.parse(text)
    except InvalidEmailError:
        _warn(EMAIL_VARIABLE, "is not a valid email")
        return None


def _read_password(environment: Mapping[str, str]) -> str | None:
    password = environment.get(PASSWORD_VARIABLE)
    if not password:
        _warn(PASSWORD_VARIABLE, _MISSING)
    elif len(password) > MAX_PASSWORD_LENGTH:
        _warn(PASSWORD_VARIABLE, f"is longer than {MAX_PASSWORD_LENGTH} characters")
    elif not _is_encodable(password):
        _warn(PASSWORD_VARIABLE, "cannot be encoded as UTF-8")
    else:
        return password
    return None


def _is_encodable(text: str) -> bool:
    # The encoding error keeps the whole text, so it goes no further than here.
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def _warn(variable: str, reason: str) -> None:
    _logger.warning("%s %s; there is no development account", variable, reason)
