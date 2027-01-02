"""Tests of ``read_input``, with keys simulated on a headless Pyxel."""

from collections.abc import Iterator

import pytest
import pyxel

from yunque.presentation.shared.input import FunctionKey, InputState, read_input

pytestmark = pytest.mark.usefixtures("headless_pyxel")

CONFIRM_KEYS = [pyxel.KEY_RETURN, pyxel.KEY_KP_ENTER, pyxel.KEY_SPACE]
OTHER_KEYS = [pyxel.KEY_A, pyxel.KEY_UP, pyxel.KEY_BACKSPACE, pyxel.KEY_TAB]
FUNCTION_KEYS = [pyxel.KEY_F1, pyxel.KEY_F2, pyxel.KEY_F3, pyxel.KEY_F4, pyxel.KEY_F5]
MOUSE_BUTTONS = [
    pyxel.MOUSE_BUTTON_LEFT,
    pyxel.MOUSE_BUTTON_RIGHT,
    pyxel.MOUSE_BUTTON_MIDDLE,
]
# Where the mouse of a headless Pyxel is while nobody moves it.
NO_WINDOW_POINTER = (0, 0)


def release_all() -> None:
    """Release every key and button used here and move to a clean frame.

    The mouse goes back to the corner too, because it is global state of Pyxel.
    """
    for key in CONFIRM_KEYS + OTHER_KEYS + FUNCTION_KEYS + MOUSE_BUTTONS:
        pyxel.set_btn(key, False)
    pyxel.set_mouse_pos(*NO_WINDOW_POINTER)
    pyxel.flip()


@pytest.fixture(autouse=True)
def released_keys() -> Iterator[None]:
    """Keep the keyboard state of one test from reaching another."""
    release_all()
    yield
    release_all()


def test_no_key_does_not_confirm() -> None:
    """pantalla-de-carga R4.2: without a key press there is no confirmation."""
    assert read_input() == InputState(confirm=False, pointer=NO_WINDOW_POINTER)


@pytest.mark.parametrize("key", CONFIRM_KEYS, ids=["enter", "keypad_enter", "space"])
def test_pressing_a_confirm_key_confirms(key: int) -> None:
    """pantalla-de-carga R4.2: Enter and Space confirm.

    inicio-de-sesion R2.5: Enter also sends the form, and Space does not.
    """
    pyxel.set_btn(key, True)

    assert read_input() == InputState(
        confirm=True, submit=key != pyxel.KEY_SPACE, pointer=NO_WINDOW_POINTER
    )


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        (pyxel.KEY_A, InputState(confirm=False, pointer=NO_WINDOW_POINTER)),
        (pyxel.KEY_UP, InputState(confirm=False, pointer=NO_WINDOW_POINTER)),
        (pyxel.KEY_BACKSPACE, InputState(confirm=False, erase=True, pointer=NO_WINDOW_POINTER)),
        (pyxel.KEY_TAB, InputState(confirm=False, next_field=True, pointer=NO_WINDOW_POINTER)),
    ],
    ids=["a", "up", "backspace", "tab"],
)
def test_other_keys_do_not_confirm(key: int, expected: InputState) -> None:
    """pantalla-de-carga R4.2: only Enter and Space confirm.

    inicio-de-sesion R2.3 and inicio-de-sesion R2.4: Tab asks for the next field and
    Backspace erases.
    """
    pyxel.set_btn(key, True)

    assert read_input() == expected


@pytest.mark.parametrize("key", CONFIRM_KEYS, ids=["enter", "keypad_enter", "space"])
def test_holding_a_confirm_key_does_not_repeat(key: int) -> None:
    """pantalla-de-carga R4.2: one press confirms once, even if the key is held."""
    pyxel.set_btn(key, True)
    pyxel.flip()

    for _ in range(90):
        assert read_input() == InputState(confirm=False, pointer=NO_WINDOW_POINTER)
        pyxel.flip()


def test_pressing_again_after_releasing_confirms_again() -> None:
    """pantalla-de-carga R4.2: each new press is a new confirmation."""
    pyxel.set_btn(pyxel.KEY_SPACE, True)
    pyxel.flip()
    pyxel.set_btn(pyxel.KEY_SPACE, False)
    pyxel.flip()

    pyxel.set_btn(pyxel.KEY_SPACE, True)

    assert read_input() == InputState(confirm=True, pointer=NO_WINDOW_POINTER)


def test_releasing_a_confirm_key_does_not_confirm() -> None:
    """pantalla-de-carga R4.2: the confirmation comes from the press, not the release."""
    pyxel.set_btn(pyxel.KEY_RETURN, True)
    pyxel.flip()
    pyxel.set_btn(pyxel.KEY_RETURN, False)

    assert read_input() == InputState(confirm=False, pointer=NO_WINDOW_POINTER)


def test_a_new_confirm_key_confirms_while_another_is_held() -> None:
    """pantalla-de-carga R4.2: pressing Space confirms even if Enter is still held."""
    pyxel.set_btn(pyxel.KEY_RETURN, True)
    pyxel.flip()

    pyxel.set_btn(pyxel.KEY_SPACE, True)

    assert read_input() == InputState(confirm=True, pointer=NO_WINDOW_POINTER)


@pytest.mark.parametrize(
    "typed",
    ["a", " ", "@", "áéíóúü", "ñÑ", "ana@correo.es"],
    ids=["letter", "space", "at", "accents", "enye", "several"],
)
def test_the_typed_text_is_delivered(typed: str) -> None:
    """inicio-de-sesion R2.2: what the player types on a frame is read as it is."""
    pyxel.set_input_text(typed)

    assert read_input() == InputState(confirm=False, text=typed, pointer=NO_WINDOW_POINTER)


def test_the_typed_text_is_delivered_only_on_its_frame() -> None:
    """inicio-de-sesion R2.2: a character is added once, not on every later frame."""
    pyxel.set_input_text("a")
    assert read_input() == InputState(confirm=False, text="a", pointer=NO_WINDOW_POINTER)

    pyxel.flip()

    assert read_input() == InputState(confirm=False, pointer=NO_WINDOW_POINTER)


def test_the_typed_text_is_not_part_of_the_representation() -> None:
    """inicio-de-sesion R5.3: what is typed, maybe a password, is not written in logs."""
    pyxel.set_input_text("marker-9f3k")

    state = read_input()

    assert "marker-9f3k" not in repr(state)
    assert "marker-9f3k" not in str(state)


@pytest.mark.parametrize(
    ("key", "pressed"),
    [
        (pyxel.KEY_TAB, InputState(confirm=False, next_field=True, pointer=NO_WINDOW_POINTER)),
        (pyxel.KEY_RETURN, InputState(confirm=True, submit=True, pointer=NO_WINDOW_POINTER)),
        (pyxel.KEY_KP_ENTER, InputState(confirm=True, submit=True, pointer=NO_WINDOW_POINTER)),
    ],
    ids=["tab", "enter", "keypad_enter"],
)
def test_holding_tab_or_enter_does_not_repeat(key: int, pressed: InputState) -> None:
    """inicio-de-sesion R2.3 and inicio-de-sesion R2.5: one press changes field or sends once."""
    pyxel.set_btn(key, True)
    assert read_input() == pressed

    for _ in range(90):
        pyxel.flip()
        assert read_input() == InputState(confirm=False, pointer=NO_WINDOW_POINTER)


def test_holding_backspace_keeps_erasing() -> None:
    """inicio-de-sesion R2.4: after half a second, a held Backspace erases every 2 frames."""
    pyxel.set_btn(pyxel.KEY_BACKSPACE, True)
    erasing_frames = []

    for frame in range(40):
        state = read_input()
        assert state == InputState(confirm=False, erase=state.erase, pointer=NO_WINDOW_POINTER)
        if state.erase:
            erasing_frames.append(frame)
        pyxel.flip()

    assert erasing_frames == [0, *range(15, 40, 2)]


def test_releasing_backspace_stops_erasing() -> None:
    """inicio-de-sesion R2.4: the erasing lasts only while the key is held."""
    pyxel.set_btn(pyxel.KEY_BACKSPACE, True)
    assert read_input() == InputState(confirm=False, erase=True, pointer=NO_WINDOW_POINTER)
    for _ in range(15):
        pyxel.flip()

    pyxel.set_btn(pyxel.KEY_BACKSPACE, False)

    for _ in range(10):
        assert read_input() == InputState(confirm=False, pointer=NO_WINDOW_POINTER)
        pyxel.flip()


@pytest.mark.parametrize(
    "position",
    [(10, 20), (32, 32), (0, 0), (63, 0), (0, 63), (63, 63)],
    ids=["inside", "centre", "top_left", "top_right", "bottom_left", "bottom_right"],
)
def test_the_pointer_is_read_inside_the_window(position: tuple[int, int]) -> None:
    """toolbar R3.2: inside the window, up to its corners, the position is read."""
    pyxel.set_mouse_pos(*position)

    assert read_input().pointer == position


@pytest.mark.parametrize(
    "position",
    [(-1, 10), (10, -1), (64, 10), (10, 64), (-1, -1), (64, 64), (10_000, -10_000)],
    ids=["left", "above", "right", "below", "before_origin", "past_end", "far_away"],
)
def test_there_is_no_pointer_outside_the_window(position: tuple[int, int]) -> None:
    """toolbar R3.2: outside the window there is no pointer."""
    pyxel.set_mouse_pos(*position)

    assert read_input().pointer is None


def test_the_pointer_comes_back_with_the_mouse() -> None:
    """toolbar R3.2: the pointer is read again once the mouse returns to the window."""
    pyxel.set_mouse_pos(-1, 5)
    assert read_input().pointer is None
    pyxel.flip()

    pyxel.set_mouse_pos(5, 5)

    assert read_input().pointer == (5, 5)


def test_a_left_click_is_read_on_the_frame_it_happens() -> None:
    """toolbar R5.5: a press of the left button is one click, and nothing else."""
    pyxel.set_mouse_pos(12, 34)
    pyxel.set_btn(pyxel.MOUSE_BUTTON_LEFT, True)

    assert read_input() == InputState(confirm=False, pointer=(12, 34), click=True)


def test_releasing_the_left_button_is_not_a_click() -> None:
    """toolbar R5.5: the click comes from the press, not the release."""
    pyxel.set_btn(pyxel.MOUSE_BUTTON_LEFT, True)
    pyxel.flip()

    pyxel.set_btn(pyxel.MOUSE_BUTTON_LEFT, False)

    assert read_input().click is False


@pytest.mark.parametrize(
    "button",
    [pyxel.MOUSE_BUTTON_RIGHT, pyxel.MOUSE_BUTTON_MIDDLE],
    ids=["right", "middle"],
)
def test_other_mouse_buttons_are_not_a_click(button: int) -> None:
    """toolbar R5.5: only the left button clicks."""
    pyxel.set_btn(button, True)

    assert read_input() == InputState(confirm=False, pointer=NO_WINDOW_POINTER)


def test_holding_the_left_button_clicks_only_once() -> None:
    """toolbar R5.5: a held mouse button counts once."""
    pyxel.set_btn(pyxel.MOUSE_BUTTON_LEFT, True)
    assert read_input().click is True

    for _ in range(90):
        pyxel.flip()
        assert read_input().click is False


def test_clicking_again_after_releasing_clicks_again() -> None:
    """toolbar R5.5: each new press is a new click."""
    pyxel.set_btn(pyxel.MOUSE_BUTTON_LEFT, True)
    pyxel.flip()
    pyxel.set_btn(pyxel.MOUSE_BUTTON_LEFT, False)
    pyxel.flip()

    pyxel.set_btn(pyxel.MOUSE_BUTTON_LEFT, True)

    assert read_input().click is True


SHORTCUTS = [
    (pyxel.KEY_F2, FunctionKey.F2),
    (pyxel.KEY_F3, FunctionKey.F3),
    (pyxel.KEY_F4, FunctionKey.F4),
]
SHORTCUT_IDS = ["f2", "f3", "f4"]


@pytest.mark.parametrize(("key", "function_key"), SHORTCUTS, ids=SHORTCUT_IDS)
def test_a_function_key_is_read_on_the_frame_it_is_pressed(
    key: int, function_key: FunctionKey
) -> None:
    """toolbar R5.5: F2, F3 and F4 arrive, without typing text or confirming anything."""
    pyxel.set_btn(key, True)

    assert read_input() == InputState(
        confirm=False,
        pointer=NO_WINDOW_POINTER,
        function_keys=frozenset({function_key}),
    )


@pytest.mark.parametrize(("key", "function_key"), SHORTCUTS, ids=SHORTCUT_IDS)
def test_holding_a_function_key_counts_only_once(key: int, function_key: FunctionKey) -> None:
    """toolbar R5.5: a held shortcut counts once."""
    pyxel.set_btn(key, True)
    assert read_input().function_keys == {function_key}

    for _ in range(90):
        pyxel.flip()
        assert read_input().function_keys == frozenset()


@pytest.mark.parametrize(("key", "function_key"), SHORTCUTS, ids=SHORTCUT_IDS)
def test_pressing_a_function_key_again_counts_again(key: int, function_key: FunctionKey) -> None:
    """toolbar R5.5: each new press of a shortcut counts."""
    pyxel.set_btn(key, True)
    pyxel.flip()
    pyxel.set_btn(key, False)
    assert read_input().function_keys == frozenset()
    pyxel.flip()

    pyxel.set_btn(key, True)

    assert read_input().function_keys == {function_key}


def test_two_function_keys_at_once_both_arrive() -> None:
    """toolbar R5.5: each shortcut pressed on a frame is counted, once."""
    pyxel.set_btn(pyxel.KEY_F2, True)
    pyxel.set_btn(pyxel.KEY_F4, True)

    assert read_input().function_keys == {FunctionKey.F2, FunctionKey.F4}


@pytest.mark.parametrize("key", [pyxel.KEY_F1, pyxel.KEY_F5], ids=["f1", "f5"])
def test_other_function_keys_are_ignored(key: int) -> None:
    """toolbar R5.5: only the shortcuts of the game are counted."""
    pyxel.set_btn(key, True)

    assert read_input() == InputState(confirm=False, pointer=NO_WINDOW_POINTER)


@pytest.mark.parametrize("position", [(-1, 10), (64, 64)], ids=["left", "past_end"])
def test_a_click_outside_the_window_has_no_pointer(position: tuple[int, int]) -> None:
    """toolbar R3.2: a click read outside the window points at nothing."""
    pyxel.set_mouse_pos(*position)
    pyxel.set_btn(pyxel.MOUSE_BUTTON_LEFT, True)

    assert read_input() == InputState(confirm=False, click=True)


def test_moving_the_mouse_with_the_button_held_does_not_click_again() -> None:
    """toolbar R5.5: dragging a held button is still the same click."""
    pyxel.set_btn(pyxel.MOUSE_BUTTON_LEFT, True)
    assert read_input().click is True

    for x in range(1, 30):
        pyxel.flip()
        pyxel.set_mouse_pos(x, x)
        state = read_input()
        assert state.click is False
        assert state.pointer == (x, x)


def test_a_held_function_key_is_not_counted_again_when_another_is_pressed() -> None:
    """toolbar R5.5: only the newly pressed shortcut counts while another is held."""
    pyxel.set_btn(pyxel.KEY_F2, True)
    pyxel.flip()

    pyxel.set_btn(pyxel.KEY_F3, True)

    assert read_input().function_keys == {FunctionKey.F3}


def test_a_press_and_release_within_one_frame_is_not_lost() -> None:
    """toolbar R3.4 and toolbar R4.1: a very quick click or shortcut still arrives."""
    for key in (pyxel.MOUSE_BUTTON_LEFT, pyxel.KEY_F3):
        pyxel.set_btn(key, True)
        pyxel.set_btn(key, False)

    state = read_input()

    assert state.click is True
    assert state.function_keys == {FunctionKey.F3}


def test_a_shortcut_arrives_while_the_player_is_typing() -> None:
    """toolbar R4.1: a shortcut is read on the same frame as typed text."""
    pyxel.set_input_text("a")
    pyxel.set_btn(pyxel.KEY_F4, True)

    assert read_input() == InputState(
        confirm=False,
        text="a",
        pointer=NO_WINDOW_POINTER,
        function_keys=frozenset({FunctionKey.F4}),
    )
