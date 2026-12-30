"""Smoke tests of the composition root (``yunque.main``) and of ``python -m yunque``.

None of them opens a window: in this process ``pyxel.init`` and ``pyxel.run`` are replaced,
and the real Pyxel only runs, headless, in subprocesses with a timeout.
"""

import json
import logging
import runpy
import subprocess
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
import pyxel
from recording_screen import RecordingScreen

import yunque.main
from yunque.application.choose_loading_creature import ChooseLoadingCreature
from yunque.infrastructure.builtin_creatures import ANVIL
from yunque.infrastructure.in_memory_creature_catalog import InMemoryCreatureCatalog
from yunque.infrastructure.monotonic_clock import MonotonicClock
from yunque.infrastructure.seeded_random import SeededRandom
from yunque.main import FONT_PATH, main
from yunque.presentation.app import App
from yunque.presentation.scenes.coming_soon_scene import ComingSoonScene
from yunque.presentation.scenes.error_scene import ErrorScene
from yunque.presentation.scenes.loading_scene import LoadingScene
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import PyxelScreen

MARKER = "secret-marker-7f3a"
TIMEOUT_SECONDS = 60
ERROR_MESSAGE = "Ha ocurrido un error. Pulsa Esc para salir."
ENGLISH_ERROR_MESSAGE = "Something went wrong. Press Esc to quit."


@dataclass
class FakePyxel:
    """What ``main`` asked Pyxel and ``App`` for, without opening anything."""

    events: list[str] = field(default_factory=list)
    init_calls: list[tuple[tuple[Any, ...], dict[str, Any]]] = field(default_factory=list)
    run_calls: int = 0
    first_scenes: list[Scene] = field(default_factory=list)
    error_scenes: list[object] = field(default_factory=list)


@pytest.fixture
def fake_pyxel(monkeypatch: pytest.MonkeyPatch) -> FakePyxel:
    """Replace ``pyxel.init`` and ``pyxel.run``, and record the first scene given to ``App``."""
    fake = FakePyxel()
    real_app_init = App.__init__

    def init(*args: Any, **kwargs: Any) -> None:
        fake.events.append("init")
        fake.init_calls.append((args, kwargs))

    def run(update: Callable[[], None], draw: Callable[[], None]) -> None:
        fake.events.append("run")
        fake.run_calls += 1

    def app_init(app: App, first_scene: Scene, *args: Any, **kwargs: Any) -> None:
        fake.first_scenes.append(first_scene)
        # ``error_scene`` is the fourth argument of ``App``, after the screen and the input.
        fake.error_scenes.append(kwargs.get("error_scene", args[2] if len(args) > 2 else None))
        real_app_init(app, first_scene, *args, **kwargs)

    monkeypatch.setattr(pyxel, "init", init)
    monkeypatch.setattr(pyxel, "run", run)
    monkeypatch.setattr(App, "__init__", app_init)
    return fake


@contextmanager
def restored_logging() -> Iterator[None]:
    """Undo whatever the code inside does to the root logger."""
    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level
    try:
        yield
    finally:
        root.handlers[:] = handlers
        root.setLevel(level)


def run_main() -> None:
    with restored_logging():
        main()


def drawn_texts(screen: RecordingScreen) -> list[str]:
    return [call[3] for call in screen.calls if call[0] == "text"]


def test_main_opens_a_window_titled_realmsmith(fake_pyxel: FakePyxel) -> None:
    """pantalla-de-carga R1.1: the window has the title, the size and the frame rate."""
    run_main()

    [(args, kwargs)] = fake_pyxel.init_calls
    assert args == (256, 192)
    assert kwargs["title"] == "Realmsmith"
    assert kwargs["fps"] == 30
    assert not kwargs.get("headless", False)


def test_escape_is_the_key_that_quits(fake_pyxel: FakePyxel) -> None:
    """pantalla-de-carga R4.4: Pyxel closes the game with Esc, on any scene."""
    run_main()

    [(_, kwargs)] = fake_pyxel.init_calls
    assert kwargs["quit_key"] == pyxel.KEY_ESCAPE


def test_main_runs_the_loading_screen_after_opening_the_window(fake_pyxel: FakePyxel) -> None:
    """pantalla-de-carga R1.1: the first scene is the loading screen, and the loop runs."""
    run_main()

    assert fake_pyxel.events == ["init", "run"]
    [scene] = fake_pyxel.first_scenes
    assert isinstance(scene, LoadingScene)


def test_the_loading_screen_is_wired_with_the_anvil_and_the_next_scene(
    fake_pyxel: FakePyxel, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R1.1: the wired screen shows the anvil and leads to the next scene."""
    now = [0.0]
    monkeypatch.setattr(MonotonicClock, "now", lambda self: now[0])
    run_main()
    [scene] = fake_pyxel.first_scenes
    screen = RecordingScreen()

    scene.update(InputState(confirm=False))
    scene.draw(screen)
    now[0] = 10.0
    following = scene.update(InputState(confirm=True))

    assert [call[3] for call in screen.calls if call[0] == "sprite"] == [ANVIL.sprite]
    assert "Realmsmith" in drawn_texts(screen)
    assert isinstance(following, ComingSoonScene)
    coming_soon = RecordingScreen()
    following.draw(coming_soon)
    assert drawn_texts(coming_soon) == ["Próximamente"]


@pytest.mark.parametrize(
    "broken", [InMemoryCreatureCatalog, SeededRandom, MonotonicClock, LoadingScene]
)
def test_a_failure_preparing_the_first_scene_shows_the_generic_error(
    broken: type,
    fake_pyxel: FakePyxel,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """pantalla-de-carga R7.1: generic message on screen, the detail only in the log."""

    def fail(*args: object, **kwargs: object) -> None:
        raise RuntimeError(MARKER)

    monkeypatch.setattr(broken, "__init__", fail)

    run_main()

    assert fake_pyxel.events == ["init", "run"]
    [scene] = fake_pyxel.first_scenes
    assert isinstance(scene, ErrorScene)
    screen = RecordingScreen()
    scene.draw(screen)
    assert drawn_texts(screen) == [ERROR_MESSAGE]
    assert fake_pyxel.error_scenes == [scene], "not the error scene given to the app"
    [record] = [record for record in caplog.records if record.levelno >= logging.ERROR]
    assert record.exc_info
    assert str(record.exc_info[1]) == MARKER


def test_a_failure_opening_the_window_is_not_hidden(
    fake_pyxel: FakePyxel, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R7.1: without a window there is nowhere to show the message."""

    def fail(*args: object, **kwargs: object) -> None:
        raise RuntimeError(MARKER)

    monkeypatch.setattr(pyxel, "init", fail)

    with pytest.raises(RuntimeError, match=MARKER):
        run_main()

    assert fake_pyxel.run_calls == 0


def test_python_m_yunque_calls_main(fake_pyxel: FakePyxel) -> None:
    """pantalla-de-carga R1.1: running the package as a module starts the game."""
    with restored_logging():
        runpy.run_module("yunque", run_name="__main__")

    assert fake_pyxel.events == ["init", "run"]


# Run before the game in a subprocess: Pyxel has no window and the loop is a single frame.
# Both are replaced before anything of ``yunque`` is imported.
_HEADLESS = """
import logging
import runpy

import pyxel

real_init = pyxel.init


def init(*args, **kwargs):
    real_init(*args, **{**kwargs, "headless": True})


def run(update, draw):
    update()
    draw()


pyxel.init = init
pyxel.run = run
"""


def run_headless(script: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-c", _HEADLESS + script],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=TIMEOUT_SECONDS,
        check=False,
    )


def test_python_m_yunque_paints_the_loading_screen_with_the_creature() -> None:
    """pantalla-de-carga R1.1: a real start reaches the screen, with the anvil painted."""
    result = run_headless(
        """
runpy.run_module("yunque", run_name="__main__")

from yunque.infrastructure.builtin_creatures import ANVIL
from yunque.presentation import layout

top = layout.CREATURE_BOTTOM_Y - 32
painted = [[pyxel.screen.pget(layout.WALK_LEFT + x, top + y) for x in range(32)] for y in range(32)]
expected = [
    [layout.BACKGROUND_COLOR if pixel == "." else int(pixel, 16) for pixel in row]
    for row in ANVIL.sprite.frames[0]
]
title = {pyxel.screen.pget(x, layout.TITLE_Y + y) for x in range(256) for y in range(6)}
assert painted == expected, "the anvil is not on the screen"
assert layout.TEXT_COLOR in title, "the game name is not on the screen"
print("PAINTED")
"""
    )

    assert result.returncode == 0, result.stderr
    assert "PAINTED" in result.stdout


def test_main_logs_to_standard_error_from_info_up() -> None:
    """pantalla-de-carga R7.1: the detail of a failure is written to the log on stderr."""
    result = run_headless(
        f"""
from yunque.infrastructure.in_memory_creature_catalog import InMemoryCreatureCatalog


def fail(*args, **kwargs):
    raise RuntimeError("{MARKER}")


InMemoryCreatureCatalog.__init__ = fail
runpy.run_module("yunque", run_name="__main__")
logging.getLogger("yunque.probe").info("info-probe")
logging.getLogger("yunque.probe").debug("debug-probe")
"""
    )

    assert result.returncode == 0, result.stderr
    assert "Traceback" in result.stderr
    assert f"RuntimeError: {MARKER}" in result.stderr
    assert "info-probe" in result.stderr
    assert "debug-probe" not in result.stderr
    assert MARKER not in result.stdout


def test_importing_main_opens_nothing_and_leaves_the_log_alone() -> None:
    """pantalla-de-carga R1.1: only running the game opens the window."""
    result = run_headless(
        """
calls = []
pyxel.init = pyxel.run = lambda *args, **kwargs: calls.append(args)

import yunque.__main__
import yunque.main

assert calls == [], "importing opened the game"
assert logging.getLogger().handlers == [], "importing configured the log"
assert logging.getLogger().level == logging.WARNING, "importing changed the log level"
"""
    )

    assert result.returncode == 0, result.stderr


def test_importing_the_entry_point_does_not_start_the_game(fake_pyxel: FakePyxel) -> None:
    """pantalla-de-carga R1.1: ``yunque.__main__`` only starts the game when it is run."""
    with restored_logging():
        runpy.run_module("yunque.__main__")

    assert fake_pyxel.events == []


def test_a_failure_building_the_use_case_shows_the_generic_error(
    fake_pyxel: FakePyxel, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R7.1: the whole preparation of the first scene is protected."""

    def fail(*args: object, **kwargs: object) -> None:
        raise RuntimeError(MARKER)

    monkeypatch.setattr(ChooseLoadingCreature, "__init__", fail)

    run_main()

    assert fake_pyxel.events == ["init", "run"]
    [scene] = fake_pyxel.first_scenes
    assert isinstance(scene, ErrorScene)


# The whole game with the real loop of Pyxel, headless: ``update`` and ``draw`` run
# together on each tick, the clock counts ticks, Enter is pressed on the ticks of
# ``PRESSED`` and the game is closed after ``LAST_TICK`` ticks.
_PLAY = """
import json

from yunque.infrastructure.monotonic_clock import MonotonicClock

PRESSED = {10, 45, 75, 80}
LAST_TICK = 90
tick = 0
texts, sprites = [], []
frames = []

# A power of two keeps the elapsed time exact: 2 seconds pass on tick 65.
MonotonicClock.now = lambda self: tick / 32

real_text, real_blt, real_run = pyxel.text, pyxel.blt, pyxel.run


def text(x, y, content, color, *font):
    texts.append(content)
    real_text(x, y, content, color, *font)


def blt(x, y, image, u, v, width, height, colkey):
    sprites.append([x, y, width])
    real_blt(x, y, image, u, v, width, height, colkey)


def play(update, draw):
    def step():
        global tick
        tick += 1
        pyxel.set_btn(pyxel.KEY_RETURN, tick in PRESSED)
        update()
        texts.clear()
        sprites.clear()
        draw()
        frames.append({"texts": list(texts), "sprites": list(sprites)})
        if tick == LAST_TICK:
            print(json.dumps(frames), flush=True)
            pyxel.quit()

    real_run(step, lambda: None)


pyxel.text, pyxel.blt, pyxel.run = text, blt, play
"""


def play_headless(setup: str = "") -> tuple[list[dict[str, Any]], str]:
    """Play the scripted game. Return what each tick painted and the standard error."""
    script = f"""
import pyxel

real_init = pyxel.init
pyxel.init = lambda *args, **kwargs: real_init(*args, **{{**kwargs, "headless": True}})
{_PLAY}
{setup}
import runpy

runpy.run_module("yunque", run_name="__main__")
"""
    result = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=TIMEOUT_SECONDS,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip(), result.stderr
    frames: list[dict[str, Any]] = json.loads(result.stdout.strip().splitlines()[-1])
    return frames, result.stderr


def test_the_whole_game_loads_and_goes_on_when_enter_is_pressed() -> None:
    """pantalla-de-carga R4.2: after the loading, Enter leads to the next scene.

    Also R4.3 (Enter is ignored while loading), R1.3, R4.1 and R5.1.
    """
    frames, log = play_headless()

    assert len(frames) == 90
    loading, ready, following = frames[:64], frames[64:74], frames[74:]
    assert all(frame["texts"] == ["Realmsmith", "Cargando criaturas"] for frame in loading)
    assert all(frame["texts"] == ["Realmsmith", "Pulsa Intro para continuar"] for frame in ready)
    assert all(frame == {"texts": ["Próximamente"], "sprites": []} for frame in following)
    positions = [frame["sprites"][0][0] for frame in frames[:74]]
    assert positions == list(range(24, 98))
    assert "Loading screen creature: " in log
    assert "Traceback" not in log


def test_an_unexpected_error_while_playing_shows_the_generic_error() -> None:
    """pantalla-de-carga R7.2: the real game survives, shows no detail and logs it."""
    frames, log = play_headless(
        f"""
from yunque.infrastructure.in_memory_creature_catalog import InMemoryCreatureCatalog


def fail(*args, **kwargs):
    raise RuntimeError("{MARKER}")


InMemoryCreatureCatalog.load = fail
"""
    )

    assert len(frames) == 90
    assert all(frame == {"texts": [ERROR_MESSAGE], "sprites": []} for frame in frames)
    assert log.count(f"RuntimeError: {MARKER}") == 1


def test_main_gives_the_screen_the_font_of_the_game(
    fake_pyxel: FakePyxel, monkeypatch: pytest.MonkeyPatch
) -> None:
    """textos-multiidioma R5.1: the composition root builds the screen with the game font."""
    paths: list[object] = []
    real_init = PyxelScreen.__init__

    def init(screen: PyxelScreen, font_path: Any = None) -> None:
        paths.append(font_path)
        real_init(screen, font_path)

    monkeypatch.setattr(PyxelScreen, "__init__", init)

    run_main()

    assert paths == [FONT_PATH]


def test_the_real_game_writes_every_text_with_the_game_font() -> None:
    """textos-multiidioma R5.1: what the player reads is painted with the loaded font."""
    frames, log = play_headless(
        """
import sys

recording_text = pyxel.text


def checking_text(x, y, content, color, *font):
    kind = "GAME-FONT" if font and font[0] is not None else "BUILT-IN-FONT"
    print(kind, file=sys.stderr)
    recording_text(x, y, content, color, *font)


pyxel.text = checking_text
"""
    )

    assert len(frames) == 90
    assert "GAME-FONT" in log
    assert "BUILT-IN-FONT" not in log


def test_the_real_game_goes_on_when_the_font_cannot_be_loaded() -> None:
    """textos-multiidioma R5.2: without the font, the game plays on and logs a warning."""
    frames, log = play_headless(
        """
from pathlib import Path

import yunque.main

yunque.main.FONT_PATH = Path("absent-game-font.ttf").resolve()
"""
    )

    assert len(frames) == 90
    assert frames[0]["texts"] == ["Realmsmith", "Cargando criaturas"]
    assert "WARNING" in log
    assert "absent-game-font.ttf" in log
    assert str(Path.cwd()) not in log
    assert "Traceback" not in log


def test_the_language_of_the_start_is_spanish() -> None:
    """textos-multiidioma R1.3: the active language fixed at the start is es-ES."""
    assert yunque.main.LANGUAGE == "es-ES"


@pytest.mark.parametrize("code", ["es-ES", "en-US"])
def test_the_window_has_the_same_title_in_every_language(
    code: str, fake_pyxel: FakePyxel, monkeypatch: pytest.MonkeyPatch
) -> None:
    """textos-multiidioma R1.4: the name of the game is not translated."""
    monkeypatch.setattr(yunque.main, "LANGUAGE", code)

    run_main()

    [(_, kwargs)] = fake_pyxel.init_calls
    assert kwargs["title"] == "Realmsmith"


def test_a_failure_preparing_the_first_scene_is_shown_in_the_active_language(
    fake_pyxel: FakePyxel, monkeypatch: pytest.MonkeyPatch
) -> None:
    """textos-multiidioma R1.2: also the error screen of the start is translated."""

    def fail(*args: object, **kwargs: object) -> None:
        raise RuntimeError(MARKER)

    monkeypatch.setattr(yunque.main, "LANGUAGE", "en-US")
    monkeypatch.setattr(InMemoryCreatureCatalog, "__init__", fail)

    run_main()

    [scene] = fake_pyxel.first_scenes
    screen = RecordingScreen()
    scene.draw(screen)
    assert drawn_texts(screen) == [ENGLISH_ERROR_MESSAGE]
    assert fake_pyxel.error_scenes == [scene]


def test_the_real_game_shows_every_screen_in_the_language_of_the_start() -> None:
    """textos-multiidioma R1.2: loading and coming soon screens follow ``LANGUAGE`` (R1.3)."""
    frames, log = play_headless('import yunque.main\n\nyunque.main.LANGUAGE = "en-US"')

    assert len(frames) == 90
    loading, ready, following = frames[:64], frames[64:74], frames[74:]
    assert all(frame["texts"] == ["Realmsmith", "Loading creatures"] for frame in loading)
    assert all(frame["texts"] == ["Realmsmith", "Press Enter to continue"] for frame in ready)
    assert all(frame == {"texts": ["Coming soon"], "sprites": []} for frame in following)
    assert "Traceback" not in log


def test_the_real_game_shows_the_error_in_the_language_of_the_start() -> None:
    """textos-multiidioma R1.2: an error while playing is told in the active language."""
    frames, log = play_headless(
        f"""
import yunque.main
from yunque.infrastructure.in_memory_creature_catalog import InMemoryCreatureCatalog


def fail(*args, **kwargs):
    raise RuntimeError("{MARKER}")


yunque.main.LANGUAGE = "en-US"
InMemoryCreatureCatalog.load = fail
"""
    )

    assert len(frames) == 90
    assert all(frame == {"texts": [ENGLISH_ERROR_MESSAGE], "sprites": []} for frame in frames)
    assert log.count(f"RuntimeError: {MARKER}") == 1
