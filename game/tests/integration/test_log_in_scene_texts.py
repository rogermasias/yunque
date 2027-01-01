"""The texts of the log in screen fit on it with the real font of the game."""

from collections.abc import Callable
from uuid import UUID

import pytest
from recording_screen import RecordingScreen
from translators import game_translator

from yunque.application.attempt_limiter import AttemptLimiter
from yunque.application.credential_store import Credential
from yunque.application.log_in import LogIn
from yunque.main import FONT_PATH
from yunque.presentation import layout
from yunque.presentation.scenes.log_in_scene import LogInScene
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import PyxelScreen
from yunque_core.email_address import EmailAddress
from yunque_core.user import User

EMAIL = "player@example.com"
USER = User(UUID("00000000-0000-0000-0000-000000000001"), EmailAddress(EMAIL))
TOO_MANY_ATTEMPTS = {
    "es-ES": "Demasiados intentos. Segundos de espera:",
    "en-US": "Too many attempts. Seconds to wait:",
}


class _Clock:
    def __init__(self) -> None:
        self.time = 0.0

    def now(self) -> float:
        return self.time


class _RejectingHasher:
    def hash(self, password: str) -> str:
        return "fake-hash"

    def verify(self, password_hash: str, password: str) -> bool:
        return False


class _Store:
    def __init__(self, has_account: bool) -> None:
        self._has_account = has_account

    def find(self, email: EmailAddress) -> Credential | None:
        return Credential(USER, "fake-hash") if self._has_account else None

    def is_empty(self) -> bool:
        return not self._has_account


class _FontMeasuredScreen(RecordingScreen):
    """Recording screen that measures the text with the given function."""

    def __init__(self, measure: Callable[[str], int]) -> None:
        super().__init__()
        self._measure = measure

    def text_width(self, text: str) -> int:
        return self._measure(text)


def _unreachable() -> Scene:
    raise AssertionError("nobody can get in here")


def _scene(code: str, clock: _Clock, has_account: bool = True) -> LogInScene:
    log_in = LogIn(_Store(has_account), _RejectingHasher(), AttemptLimiter(clock))
    return LogInScene(log_in, game_translator(code), _unreachable)


def _enter(scene: LogInScene) -> None:
    scene.update(InputState(confirm=True, submit=True))


def _fill(scene: LogInScene) -> None:
    scene.update(InputState(confirm=False, text=EMAIL))
    scene.update(InputState(confirm=False, next_field=True))
    scene.update(InputState(confirm=False, text="invented"))


def _assert_fits(scene: LogInScene, font: PyxelScreen) -> list[str]:
    screen = _FontMeasuredScreen(font.text_width)
    scene.draw(screen)
    lines = [(call[1], call[3]) for call in screen.calls if call[0] == "text"]
    assert lines
    outside = [
        text for x, text in lines if x < 0 or x + font.text_width(text) > layout.SCREEN_WIDTH
    ]
    assert outside == []
    return [text for _, text in lines]


@pytest.mark.parametrize("code", list(TOO_MANY_ATTEMPTS))
def test_every_text_of_the_screen_fits_with_the_font_of_the_game(
    code: str, headless_pyxel: None
) -> None:
    """inicio-de-sesion R1.7: nothing is cut off, not even the longest wait of 300 seconds."""
    assert FONT_PATH.is_file()
    font = PyxelScreen(FONT_PATH)
    clock = _Clock()

    _assert_fits(_scene(code, clock, has_account=False), font)
    scene = _scene(code, clock)
    _assert_fits(scene, font)
    _enter(scene)
    _assert_fits(scene, font)

    _fill(scene)
    _enter(scene)
    _assert_fits(scene, font)
    # Four more failures start the first wait; each later one doubles it up to 300.
    for failure in range(2, 10):
        scene.update(InputState(confirm=False, text="invented"))
        _enter(scene)
        if failure >= 5 and failure < 9:
            clock.time += 300

    lines = _assert_fits(scene, font)
    assert f"{TOO_MANY_ATTEMPTS[code]} 300" in lines
