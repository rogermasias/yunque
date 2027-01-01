"""Tests for Argon2PasswordHasher, the Argon2id adapter of the PasswordHasher port.

They use the real Argon2id. All the passwords are made up.
"""

import base64
import logging
import re
from collections.abc import Callable

import pytest

from yunque.application.password_hasher import PasswordHasher, UnreadableHashError
from yunque.infrastructure.argon2_password_hasher import Argon2PasswordHasher

TYPED = "Tejado-verde 42"
OTHER = "Tejado-rojo 42"
# A lone surrogate cannot be encoded as UTF-8.
UNENCODABLE = "Tejado-verde-\udcff"
VISIBLE_PART = "Tejado-verde"

ENCODED = re.compile(
    r"\$argon2id\$v=19\$m=(?P<memory>\d+),t=(?P<passes>\d+),p=(?P<threads>\d+)"
    r"\$(?P<salt>[A-Za-z0-9+/]+)\$(?P<digest>[A-Za-z0-9+/]+)"
)


def parse(encoded: str) -> re.Match[str]:
    match = ENCODED.fullmatch(encoded)
    assert match is not None, "not an encoded Argon2id hash"
    return match


def decode(segment: str) -> bytes:
    return base64.b64decode(segment + "=" * (-len(segment) % 4), validate=True)


def assert_error_does_not_carry(error: BaseException, *secrets_: str) -> None:
    """Walk the whole exception chain looking for any of the values."""
    pending: list[BaseException] = [error]
    seen: set[int] = set()
    while pending:
        current = pending.pop()
        if id(current) in seen:
            continue
        seen.add(id(current))
        texts = [str(current), repr(current), *(str(arg) for arg in current.args)]
        texts.extend(str(value) for value in vars(current).values())
        if isinstance(current, UnicodeError):
            # UnicodeEncodeError keeps the whole text it could not encode.
            texts.append(str(getattr(current, "object", "")))
        texts.extend(getattr(current, "__notes__", []))
        for value in secrets_:
            assert not any(value in text for text in texts), (
                f"{type(current).__name__} carries a sensitive value"
            )
        pending.extend(
            linked for linked in (current.__cause__, current.__context__) if linked is not None
        )


def test_satisfies_the_password_hasher_port() -> None:
    """inicio-de-sesion R5.1: the adapter hashes and checks through the port."""
    hasher: PasswordHasher = Argon2PasswordHasher()

    assert hasher.verify(hasher.hash(TYPED), TYPED) is True


def test_hash_is_argon2id_and_does_not_contain_the_password() -> None:
    """inicio-de-sesion R5.1: only an Argon2id hash is produced, without the password."""
    encoded = Argon2PasswordHasher().hash(TYPED)

    assert encoded.startswith("$argon2id$")
    assert TYPED not in encoded
    assert VISIBLE_PART not in encoded


def test_same_password_gets_a_different_salt_and_hash_each_time() -> None:
    """inicio-de-sesion R5.1: every account gets its own random salt."""
    hasher = Argon2PasswordHasher()

    first = parse(hasher.hash(TYPED))
    second = parse(hasher.hash(TYPED))
    third = parse(Argon2PasswordHasher().hash(TYPED))

    assert len({first["salt"], second["salt"], third["salt"]}) == 3
    assert len({first["digest"], second["digest"], third["digest"]}) == 3


def test_a_hash_is_verified_by_another_instance() -> None:
    """inicio-de-sesion R5.1: the hash alone, with its salt, is enough to check it."""
    encoded = Argon2PasswordHasher().hash(TYPED)

    assert Argon2PasswordHasher().verify(encoded, TYPED) is True


@pytest.mark.parametrize(
    "wrong",
    [OTHER, TYPED.upper(), TYPED.lower(), f" {TYPED}", f"{TYPED} ", TYPED[:-1], ""],
    ids=["other", "upper", "lower", "leading-space", "trailing-space", "shorter", "empty"],
)
def test_a_different_password_does_not_match(wrong: str) -> None:
    """inicio-de-sesion R5.1: only the exact password matches, case and spaces included."""
    hasher = Argon2PasswordHasher()
    encoded = hasher.hash(TYPED)

    assert hasher.verify(encoded, wrong) is False


def test_accepts_accents_enye_and_spaces() -> None:
    """inicio-de-sesion R5.1: a password with accents, ñ and spaces is verified."""
    hasher = Argon2PasswordHasher()
    typed = "  Pingüino añil número 7  "
    encoded = hasher.hash(typed)

    assert hasher.verify(encoded, typed) is True
    assert hasher.verify(encoded, "  Pinguino anil numero 7  ") is False


@pytest.mark.parametrize(
    ("stored", "typed"),
    [
        ("ma\u00f1ana-azul", "man\u0303ana-azul"),
        ("man\u0303ana-azul", "ma\u00f1ana-azul"),
        ("\ufb01cha-7", "ficha-7"),
        ("\uff21zul-7", "Azul-7"),
    ],
    ids=["composed-then-decomposed", "decomposed-then-composed", "ligature", "fullwidth"],
)
def test_two_unicode_spellings_are_the_same_password(stored: str, typed: str) -> None:
    """inicio-de-sesion R5.1: the password is normalized with NFKC before hashing it."""
    hasher = Argon2PasswordHasher()
    assert stored != typed

    assert hasher.verify(hasher.hash(stored), typed) is True


def test_hash_carries_the_designed_parameters_salt_and_digest_sizes() -> None:
    """inicio-de-sesion R5.2: m=65536, t=3, p=4, a 16-byte salt and a 32-byte hash."""
    match = parse(Argon2PasswordHasher().hash(TYPED))

    assert (match["memory"], match["passes"], match["threads"]) == ("65536", "3", "4")
    assert len(decode(match["salt"])) == 16
    assert len(decode(match["digest"])) == 32


def test_parameters_are_at_least_the_owasp_minimum() -> None:
    """inicio-de-sesion R5.2: at least 19 MiB of memory, 2 passes and 1 thread."""
    match = parse(Argon2PasswordHasher().hash(TYPED))

    assert int(match["memory"]) >= 19 * 1024
    assert int(match["passes"]) >= 2
    assert int(match["threads"]) >= 1


DAMAGES: dict[str, Callable[[str], str]] = {
    "empty": lambda encoded: "",
    "any-text": lambda encoded: "this is not a hash",
    "only-the-password": lambda encoded: TYPED,
    "truncated-in-half": lambda encoded: encoded[: len(encoded) // 2],
    "truncated-without-digest": lambda encoded: encoded.rsplit("$", 1)[0],
    "header-first-character": lambda encoded: "#" + encoded[1:],
    "header-variant": lambda encoded: encoded.replace("$argon2id$", "$argon2ix$", 1),
    "header-version": lambda encoded: encoded.replace("$v=19$", "$v=1x$", 1),
    "header-memory": lambda encoded: encoded.replace("m=65536", "m=6553x", 1),
    "non-ascii-added": lambda encoded: encoded + "ñ",
    "non-ascii-inside": lambda encoded: encoded[:-5] + "é" + encoded[-4:],
    "lone-surrogate": lambda encoded: encoded + "\udcff",
}


@pytest.mark.parametrize("damage", DAMAGES.values(), ids=DAMAGES.keys())
def test_damaged_hash_is_unreadable_and_nothing_leaks(
    damage: Callable[[str], str], caplog: pytest.LogCaptureFixture
) -> None:
    """inicio-de-sesion R5.5: a damaged hash denies entry, without its value (R5.3)."""
    hasher = Argon2PasswordHasher()
    encoded = hasher.hash(TYPED)
    damaged = damage(encoded)
    assert damaged != encoded
    match = parse(encoded)
    sensitive = [TYPED, match["salt"], match["digest"][:20]]
    if damaged:
        sensitive.append(damaged)

    with caplog.at_level(logging.DEBUG), pytest.raises(UnreadableHashError) as raised:
        hasher.verify(damaged, TYPED)

    assert_error_does_not_carry(raised.value, *sensitive)
    assert not any(value in caplog.text for value in sensitive)


def test_hashing_an_unencodable_password_raises_without_carrying_it(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """inicio-de-sesion R5.3: the ValueError and its chain do not carry the password."""
    hasher = Argon2PasswordHasher()

    with caplog.at_level(logging.DEBUG), pytest.raises(ValueError) as raised:
        hasher.hash(UNENCODABLE)

    assert_error_does_not_carry(raised.value, VISIBLE_PART)
    assert VISIBLE_PART not in caplog.text


def test_an_unencodable_password_never_matches_and_is_not_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """inicio-de-sesion R5.3: verify denies it, with no error and nothing in the log."""
    hasher = Argon2PasswordHasher()
    encoded = hasher.hash(VISIBLE_PART)

    with caplog.at_level(logging.DEBUG):
        matches = hasher.verify(encoded, UNENCODABLE)

    assert matches is False
    assert VISIBLE_PART not in caplog.text
    assert encoded not in caplog.text


def test_normal_use_leaves_nothing_sensitive_in_the_log_or_repr(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """inicio-de-sesion R5.3: neither the password nor the hash is logged or in repr."""
    with caplog.at_level(logging.DEBUG):
        hasher = Argon2PasswordHasher()
        encoded = hasher.hash(TYPED)
        hasher.verify(encoded, TYPED)
        hasher.verify(encoded, OTHER)

    for value in (TYPED, OTHER, encoded, parse(encoded)["digest"]):
        assert value not in caplog.text
        assert value not in repr(hasher)
        assert value not in repr(vars(hasher))


def test_a_password_with_a_nul_is_not_cut_at_the_nul() -> None:
    """inicio-de-sesion R5.1: everything typed counts, also what follows a NUL."""
    hasher = Argon2PasswordHasher()
    encoded = hasher.hash("Tejado\0verde")

    assert hasher.verify(encoded, "Tejado\0verde") is True
    assert hasher.verify(encoded, "Tejado") is False
    assert hasher.verify(encoded, "Tejado\0rojo") is False


def test_a_nul_after_the_password_is_a_different_password() -> None:
    """inicio-de-sesion R5.1: adding a NUL and more text does not match."""
    hasher = Argon2PasswordHasher()

    assert hasher.verify(hasher.hash(TYPED), TYPED + "\0mas") is False


OUT_OF_RANGE: dict[str, Callable[[str], str]] = {
    "memory-too-small": lambda encoded: encoded.replace("m=65536", "m=1", 1),
    "memory-overflow": lambda encoded: encoded.replace("m=65536", "m=99999999999999999999", 1),
    "no-passes": lambda encoded: encoded.replace("t=3", "t=0", 1),
    "no-threads": lambda encoded: encoded.replace("p=4", "p=0", 1),
    "too-many-threads": lambda encoded: encoded.replace("p=4", "p=16777216", 1),
    "trailing-text": lambda encoded: encoded + "$mas",
    "trailing-newline": lambda encoded: encoded + "\n",
    "nul-at-start": lambda encoded: "\0" + encoded,
    "nul-before-digest": lambda encoded: "\0$".join(encoded.rsplit("$", 1)),
}


@pytest.mark.parametrize("damage", OUT_OF_RANGE.values(), ids=OUT_OF_RANGE.keys())
def test_a_hash_the_library_rejects_is_unreadable_and_not_chained(
    damage: Callable[[str], str],
) -> None:
    """inicio-de-sesion R5.5: whatever the library error, the hash cannot be checked."""
    hasher = Argon2PasswordHasher()
    encoded = hasher.hash(TYPED)
    damaged = damage(encoded)
    assert damaged != encoded

    with pytest.raises(UnreadableHashError) as raised:
        hasher.verify(damaged, TYPED)

    assert raised.value.__cause__ is None
    assert raised.value.__context__ is None
    assert_error_does_not_carry(raised.value, TYPED, damaged, parse(encoded)["salt"])


NUL_AFTER_DIGEST: dict[str, Callable[[str, str], str]] = {
    "nul-and-junk": lambda encoded, other: encoded + "\0basura",
    "trailing-nul": lambda encoded, other: encoded + "\0",
    "nul-and-another-hash": lambda encoded, other: encoded + "\0" + other,
}


@pytest.mark.parametrize("damage", NUL_AFTER_DIGEST.values(), ids=NUL_AFTER_DIGEST.keys())
def test_a_hash_with_a_nul_after_the_digest_is_unreadable(
    damage: Callable[[str, str], str], caplog: pytest.LogCaptureFixture
) -> None:
    """inicio-de-sesion R5.5: a NUL after the digest damages the hash (regresión de F1).

    The library reads the hash only up to the NUL, so the right password must not
    get in. Neither the error nor the log carry the hash (R5.3).
    """
    hasher = Argon2PasswordHasher()
    encoded = hasher.hash(TYPED)
    damaged = damage(encoded, hasher.hash(OTHER))
    match = parse(encoded)

    with caplog.at_level(logging.DEBUG), pytest.raises(UnreadableHashError) as raised:
        hasher.verify(damaged, TYPED)

    sensitive = [TYPED, damaged, encoded, match["salt"], match["digest"][:20]]
    assert raised.value.__cause__ is None
    assert raised.value.__context__ is None
    assert_error_does_not_carry(raised.value, *sensitive)
    assert not any(value in caplog.text for value in sensitive)
