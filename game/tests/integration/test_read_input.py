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
    """pantalla-de-carga R4.2: Enter and Space confirm."""
    pyxel.set_btn(key, True)

    assert read_input() == InputState(confirm=True)


@pytest.mark.parametrize("key", OTHER_KEYS, ids=["a", "up", "backspace", "tab"])
def test_other_keys_do_not_confirm(key: int) -> None:
    """pantalla-de-carga R4.2: only Enter and Space confirm."""
    pyxel.set_btn(key, True)

    assert read_input() == InputState(confirm=False)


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
