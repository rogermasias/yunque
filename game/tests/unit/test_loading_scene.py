"""Tests of ``LoadingScene``, with fakes of the ports and a recording screen."""

from collections.abc import Callable, Sequence
from typing import Any

import pytest
from recording_screen import RecordingScreen
from translators import game_translator

from yunque.application.choose_loading_creature import ChooseLoadingCreature
from yunque.application.creature_catalog import (
    CatalogEntry,
    CatalogUnavailableError,
)
from yunque.application.shared.loading import LoadingStep
from yunque.application.translator import TextId, Translation, Translator
from yunque.infrastructure.builtin_translations import LANGUAGES, SPANISH
from yunque.presentation import layout, texts
from yunque.presentation.scenes.loading_scene import LoadingScene
from yunque.presentation.shared.input import InputState
from yunque.presentation.shared.progress_bar import filled_width
from yunque.presentation.shared.scene import Scene
from yunque.presentation.shared.screen import Screen
from yunque.presentation.shared.text_layout import centered_x
from yunque_core.creature import Creature
from yunque_core.pixel_sprite import PixelSprite

NO_INPUT = InputState(confirm=False)
CONFIRM = InputState(confirm=True)
EXTRA_STEP = "Paso extra"
OTHER_STEP = "Otro paso"
LOADING_CREATURES = "Cargando criaturas"
PRESS_TO_CONTINUE = "Pulsa Intro para continuar"

Call = tuple[Any, ...]


def build_entry(
    creature_id: str = "green-slime",
    width: int = 16,
    height: int = 16,
    frame_count: int = 2,
) -> CatalogEntry:
    frames = tuple((color * width,) * height for color in "37"[:frame_count])
    sprite = PixelSprite(width=width, height=height, frames=frames)
    return CatalogEntry(creature=Creature(creature_id=creature_id, name="Baba"), sprite=sprite)


FALLBACK = build_entry("default-imp", width=24, height=32)


class FakeCatalogSource:
    """In-memory fake of the CreatureCatalogSource port that counts its loads."""

    def __init__(self, entries: Sequence[CatalogEntry], available: bool = True) -> None:
        self._entries = entries
        self._available = available
        self.load_count = 0

    def load(self) -> Sequence[CatalogEntry]:
        self.load_count += 1
        if not self._available:
            raise CatalogUnavailableError("no entries")
        return self._entries


class FirstRandomSource:
    """Fake of the RandomSource port that always chooses the first entry."""

    def randrange(self, n: int) -> int:
        return 0


class FakeClock:
    """Clock whose instant is set by the test."""

    def __init__(self) -> None:
        self.instant = 100.0

    def now(self) -> float:
        return self.instant


class FakeScene:
    """Scene that follows the loading; it does nothing."""

    def update(self, input_state: InputState) -> Scene | None:
        return None

    def draw(self, screen: Screen) -> None:
        return None


class Harness:
    """A ``LoadingScene`` together with the fakes it was built with."""

    def __init__(
        self,
        entry: CatalogEntry | None = None,
        *,
        available: bool = True,
        min_duration: float | None = 0.0,
        extra_steps: Sequence[LoadingStep] = (),
        translator: Translator | None = None,
    ) -> None:
        translator = translator or game_translator()
        self.source = FakeCatalogSource((entry or build_entry(),), available)
        self.clock = FakeClock()
        self.following = FakeScene()
        self.next_scene_calls = 0
        choose_creature = ChooseLoadingCreature(self.source, FirstRandomSource(), FALLBACK)
        if min_duration is None:
            self.scene = LoadingScene(choose_creature, self.clock, self._next_scene, translator)
        else:
            self.scene = LoadingScene(
                choose_creature,
                self.clock,
                self._next_scene,
                translator,
                min_duration,
                extra_steps,
            )

    def _next_scene(self) -> Scene:
        self.next_scene_calls += 1
        return self.following

    def update(self, times: int = 1) -> None:
        for _ in range(times):
            assert self.scene.update(NO_INPUT) is None

    def draw(self) -> list[Call]:
        screen = RecordingScreen()
        self.scene.draw(screen)
        return screen.calls


def steps(log: list[str], *names: str) -> list[LoadingStep]:
    def recorder(name: str) -> Callable[[], None]:
        return lambda: log.append(name)

    return [LoadingStep(name, recorder(name)) for name in names]


def title_call() -> Call:
    x = centered_x(RecordingScreen().text_width(texts.GAME_NAME), layout.SCREEN_WIDTH)
    return ("text", x, layout.TITLE_Y, texts.GAME_NAME, layout.TEXT_COLOR)


def message_call(message: str) -> Call:
    x = centered_x(RecordingScreen().text_width(message), layout.SCREEN_WIDTH)
    return ("text", x, layout.MESSAGE_Y, message, layout.TEXT_COLOR)


def bar_calls(percent: int) -> list[Call]:
    calls: list[Call] = [
        (
            "rectb",
            layout.BAR_X,
            layout.BAR_Y,
            layout.BAR_WIDTH,
            layout.BAR_HEIGHT,
            layout.BAR_BORDER_COLOR,
        )
    ]
    fill = filled_width(layout.BAR_WIDTH - 2, percent)
    if fill > 0:
        calls.append(
            (
                "rect",
                layout.BAR_X + 1,
                layout.BAR_Y + 1,
                fill,
                layout.BAR_HEIGHT - 2,
                layout.BAR_FILL_COLOR,
            )
        )
    return calls


def sprite_call(entry: CatalogEntry, x: int, frame: int = 0, *, facing_left: bool = False) -> Call:
    y = layout.CREATURE_BOTTOM_Y - entry.sprite.height
    return ("sprite", x, y, entry.sprite, frame, facing_left)


def sprites(calls: list[Call]) -> list[Call]:
    return [call for call in calls if call[0] == "sprite"]


def only_sprite(harness: Harness) -> Call:
    drawn = sprites(harness.draw())
    assert len(drawn) == 1
    return drawn[0]


def messages(calls: list[Call]) -> list[str]:
    return [call[3] for call in calls if call[0] == "text" and call[2] == layout.MESSAGE_Y]


def test_creating_the_scene_runs_no_loading_step() -> None:
    """pantalla-de-carga R1.3: no step runs before the screen is updated."""
    log: list[str] = []

    harness = Harness(extra_steps=steps(log, EXTRA_STEP))

    assert harness.source.load_count == 0
    assert log == []
    assert harness.next_scene_calls == 0


def test_draws_name_bar_and_step_before_the_first_update() -> None:
    """pantalla-de-carga R1.2: the name and an empty bar are shown from the start."""
    harness = Harness(min_duration=2.0)

    assert harness.draw() == [
        ("clear", layout.BACKGROUND_COLOR),
        title_call(),
        *bar_calls(0),
        message_call(LOADING_CREATURES),
    ]


@pytest.mark.parametrize(
    ("elapsed", "percent"), [(0.0, 0), (0.5, 25), (1.0, 50), (2.0, 100), (9.0, 100)]
)
def test_the_bar_shows_the_progress_of_the_loading(elapsed: float, percent: int) -> None:
    """pantalla-de-carga R1.2: the bar is filled with the progress of the loading."""
    harness = Harness(min_duration=2.0)
    harness.update()
    harness.clock.instant += elapsed
    harness.update()

    calls = harness.draw()

    assert title_call() in calls
    assert [call for call in calls if call[0] in ("rectb", "rect")] == bar_calls(percent)


def test_draws_in_order_clear_name_creature_bar_and_message() -> None:
    """pantalla-de-carga R1.2: name and bar are drawn over the cleared screen."""
    entry = build_entry()
    harness = Harness(entry, extra_steps=steps([], EXTRA_STEP))
    harness.update()

    assert harness.draw() == [
        ("clear", layout.BACKGROUND_COLOR),
        title_call(),
        sprite_call(entry, layout.WALK_LEFT),
        *bar_calls(50),
        message_call(EXTRA_STEP),
    ]


def test_shows_the_name_of_each_step_in_turn() -> None:
    """pantalla-de-carga R1.3: the message is the name of the current step."""
    log: list[str] = []
    harness = Harness(extra_steps=steps(log, EXTRA_STEP, OTHER_STEP))
    assert messages(harness.draw()) == [LOADING_CREATURES]

    harness.update()
    assert messages(harness.draw()) == [EXTRA_STEP]
    assert harness.source.load_count == 1
    assert log == []

    harness.update()
    assert messages(harness.draw()) == [OTHER_STEP]
    assert log == [EXTRA_STEP]

    harness.update()
    assert messages(harness.draw()) == [PRESS_TO_CONTINUE]
    assert log == [EXTRA_STEP, OTHER_STEP]
    assert harness.source.load_count == 1


def test_keeps_the_step_name_while_the_minimum_duration_has_not_passed() -> None:
    """pantalla-de-carga R1.3: with the steps done but no time, the loading is not over."""
    harness = Harness(min_duration=2.0)
    harness.update(3)

    assert messages(harness.draw()) == [LOADING_CREATURES]


@pytest.mark.parametrize("side", [16, 64])
def test_draws_the_chosen_creature_standing_on_the_walking_line(side: int) -> None:
    """pantalla-de-carga R1.4: once chosen, the creature is shown in the walking area."""
    entry = build_entry(width=side, height=side)
    harness = Harness(entry, min_duration=2.0)
    assert sprites(harness.draw()) == []

    harness.update()

    assert only_sprite(harness) == sprite_call(entry, layout.WALK_LEFT)


def test_places_a_creature_by_its_height_not_by_its_width() -> None:
    """pantalla-de-carga R1.4: the creature stands on the line whatever its shape."""
    entry = build_entry(width=64, height=24)
    harness = Harness(entry)
    harness.update()

    assert only_sprite(harness) == sprite_call(entry, layout.WALK_LEFT)


def test_draws_the_default_creature_when_the_catalog_is_unavailable() -> None:
    """pantalla-de-carga R1.4: the default creature is the chosen one without a catalog."""
    harness = Harness(available=False)
    harness.update()

    assert only_sprite(harness) == sprite_call(FALLBACK, layout.WALK_LEFT)


def test_shows_the_prompt_instead_of_the_step_name_when_loaded() -> None:
    """pantalla-de-carga R4.1: once loaded, the prompt replaces the step name."""
    harness = Harness(min_duration=2.0)
    harness.update()
    harness.clock.instant += 2.0
    harness.update()

    calls = harness.draw()

    assert messages(calls) == [PRESS_TO_CONTINUE]
    assert message_call(PRESS_TO_CONTINUE) in calls
    assert message_call(LOADING_CREATURES) not in calls


def test_confirm_after_loading_goes_to_the_next_scene() -> None:
    """pantalla-de-carga R4.2: confirming with the loading over leaves the screen."""
    harness = Harness()
    harness.update(3)
    assert harness.next_scene_calls == 0

    result = harness.scene.update(CONFIRM)

    assert result is harness.following
    assert harness.next_scene_calls == 1


def test_confirm_on_the_frame_that_ends_the_loading_is_accepted() -> None:
    """pantalla-de-carga R4.2: the loading is already over when the key is checked."""
    harness = Harness(min_duration=2.0)
    harness.update()
    harness.clock.instant += 2.0

    assert harness.scene.update(CONFIRM) is harness.following


def test_stays_on_the_screen_while_the_player_does_not_confirm() -> None:
    """pantalla-de-carga R4.2: without the key nothing changes, however long it takes."""
    harness = Harness()

    harness.update(100)

    assert harness.next_scene_calls == 0


def test_confirm_with_pending_steps_is_ignored() -> None:
    """pantalla-de-carga R4.3: the key does nothing while a step is pending."""
    harness = Harness(extra_steps=steps([], EXTRA_STEP, OTHER_STEP))

    assert harness.scene.update(CONFIRM) is None
    assert harness.scene.update(CONFIRM) is None
    assert harness.next_scene_calls == 0


def test_confirm_before_the_minimum_duration_is_ignored() -> None:
    """pantalla-de-carga R4.3: the steps done are not enough to leave the screen."""
    harness = Harness(min_duration=2.0)
    harness.update()
    harness.clock.instant += 1.999

    assert harness.scene.update(CONFIRM) is None
    assert harness.next_scene_calls == 0


def test_an_ignored_confirm_is_not_remembered() -> None:
    """pantalla-de-carga R4.3: an early key press does not count when the loading ends."""
    harness = Harness(min_duration=2.0)
    assert harness.scene.update(CONFIRM) is None

    harness.clock.instant += 2.0
    harness.update()

    assert harness.next_scene_calls == 0


def test_the_default_minimum_duration_is_two_seconds() -> None:
    """pantalla-de-carga R4.3: by default the key is ignored during the first two seconds."""
    harness = Harness(min_duration=None)
    harness.update()
    harness.clock.instant += 1.999
    assert harness.scene.update(CONFIRM) is None

    harness.clock.instant = 102.0  # the clock of the harness starts at 100.0

    assert harness.scene.update(CONFIRM) is harness.following


def test_the_creature_advances_one_step_on_each_update() -> None:
    """pantalla-de-carga R5.1: the walk starts at the left edge and moves at constant speed."""
    entry = build_entry(frame_count=1)
    harness = Harness(entry, min_duration=2.0)

    for updates_after_choice in range(5):
        harness.update()
        x = layout.WALK_LEFT + updates_after_choice * layout.WALK_SPEED
        assert only_sprite(harness) == sprite_call(entry, x)


def test_drawing_does_not_move_the_creature() -> None:
    """pantalla-de-carga R5.1: the walk advances with the updates, not with the drawing."""
    harness = Harness()
    harness.update(2)

    assert harness.draw() == harness.draw()


def test_the_creature_keeps_walking_after_the_loading_is_over() -> None:
    """pantalla-de-carga R5.1: the walk does not stop while the screen is shown."""
    entry = build_entry(frame_count=1)
    harness = Harness(entry)
    harness.update(11)

    assert messages(harness.draw()) == [PRESS_TO_CONTINUE]
    assert only_sprite(harness) == sprite_call(entry, layout.WALK_LEFT + 10 * layout.WALK_SPEED)


def test_a_wide_creature_never_leaves_the_walking_area() -> None:
    """pantalla-de-carga R5.1: the whole creature stays between the edges of the area."""
    harness = Harness(build_entry(width=64, height=64))
    positions = []
    for _ in range(700):
        harness.update()
        positions.append(int(only_sprite(harness)[1]))

    assert min(positions) == layout.WALK_LEFT
    assert max(positions) == layout.WALK_RIGHT - 64


def test_the_creature_is_flipped_when_it_turns_around() -> None:
    """pantalla-de-carga R5.2: it looks left from the right edge and right from the left one."""
    entry = build_entry(width=64, height=64, frame_count=1)
    right = layout.WALK_RIGHT - 64
    travel = (right - layout.WALK_LEFT) // layout.WALK_SPEED
    harness = Harness(entry)

    harness.update(travel)
    assert only_sprite(harness) == sprite_call(entry, right - layout.WALK_SPEED)

    harness.update()
    assert only_sprite(harness) == sprite_call(entry, right, facing_left=True)

    harness.update()
    assert only_sprite(harness) == sprite_call(entry, right - layout.WALK_SPEED, facing_left=True)

    harness.update(travel - 1)
    assert only_sprite(harness) == sprite_call(entry, layout.WALK_LEFT)


def test_the_creature_alternates_its_two_frames() -> None:
    """pantalla-de-carga R5.3: each frame lasts the same number of updates."""
    entry = build_entry(width=64, height=64, frame_count=2)
    harness = Harness(entry)

    for updates_after_choice in range(layout.TICKS_PER_FRAME * 5):
        harness.update()
        x = layout.WALK_LEFT + updates_after_choice * layout.WALK_SPEED
        frame = (updates_after_choice // layout.TICKS_PER_FRAME) % 2
        assert only_sprite(harness) == sprite_call(entry, x, frame)


def test_a_single_frame_creature_always_shows_it() -> None:
    """pantalla-de-carga R5.4: with one frame, the painted frame never changes."""
    entry = build_entry(frame_count=1)
    harness = Harness(entry)
    frames = set()
    for _ in range(layout.TICKS_PER_FRAME * 4):
        harness.update()
        frames.add(only_sprite(harness)[4])

    assert frames == {0}


def test_the_player_reads_the_name_and_the_prompt_of_the_spec() -> None:
    """pantalla-de-carga R4.1: the literal prompt replaces the step; R1.2: the game name."""
    harness = Harness()
    harness.update()

    written = [call[3] for call in harness.draw() if call[0] == "text"]

    assert written == ["Realmsmith", "Pulsa Intro para continuar"]


def test_a_left_facing_creature_alternates_its_own_two_frames() -> None:
    """pantalla-de-carga R5.2: flipping keeps the frame alternation (R5.3)."""
    harness = Harness(build_entry(width=64, height=64, frame_count=2))
    painted = set()
    for _ in range(400):
        harness.update()
        *_, frame, flipped = only_sprite(harness)
        if flipped:
            painted.add(frame)

    assert painted == {0, 1}


def test_the_largest_creature_does_not_cover_the_name_or_the_bar() -> None:
    """pantalla-de-carga R1.4: the biggest creature is shown between the name and the bar."""
    font_height = 6
    harness = Harness(build_entry(width=64, height=64))
    for _ in range(400):
        harness.update()
        _, x, y, *_ = only_sprite(harness)

        assert 0 <= int(x) <= layout.SCREEN_WIDTH - 64
        assert int(y) >= layout.TITLE_Y + font_height
        assert int(y) + 64 <= layout.BAR_Y


def test_a_failing_step_is_not_swallowed_and_does_not_leave_the_screen() -> None:
    """pantalla-de-carga R7.2: an unexpected error reaches whoever runs the scene."""

    def fail() -> None:
        raise RuntimeError("broken step")

    harness = Harness(extra_steps=(LoadingStep(EXTRA_STEP, fail),))
    harness.update()

    with pytest.raises(RuntimeError, match="broken step"):
        harness.scene.update(CONFIRM)

    assert harness.next_scene_calls == 0
    assert messages(harness.draw()) == [EXTRA_STEP]


@pytest.mark.parametrize(("width", "height"), [(64, 16), (16, 64)], ids=["wide", "tall"])
def test_the_walk_uses_the_width_and_the_floor_uses_the_height(width: int, height: int) -> None:
    """pantalla-de-carga R1.4: a drawing that is not square stays in the walking area (R5.1)."""
    harness = Harness(build_entry(width=width, height=height))
    positions, floors = [], set()
    for _ in range(700):
        harness.update()
        _, x, y, *_ = only_sprite(harness)
        positions.append(int(x))
        floors.add(int(y) + height)

    assert (min(positions), max(positions)) == (layout.WALK_LEFT, layout.WALK_RIGHT - width)
    assert floors == {layout.CREATURE_BOTTOM_Y}


@pytest.mark.parametrize(
    ("code", "step", "prompt"),
    [
        ("es-ES", "Cargando criaturas", "Pulsa Intro para continuar"),
        ("en-US", "Loading creatures", "Press Enter to continue"),
    ],
)
def test_shows_its_step_and_prompt_in_the_active_language(
    code: str, step: str, prompt: str
) -> None:
    """textos-multiidioma R1.2: step and prompt are translated; R1.4: the name is not."""
    harness = Harness(translator=game_translator(code))
    title_x = centered_x(RecordingScreen().text_width("Realmsmith"), layout.SCREEN_WIDTH)
    title = ("text", title_x, layout.TITLE_Y, "Realmsmith", layout.TEXT_COLOR)

    loading = harness.draw()
    harness.update()
    loaded = harness.draw()

    assert title in loading
    assert title in loaded
    assert message_call(step) in loading
    assert messages(loading) == [step]
    assert message_call(prompt) in loaded
    assert messages(loaded) == [prompt]


def test_asks_the_translator_for_the_step_and_the_prompt() -> None:
    """textos-multiidioma R1.1: the texts come from the translator, not from the scene."""
    translator = Translator(
        LANGUAGES,
        [
            Translation(SPANISH, TextId.LOADING_CREATURES, "Otro paso de carga"),
            Translation(SPANISH, TextId.PRESS_TO_CONTINUE, "Otro aviso"),
        ],
        "es-ES",
    )
    harness = Harness(translator=translator)

    assert messages(harness.draw()) == ["Otro paso de carga"]
    harness.update()
    assert messages(harness.draw()) == ["Otro aviso"]
