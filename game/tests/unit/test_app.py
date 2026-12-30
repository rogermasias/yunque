"""Tests of ``App``, with fake scenes, a recording screen and a fake input."""

import logging
from collections.abc import Callable

import pytest
import pyxel
from recording_screen import RecordingScreen

from yunque.application.choose_loading_creature import ChooseLoadingCreature
from yunque.application.creature_catalog import CatalogEntry
from yunque.presentation import layout, texts
from yunque.presentation.app import App
from yunque.presentation.scenes.coming_soon_scene import ComingSoonScene
from yunque.presentation.scenes.error_scene import ErrorScene
from yunque.presentation.scenes.loading_scene import LoadingScene
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import Screen
from yunque.presentation.shared.text_layout import centered_x
from yunque_core.creature import Creature
from yunque_core.pixel_sprite import PixelSprite

NO_INPUT = InputState(confirm=False)
CONFIRM = InputState(confirm=True)
MARKER = "MARKER-DETAIL C:/private/save.json"
PLACES = ["read_input", "update", "draw"]

Call = tuple[str | int, ...]


class FakeScene:
    """Scene that records its inputs, may switch and may fail."""

    def __init__(self, name: str = "first") -> None:
        self.name = name
        self.inputs: list[InputState] = []
        self.draw_count = 0
        self.following: Scene | None = None
        self.update_error: BaseException | None = None
        self.draw_error: BaseException | None = None

    def update(self, input_state: InputState) -> Scene | None:
        self.inputs.append(input_state)
        if self.update_error is not None:
            raise self.update_error
        return self.following

    def draw(self, screen: Screen) -> None:
        self.draw_count += 1
        screen.text(0, 0, self.name, 7)
        if self.draw_error is not None:
            raise self.draw_error


class FakeInput:
    """Source of input whose state and failure are set by the test."""

    def __init__(self) -> None:
        self.state = NO_INPUT
        self.error: BaseException | None = None

    def __call__(self) -> InputState:
        if self.error is not None:
            raise self.error
        return self.state


class BrokenScreen(RecordingScreen):
    """Screen on which no text can be written."""

    def text(self, x: int, y: int, text: str, color: int) -> None:
        raise RuntimeError("broken screen")


def error_screen() -> list[Call]:
    message = texts.UNEXPECTED_ERROR
    x = centered_x(RecordingScreen().text_width(message), layout.SCREEN_WIDTH)
    return [
        ("clear", layout.BACKGROUND_COLOR),
        ("text", x, layout.CENTER_Y, message, layout.TEXT_COLOR),
    ]


def shown(app: App, screen: RecordingScreen) -> list[Call]:
    screen.calls.clear()
    app.draw()
    return list(screen.calls)


def name_call(name: str) -> Call:
    return ("text", 0, 0, name, 7)


def fail_at(place: str, scene: FakeScene, source: FakeInput, error: BaseException) -> None:
    if place == "read_input":
        source.error = error
    elif place == "update":
        scene.update_error = error
    else:
        scene.draw_error = error


def run_step(app: App, place: str) -> None:
    step: Callable[[], None] = app.draw if place == "draw" else app.update
    step()


def test_creating_the_app_neither_updates_nor_draws() -> None:
    """pantalla-de-carga R4.2: the scenes only run when the loop asks for it."""
    scene, screen = FakeScene(), RecordingScreen()

    App(scene, screen, FakeInput())

    assert scene.inputs == []
    assert screen.calls == []


def test_passes_the_input_of_each_frame_to_the_scene() -> None:
    """pantalla-de-carga R4.2: the key that the player presses reaches the scene."""
    scene, source = FakeScene(), FakeInput()
    app = App(scene, RecordingScreen(), source)

    app.update()
    source.state = CONFIRM
    app.update()
    source.state = NO_INPUT
    app.update()

    assert scene.inputs == [NO_INPUT, CONFIRM, NO_INPUT]


def test_stays_on_the_scene_while_update_returns_none() -> None:
    """pantalla-de-carga R4.2: without a new scene, the same one keeps running."""
    scene, screen = FakeScene(), RecordingScreen()
    app = App(scene, screen, FakeInput())

    for _ in range(5):
        app.update()
        assert shown(app, screen) == [name_call("first")]

    assert len(scene.inputs) == 5


def test_switches_to_the_scene_that_update_returns() -> None:
    """pantalla-de-carga R4.2: the app passes to the next scene and stays on it."""
    first, second, screen = FakeScene(), FakeScene("second"), RecordingScreen()
    app = App(first, screen, FakeInput())
    app.update()
    first.following = second

    app.update()

    assert second.inputs == []
    assert shown(app, screen) == [name_call("second")]
    app.update()
    app.update()
    assert len(first.inputs) == 2
    assert len(second.inputs) == 2


@pytest.mark.parametrize("place", PLACES)
def test_an_error_shows_the_generic_message_without_its_detail(place: str) -> None:
    """pantalla-de-carga R7.2: neither the text of the exception nor the traceback."""
    scene, source, screen = FakeScene(), FakeInput(), RecordingScreen()
    app = App(scene, screen, source)
    fail_at(place, scene, source, RuntimeError(MARKER))

    run_step(app, place)
    source.error = None
    calls = shown(app, screen)

    assert calls == error_screen()
    written = " ".join(str(value) for call in calls for value in call)
    assert "MARKER" not in written
    assert "Traceback" not in written
    assert "RuntimeError" not in written


@pytest.mark.parametrize("place", PLACES)
def test_an_error_is_logged_with_its_detail(place: str, caplog: pytest.LogCaptureFixture) -> None:
    """pantalla-de-carga R7.2: the detail goes to the log, once, with the traceback."""
    scene, source = FakeScene(), FakeInput()
    app = App(scene, RecordingScreen(), source)
    error = RuntimeError(MARKER)
    fail_at(place, scene, source, error)

    run_step(app, place)

    assert len(caplog.records) == 1
    record = caplog.records[0]
    assert record.levelno == logging.ERROR
    assert isinstance(record.exc_info, tuple)
    assert record.exc_info[1] is error
    assert record.exc_info[2] is not None


def test_a_draw_error_shows_the_error_scene_on_the_same_frame() -> None:
    """pantalla-de-carga R7.2: a half drawn frame is covered by the generic message."""
    scene, screen = FakeScene(), RecordingScreen()
    scene.draw_error = ValueError(MARKER)
    app = App(scene, screen, FakeInput())

    app.draw()

    assert screen.calls == [name_call("first"), *error_screen()]


@pytest.mark.parametrize("place", PLACES)
def test_the_failed_scene_never_runs_again(place: str, caplog: pytest.LogCaptureFixture) -> None:
    """pantalla-de-carga R7.2: the error scene stays, also when the player confirms."""
    scene, source, screen = FakeScene(), FakeInput(), RecordingScreen()
    app = App(scene, screen, source)
    fail_at(place, scene, source, RuntimeError(MARKER))
    run_step(app, place)
    source.error = None
    source.state = CONFIRM
    updates, draws = len(scene.inputs), scene.draw_count

    for _ in range(3):
        app.update()
        assert shown(app, screen) == error_screen()

    assert len(scene.inputs) == updates
    assert scene.draw_count == draws
    assert len(caplog.records) == 1


def test_an_update_error_after_the_error_scene_is_not_caught(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """pantalla-de-carga R7.2: nothing better to show, and the log is not flooded."""
    source = FakeInput()
    source.error = RuntimeError("broken input")
    app = App(FakeScene(), RecordingScreen(), source)
    app.update()

    with pytest.raises(RuntimeError, match="broken input"):
        app.update()

    assert len(caplog.records) == 1


def test_a_failing_error_scene_is_not_caught(caplog: pytest.LogCaptureFixture) -> None:
    """pantalla-de-carga R7.2: if the generic message cannot be drawn, the error goes up."""
    app = App(FakeScene(), BrokenScreen(), FakeInput())

    with pytest.raises(RuntimeError, match="broken screen"):
        app.draw()
    with pytest.raises(RuntimeError, match="broken screen"):
        app.draw()

    assert len(caplog.records) == 1


@pytest.mark.parametrize("error_type", [KeyboardInterrupt, SystemExit])
@pytest.mark.parametrize("place", PLACES)
def test_the_requests_to_quit_are_not_caught(
    place: str, error_type: type[BaseException], caplog: pytest.LogCaptureFixture
) -> None:
    """pantalla-de-carga R7.2: quitting is not an unexpected error."""
    scene, source, screen = FakeScene(), FakeInput(), RecordingScreen()
    app = App(scene, screen, source)
    fail_at(place, scene, source, error_type())

    with pytest.raises(error_type):
        run_step(app, place)

    assert caplog.records == []
    assert error_screen()[1] not in screen.calls


def test_run_hands_update_and_draw_to_the_pyxel_loop(monkeypatch: pytest.MonkeyPatch) -> None:
    """pantalla-de-carga R4.2: the Pyxel loop drives the changes of scene."""
    loops: list[tuple[Callable[[], None], Callable[[], None]]] = []

    def fake_run(update: Callable[[], None], draw: Callable[[], None]) -> None:
        loops.append((update, draw))

    monkeypatch.setattr(pyxel, "run", fake_run)
    app = App(FakeScene(), RecordingScreen(), FakeInput())

    app.run()

    assert loops == [(app.update, app.draw)]


@pytest.mark.parametrize("place", ["update", "draw"])
def test_an_error_of_a_later_scene_is_also_protected(
    place: str, caplog: pytest.LogCaptureFixture
) -> None:
    """pantalla-de-carga R7.2: the protection does not end with the first scene."""
    first, second, screen = FakeScene(), FakeScene("second"), RecordingScreen()
    source = FakeInput()
    first.following = second
    app = App(first, screen, source)
    app.update()
    fail_at(place, second, source, RuntimeError(MARKER))

    run_step(app, place)

    assert shown(app, screen) == error_screen()
    assert len(caplog.records) == 1


@pytest.mark.parametrize("error_type", [AssertionError, MemoryError, RecursionError, OSError])
def test_any_kind_of_exception_shows_the_generic_message(
    error_type: type[Exception], caplog: pytest.LogCaptureFixture
) -> None:
    """pantalla-de-carga R7.2: any other unexpected error, whatever its type."""
    scene, screen = FakeScene(), RecordingScreen()
    scene.update_error = error_type(MARKER)
    app = App(scene, screen, FakeInput())

    app.update()

    assert shown(app, screen) == error_screen()
    assert len(caplog.records) == 1


def test_an_error_scene_given_as_first_scene_is_shown_and_logs_nothing(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """pantalla-de-carga R7.1: the composition root can start on the generic message."""
    source, screen = FakeInput(), RecordingScreen()
    source.state = CONFIRM
    app = App(ErrorScene(), screen, source)

    for _ in range(3):
        app.update()
        assert shown(app, screen) == error_screen()

    assert caplog.records == []


@pytest.mark.parametrize("message", [texts.COMING_SOON, texts.UNEXPECTED_ERROR])
def test_the_messages_of_the_new_scenes_fit_in_the_window(message: str) -> None:
    """pantalla-de-carga R7.2: the whole message is visible, with plain characters."""
    width = len(message) * pyxel.FONT_WIDTH
    x = centered_x(width, layout.SCREEN_WIDTH)

    assert x >= 0
    assert x + width <= layout.SCREEN_WIDTH
    assert message.isascii()


class FrozenClock:
    """Clock moved by hand."""

    def __init__(self) -> None:
        self.time = 0.0

    def now(self) -> float:
        return self.time


class OneCreatureSource:
    """Catalog with a single creature."""

    def load(self) -> list[CatalogEntry]:
        sprite = PixelSprite(width=32, height=32, frames=(("0" * 32,) * 32, ("7" * 32,) * 32))
        return [CatalogEntry(Creature("slime", "Slime"), sprite)]


class FirstIndex:
    def randrange(self, n: int) -> int:
        return 0


def loading_app(
    next_scene: Callable[[], Scene], screen: RecordingScreen, source: FakeInput
) -> tuple[App, FrozenClock]:
    clock = FrozenClock()
    fallback = OneCreatureSource().load()[0]
    choose_creature = ChooseLoadingCreature(OneCreatureSource(), FirstIndex(), fallback)
    return App(LoadingScene(choose_creature, clock, next_scene), screen, source), clock


def test_confirming_after_the_loading_passes_to_the_coming_soon_scene() -> None:
    """pantalla-de-carga R4.2: from the real loading scene to the real next scene."""
    screen, source = RecordingScreen(), FakeInput()
    app, clock = loading_app(ComingSoonScene, screen, source)
    app.update()
    clock.time = 2.0
    app.update()
    source.state = CONFIRM

    app.update()

    assert shown(app, screen)[1][3] == texts.COMING_SOON


def test_a_failing_factory_of_the_next_scene_shows_the_generic_message(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """pantalla-de-carga R7.2: also an error while building the next scene."""

    def broken_factory() -> Scene:
        raise RuntimeError(MARKER)

    screen, source = RecordingScreen(), FakeInput()
    app, clock = loading_app(broken_factory, screen, source)
    app.update()
    clock.time = 2.0
    source.state = CONFIRM

    app.update()

    assert shown(app, screen) == error_screen()
    assert len(caplog.records) == 1
