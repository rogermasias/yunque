"""Tests of the protection against the captures of Pyxel, on a headless Pyxel.

Alt is only ever pressed on its own: together with a number, Pyxel would write a capture on
the desktop. ``screenshot`` and ``screencast`` are replaced so that nothing can call them.
"""

from collections.abc import Iterator

import pytest
import pyxel
from recording_screen import RecordingScreen
from translators import game_translator

from yunque.application.attempt_limiter import AttemptLimiter
from yunque.application.log_in import LogIn
from yunque.infrastructure.argon2_password_hasher import Argon2PasswordHasher
from yunque.infrastructure.in_memory_credential_store import InMemoryCredentialStore
from yunque.infrastructure.monotonic_clock import MonotonicClock
from yunque.presentation.app import App
from yunque.presentation.scenes.coming_soon_scene import ComingSoonScene
from yunque.presentation.scenes.error_scene import ErrorScene
from yunque.presentation.scenes.log_in_scene import LogInScene
from yunque.presentation.shared.capture import block_capture
from yunque.presentation.shared.input import InputState, read_input

pytestmark = pytest.mark.usefixtures("headless_pyxel")


def _forbidden(*args: object, **kwargs: object) -> None:
    raise AssertionError("a capture would be written to the desktop")


@pytest.fixture
def discarded(monkeypatch: pytest.MonkeyPatch) -> Iterator[list[str]]:
    """Record the discards of the screen recording, and leave Alt released afterwards."""
    calls: list[str] = []
    real_reset = pyxel.reset_screencast

    def reset() -> None:
        calls.append("reset")
        real_reset()

    monkeypatch.setattr(pyxel, "reset_screencast", reset)
    monkeypatch.setattr(pyxel, "screenshot", _forbidden)
    monkeypatch.setattr(pyxel, "screencast", _forbidden)
    pyxel.set_btn(pyxel.KEY_ALT, False)
    pyxel.flip()
    yield calls
    pyxel.set_btn(pyxel.KEY_ALT, False)
    pyxel.flip()


def _hold_alt() -> None:
    pyxel.set_btn(pyxel.KEY_ALT, True)
    pyxel.flip()
    assert pyxel.btn(pyxel.KEY_ALT)


def test_block_capture_releases_the_alt_key(discarded: list[str]) -> None:
    """inicio-de-sesion R5.6: without Alt, the capture shortcuts do nothing."""
    _hold_alt()

    block_capture()

    assert not pyxel.btn(pyxel.KEY_ALT)
    pyxel.flip()
    assert not pyxel.btn(pyxel.KEY_ALT)


def test_block_capture_discards_the_screen_recording(discarded: list[str]) -> None:
    """inicio-de-sesion R5.6 and R5.7: no image of the screen stays in the recording."""
    block_capture()
    block_capture()

    assert discarded == ["reset", "reset"]
    assert not pyxel.btn(pyxel.KEY_ALT)


def test_what_is_typed_is_still_read_while_blocking(discarded: list[str]) -> None:
    """inicio-de-sesion R5.6: characters typed with AltGr still reach the form."""
    _hold_alt()
    pyxel.set_input_text("#|@")

    block_capture()

    assert discarded == ["reset"]
    assert read_input().text == "#|@"


def test_the_app_blocks_the_captures_of_the_real_log_in_by_default(
    discarded: list[str],
) -> None:
    """inicio-de-sesion R5.6: without being told, the app protects the log in screen."""
    translator = game_translator()
    log_in = LogIn(
        InMemoryCredentialStore([]), Argon2PasswordHasher(), AttemptLimiter(MonotonicClock())
    )
    scene = LogInScene(log_in, translator, next_scene=lambda: ComingSoonScene(translator))
    app = App(scene, RecordingScreen(), read_input, ErrorScene(translator))
    _hold_alt()

    app.update()
    pyxel.flip()

    assert not pyxel.btn(pyxel.KEY_ALT)
    assert discarded == ["reset"]


def test_space_and_a_failed_enter_keep_the_captures_blocked(discarded: list[str]) -> None:
    """inicio-de-sesion R5.6: what does not leave the log in screen does not unprotect it."""
    translator = game_translator()
    log_in = LogIn(
        InMemoryCredentialStore([]), Argon2PasswordHasher(), AttemptLimiter(MonotonicClock())
    )
    scene = LogInScene(log_in, translator, next_scene=lambda: ComingSoonScene(translator))
    frames = [
        InputState(confirm=True, text=" "),
        InputState(confirm=True, submit=True),
        InputState(confirm=False),
    ]
    app = App(scene, RecordingScreen(), lambda: frames.pop(0), ErrorScene(translator))

    for expected in (1, 2, 3):
        _hold_alt()
        app.update()
        pyxel.flip()

        assert not pyxel.btn(pyxel.KEY_ALT)
        assert discarded == ["reset"] * expected
