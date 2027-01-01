"""Log in use case: decide whether the received data lets the player in."""

import logging
from dataclasses import dataclass
from typing import Final

from yunque.application.attempt_limiter import AttemptLimiter
from yunque.application.credential_store import Credential, CredentialStore
from yunque.application.password_hasher import (
    MAX_PASSWORD_LENGTH,
    PasswordHasher,
    UnreadableHashError,
)
from yunque_core.email_address import EmailAddress, InvalidEmailError
from yunque_core.user import User

# Text hashed once to have something to check when there is no account to check against.
# Matching it is worth nothing, so it does not need to be secret.
_FILLER_TEXT: Final = "filler text of no account"

_logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LoggedIn:
    """The data is correct and the user is in."""

    user: User


@dataclass(frozen=True)
class WrongCredentials:
    """The data does not let the player in, without telling which part failed."""


@dataclass(frozen=True)
class MissingData:
    """The email or the password is empty, so nothing was checked."""


@dataclass(frozen=True)
class MustWait:
    """A wait is in progress, so nothing was checked."""

    seconds: int


@dataclass(frozen=True)
class NoAccounts:
    """There are no accounts, so nobody can sign in."""


LogInResult = LoggedIn | WrongCredentials | MissingData | MustWait | NoAccounts


class LogIn:
    """Check an email and a password against the accounts, limiting the attempts."""

    def __init__(
        self,
        credentials: CredentialStore,
        hasher: PasswordHasher,
        limiter: AttemptLimiter,
    ) -> None:
        """Keep the accounts, the password hasher and the attempt limiter."""
        self._credentials = credentials
        self._hasher = hasher
        self._limiter = limiter
        # Computed here so that no attempt pays for it and all of them take the same.
        self._filler_hash = hasher.hash(_FILLER_TEXT)

    @property
    def has_accounts(self) -> bool:
        """Tell whether there is any account to sign in with."""
        return not self._credentials.is_empty()

    def remaining_seconds(self) -> int:
        """Return the seconds left to wait, or 0 if an attempt is allowed."""
        return self._limiter.remaining_seconds()

    def execute(self, email: str, password: str) -> LogInResult:
        """Try to sign in with the data as the player typed it.

        Args:
            email: The email as it was received.
            password: The password as it was received.

        Returns:
            The result that describes what happened.
        """
        if not self.has_accounts:
            return NoAccounts()
        seconds = self.remaining_seconds()
        if seconds > 0:
            return MustWait(seconds)
        if not email or not password:
            return MissingData()
        user = self._authenticate(email, password)
        if user is None:
            return self._reject()
        self._limiter.reset()
        _logger.info("A user has signed in")
        return LoggedIn(user)

    def _authenticate(self, email: str, password: str) -> User | None:
        """Return the user that owns the data, or None, always with exactly one check."""
        credential = self._find(email)
        if credential is None or len(password) > MAX_PASSWORD_LENGTH:
            # Never valid, but it costs the same single check as a wrong password.
            self._matches(self._filler_hash, password[:MAX_PASSWORD_LENGTH])
            return None
        return credential.user if self._matches(credential.password_hash, password) else None

    def _find(self, email: str) -> Credential | None:
        """Return the credential for the typed email, or None if invalid or unknown."""
        try:
            address = EmailAddress.parse(email)
        except InvalidEmailError:
            return None
        return self._credentials.find(address)

    def _matches(self, password_hash: str, password: str) -> bool:
        """Check the password, denying it if the hash cannot be read."""
        try:
            return self._hasher.verify(password_hash, password)
        except UnreadableHashError:
            # No traceback: the message of the error could carry the hash.
            _logger.error("A password hash cannot be read")
            return False

    def _reject(self) -> WrongCredentials:
        """Count the failed attempt and log it."""
        self._limiter.record_failure()
        if self._limiter.remaining_seconds() > 0:
            _logger.warning("Sign in failed, a wait starts")
        else:
            _logger.info("Sign in failed")
        return WrongCredentials()
