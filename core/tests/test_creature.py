"""Tests of the Creature value object."""

from dataclasses import FrozenInstanceError
from typing import Any

import pytest

from yunque_core.creature import Creature, InvalidCreatureError

VALID_ID = "slime"
VALID_NAME = "Slime"
MARKER = "SECRETMARKER"


@pytest.mark.parametrize(
    "creature_id",
    ["a", "a" * 32],
    ids=["id-1-char", "id-32-chars"],
)
def test_accepts_identifier_at_length_limits(creature_id: str) -> None:
    """pantalla-de-carga R6.2: an identifier of 1 to 32 characters is accepted."""
    creature = Creature(creature_id=creature_id, name=VALID_NAME)

    assert creature.creature_id == creature_id


@pytest.mark.parametrize(
    "creature_id",
    ["", "a" * 33],
    ids=["id-empty", "id-33-chars"],
)
def test_rejects_identifier_outside_length_limits(creature_id: str) -> None:
    """pantalla-de-carga R6.2: an empty or too long identifier is rejected."""
    with pytest.raises(InvalidCreatureError):
        Creature(creature_id=creature_id, name=VALID_NAME)


@pytest.mark.parametrize(
    "name",
    ["A", "A" * 24],
    ids=["name-1-char", "name-24-chars"],
)
def test_accepts_name_at_length_limits(name: str) -> None:
    """pantalla-de-carga R6.2: a name of 1 to 24 characters is accepted."""
    creature = Creature(creature_id=VALID_ID, name=name)

    assert creature.name == name


@pytest.mark.parametrize(
    "name",
    ["", "A" * 25],
    ids=["name-empty", "name-25-chars"],
)
def test_rejects_name_outside_length_limits(name: str) -> None:
    """pantalla-de-carga R6.2: an empty or too long name is rejected."""
    with pytest.raises(InvalidCreatureError):
        Creature(creature_id=VALID_ID, name=name)


@pytest.mark.parametrize(
    "creature_id",
    ["a", "z", "0", "9", "_", "-", "fire_drake-09"],
)
def test_accepts_allowed_identifier_characters(creature_id: str) -> None:
    """pantalla-de-carga R6.2: the identifier admits a-z, 0-9, underscore and hyphen."""
    creature = Creature(creature_id=creature_id, name=VALID_NAME)

    assert creature.creature_id == creature_id


@pytest.mark.parametrize(
    "creature_id",
    [
        "Slime",
        "SLIME",
        "sli me",
        "sli.me",
        "sli/me",
        "slíme",
        "slime\u0661",
        "abc\n",
    ],
    ids=[
        "capital-first",
        "all-capitals",
        "space",
        "dot",
        "slash",
        "accented-letter",
        "non-ascii-digit",
        "trailing-newline",
    ],
)
def test_rejects_forbidden_identifier_characters(creature_id: str) -> None:
    """pantalla-de-carga R6.2: any other identifier character is rejected."""
    with pytest.raises(InvalidCreatureError):
        Creature(creature_id=creature_id, name=VALID_NAME)


@pytest.mark.parametrize(
    "name",
    ["Fire Drake", "Dragón Añil"],
    ids=["with-spaces", "with-accents"],
)
def test_accepts_printable_name(name: str) -> None:
    """pantalla-de-carga R6.2: a printable name with spaces or accents is accepted."""
    creature = Creature(creature_id=VALID_ID, name=name)

    assert creature.name == name


@pytest.mark.parametrize(
    "name",
    ["Sli\nme", "Slime\n", "Sli\tme", "Sli\x00me", "\x1b[31mSlime"],
    ids=["newline", "trailing-newline", "tab", "null", "ansi-escape"],
)
def test_rejects_non_printable_name(name: str) -> None:
    """pantalla-de-carga R6.2: a name with non printable characters is rejected."""
    with pytest.raises(InvalidCreatureError):
        Creature(creature_id=VALID_ID, name=name)


@pytest.mark.parametrize(
    ("creature_id", "name"),
    [
        (MARKER, VALID_NAME),
        (f"{MARKER.lower()}\n", VALID_NAME),
        (MARKER.lower() * 3, VALID_NAME),
        (VALID_ID, f"{MARKER}\n"),
        (VALID_ID, MARKER * 3),
    ],
    ids=[
        "id-bad-characters",
        "id-trailing-newline",
        "id-too-long",
        "name-not-printable",
        "name-too-long",
    ],
)
def test_error_message_does_not_include_the_value(creature_id: str, name: str) -> None:
    """pantalla-de-carga R6.2: the error never echoes the received value (security, A09)."""
    with pytest.raises(InvalidCreatureError) as error:
        Creature(creature_id=creature_id, name=name)

    message = str(error.value)
    assert message
    assert MARKER.lower() not in message.lower()
    assert "\n" not in message


def test_creature_is_immutable() -> None:
    """pantalla-de-carga R6.1: the identity of a creature cannot change after it is built."""
    creature = Creature(creature_id=VALID_ID, name=VALID_NAME)

    with pytest.raises(FrozenInstanceError):
        creature.creature_id = "other"  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        creature.name = "Other"  # type: ignore[misc]


def test_creatures_with_the_same_data_are_equal() -> None:
    """pantalla-de-carga R6.1: two creatures with the same data are the same value."""
    first = Creature(creature_id=VALID_ID, name=VALID_NAME)
    second = Creature(creature_id=VALID_ID, name=VALID_NAME)

    assert first == second
    assert hash(first) == hash(second)


@pytest.mark.parametrize(
    "creature_id",
    ["\nabc", "abc\r", "ab\x00", "..", "a\\b", "\uff53lime", "\u017flime", "\u212aing"],
    ids=[
        "leading-newline",
        "trailing-carriage-return",
        "null",
        "dot-dot",
        "backslash",
        "fullwidth-letter",
        "long-s",
        "kelvin-sign",
    ],
)
def test_rejects_identifier_lookalikes_and_control_characters(creature_id: str) -> None:
    """pantalla-de-carga R6.2: lookalike letters, paths and control characters are rejected."""
    with pytest.raises(InvalidCreatureError):
        Creature(creature_id=creature_id, name=VALID_NAME)


@pytest.mark.parametrize(
    "name",
    [
        "Sli\rme",
        "Sli\x7fme",
        "Sli\x85me",
        "Sli\x9bme",
        "Sli\u2028me",
        "Sli\u202eme",
        "Sli\u200bme",
        "Sli\ud800me",
    ],
    ids=[
        "carriage-return",
        "delete",
        "next-line",
        "c1-csi",
        "line-separator",
        "bidi-override",
        "zero-width-space",
        "lone-surrogate",
    ],
)
def test_rejects_unicode_characters_that_could_forge_text(name: str) -> None:
    """pantalla-de-carga R6.2: invisible or line breaking Unicode characters are rejected."""
    with pytest.raises(InvalidCreatureError):
        Creature(creature_id=VALID_ID, name=name)


def test_name_length_is_counted_in_characters_not_bytes() -> None:
    """pantalla-de-carga R6.2: the name limit of 24 applies to characters, not to bytes."""
    assert Creature(creature_id=VALID_ID, name="\u00d1" * 24).name == "\u00d1" * 24
    with pytest.raises(InvalidCreatureError):
        Creature(creature_id=VALID_ID, name="\u00d1" * 25)


@pytest.mark.parametrize(
    ("creature_id", "name", "field"),
    [("Bad Id", VALID_NAME, "creature_id"), (VALID_ID, "", "name")],
    ids=["identifier", "name"],
)
def test_error_message_names_the_failing_field(creature_id: str, name: str, field: str) -> None:
    """pantalla-de-carga R6.5: the reason that will be logged says which field failed."""
    with pytest.raises(ValueError, match=rf"^{field} ") as error:
        Creature(creature_id=creature_id, name=name)

    assert isinstance(error.value, InvalidCreatureError)


class _StrSubclass(str):
    """A str subclass, which is not an exact built-in type."""


@pytest.mark.parametrize(
    "value",
    [987654, None, b"a", ["x"], _StrSubclass(VALID_ID)],
    ids=["int", "none", "bytes", "list", "str-subclass"],
)
@pytest.mark.parametrize("field", ["creature_id", "name"])
def test_rejects_value_that_is_not_an_exact_str(field: str, value: object) -> None:
    """pantalla-de-carga R6.5: a wrong type is rejected like any broken rule (R6.2).

    The error names the field and never echoes the value (regression of F1).
    """
    arguments: dict[str, Any] = {"creature_id": VALID_ID, "name": VALID_NAME, field: value}

    with pytest.raises(InvalidCreatureError, match=rf"^{field} ") as error:
        Creature(**arguments)

    assert repr(value) not in str(error.value)
