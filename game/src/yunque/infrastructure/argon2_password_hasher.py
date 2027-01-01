"""Password hasher based on Argon2id."""

import unicodedata
from typing import Final

from argon2 import PasswordHasher as LibraryHasher
from argon2 import Type
from argon2.exceptions import Argon2Error, VerifyMismatchError

from yunque.application.password_hasher import UnreadableHashError

# Above the OWASP minimum for Argon2id (19 MiB, 2 passes, 1 thread).
MEMORY_COST_KIB: Final = 64 * 1024
TIME_COST: Final = 3
PARALLELISM: Final = 4
SALT_BYTES: Final = 16
HASH_BYTES: Final = 32


def _encode(password: str) -> bytes | None:
    """Return the NFKC form of the password in UTF-8, or None if it has none.

    The encoding error is not propagated because it keeps the whole password.
    """
    try:
        return unicodedata.normalize("NFKC", password).encode("utf-8")
    except UnicodeEncodeError:
        return None


class Argon2PasswordHasher:
    """Hash and check passwords with Argon2id.

    Satisfies the ``yunque.application.password_hasher.PasswordHasher`` port.
    Passwords are normalized with NFKC before use. No error raised by this
    class carries the password or the hash.
    """

    def __init__(self) -> None:
        """Create a hasher with fixed Argon2id parameters."""
        self._hasher = LibraryHasher(
            time_cost=TIME_COST,
            memory_cost=MEMORY_COST_KIB,
            parallelism=PARALLELISM,
            hash_len=HASH_BYTES,
            salt_len=SALT_BYTES,
            type=Type.ID,
        )

    def hash(self, password: str) -> str:
        """Return the Argon2id hash of the password, with a random salt.

        Raises:
            ValueError: If the password cannot be encoded as UTF-8.
        """
        secret = _encode(password)
        if secret is None:
            raise ValueError("the password cannot be encoded as UTF-8")
        return self._hasher.hash(secret)

    def verify(self, password_hash: str, password: str) -> bool:
        """Tell whether the password matches the hash.

        A password that cannot be encoded as UTF-8 never matches.

        Raises:
            UnreadableHashError: If the hash is damaged or cannot be checked.
        """
        secret = _encode(password)
        if secret is None:
            return False
        # The C library stops reading the hash at the first NUL, so it would
        # accept a damaged one.
        if "\0" in password_hash:
            raise UnreadableHashError("the password hash cannot be checked")
        try:
            return self._hasher.verify(password_hash, secret)
        except VerifyMismatchError:
            return False
        except (Argon2Error, ValueError):
            # Raised below, outside the handler, so that the library error is
            # not chained: it may carry the hash.
            pass
        raise UnreadableHashError("the password hash cannot be checked")
