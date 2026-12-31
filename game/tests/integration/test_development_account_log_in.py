"""The development account is usable: what the variables say is what lets the player in.

It wires the real adapters (Argon2id and the in-memory store) to the log in use case.
All emails and passwords are invented.
"""

import pytest

from yunque.application.attempt_limiter import AttemptLimiter
from yunque.application.log_in import LoggedIn, LogIn, NoAccounts, WrongCredentials
from yunque.infrastructure.argon2_password_hasher import Argon2PasswordHasher
from yunque.infrastructure.development_account import (
    EMAIL_VARIABLE,
    PASSWORD_VARIABLE,
    development_credentials,
)
from yunque.infrastructure.in_memory_credential_store import InMemoryCredentialStore

EMAIL = "dev@example.com"


class FrozenClock:
    """Clock that never moves."""

    def now(self) -> float:
        """Return always the same instant."""
        return 0.0


def log_in_with(environment: dict[str, str]) -> LogIn:
    """Build the use case the way the composition root will."""
    hasher = Argon2PasswordHasher()
    created = development_credentials(environment, hasher)
    store = InMemoryCredentialStore([] if created is None else [created])
    return LogIn(store, hasher, AttemptLimiter(FrozenClock()))


@pytest.mark.parametrize(
    "password",
    ["   ", "  invented con espacios  ", "\u00f1" * 128, "in$vented #phrase"],
    ids=["only-spaces", "outer-spaces", "128-two-bytes", "shell-symbols"],
)
def test_the_password_of_the_variable_lets_the_player_in(password: str) -> None:
    """inicio-de-sesion R4.1: the account is created with exactly the value of the variable."""
    log_in = log_in_with({EMAIL_VARIABLE: f" {EMAIL.upper()} ", PASSWORD_VARIABLE: password})

    assert isinstance(log_in.execute(EMAIL, password), LoggedIn)
    assert isinstance(log_in.execute(EMAIL, password + "x"), WrongCredentials)


def test_a_password_over_the_limit_in_received_characters_leaves_no_account() -> None:
    """inicio-de-sesion R4.2: more than 128 characters, even if they compose into fewer."""
    decomposed = "n\u0303" * 65

    log_in = log_in_with({EMAIL_VARIABLE: EMAIL, PASSWORD_VARIABLE: decomposed})

    assert log_in.has_accounts is False
    assert isinstance(log_in.execute(EMAIL, "n\u0303"), NoAccounts)
