"""Tests of ``LogInScene``, the form that lets the player in, with the real ``LogIn``."""

import logging
from uuid import UUID

import pytest
from recording_screen import RecordingScreen
from translators import game_translator

from yunque.application.attempt_limiter import AttemptLimiter
from yunque.application.credential_store import Credential
from yunque.application.log_in import LogIn
from yunque.presentation import layout
from yunque.presentation.app import App
from yunque.presentation.scenes.log_in_scene import LogInScene
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.scene import PrivateScene, Scene
from yunque.presentation.shared.screen import Screen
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

TEXTS = {
    "es-ES": {
        "log_in_title": "Iniciar sesión",
        "email_label": "Correo",
        "log_in_help": "Tab cambia de campo. Intro entra.",
        "credentials_required": "Escribe el correo y la contraseña",
        "wrong_credentials": "Correo o contraseña incorrectos",
        "too_many_attempts": "Demasiados intentos. Segundos de espera:",
        "no_account": "No hay ninguna cuenta configurada",
    },
    "en-US": {
        "log_in_title": "Log in",
        "email_label": "Email",
        "log_in_help": "Tab switches field. Enter logs in.",
        "credentials_required": "Enter your email and password",
        "wrong_credentials": "Wrong email or password",
        "too_many_attempts": "Too many attempts. Seconds to wait:",
        "no_account": "No account is set up",
    },
}
_SECRET_FIELD_ROWS = (
    ("es-ES", "Contraseña"),
    ("en-US", "Password"),
)
for _code, _label in _SECRET_FIELD_ROWS:
    TEXTS[_code]["password_label"] = _label
SPANISH = TEXTS["es-ES"]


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
    """Fast password hasher that remembers what it was asked to check."""

    def __init__(self) -> None:
        """Start with no hashes and no checks."""
        self.verified: list[tuple[str, str]] = []
        self._phrases: dict[str, str] = {}

    def hash(self, password: str) -> str:
        """Return a new fake hash of the password."""
        digest = f"{HASH_MARKER}-{len(self._phrases)}"
        self._phrases[digest] = password
        return digest

    def verify(self, password_hash: str, password: str) -> bool:
        """Tell whether the password is the one behind the hash."""
        self.verified.append((password_hash, password))
        return self._phrases.get(password_hash) == password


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


class NextScene:
    """Scene that follows the log in; it does nothing."""

    def update(self, input_state: InputState) -> Scene | None:
        """Stay."""
        return None

    def draw(self, screen: Screen) -> None:
        """Draw nothing."""


class FakeKeyboard:
    """Input of the ``App``, set by the test before each frame."""

    def __init__(self) -> None:
        """Start with no key pressed."""
        self.state = InputState(confirm=False)

    def __call__(self) -> InputState:
        """Return the input of the current frame."""
        return self.state


class Form:
    """A ``LogInScene`` with its doubles, driven as the keyboard would do it."""

    def __init__(
        self, code: str = "es-ES", with_account: bool = True, phrase: str = GOOD_PHRASE
    ) -> None:
        """Build the scene over a real ``LogIn``."""
        self.clock = FakeClock()
        self.hasher = FakeHasher()
        self.stored_hash = self.hasher.hash(phrase)
        accounts = [Credential(USER, self.stored_hash)] if with_account else []
        log_in = LogIn(FakeCredentialStore(*accounts), self.hasher, AttemptLimiter(self.clock))
        self.next = NextScene()
        self.built = 0
        self.scene = LogInScene(log_in, game_translator(code), self._build_next)

    def _build_next(self) -> Scene:
        self.built += 1
        return self.next

    def press(
        self,
        text: str = "",
        *,
        confirm: bool = False,
        erase: bool = False,
        tab: bool = False,
        enter: bool = False,
    ) -> Scene | None:
        """Send one frame of input."""
        return self.scene.update(
            InputState(
                confirm=confirm or enter,
                text=text,
                erase=erase,
                next_field=tab,
                submit=enter,
            )
        )

    def fill(self, email: str, password: str) -> None:
        """Type both fields, starting and ending on the email field."""
        self.press(email)
        self.press(tab=True)
        self.press(password)
        self.press(tab=True)

    def send(self, email: str, password: str) -> Scene | None:
        """Type over both fields, emptying them first, and press Enter."""
        for _ in range(2):
            for _ in range(len(self.email_shown())):
                self.press(erase=True)
            for _ in range(len(self.password_shown())):
                self.press(erase=True)
            self.press(tab=True)
        self.fill(email, password)
        return self.press(enter=True)

    def fail(self, times: int) -> None:
        """Send a wrong password ``times`` times."""
        for _ in range(times):
            self.send(EMAIL, BAD_PHRASE)

    def drawn(self, char_width: int = 5) -> RecordingScreen:
        """Draw the scene on a new recording screen."""
        screen = RecordingScreen(char_width)
        self.scene.draw(screen)
        return screen

    def _field_content(self, field_y: int) -> str:
        # A font of zero width makes the whole content fit, however long it is.
        screen = self.drawn(char_width=0)
        (line,) = [
            call[3]
            for call in screen.calls
            if call[0] == "text" and field_y <= call[2] < field_y + layout.FIELD_HEIGHT
        ]
        border = _border_color(screen, field_y)
        if border == layout.ACTIVE_FIELD_BORDER_COLOR:
            assert line.endswith("_")
            return str(line[:-1])
        return str(line)

    def email_shown(self) -> str:
        """Content that the email field shows, without the cursor."""
        return self._field_content(layout.EMAIL_FIELD_Y)

    def password_shown(self) -> str:
        """Content that the password field shows, without the cursor."""
        return self._field_content(layout.PASSWORD_FIELD_Y)

    def borders(self) -> tuple[int, int]:
        """Border colors of the email and password fields."""
        screen = self.drawn()
        return (
            _border_color(screen, layout.EMAIL_FIELD_Y),
            _border_color(screen, layout.PASSWORD_FIELD_Y),
        )

    def message(self) -> str | None:
        """The message under the form, or ``None`` if there is none."""
        lines = [
            call[3]
            for call in self.drawn().calls
            if call[0] == "text" and call[2] == layout.FORM_MESSAGE_Y and call[3]
        ]
        assert len(lines) <= 1
        return str(lines[0]) if lines else None


def _border_color(screen: RecordingScreen, field_y: int) -> int:
    (color,) = [
        call[5]
        for call in screen.calls
        if call[:5] == ("rectb", layout.FORM_X, field_y, layout.FORM_WIDTH, layout.FIELD_HEIGHT)
    ]
    return int(color)


EMAIL_ACTIVE = (layout.ACTIVE_FIELD_BORDER_COLOR, layout.FIELD_BORDER_COLOR)
PASSWORD_ACTIVE = (layout.FIELD_BORDER_COLOR, layout.ACTIVE_FIELD_BORDER_COLOR)


def _centered(screen: RecordingScreen, text: str, y: int) -> tuple[object, ...]:
    x = (layout.SCREEN_WIDTH - screen.text_width(text)) // 2
    return ("text", x, y, text, layout.TEXT_COLOR)


@pytest.mark.parametrize("code", list(TEXTS))
def test_the_form_is_drawn_with_the_texts_of_the_active_language(code: str) -> None:
    """inicio-de-sesion R1.7: title, labels and help, in place and in the active language."""
    texts = TEXTS[code]
    screen = Form(code).drawn()

    assert screen.calls[0] == ("clear", layout.BACKGROUND_COLOR)
    assert _centered(screen, texts["log_in_title"], layout.TITLE_Y) in screen.calls
    assert _centered(screen, texts["log_in_help"], layout.HELP_Y) in screen.calls
    for key, y in (
        ("email_label", layout.EMAIL_LABEL_Y),
        ("password_label", layout.PASSWORD_LABEL_Y),
    ):
        assert ("text", layout.FORM_X, y, texts[key], layout.TEXT_COLOR) in screen.calls


@pytest.mark.parametrize("code", list(TEXTS))
def test_every_message_is_shown_centered_in_the_active_language(code: str) -> None:
    """inicio-de-sesion R1.7: the four messages follow the active language."""
    texts = TEXTS[code]
    form = Form(code)
    no_account = Form(code, with_account=False)
    shown = [(no_account, texts["no_account"])]

    assert form.message() is None
    form.press(enter=True)
    shown.append((form, texts["credentials_required"]))
    for scene_form, message in shown:
        screen = scene_form.drawn()
        assert _centered(screen, message, layout.FORM_MESSAGE_Y) in screen.calls

    form.fail(1)
    screen = form.drawn()
    assert _centered(screen, texts["wrong_credentials"], layout.FORM_MESSAGE_Y) in screen.calls

    form.fail(4)
    screen = form.drawn()
    waiting = f"{texts['too_many_attempts']} 30"
    assert _centered(screen, waiting, layout.FORM_MESSAGE_Y) in screen.calls


def test_the_right_data_goes_to_the_next_scene() -> None:
    """inicio-de-sesion R1.5: only a successful log in builds and returns the next scene."""
    form = Form()
    form.fill(EMAIL, GOOD_PHRASE)
    assert form.built == 0

    result = form.press(enter=True)

    assert result is form.next
    assert form.built == 1


@pytest.mark.parametrize(
    ("email", "password"),
    [
        pytest.param(UNKNOWN_EMAIL, GOOD_PHRASE, id="unknown-email"),
        pytest.param(INVALID_EMAIL, GOOD_PHRASE, id="invalid-email"),
        pytest.param(EMAIL, BAD_PHRASE, id="wrong-password"),
    ],
)
def test_any_wrong_data_shows_the_same_message_and_stays(email: str, password: str) -> None:
    """inicio-de-sesion R1.3 and R6.1: the message does not tell which part failed."""
    form = Form()

    result = form.send(email, password)

    assert result is None
    assert form.built == 0
    assert form.message() == SPANISH["wrong_credentials"]


@pytest.mark.parametrize(
    ("email", "password"),
    [
        pytest.param("", GOOD_PHRASE, id="empty-email"),
        pytest.param(EMAIL, "", id="empty-password"),
        pytest.param("", "", id="both-empty"),
    ],
)
def test_an_empty_field_asks_for_the_data(email: str, password: str) -> None:
    """inicio-de-sesion R1.4: nothing is checked and the next scene is not reached."""
    form = Form()

    result = form.send(email, password)

    assert result is None
    assert form.built == 0
    assert form.hasher.verified == []
    assert form.message() == SPANISH["credentials_required"]


def test_many_empty_submits_do_not_start_a_wait() -> None:
    """inicio-de-sesion R1.4: an empty submit is not a failed attempt."""
    form = Form()
    for _ in range(20):
        form.press(enter=True)

    assert form.message() == SPANISH["credentials_required"]
    assert form.send(EMAIL, GOOD_PHRASE) is form.next


def test_the_last_submit_decides_the_message() -> None:
    """inicio-de-sesion R1.3 and R1.4: a new submit replaces the previous message."""
    form = Form()
    form.press(enter=True)

    form.send(EMAIL, BAD_PHRASE)
    assert form.message() == SPANISH["wrong_credentials"]

    form.press(enter=True)
    assert form.message() == SPANISH["credentials_required"]


def test_space_and_the_other_keys_do_not_send_the_form() -> None:
    """inicio-de-sesion R1.5: Space confirms and types, but never sends."""
    form = Form()
    form.fill(EMAIL, GOOD_PHRASE)

    results = [
        form.press(" ", confirm=True),
        form.press(confirm=True),
        form.press(erase=True),
        form.press(tab=True),
        form.press(),
    ]

    assert results == [None] * len(results)
    assert form.built == 0
    assert form.hasher.verified == []


def test_the_email_is_the_active_field_when_the_screen_opens() -> None:
    """inicio-de-sesion R2.1: the email has the focus and receives what is typed."""
    form = Form()
    assert form.borders() == EMAIL_ACTIVE

    form.press("abc")

    assert form.email_shown() == "abc"
    assert form.password_shown() == ""


def test_tab_switches_the_active_field_and_marks_it() -> None:
    """inicio-de-sesion R2.3: each Tab switches the field, and the border tells which."""
    form = Form()

    form.press(tab=True)
    assert form.borders() == PASSWORD_ACTIVE
    form.press(tab=True)
    assert form.borders() == EMAIL_ACTIVE
    for _ in range(5):
        form.press(tab=True)
    assert form.borders() == PASSWORD_ACTIVE


def test_typing_and_erasing_go_to_the_active_field() -> None:
    """inicio-de-sesion R2.3: only the active field changes."""
    form = Form()
    form.press("abc")
    form.press(tab=True)
    form.press("xyz")
    form.press(erase=True)
    assert (form.email_shown(), form.password_shown()) == ("abc", "**")

    form.press(tab=True)
    form.press(erase=True)

    assert (form.email_shown(), form.password_shown()) == ("ab", "**")


@pytest.mark.parametrize("on_password", [False, True], ids=["from-email", "from-password"])
def test_enter_sends_from_either_field(on_password: bool) -> None:
    """inicio-de-sesion R2.5: Enter sends the data whatever the active field is."""
    form = Form()
    form.fill(EMAIL, GOOD_PHRASE)
    if on_password:
        form.press(tab=True)

    assert form.press(enter=True) is form.next


def test_text_typed_in_the_same_frame_as_enter_is_sent() -> None:
    """inicio-de-sesion R2.5: the typed text is applied before sending."""
    form = Form()
    form.fill(EMAIL, GOOD_PHRASE[:-1])
    form.press(tab=True)

    result = form.press(GOOD_PHRASE[-1], enter=True)

    assert result is form.next


def test_the_password_is_shown_as_asterisks() -> None:
    """inicio-de-sesion R2.6: the password never appears on the screen."""
    form = Form()
    form.fill(EMAIL, GOOD_PHRASE)

    assert form.password_shown() == "*" * len(GOOD_PHRASE)
    assert not any(GOOD_PHRASE in str(call) for call in form.drawn(char_width=0).calls)


def test_the_email_field_holds_254_characters() -> None:
    """inicio-de-sesion R2.7: the email does not grow beyond its maximum."""
    form = Form()

    form.press("a" * 253)
    form.press("b")
    form.press("c")

    assert form.email_shown() == "a" * 253 + "b"


def test_the_password_field_holds_128_characters() -> None:
    """inicio-de-sesion R2.7: extra characters are not added nor sent."""
    form = Form(phrase="p" * 128)
    form.fill(EMAIL, "p" * 127)
    form.press(tab=True)
    form.press("p")
    form.press("extra")
    assert form.password_shown() == "*" * 128

    result = form.press(enter=True)

    assert result is form.next
    assert form.hasher.verified == [(form.stored_hash, "p" * 128)]


def test_without_accounts_the_screen_says_so_from_the_first_frame() -> None:
    """inicio-de-sesion R4.3: the message is there before the player does anything."""
    assert Form(with_account=False).message() == SPANISH["no_account"]


@pytest.mark.parametrize(
    ("email", "password"),
    [
        pytest.param(EMAIL, GOOD_PHRASE, id="filled"),
        pytest.param("", "", id="empty"),
    ],
)
def test_sending_without_accounts_keeps_the_message(email: str, password: str) -> None:
    """inicio-de-sesion R4.3 and R1.5: nothing is checked and nobody gets in."""
    form = Form(with_account=False)

    result = form.send(email, password)

    assert result is None
    assert form.built == 0
    assert form.hasher.verified == []
    assert form.message() == SPANISH["no_account"]
    assert form.password_shown() == "*" * len(password)


@pytest.mark.parametrize(
    "password",
    [pytest.param(GOOD_PHRASE, id="right"), pytest.param(BAD_PHRASE, id="wrong")],
)
def test_the_password_is_emptied_once_checked_and_the_email_stays(password: str) -> None:
    """inicio-de-sesion R5.4: the password is cleared, right or wrong."""
    form = Form()

    form.send(EMAIL, password)

    assert len(form.hasher.verified) == 1
    assert form.password_shown() == ""
    assert form.email_shown() == EMAIL


def test_the_password_stays_when_nothing_was_checked_for_missing_data() -> None:
    """inicio-de-sesion R5.4: without an email there is no check, so nothing is emptied."""
    form = Form()

    form.send("", GOOD_PHRASE)

    assert form.password_shown() == "*" * len(GOOD_PHRASE)


def test_the_scene_does_not_leak_the_data_to_the_log(caplog: pytest.LogCaptureFixture) -> None:
    """inicio-de-sesion R5.3: neither the email, the password nor the hash are logged."""
    caplog.set_level(logging.DEBUG)
    form = Form()
    form.send("", BAD_PHRASE)
    form.fail(5)
    form.press(enter=True)
    form.clock.advance(30)
    form.send(EMAIL, GOOD_PHRASE)
    form.drawn()

    logged = caplog.text + "".join(f"{r.getMessage()} {vars(r)!r}" for r in caplog.records)

    for secret in (EMAIL, GOOD_PHRASE, BAD_PHRASE, HASH_MARKER):
        assert secret not in logged
    # The scene itself writes nothing.
    assert not [r for r in caplog.records if r.name.startswith("yunque.presentation")]


def test_the_wait_shows_the_seconds_left_and_goes_away() -> None:
    """inicio-de-sesion R6.5: the seconds go down and the message disappears at the end."""
    form = Form()
    waiting = SPANISH["too_many_attempts"]
    form.fail(4)
    assert form.message() == SPANISH["wrong_credentials"]
    form.fail(1)
    assert form.message() == f"{waiting} 30"

    form.clock.advance(1)
    assert form.message() == f"{waiting} 29"
    form.clock.advance(28.5)
    assert form.message() == f"{waiting} 1"
    form.clock.advance(0.5)

    assert not (form.message() or "").startswith(waiting)


def test_sending_during_the_wait_checks_nothing() -> None:
    """inicio-de-sesion R6.5: not even the right data is checked, and it is not emptied."""
    form = Form()
    form.fail(5)
    checks = len(form.hasher.verified)

    result = form.send(EMAIL, GOOD_PHRASE)

    assert result is None
    assert form.built == 0
    assert len(form.hasher.verified) == checks
    assert form.password_shown() == "*" * len(GOOD_PHRASE)
    assert form.message() == f"{SPANISH['too_many_attempts']} 30"

    form.clock.advance(30)
    assert form.press(enter=True) is form.next


def test_a_tab_in_the_same_frame_as_text_types_in_the_new_field() -> None:
    """inicio-de-sesion R2.3: the field changes before the text of the frame is added."""
    form = Form()

    form.press("abc", tab=True)

    assert (form.email_shown(), form.password_shown()) == ("", "***")


def test_erasing_in_the_same_frame_as_enter_is_applied_before_sending() -> None:
    """inicio-de-sesion R2.5: what is sent is what the field holds after the frame."""
    form = Form()
    form.fill(EMAIL, GOOD_PHRASE + "x")
    form.press(tab=True)

    assert form.press(erase=True, enter=True) is form.next


def test_spaces_accents_and_symbols_reach_the_check_unchanged() -> None:
    """inicio-de-sesion R2.2: the typed characters are checked exactly as typed."""
    typed = " ñandú @ árbol "
    form = Form(phrase=typed)

    assert form.send(EMAIL, typed) is form.next
    assert form.hasher.verified == [(form.stored_hash, typed)]


def test_an_email_typed_with_capitals_and_spaces_gets_in() -> None:
    """inicio-de-sesion R3.1 and R1.2: the scene sends the email for it to be normalised."""
    form = Form()

    assert form.send(f"  {EMAIL.upper()} ", GOOD_PHRASE) is form.next


def test_no_message_is_left_after_a_wait_that_swallowed_the_last_submit() -> None:
    """inicio-de-sesion R6.5: the wait message does not turn into another one."""
    form = Form()
    form.fail(5)
    form.press(enter=True)

    form.clock.advance(30)

    assert form.message() is None


def _app_over(form: Form) -> tuple[App, list[str], FakeKeyboard]:
    """The real ``App`` on the form, with the calls that block the captures recorded."""
    blocked: list[str] = []
    keyboard = FakeKeyboard()
    app = App(
        form.scene,
        RecordingScreen(),
        keyboard,
        NextScene(),
        block_capture=lambda: blocked.append("block"),
    )
    return app, blocked, keyboard


def test_the_log_in_scene_is_private() -> None:
    """inicio-de-sesion R5.6: it shows the email, so it must not be captured."""
    scene = Form().scene

    assert isinstance(scene, PrivateScene)
    assert scene.private is True


def test_the_captures_stay_blocked_after_space_and_after_failed_attempts() -> None:
    """inicio-de-sesion R5.6 and R5.7: while the player does not leave, it stays protected."""
    app, blocked, keyboard = _app_over(Form())
    frames = [
        InputState(confirm=False, text=EMAIL),
        InputState(confirm=True, text=" "),
        InputState(confirm=True, submit=True),
        InputState(confirm=False, next_field=True),
        InputState(confirm=False, text=BAD_PHRASE),
        InputState(confirm=True, submit=True),
        InputState(confirm=False),
    ]

    for count, state in enumerate(frames, start=1):
        keyboard.state = state
        app.update()
        assert len(blocked) == count


def test_the_captures_are_blocked_on_the_frame_of_the_log_in_and_not_after_it() -> None:
    """inicio-de-sesion R5.7: the recording is discarded on the frame that leaves the form."""
    form = Form()
    app, blocked, keyboard = _app_over(form)
    for state in (
        InputState(confirm=False, text=EMAIL),
        InputState(confirm=False, next_field=True),
        InputState(confirm=False, text=GOOD_PHRASE),
    ):
        keyboard.state = state
        app.update()

    keyboard.state = InputState(confirm=True, submit=True)
    app.update()

    assert form.built == 1
    assert len(blocked) == 4
    keyboard.state = InputState(confirm=False)
    app.update()
    app.update()
    assert len(blocked) == 4
