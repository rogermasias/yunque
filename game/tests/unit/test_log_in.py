"""Tests of ``LogIn``, the use case that decides whether the received data lets the player in."""

import logging
from uuid import UUID

import pytest

from yunque.application.attempt_limiter import AttemptLimiter
from yunque.application.credential_store import Credential
from yunque.application.log_in import (
    LoggedIn,
    LogIn,
    LogInResult,
    MissingData,
    MustWait,
    NoAccounts,
    WrongCredentials,
)
from yunque.application.password_hasher import UnreadableHashError
from yunque_core.email_address import EmailAddress
from yunque_core.user import User

# Invented data with a recognisable marker, so that a leak is easy to find.
EMAIL = "mail-marker@example.com"
UNKNOWN_EMAIL = "other-marker@example.com"
INVALID_EMAIL = "broken-marker-without-at"
GOOD_PHRASE = "phrase-marker-good"
BAD_PHRASE = "phrase-marker-bad"
HASH_MARKER = "hash-marker"
USER = User(UUID("00000000-0000-0000-0000-000000000001"), EmailAddress(EMAIL))

WRONG_DATA = [
    pytest.param(UNKNOWN_EMAIL, GOOD_PHRASE, id="unknown-email"),
    pytest.param(INVALID_EMAIL, GOOD_PHRASE, id="invalid-email"),
    pytest.param("   ", GOOD_PHRASE, id="spaces-only-email"),
    pytest.param(EMAIL, BAD_PHRASE, id="wrong-password"),
]


class FakeClock:
    """Monotonic clock that only moves when the test says so."""

    def __init__(self) -> None:
        """Start at zero seconds."""
        self._now = 0.0

    def now(self) -> float:
        """Return the current fake time."""
        return self._now

    def advance(self, seconds: float) -> None:
        """Move the time forward."""
        self._now += seconds


class FakeHasher:
    """Fast password hasher that remembers every call."""

    def __init__(self, always_matches: bool = False, unreadable: bool = False) -> None:
        """Choose whether it accepts anything or cannot read any hash."""
        self.hashed: list[str] = []
        self.verified: list[tuple[str, str]] = []
        self._phrases: dict[str, str] = {}
        self._always_matches = always_matches
        self._unreadable = unreadable

    def enrol(self, phrase: str) -> str:
        """Make the hash of a stored account, without counting it as a call to ``hash``."""
        digest = f"{HASH_MARKER}-{len(self._phrases)}"
        self._phrases[digest] = phrase
        return digest

    def hash(self, password: str) -> str:
        """Return a new fake hash and remember it."""
        digest = self.enrol(password)
        self.hashed.append(digest)
        return digest

    def verify(self, password_hash: str, password: str) -> bool:
        """Tell whether the password is the one behind the hash."""
        self.verified.append((password_hash, password))
        if self._unreadable:
            # The hash is put in the message on purpose: it must not reach the log.
            raise UnreadableHashError(f"cannot read {password_hash}")
        return self._always_matches or self._phrases.get(password_hash) == password


class FakeCredentialStore:
    """Credentials kept in a dictionary."""

    def __init__(self, *credentials: Credential) -> None:
        """Keep the given credentials."""
        self._by_email = {credential.user.email: credential for credential in credentials}

    def find(self, email: EmailAddress) -> Credential | None:
        """Return the credential with that email, or None."""
        return self._by_email.get(email)

    def is_empty(self) -> bool:
        """Tell whether there are no credentials."""
        return not self._by_email


class Setup:
    """A ``LogIn`` with its doubles."""

    def __init__(
        self,
        hasher: FakeHasher | None = None,
        phrase: str = GOOD_PHRASE,
        with_account: bool = True,
    ) -> None:
        """Build the use case, with one account unless told otherwise."""
        self.clock = FakeClock()
        self.limiter = AttemptLimiter(self.clock)
        self.hasher = hasher or FakeHasher()
        self.stored_hash = self.hasher.enrol(phrase)
        accounts = [Credential(USER, self.stored_hash)] if with_account else []
        self.log_in = LogIn(FakeCredentialStore(*accounts), self.hasher, self.limiter)

    def fail(self, times: int) -> list[LogInResult]:
        """Send a wrong password ``times`` times."""
        return [self.log_in.execute(EMAIL, BAD_PHRASE) for _ in range(times)]

    @property
    def filler_hash(self) -> str:
        """Return the only hash that ``LogIn`` asked the hasher for."""
        (digest,) = self.hasher.hashed
        return digest


def logged_text(caplog: pytest.LogCaptureFixture) -> str:
    """Return everything the log received, including the arguments and the extras."""
    return caplog.text + "".join(f"{r.getMessage()} {vars(r)!r}" for r in caplog.records)


def test_correct_data_lets_the_user_in() -> None:
    """inicio-de-sesion R1.2: the email and password of an account give ``LoggedIn``."""
    setup = Setup()

    result = setup.log_in.execute(EMAIL, GOOD_PHRASE)

    assert result == LoggedIn(USER)
    assert setup.hasher.verified == [(setup.stored_hash, GOOD_PHRASE)]


def test_the_email_is_normalised_before_looking_for_the_account() -> None:
    """inicio-de-sesion R3.1: capitals and surrounding spaces do not matter in the email."""
    setup = Setup()

    result = setup.log_in.execute(f"  {EMAIL.upper()}  ", GOOD_PHRASE)

    assert result == LoggedIn(USER)


@pytest.mark.parametrize(
    "phrase",
    [
        pytest.param("a" * 128, id="128-characters"),
        pytest.param("  Phrase With Spaces  ", id="spaces-and-capitals"),
    ],
)
def test_the_password_reaches_the_hasher_as_it_was_typed(phrase: str) -> None:
    """inicio-de-sesion R1.2: up to 128 characters, the password is checked untouched."""
    setup = Setup(phrase=phrase)

    result = setup.log_in.execute(EMAIL, phrase)

    assert result == LoggedIn(USER)
    assert setup.hasher.verified == [(setup.stored_hash, phrase)]


def test_entering_clears_the_failures() -> None:
    """inicio-de-sesion R6.6: after entering, four more failures do not start a wait."""
    setup = Setup()
    setup.fail(4)

    setup.log_in.execute(EMAIL, GOOD_PHRASE)
    setup.fail(4)

    assert setup.log_in.remaining_seconds() == 0


@pytest.mark.parametrize(
    ("email", "phrase"),
    [
        pytest.param("", GOOD_PHRASE, id="empty-email"),
        pytest.param(EMAIL, "", id="empty-password"),
        pytest.param("", "", id="both-empty"),
    ],
)
def test_an_empty_field_is_missing_data_and_nothing_is_checked(email: str, phrase: str) -> None:
    """inicio-de-sesion R1.4: with an empty field there is no check."""
    setup = Setup()

    result = setup.log_in.execute(email, phrase)

    assert result == MissingData()
    assert setup.hasher.verified == []


def test_empty_submissions_neither_count_as_failures_nor_clear_them() -> None:
    """inicio-de-sesion R1.4: an empty submission does not touch the failed attempts."""
    setup = Setup()
    setup.fail(4)

    for _ in range(5):
        setup.log_in.execute("", "")
    after_empty = setup.log_in.remaining_seconds()
    setup.fail(1)

    assert (after_empty, setup.log_in.remaining_seconds()) == (0, 30)


def test_a_password_of_only_spaces_is_not_empty() -> None:
    """inicio-de-sesion R1.4: a password made of spaces is checked like any other."""
    setup = Setup()

    result = setup.log_in.execute(EMAIL, "   ")

    assert result == WrongCredentials()
    assert setup.hasher.verified == [(setup.stored_hash, "   ")]


@pytest.mark.parametrize(("email", "phrase"), WRONG_DATA)
def test_wrong_data_always_gives_the_same_result(email: str, phrase: str) -> None:
    """inicio-de-sesion R3.3, R6.1: the result does not tell which part failed."""
    setup = Setup()

    result = setup.log_in.execute(email, phrase)

    assert result == WrongCredentials()


@pytest.mark.parametrize(("email", "phrase"), WRONG_DATA)
def test_wrong_data_counts_as_a_failed_attempt(email: str, phrase: str) -> None:
    """inicio-de-sesion R6.1: every kind of wrong data counts towards the wait."""
    setup = Setup()
    setup.fail(4)

    setup.log_in.execute(email, phrase)

    assert setup.log_in.remaining_seconds() == 30


@pytest.mark.parametrize(
    "email",
    [
        pytest.param(UNKNOWN_EMAIL, id="unknown-email"),
        pytest.param(INVALID_EMAIL, id="invalid-email"),
        pytest.param("   ", id="spaces-only-email"),
    ],
)
def test_without_an_account_one_check_is_still_made_against_the_filler_hash(email: str) -> None:
    """inicio-de-sesion R6.2: an unknown or invalid email costs the same single check."""
    setup = Setup()

    setup.log_in.execute(email, GOOD_PHRASE)

    assert setup.hasher.verified == [(setup.filler_hash, GOOD_PHRASE)]


def test_a_wrong_password_is_checked_once_against_the_stored_hash() -> None:
    """inicio-de-sesion R6.2: an existing account costs exactly one check too."""
    setup = Setup()

    setup.log_in.execute(EMAIL, BAD_PHRASE)

    assert setup.hasher.verified == [(setup.stored_hash, BAD_PHRASE)]


def test_the_filler_hash_is_computed_only_once_when_building() -> None:
    """inicio-de-sesion R6.2: no attempt pays for a new hash, so they all take the same."""
    setup = Setup()
    built_with = len(setup.hasher.hashed)

    setup.log_in.execute(UNKNOWN_EMAIL, GOOD_PHRASE)
    setup.log_in.execute(INVALID_EMAIL, GOOD_PHRASE)
    setup.log_in.execute(EMAIL, BAD_PHRASE)
    setup.log_in.execute(EMAIL, GOOD_PHRASE)

    assert (built_with, len(setup.hasher.hashed)) == (1, 1)


@pytest.mark.parametrize("email", [UNKNOWN_EMAIL, INVALID_EMAIL])
def test_matching_the_filler_hash_does_not_let_anyone_in(email: str) -> None:
    """inicio-de-sesion R6.2: without an account, a successful check is worth nothing."""
    setup = Setup(FakeHasher(always_matches=True))
    for _ in range(4):
        setup.log_in.execute(email, GOOD_PHRASE)

    result = setup.log_in.execute(email, GOOD_PHRASE)

    assert result == WrongCredentials()
    assert setup.log_in.remaining_seconds() == 30


def test_the_fifth_failure_is_still_wrong_credentials_and_starts_the_wait() -> None:
    """inicio-de-sesion R6.5: the failure that starts the wait was checked."""
    setup = Setup()

    results = setup.fail(5)

    assert results == [WrongCredentials()] * 5
    assert setup.log_in.remaining_seconds() == 30


@pytest.mark.parametrize(
    ("email", "phrase"),
    [
        pytest.param(EMAIL, GOOD_PHRASE, id="correct-data"),
        pytest.param(EMAIL, BAD_PHRASE, id="wrong-password"),
        pytest.param(INVALID_EMAIL, GOOD_PHRASE, id="invalid-email"),
        pytest.param("", "", id="empty-fields"),
    ],
)
def test_during_the_wait_nothing_is_checked(email: str, phrase: str) -> None:
    """inicio-de-sesion R6.5: during the wait the answer is the seconds left."""
    setup = Setup()
    setup.fail(5)
    checks = len(setup.hasher.verified)
    setup.clock.advance(10)

    result = setup.log_in.execute(email, phrase)

    assert result == MustWait(20)
    assert len(setup.hasher.verified) == checks


def test_attempts_during_the_wait_do_not_lengthen_it() -> None:
    """inicio-de-sesion R6.5: what is sent during the wait is not counted."""
    setup = Setup()
    setup.fail(5)

    setup.fail(10)
    setup.clock.advance(30)
    after_wait = setup.log_in.remaining_seconds()
    setup.fail(1)

    assert (after_wait, setup.log_in.remaining_seconds()) == (0, 60)


def test_when_the_wait_ends_the_data_is_checked_again() -> None:
    """inicio-de-sesion R6.5: once the wait is over the correct data lets the user in."""
    setup = Setup()
    setup.fail(5)
    setup.clock.advance(30)

    result = setup.log_in.execute(EMAIL, GOOD_PHRASE)

    assert result == LoggedIn(USER)


def test_an_unreadable_hash_denies_the_entry(caplog: pytest.LogCaptureFixture) -> None:
    """inicio-de-sesion R5.5: a damaged hash lets nobody in and is logged as an error."""
    setup = Setup(FakeHasher(unreadable=True))
    caplog.set_level(logging.DEBUG)

    result = setup.log_in.execute(EMAIL, GOOD_PHRASE)

    assert result == WrongCredentials()
    assert len(setup.hasher.verified) == 1
    errors = [record for record in caplog.records if record.levelno >= logging.ERROR]
    assert len(errors) == 1
    assert errors[0].exc_info is None
    assert HASH_MARKER not in logged_text(caplog)
    assert GOOD_PHRASE not in logged_text(caplog)
    assert EMAIL not in logged_text(caplog)


def test_an_unreadable_hash_counts_as_a_failed_attempt() -> None:
    """inicio-de-sesion R5.5: denying because of a damaged hash also leads to the wait."""
    setup = Setup(FakeHasher(unreadable=True))

    for _ in range(5):
        setup.log_in.execute(EMAIL, GOOD_PHRASE)

    assert setup.log_in.remaining_seconds() == 30


def test_no_data_of_the_account_reaches_the_log(caplog: pytest.LogCaptureFixture) -> None:
    """inicio-de-sesion R5.3: no path writes the email, the password, the hash or the id."""
    setup = Setup()
    caplog.set_level(logging.DEBUG)

    setup.log_in.execute("", GOOD_PHRASE)
    setup.log_in.execute(UNKNOWN_EMAIL, GOOD_PHRASE)
    setup.log_in.execute(INVALID_EMAIL, GOOD_PHRASE)
    setup.log_in.execute(EMAIL, "x" * 100 + BAD_PHRASE + "x" * 100)
    setup.fail(2)
    setup.log_in.execute(EMAIL, GOOD_PHRASE)
    setup.fail(5)
    setup.log_in.execute(EMAIL, GOOD_PHRASE)

    text = logged_text(caplog)
    secrets = ["marker", str(USER.user_id), USER.user_id.hex]
    assert caplog.records
    assert [secret for secret in secrets if secret in text] == []


def test_entering_failing_and_starting_a_wait_are_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """inicio-de-sesion R5.3: the events are recorded, without the data of the account."""
    setup = Setup()
    caplog.set_level(logging.DEBUG)

    def messages_of(phrase: str) -> list[str]:
        caplog.clear()
        setup.log_in.execute(EMAIL, phrase)
        return [record.getMessage() for record in caplog.records]

    entered = messages_of(GOOD_PHRASE)
    setup.fail(3)
    failed = messages_of(BAD_PHRASE)
    wait_started = messages_of(BAD_PHRASE)

    assert entered
    assert failed
    assert entered != failed
    assert wait_started != failed


def test_no_representation_shows_the_data_of_the_account() -> None:
    """inicio-de-sesion R5.3: ``repr`` never shows the email, the password or the hash."""
    setup = Setup()
    results = [
        setup.log_in.execute(EMAIL, GOOD_PHRASE),
        setup.log_in.execute(EMAIL, BAD_PHRASE),
        setup.log_in.execute(EMAIL, ""),
    ]
    setup.fail(4)
    results.append(setup.log_in.execute(EMAIL, GOOD_PHRASE))

    text = repr([Credential(USER, setup.stored_hash), setup.log_in, *results])

    assert "marker" not in text


def test_without_accounts_nobody_can_sign_in() -> None:
    """inicio-de-sesion R4.3: with no accounts the answer is ``NoAccounts``."""
    setup = Setup(FakeHasher(always_matches=True), with_account=False)

    result = setup.log_in.execute(EMAIL, GOOD_PHRASE)

    assert result == NoAccounts()
    assert setup.hasher.verified == []


def test_without_accounts_empty_fields_and_a_wait_are_not_reported() -> None:
    """inicio-de-sesion R4.3: having no accounts comes before any other answer."""
    setup = Setup(with_account=False)
    for _ in range(5):
        setup.limiter.record_failure()

    result = setup.log_in.execute("", "")

    assert result == NoAccounts()


@pytest.mark.parametrize("with_account", [True, False])
def test_it_tells_whether_there_are_accounts(with_account: bool) -> None:
    """inicio-de-sesion R4.3: ``has_accounts`` follows the credential store."""
    setup = Setup(with_account=with_account)

    assert setup.log_in.has_accounts is with_account


@pytest.mark.parametrize("always_matches", [False, True])
def test_a_password_over_the_maximum_is_wrong(always_matches: bool) -> None:
    """inicio-de-sesion R2.7: 129 characters are wrong, even if the first 128 are right."""
    setup = Setup(FakeHasher(always_matches=always_matches), phrase="a" * 128)

    result = setup.log_in.execute(EMAIL, "a" * 129)

    assert result == WrongCredentials()
    assert setup.hasher.verified == [(setup.filler_hash, "a" * 128)]


def test_a_password_over_the_maximum_counts_as_a_failed_attempt() -> None:
    """inicio-de-sesion R2.7: sending too long a password also leads to the wait."""
    setup = Setup()
    setup.fail(4)

    setup.log_in.execute(EMAIL, "a" * 129)

    assert setup.log_in.remaining_seconds() == 30


@pytest.mark.parametrize(
    "email",
    [
        pytest.param("mail-marker\x00@example.com", id="control-character"),
        pytest.param("mail-marker\ud800@example.com", id="lone-surrogate"),
        pytest.param("mail-marker @example.com", id="space-inside"),
        pytest.param("m" * 243 + "@example.com", id="255-characters"),
        pytest.param("m" * 100_000 + "@example.com", id="huge"),
    ],
)
def test_a_hostile_email_is_answered_like_any_wrong_data(email: str) -> None:
    """inicio-de-sesion R3.3: whatever makes the email invalid, the answer is the same."""
    setup = Setup(FakeHasher(always_matches=True))

    result = setup.log_in.execute(email, GOOD_PHRASE)

    assert result == WrongCredentials()
    assert setup.hasher.verified == [(setup.filler_hash, GOOD_PHRASE)]


@pytest.mark.parametrize("email", [UNKNOWN_EMAIL, INVALID_EMAIL])
def test_a_too_long_password_without_an_account_costs_one_check_too(email: str) -> None:
    """inicio-de-sesion R6.2: unknown email and long password still make one check."""
    setup = Setup()

    result = setup.log_in.execute(email, "a" * 10_000)

    assert result == WrongCredentials()
    assert setup.hasher.verified == [(setup.filler_hash, "a" * 128)]


@pytest.mark.parametrize("email", [EMAIL, UNKNOWN_EMAIL, INVALID_EMAIL])
def test_an_unreadable_hash_answers_the_same_with_and_without_account(email: str) -> None:
    """inicio-de-sesion R6.1: a hasher that cannot read does not reveal which emails exist."""
    setup = Setup(FakeHasher(unreadable=True))

    result = setup.log_in.execute(email, GOOD_PHRASE)

    assert result == WrongCredentials()
    assert len(setup.hasher.verified) == 1


def test_changing_the_email_or_the_kind_of_error_does_not_avoid_the_wait() -> None:
    """inicio-de-sesion R6.3: five failures with any email start the wait."""
    setup = Setup()
    for email, phrase in [
        (UNKNOWN_EMAIL, GOOD_PHRASE),
        (INVALID_EMAIL, GOOD_PHRASE),
        ("   ", GOOD_PHRASE),
        (EMAIL, "a" * 129),
        (EMAIL, BAD_PHRASE),
    ]:
        setup.log_in.execute(email, phrase)

    result = setup.log_in.execute(EMAIL, GOOD_PHRASE)

    assert result == MustWait(30)


def test_just_before_the_wait_ends_nothing_is_checked_yet() -> None:
    """inicio-de-sesion R6.5: a fraction of a second left is still a wait."""
    setup = Setup()
    setup.fail(5)
    checks = len(setup.hasher.verified)
    setup.clock.advance(29.999)

    result = setup.log_in.execute(EMAIL, GOOD_PHRASE)

    assert result == MustWait(1)
    assert len(setup.hasher.verified) == checks


def test_entering_after_a_wait_also_clears_its_duration() -> None:
    """inicio-de-sesion R6.6: after entering, the next wait is 30 seconds again."""
    setup = Setup()
    setup.fail(5)
    setup.clock.advance(30)
    setup.log_in.execute(EMAIL, GOOD_PHRASE)

    setup.fail(5)

    assert setup.log_in.remaining_seconds() == 30
