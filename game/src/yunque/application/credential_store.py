"""Credential store: the accounts that can sign in and how they are looked up."""

from dataclasses import dataclass, field
from typing import Protocol

from yunque_core.email_address import EmailAddress
from yunque_core.user import User


@dataclass(frozen=True)
class Credential:
    """A user together with the hash of their password.

    The hash is sensitive, so it is left out of the representation.
    """

    user: User
    password_hash: str = field(repr=False)


class CredentialStore(Protocol):
    """Port that provides the credentials of the accounts."""

    def find(self, email: EmailAddress) -> Credential | None:
        """Return the credential of the account with that email, or None if there is none."""

    def is_empty(self) -> bool:
        """Tell whether there are no accounts at all."""
