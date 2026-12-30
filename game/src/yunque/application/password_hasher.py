"""Password hasher: how passwords are protected and checked."""

from typing import Final, Protocol

MAX_PASSWORD_LENGTH: Final = 128


class UnreadableHashError(Exception):
    """A password hash is damaged or cannot be checked."""


class PasswordHasher(Protocol):
    """Port that hashes passwords and checks them against a hash."""

    def hash(self, password: str) -> str:
        """Return the hash of the password."""

    def verify(self, password_hash: str, password: str) -> bool:
        """Tell whether the password matches the hash.

        Raises:
            UnreadableHashError: If the hash is damaged or cannot be checked.
        """
