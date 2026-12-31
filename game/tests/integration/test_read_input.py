"""Tests of ``read_input``, with keys simulated on a headless Pyxel."""

from collections.abc import Iterator

import pytest
import pyxel

from yunque.presentation.shared.input import InputState, read_input

pytestmark = pytest.mark.usefixtures("headless_pyxel")

CONFIRM_KEYS = [pyxel.KEY_RETURN, pyxel.KEY_KP_ENTER, pyxel.KEY_SPACE]
OTHER_KEYS = [pyxel.KEY_A, pyxel.KEY_UP, pyxel.KEY_BACKSPACE, pyxel.KEY_TAB]


def release_all() -> None:
    """Release every key used here and move to a clean frame."""
    for key in CONFIRM_KEYS + OTHER_KEYS:
        pyxel.set_btn(key, False)
    pyxel.flip()


@pytest.fixture(autouse=True)
def released_keys() -> Iterator[None]:
    """Keep the keyboard state of one test from reaching another."""
    release_all()
    yield
    release_all()


def test_no_key_does_not_confirm() -> None:
    """pantalla-de-carga R4.2: without a key press there is no confirmation."""
    assert read_input() == InputState(confirm=False)


@pytest.mark.parametrize("key", CONFIRM_KEYS, ids=["enter", "keypad_enter", "space"])
def test_pressing_a_confirm_key_confirms(key: int) -> None:
    """pantalla-de-carga R4.2: Enter and Space confirm.

    inicio-de-sesion R2.5: Enter also sends the form, and Space does not.
    """
    pyxel.set_btn(key, True)

    assert read_input() == InputState(confirm=True, submit=key != pyxel.KEY_SPACE)


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        (pyxel.KEY_A, InputState(confirm=False)),
        (pyxel.KEY_UP, InputState(confirm=False)),
        (pyxel.KEY_BACKSPACE, InputState(confirm=False, erase=True)),
        (pyxel.KEY_TAB, InputState(confirm=False, next_field=True)),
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
        assert read_input() == InputState(confirm=False)
        pyxel.flip()


def test_pressing_again_after_releasing_confirms_again() -> None:
    """pantalla-de-carga R4.2: each new press is a new confirmation."""
    pyxel.set_btn(pyxel.KEY_SPACE, True)
    pyxel.flip()
    pyxel.set_btn(pyxel.KEY_SPACE, False)
    pyxel.flip()

    pyxel.set_btn(pyxel.KEY_SPACE, True)

    assert read_input() == InputState(confirm=True)


def test_releasing_a_confirm_key_does_not_confirm() -> None:
    """pantalla-de-carga R4.2: the confirmation comes from the press, not the release."""
    pyxel.set_btn(pyxel.KEY_RETURN, True)
    pyxel.flip()
    pyxel.set_btn(pyxel.KEY_RETURN, False)

    assert read_input() == InputState(confirm=False)


def test_a_new_confirm_key_confirms_while_another_is_held() -> None:
    """pantalla-de-carga R4.2: pressing Space confirms even if Enter is still held."""
    pyxel.set_btn(pyxel.KEY_RETURN, True)
    pyxel.flip()

    pyxel.set_btn(pyxel.KEY_SPACE, True)

    assert read_input() == InputState(confirm=True)


@pytest.mark.parametrize(
    "typed",
    ["a", " ", "@", "áéíóúü", "ñÑ", "ana@correo.es"],
    ids=["letter", "space", "at", "accents", "enye", "several"],
)
def test_the_typed_text_is_delivered(typed: str) -> None:
    """inicio-de-sesion R2.2: what the player types on a frame is read as it is."""
    pyxel.set_input_text(typed)

    assert read_input() == InputState(confirm=False, text=typed)


def test_the_typed_text_is_delivered_only_on_its_frame() -> None:
    """inicio-de-sesion R2.2: a character is added once, not on every later frame."""
    pyxel.set_input_text("a")
    assert read_input() == InputState(confirm=False, text="a")

    pyxel.flip()

    assert read_input() == InputState(confirm=False)


def test_the_typed_text_is_not_part_of_the_representation() -> None:
    """inicio-de-sesion R5.3: what is typed, maybe a password, is not written in logs."""
    pyxel.set_input_text("marker-9f3k")

    state = read_input()

    assert "marker-9f3k" not in repr(state)
    assert "marker-9f3k" not in str(state)


@pytest.mark.parametrize(
    ("key", "pressed"),
    [
        (pyxel.KEY_TAB, InputState(confirm=False, next_field=True)),
        (pyxel.KEY_RETURN, InputState(confirm=True, submit=True)),
        (pyxel.KEY_KP_ENTER, InputState(confirm=True, submit=True)),
    ],
    ids=["tab", "enter", "keypad_enter"],
)
def test_holding_tab_or_enter_does_not_repeat(key: int, pressed: InputState) -> None:
    """inicio-de-sesion R2.3 and inicio-de-sesion R2.5: one press changes field or sends once."""
    pyxel.set_btn(key, True)
    assert read_input() == pressed

    for _ in range(90):
        pyxel.flip()
        assert read_input() == InputState(confirm=False)


def test_holding_backspace_keeps_erasing() -> None:
    """inicio-de-sesion R2.4: after half a second, a held Backspace erases every 2 frames."""
    pyxel.set_btn(pyxel.KEY_BACKSPACE, True)
    erasing_frames = []

    for frame in range(40):
        state = read_input()
        assert state == InputState(confirm=False, erase=state.erase)
        if state.erase:
            erasing_frames.append(frame)
        pyxel.flip()

    assert erasing_frames == [0, *range(15, 40, 2)]


def test_releasing_backspace_stops_erasing() -> None:
    """inicio-de-sesion R2.4: the erasing lasts only while the key is held."""
    pyxel.set_btn(pyxel.KEY_BACKSPACE, True)
    assert read_input() == InputState(confirm=False, erase=True)
    for _ in range(15):
        pyxel.flip()

    pyxel.set_btn(pyxel.KEY_BACKSPACE, False)

    for _ in range(10):
        assert read_input() == InputState(confirm=False)
        pyxel.flip()
