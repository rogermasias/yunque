"""Credential store kept in memory."""

from collections.abc import Iterable

from yunque.application.credential_store import Credential
from yunque_core.email_address import EmailAddress


class DuplicateAccountError(ValueError):
    """Two accounts have the same email.

    The message carries neither the email nor the password hash.
    """


class InMemoryCredentialStore:
    """CredentialStore that serves the accounts it is built with."""

    def __init__(self, credentials: Iterable[Credential]) -> None:
        """Keep a copy of ``credentials``.

        Raises:
            DuplicateAccountError: If two accounts have the same email.
        """
        self._accounts: dict[EmailAddress, Credential] = {}
        for credential in credentials:
            if credential.user.email in self._accounts:
                raise DuplicateAccountError("two accounts have the same email")
            self._accounts[credential.user.email] = credential

    def find(self, email: EmailAddress) -> Credential | None:
        """Return the credential of the account with that email, or None if there is none."""
        return self._accounts.get(email)

    def is_empty(self) -> bool:
        """Tell whether there are no accounts at all."""
        return not self._accounts
