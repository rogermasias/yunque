"""Tests of the User entity."""

from dataclasses import FrozenInstanceError, replace
from uuid import UUID

import pytest

from yunque_core.email_address import EmailAddress
from yunque_core.user import User

FIRST_ID = UUID("00000000-0000-4000-8000-000000000001")
SECOND_ID = UUID("00000000-0000-4000-8000-000000000002")


def test_users_with_the_same_email_and_different_identifiers_differ() -> None:
    """inicio-de-sesion R3.4: the identifier, not the email, tells users apart."""
    email = EmailAddress.parse("player@example.com")

    first = User(user_id=FIRST_ID, email=email)
    second = User(user_id=SECOND_ID, email=email)

    assert first != second
    assert first.user_id != second.user_id


def test_identifier_survives_an_email_change() -> None:
    """inicio-de-sesion R3.4: the identifier does not depend on the email."""
    user = User(user_id=FIRST_ID, email=EmailAddress.parse("player@example.com"))
    new_email = EmailAddress.parse("renamed@example.com")

    changed = replace(user, email=new_email)

    assert changed.user_id == FIRST_ID
    assert changed.email == new_email


def test_repr_does_not_include_the_email() -> None:
    """inicio-de-sesion R3.4: a user is shown by its identifier, not its email (A09)."""
    user = User(user_id=FIRST_ID, email=EmailAddress.parse("secretmarker@example.com"))

    shown = repr(user)

    assert str(FIRST_ID) in shown
    assert "secretmarker" not in shown
    assert "example.com" not in shown


def test_user_is_immutable() -> None:
    """inicio-de-sesion R3.4: the identifier of a user cannot be reassigned."""
    user = User(user_id=FIRST_ID, email=EmailAddress.parse("player@example.com"))

    with pytest.raises(FrozenInstanceError):
        user.user_id = SECOND_ID  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        user.email = EmailAddress.parse("other@example.com")  # type: ignore[misc]
