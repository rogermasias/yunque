"""Tests for the development account built from environment variables.

The environment is always a dictionary made up here: the real ``.env`` file and
the variables of the machine are never read. All emails and passwords are invented.
"""

import logging
from pathlib import Path

import pytest

from yunque.application.password_hasher import PasswordHasher
from yunque.infrastructure.argon2_password_hasher import Argon2PasswordHasher
from yunque.infrastructure.development_account import (
    EMAIL_VARIABLE,
    PASSWORD_VARIABLE,
    development_credentials,
)
from yunque.infrastructure.in_memory_credential_store import InMemoryCredentialStore
from yunque_core.email_address import EmailAddress

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]

# Invented data with a recognisable marker, so that a leak is easy to find.
EMAIL = "mail-marker@example.com"
INVALID_EMAIL = "broken-marker-without-at"
PHRASE = "phrase-marker-good"
LONGEST_PHRASE = "z" * 128
TOO_LONG_PHRASE = "z" * 129
# A lone surrogate cannot be encoded as UTF-8.
UNENCODABLE_PHRASE = "phrase-marker-\udcff"
HASH_MARKER = "hash-marker"

SENSITIVE = ("mail-marker", "broken-marker", "phrase-marker", "z" * 20, HASH_MARKER)


class FakeHasher:
    """Fast password hasher that remembers what it was asked to hash."""

    def __init__(self) -> None:
        """Start without any call."""
        self.received: list[str] = []

    def hash(self, password: str) -> str:
        """Return a fake hash that does not contain the password.

        Like the real adapter, it rejects a password without UTF-8 form.
        """
        self.received.append(password)
        if any("\ud800" <= character <= "\udfff" for character in password):
            raise ValueError("the password cannot be encoded as UTF-8")
        return f"{HASH_MARKER}-{len(self.received)}"

    def verify(self, password_hash: str, password: str) -> bool:
        """Not used to build the account."""
        raise AssertionError("building the account must not verify anything")


def environment(email: str | None = EMAIL, password: str | None = PHRASE) -> dict[str, str]:
    """Build the environment; None leaves the variable out."""
    values = {EMAIL_VARIABLE: email, PASSWORD_VARIABLE: password}
    return {name: value for name, value in values.items() if value is not None}


def assert_warns_only_about(caplog: pytest.LogCaptureFixture, *failing: str) -> None:
    """Check there is one warning per failing variable, naming it and nothing sensitive."""
    warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
    assert len(warnings) == len(failing)
    for name in (EMAIL_VARIABLE, PASSWORD_VARIABLE):
        naming = [record for record in warnings if name in record.getMessage()]
        assert len(naming) == (1 if name in failing else 0), name
    assert_nothing_sensitive_in_log(caplog)


def assert_nothing_sensitive_in_log(caplog: pytest.LogCaptureFixture) -> None:
    """Check messages, arguments and extra fields, and that no exception is attached."""
    for record in caplog.records:
        assert record.exc_info is None
        assert record.stack_info is None
        texts = [record.getMessage(), *(repr(value) for value in vars(record).values())]
        for value in SENSITIVE:
            assert not any(value in text for text in texts), "a log record carries sensitive data"


def test_variable_names_are_the_ones_of_the_spec() -> None:
    """inicio-de-sesion R4.1: the account comes from these two variables."""
    assert (EMAIL_VARIABLE, PASSWORD_VARIABLE) == ("YUNQUE_DEV_EMAIL", "YUNQUE_DEV_PASSWORD")


def test_both_variables_give_a_credential_with_email_and_password_hash() -> None:
    """inicio-de-sesion R4.1: the credential has the email and the hash of the password."""
    hasher = FakeHasher()

    created = development_credentials(environment(), hasher)

    assert created is not None
    assert created.user.email == EmailAddress(EMAIL)
    assert hasher.received == [PHRASE]
    assert created.password_hash == f"{HASH_MARKER}-1"


def test_the_email_is_normalised() -> None:
    """inicio-de-sesion R4.1: the email of the account is the normalised one."""
    created = development_credentials(environment(email=f"  {EMAIL.upper()}\t"), FakeHasher())

    assert created is not None
    assert created.user.email.value == EMAIL


@pytest.mark.parametrize(
    "password",
    ["  Phrase-Marker Con Espacios  ", "man\u0303ana", "   ", "a", "uno\ndos"],
    ids=["spaces-and-case", "decomposed", "only-spaces", "one-character", "newline"],
)
def test_the_password_is_hashed_exactly_as_received(password: str) -> None:
    """inicio-de-sesion R4.1: the password is neither trimmed nor normalised before hashing."""
    hasher = FakeHasher()

    created = development_credentials(environment(password=password), hasher)

    assert created is not None
    assert hasher.received == [password]


def test_each_account_gets_its_own_random_identifier() -> None:
    """inicio-de-sesion R4.1: the user identifier is a random UUID, not tied to the email."""
    first = development_credentials(environment(), FakeHasher())
    second = development_credentials(environment(), FakeHasher())

    assert first is not None
    assert second is not None
    assert first.user.user_id.version == 4
    assert second.user.user_id.version == 4
    assert first.user.user_id != second.user.user_id


def test_the_store_finds_the_development_account() -> None:
    """inicio-de-sesion R4.1: the account created can be looked up in the store."""
    created = development_credentials(environment(email=f" {EMAIL.upper()} "), FakeHasher())
    assert created is not None

    store = InMemoryCredentialStore([created])

    assert store.find(EmailAddress.parse(EMAIL)) == created


def test_other_variables_of_the_environment_are_ignored() -> None:
    """inicio-de-sesion R4.1: only the two variables of the account are used."""
    values = environment() | {"PATH": "somewhere", "YUNQUE_DEV_OTHER": "x"}

    created = development_credentials(values, FakeHasher())

    assert created is not None
    assert created.user.email.value == EMAIL


def test_only_the_received_environment_is_read(monkeypatch: pytest.MonkeyPatch) -> None:
    """inicio-de-sesion R4.1: the module uses the mapping it receives, not the process one."""
    monkeypatch.setenv("YUNQUE_DEV_EMAIL", EMAIL)
    monkeypatch.setenv("YUNQUE_DEV_PASSWORD", PHRASE)

    assert development_credentials({}, FakeHasher()) is None


@pytest.mark.parametrize(
    "password",
    [LONGEST_PHRASE, "\u00f1" * 128],
    ids=["ascii", "two-bytes-each"],
)
def test_a_password_of_128_characters_is_accepted(password: str) -> None:
    """inicio-de-sesion R4.2: the limit is 128 characters, not bytes, and 128 is valid."""
    hasher = FakeHasher()

    created = development_credentials(environment(password=password), hasher)

    assert created is not None
    assert hasher.received == [password]


@pytest.mark.parametrize(
    ("email", "password", "failing"),
    [
        (None, PHRASE, ["YUNQUE_DEV_EMAIL"]),
        ("", PHRASE, ["YUNQUE_DEV_EMAIL"]),
        ("   ", PHRASE, ["YUNQUE_DEV_EMAIL"]),
        (INVALID_EMAIL, PHRASE, ["YUNQUE_DEV_EMAIL"]),
        ("mail-marker @example.com", PHRASE, ["YUNQUE_DEV_EMAIL"]),
        ("mail-marker" + "a" * 250 + "@example.com", PHRASE, ["YUNQUE_DEV_EMAIL"]),
        ("mail-marker-\udcff@example.com", PHRASE, ["YUNQUE_DEV_EMAIL"]),
        (EMAIL, None, ["YUNQUE_DEV_PASSWORD"]),
        (EMAIL, "", ["YUNQUE_DEV_PASSWORD"]),
        (EMAIL, TOO_LONG_PHRASE, ["YUNQUE_DEV_PASSWORD"]),
        (None, None, ["YUNQUE_DEV_EMAIL", "YUNQUE_DEV_PASSWORD"]),
        ("", "", ["YUNQUE_DEV_EMAIL", "YUNQUE_DEV_PASSWORD"]),
        (None, TOO_LONG_PHRASE, ["YUNQUE_DEV_EMAIL", "YUNQUE_DEV_PASSWORD"]),
        (INVALID_EMAIL, "", ["YUNQUE_DEV_EMAIL", "YUNQUE_DEV_PASSWORD"]),
        (INVALID_EMAIL, UNENCODABLE_PHRASE, ["YUNQUE_DEV_EMAIL", "YUNQUE_DEV_PASSWORD"]),
    ],
    ids=[
        "email-missing",
        "email-empty",
        "email-only-spaces",
        "email-without-at",
        "email-with-space",
        "email-too-long",
        "email-unencodable",
        "password-missing",
        "password-empty",
        "password-129",
        "both-missing",
        "both-empty",
        "email-missing-password-129",
        "email-invalid-password-empty",
        "email-invalid-password-unencodable",
    ],
)
def test_a_wrong_variable_gives_no_account_and_is_named_in_the_log(
    email: str | None,
    password: str | None,
    failing: list[str],
    caplog: pytest.LogCaptureFixture,
) -> None:
    """inicio-de-sesion R4.2: no account, one warning per failing variable, no values (R5.3)."""
    hasher = FakeHasher()

    with caplog.at_level(logging.DEBUG):
        created = development_credentials(environment(email, password), hasher)

    assert created is None
    assert hasher.received == []
    assert_warns_only_about(caplog, *failing)


def test_an_unencodable_password_gives_no_account_and_is_not_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """inicio-de-sesion R4.2: a password without UTF-8 form is not valid (R5.3)."""
    with caplog.at_level(logging.DEBUG):
        created = development_credentials(environment(password=UNENCODABLE_PHRASE), FakeHasher())

    assert created is None
    assert_warns_only_about(caplog, PASSWORD_VARIABLE)


def test_success_leaves_nothing_sensitive_in_the_log_or_repr(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """inicio-de-sesion R5.3: a created account shows no email, password or hash."""
    with caplog.at_level(logging.DEBUG):
        created = development_credentials(environment(), FakeHasher())

    assert created is not None
    for value in SENSITIVE:
        assert value not in repr(created)
        assert value not in str(created)
    assert_nothing_sensitive_in_log(caplog)


def test_with_argon2_the_account_verifies_its_password() -> None:
    """inicio-de-sesion R4.1: end to end with Argon2id, the stored hash matches the password."""
    hasher: PasswordHasher = Argon2PasswordHasher()

    created = development_credentials(environment(), hasher)

    assert created is not None
    store = InMemoryCredentialStore([created])
    found = store.find(EmailAddress.parse(EMAIL))
    assert found is not None
    assert PHRASE not in found.password_hash
    assert hasher.verify(found.password_hash, PHRASE) is True
    assert hasher.verify(found.password_hash, "phrase-marker-bad") is False


def test_with_argon2_an_unencodable_password_gives_no_account(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """inicio-de-sesion R4.2: the real hasher cannot take it, so there is no account (R5.3)."""
    with caplog.at_level(logging.DEBUG):
        created = development_credentials(
            environment(password=UNENCODABLE_PHRASE), Argon2PasswordHasher()
        )

    assert created is None
    assert_warns_only_about(caplog, PASSWORD_VARIABLE)


def test_env_example_declares_both_variables_without_values() -> None:
    """inicio-de-sesion R4.4: .env.example has the two names and no values."""
    example = REPOSITORY_ROOT / ".env.example"
    assert example.is_file(), ".env.example does not exist"

    lines = [line.strip() for line in example.read_text(encoding="utf-8").splitlines()]
    declarations = [line for line in lines if line and not line.startswith("#")]

    assert sorted(declarations) == ["YUNQUE_DEV_EMAIL=", "YUNQUE_DEV_PASSWORD="]
    assert not any("@" in line for line in lines), "no email, not even in a comment"


def test_gitignore_excludes_env_but_not_the_example() -> None:
    """inicio-de-sesion R4.4: the repository excludes .env and keeps .env.example."""
    lines = (REPOSITORY_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    rules = [line.strip() for line in lines if line.strip() and not line.startswith("#")]

    assert ".env" in rules
    assert "!.env.example" in rules
    exclusions = [rules.index(rule) for rule in rules if rule.startswith(".env")]
    assert rules.index("!.env.example") > max(exclusions), "a later rule would exclude it"
