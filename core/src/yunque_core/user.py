"""User entity of the game domain."""

from dataclasses import dataclass
from uuid import UUID

from yunque_core.email_address import EmailAddress


@dataclass(frozen=True)
class User:
    """A user with an identifier of its own that does not depend on the email.

    The identifier is supplied by the caller, because the domain uses no randomness.
    """

    user_id: UUID
    email: EmailAddress
