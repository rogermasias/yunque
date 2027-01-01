"""Tests for InMemoryCredentialStore, the in-memory adapter of the CredentialStore port.

All the emails and hashes are made up.
"""

import logging
from uuid import UUID

import pytest

from yunque.application.credential_store import Credential, CredentialStore
from yunque.infrastructure.in_memory_credential_store import (
    DuplicateAccountError,
    InMemoryCredentialStore,
)
from yunque_core.email_address import EmailAddress
from yunque_core.user import User

# Invented data with a recognisable marker, so that a leak is easy to find.
EMAIL = "mail-marker@example.com"
OTHER_EMAIL = "second-marker@example.com"
THIRD_EMAIL = "third-marker@example.com"
HASH = "hash-marker-one"
OTHER_HASH = "hash-marker-two"


def credential(number: int, email: str, password_hash: str) -> Credential:
    return Credential(User(UUID(int=number), EmailAddress.parse(email)), password_hash)


def texts_of(error: BaseException) -> list[str]:
    """Collect every text carried by the exception and its whole chain."""
    pending: list[BaseException] = [error]
    seen: set[int] = set()
    texts: list[str] = []
    while pending:
        current = pending.pop()
        if id(current) in seen:
            continue
        seen.add(id(current))
        texts.extend([str(current), repr(current), *(str(arg) for arg in current.args)])
        texts.extend(str(value) for value in vars(current).values())
        texts.extend(getattr(current, "__notes__", []))
        pending.extend(
            linked for linked in (current.__cause__, current.__context__) if linked is not None
        )
    return texts


def test_finds_each_account_by_its_email() -> None:
    """inicio-de-sesion R3.5: accounts with different emails are accepted and found."""
    first = credential(1, EMAIL, HASH)
    second = credential(2, OTHER_EMAIL, OTHER_HASH)

    store: CredentialStore = InMemoryCredentialStore([first, second])

    assert store.find(EmailAddress.parse(EMAIL)) == first
    assert store.find(EmailAddress.parse(OTHER_EMAIL)) == second
    assert store.is_empty() is False


def test_finds_the_account_whatever_the_case_and_spaces_of_the_typed_email() -> None:
    """inicio-de-sesion R3.5: the accounts are told apart by the normalised email."""
    stored = credential(1, f"  {EMAIL.upper()}  ", HASH)

    store = InMemoryCredentialStore([stored])

    assert store.find(EmailAddress.parse(EMAIL)) == stored


def test_an_unknown_email_is_not_found() -> None:
    """inicio-de-sesion R3.5: an email without account gives no credential."""
    store = InMemoryCredentialStore([credential(1, EMAIL, HASH)])

    assert store.find(EmailAddress.parse(OTHER_EMAIL)) is None


def test_an_empty_set_is_accepted_and_is_empty() -> None:
    """inicio-de-sesion R3.5: a set without accounts has no duplicates."""
    store = InMemoryCredentialStore([])

    assert store.is_empty() is True
    assert store.find(EmailAddress.parse(EMAIL)) is None


def test_accepts_a_one_shot_iterable() -> None:
    """inicio-de-sesion R3.5: the accounts can come from any iterable, read only once."""
    stored = credential(1, EMAIL, HASH)

    store = InMemoryCredentialStore(item for item in [stored])

    assert store.is_empty() is False
    assert store.find(EmailAddress.parse(EMAIL)) == stored


def test_later_changes_to_the_input_do_not_affect_the_store() -> None:
    """inicio-de-sesion R3.5: the store keeps a copy of the accounts it checked."""
    stored = credential(1, EMAIL, HASH)
    accounts = [stored]
    store = InMemoryCredentialStore(accounts)

    accounts.clear()
    accounts.append(credential(2, OTHER_EMAIL, OTHER_HASH))

    assert store.find(EmailAddress.parse(EMAIL)) == stored
    assert store.find(EmailAddress.parse(OTHER_EMAIL)) is None
    assert store.is_empty() is False


@pytest.mark.parametrize(
    "repeated",
    [EMAIL, EMAIL.upper(), f"  {EMAIL}  ", f"\t{EMAIL.title()}\n"],
    ids=["same", "upper", "spaces", "mixed"],
)
def test_two_accounts_with_the_same_normalised_email_are_rejected(repeated: str) -> None:
    """inicio-de-sesion R3.5: a repeated normalised email rejects the whole set."""
    accounts = [
        credential(1, EMAIL, HASH),
        credential(2, OTHER_EMAIL, "hash-marker-middle"),
        credential(3, repeated, OTHER_HASH),
    ]

    with pytest.raises(DuplicateAccountError):
        InMemoryCredentialStore(accounts)


def test_the_very_same_account_twice_is_rejected() -> None:
    """inicio-de-sesion R3.5: two accounts with one email are rejected, even if equal."""
    stored = credential(1, EMAIL, HASH)

    with pytest.raises(DuplicateAccountError):
        InMemoryCredentialStore([stored, stored])


def test_the_duplicate_error_is_a_value_error_without_email_or_hash(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """inicio-de-sesion R5.3: the duplicate error and its chain carry no email or hash."""
    accounts = [credential(1, EMAIL, HASH), credential(2, EMAIL, OTHER_HASH)]

    with caplog.at_level(logging.DEBUG), pytest.raises(DuplicateAccountError) as raised:
        InMemoryCredentialStore(accounts)

    assert isinstance(raised.value, ValueError)
    for value in ("mail-marker", HASH, OTHER_HASH):
        assert not any(value in text for text in texts_of(raised.value))
        assert value not in caplog.text


def test_the_store_repr_shows_no_email_or_hash(caplog: pytest.LogCaptureFixture) -> None:
    """inicio-de-sesion R5.3: neither repr, str nor the log show emails or hashes."""
    with caplog.at_level(logging.DEBUG):
        store = InMemoryCredentialStore(
            [credential(1, EMAIL, HASH), credential(2, THIRD_EMAIL, OTHER_HASH)]
        )
        found = store.find(EmailAddress.parse(EMAIL))

    for value in ("mail-marker", "third-marker", HASH, OTHER_HASH):
        assert value not in repr(store)
        assert value not in str(store)
        assert value not in repr(found)
        assert value not in caplog.text
