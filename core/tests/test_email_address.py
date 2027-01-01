"""Tests of the EmailAddress value object."""

import pytest

from yunque_core.email_address import EmailAddress, InvalidEmailError

VALID = "player@example.com"
DOMAIN = "@example.com"
MARKER = "secretmarker"


def _address_of_length(length: int) -> str:
    return "a" * (length - len(DOMAIN)) + DOMAIN


@pytest.mark.parametrize(
    "text",
    [
        f"  {VALID}  ",
        f"\t{VALID}\t",
        f"\n{VALID}\r\n",
        "Player@example.com",
        "player@EXAMPLE.Com",
        "  PLAYER@EXAMPLE.COM\n",
    ],
    ids=["spaces", "tabs", "newlines", "capital-local", "capital-domain", "all-at-once"],
)
def test_parse_strips_surrounding_whitespace_and_lowercases(text: str) -> None:
    """inicio-de-sesion R3.1: parse removes surrounding whitespace and lowercases."""
    assert EmailAddress.parse(text).value == VALID


def test_parse_keeps_a_normalised_value_unchanged() -> None:
    """inicio-de-sesion R3.1: an already normalised address does not change."""
    assert EmailAddress.parse(VALID).value == VALID
    assert EmailAddress(VALID).value == VALID


def test_addresses_differing_only_in_case_or_spaces_are_the_same() -> None:
    """inicio-de-sesion R3.1: equal after normalising, with the same hash."""
    first = EmailAddress.parse(VALID)
    second = EmailAddress.parse("  Player@Example.COM \t")

    assert first == second
    assert hash(first) == hash(second)


@pytest.mark.parametrize(
    "value",
    ["Player@example.com", "player@Example.com", f" {VALID}", f"{VALID} ", f"{VALID}\n"],
    ids=[
        "capital-local",
        "capital-domain",
        "leading-space",
        "trailing-space",
        "trailing-newline",
    ],
)
def test_constructor_rejects_a_value_that_is_not_normalised(value: str) -> None:
    """inicio-de-sesion R3.1: the constructor only admits normalised values."""
    with pytest.raises(InvalidEmailError):
        EmailAddress(value)


INVALID_FORMS = {
    "empty": "",
    "only-spaces": "   ",
    "no-at": "player.example.com",
    "two-ats": "player@@example.com",
    "two-separated-ats": "pla@yer@example.com",
    "nothing-before": "@example.com",
    "nothing-after": "player@",
    "only-at": "@",
    "space-in-local": "pla yer@example.com",
    "space-in-domain": "player@exam ple.com",
    "tab-inside": "pla\tyer@example.com",
    "newline-inside": "player@exam\nple.com",
    "non-breaking-space": "pla\u00a0yer@example.com",
    "null-inside": "pla\x00yer@example.com",
    "escape-inside": "pla\x1byer@example.com",
    "delete-inside": "pla\x7fyer@example.com",
    "zero-width-space": "pla\u200byer@example.com",
    "bidi-override": "pla\u202eyer@example.com",
    "lone-surrogate": "pla\ud800yer@example.com",
    "255-chars": _address_of_length(255),
}


@pytest.mark.parametrize("text", INVALID_FORMS.values(), ids=INVALID_FORMS.keys())
def test_parse_rejects_an_invalid_address(text: str) -> None:
    """inicio-de-sesion R3.2: no `part@domain` form, inner spaces or too long."""
    with pytest.raises(InvalidEmailError):
        EmailAddress.parse(text)


@pytest.mark.parametrize(
    "value",
    ["", "player.example.com", "pla yer@example.com", _address_of_length(255)],
    ids=["empty", "no-at", "inner-space", "255-chars"],
)
def test_constructor_rejects_an_invalid_address(value: str) -> None:
    """inicio-de-sesion R3.2: the constructor applies the same rules as parse."""
    with pytest.raises(InvalidEmailError):
        EmailAddress(value)


@pytest.mark.parametrize(
    "value",
    [_address_of_length(254), "a@b"],
    ids=["254-chars", "one-letter-each-side"],
)
def test_accepts_addresses_at_the_limits(value: str) -> None:
    """inicio-de-sesion R3.2: 254 characters and one letter on each side are accepted."""
    assert EmailAddress.parse(value).value == value
    assert EmailAddress(value).value == value


def test_length_is_counted_after_stripping() -> None:
    """inicio-de-sesion R3.2: surrounding spaces do not count towards the 254 limit."""
    address = _address_of_length(254)

    assert EmailAddress.parse(f"   {address}   ").value == address


@pytest.mark.parametrize(
    "value",
    [None, b"player@example.com", 987654],
    ids=["none", "bytes", "int"],
)
def test_constructor_rejects_what_is_not_a_str(value: object) -> None:
    """inicio-de-sesion R3.2: a value that is not a str is rejected."""
    with pytest.raises(InvalidEmailError):
        EmailAddress(value)  # type: ignore[arg-type]


def _chain_of(error: BaseException) -> list[BaseException]:
    chain: list[BaseException] = []
    pending: list[BaseException | None] = [error]
    while pending:
        current = pending.pop()
        if current is None or current in chain:
            continue
        chain.append(current)
        pending.extend([current.__cause__, current.__context__])
    return chain


@pytest.mark.parametrize(
    "text",
    [
        f"{MARKER}.example.com",
        f"{MARKER}@@example.com",
        f"@{MARKER}.example.com",
        f"{MARKER}@",
        f"{MARKER} x@example.com",
        f"{MARKER}\x00@example.com",
        MARKER * 25 + DOMAIN,
    ],
    ids=[
        "no-at",
        "two-ats",
        "nothing-before",
        "nothing-after",
        "inner-space",
        "control-character",
        "too-long",
    ],
)
def test_error_never_includes_the_value(text: str) -> None:
    """inicio-de-sesion R3.2: the rejection never echoes the address (security, A09)."""
    with pytest.raises(InvalidEmailError) as caught:
        EmailAddress.parse(text)

    assert str(caught.value)
    for error in _chain_of(caught.value):
        assert MARKER not in str(error).lower()
        assert MARKER not in repr(error).lower()


def test_error_for_a_value_that_is_not_normalised_does_not_include_it() -> None:
    """inicio-de-sesion R3.2: the constructor rejection does not echo it (security, A09)."""
    with pytest.raises(InvalidEmailError) as caught:
        EmailAddress(f"{MARKER.upper()}{DOMAIN}")

    for error in _chain_of(caught.value):
        assert MARKER not in str(error).lower()
        assert MARKER not in repr(error).lower()


def test_repr_and_str_do_not_include_the_value() -> None:
    """inicio-de-sesion R3.2: the address is personal data and is not shown (security, A09)."""
    address = EmailAddress.parse(f"{MARKER}{DOMAIN}")

    for shown in (repr(address), str(address)):
        assert MARKER not in shown
        assert "example.com" not in shown


def test_parse_lowercases_non_ascii_letters() -> None:
    """inicio-de-sesion R3.1: letters outside ASCII are lowercased too."""
    address = EmailAddress.parse("  MUÑOZ.ÁNGEL@EXAMPLE.COM ")

    assert address.value == "muñoz.ángel@example.com"


def test_parse_of_any_character_gives_a_value_the_constructor_accepts() -> None:
    """inicio-de-sesion R3.1: normalising twice gives the same value for every character."""
    for code in range(0x110000):
        try:
            address = EmailAddress.parse(f"{chr(code)}a@example.com{chr(code)}")
        except InvalidEmailError as error:
            assert "lowercase" not in str(error), f"U+{code:04X} is not stable"
            continue
        assert EmailAddress.parse(address.value) == address, f"U+{code:04X} is not stable"


def test_length_is_counted_after_lowercasing() -> None:
    """inicio-de-sesion R3.2: the limit applies to the normalised value, which may grow."""
    # "İ" (U+0130) is one character, and two once lowercased.
    text = "İ" + _address_of_length(253)

    assert len(text) == 254
    with pytest.raises(InvalidEmailError):
        EmailAddress.parse(text)


@pytest.mark.parametrize(
    "character",
    ["\u00ad", "\u2028", "\u3000", "\ufeff", "\U000e0001"],
    ids=["soft-hyphen", "line-separator", "ideographic-space", "byte-order-mark", "language-tag"],
)
def test_parse_rejects_invisible_characters_inside(character: str) -> None:
    """inicio-de-sesion R3.2: inner spaces and non printable characters are rejected."""
    with pytest.raises(InvalidEmailError):
        EmailAddress.parse(f"pla{character}yer@example.com")


def test_parse_rejects_a_huge_input_without_echoing_it() -> None:
    """inicio-de-sesion R3.2: a very long input is rejected by its length (security, A10)."""
    with pytest.raises(InvalidEmailError) as caught:
        EmailAddress.parse(MARKER * 100_000 + DOMAIN)

    assert MARKER not in str(caught.value)
