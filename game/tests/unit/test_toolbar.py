"""Tests of the toolbar, drawn on a recording screen.

The fake font is 5 pixels wide per character and the drawings are 16x16. With the keys
shown and no labels, a button is 2 + 16 + 2 + 10 + 2 = 32 pixels wide. The rightmost one
ends at ``width - 2`` and each next one ends 2 pixels before the previous one starts.
"""

from collections import Counter
from dataclasses import replace
from typing import Any

import pytest
from recording_screen import RecordingScreen

from yunque.presentation.shared.input import FunctionKey, InputState
from yunque.presentation.shared.toolbar import Toolbar, ToolbarItem, ToolbarStyle
from yunque_core.pixel_sprite import PixelSprite

BACKGROUND = 1
TEXT = 7
HOVER = 5
FLASH = 10
MARKED = 11

# An odd difference with the icon, so that the vertical position shows the rounding.
STYLE = ToolbarStyle(
    width=200,
    height=21,
    text_y=8,
    background_color=BACKGROUND,
    text_color=TEXT,
    hover_color=HOVER,
    flash_color=FLASH,
    marked_color=MARKED,
)
ICON_Y = 2
STRIP = ("rect", 0, 0, 200, 21, BACKGROUND)


def make_icon(color: str, frames: int = 1) -> PixelSprite:
    """Build a 16x16 drawing of a single color, different for each color."""
    frame = (color * 16,) * 16
    return PixelSprite(16, 16, (frame,) * frames)


EXIT_ICON = make_icon("8")
HELP_ICON = make_icon("9")
ONLINE_ICON = make_icon("b", frames=2)
POINTER_ICON = make_icon("7")

# Rightmost first. Labels of different lengths: 20, 10 and 30 pixels wide.
EXIT = ToolbarItem("exit", EXIT_ICON, "Exit", FunctionKey.F4)
HELP = ToolbarItem("help", HELP_ICON, "Aa", FunctionKey.F3)
ONLINE = ToolbarItem("online", ONLINE_ICON, "Online", FunctionKey.F2, frame=1)


def make_toolbar(screen: RecordingScreen | None = None) -> Toolbar:
    """Build a toolbar with the three buttons, measuring texts with the fake font."""
    font = screen or RecordingScreen()
    return Toolbar((EXIT, HELP, ONLINE), STYLE, POINTER_ICON, font.text_width)


def drawn(toolbar: Toolbar) -> list[tuple[Any, ...]]:
    """Draw the toolbar on a new screen and return the recorded calls."""
    screen = RecordingScreen()
    toolbar.draw(screen)
    return screen.calls


def icon_at(x: int, item: ToolbarItem) -> tuple[Any, ...]:
    """Expected call that draws the icon of ``item`` at ``x``."""
    return ("sprite", x, ICON_Y, item.icon, item.frame, False)


def text_at(x: int, text: str) -> tuple[Any, ...]:
    """Expected call that draws ``text`` at ``x``."""
    return ("text", x, STYLE.text_y, text, TEXT)


def assert_bar(calls: list[tuple[Any, ...]], *expected: tuple[Any, ...]) -> None:
    """Check that the strip comes first and then exactly ``expected``, in any order."""
    assert calls[0] == STRIP
    assert Counter(calls[1:]) == Counter(expected)


def test_draws_the_strip_first_and_each_icon_with_its_key() -> None:
    """toolbar R1.3: each visible button shows its icon and, to the right, its key."""
    toolbar = make_toolbar()
    toolbar.show(["exit", "help", "online"])

    assert_bar(
        drawn(toolbar),
        icon_at(168, EXIT),
        text_at(186, "F4"),
        icon_at(134, HELP),
        text_at(152, "F3"),
        icon_at(100, ONLINE),
        text_at(118, "F2"),
    )


def test_draws_the_frame_of_each_item() -> None:
    """toolbar R1.3: the icon of a button is drawn with its own frame."""
    toolbar = make_toolbar()
    toolbar.show(["online"])

    assert ("sprite", 168, ICON_Y, ONLINE_ICON, 1, False) in drawn(toolbar)


def test_draws_each_icon_before_its_texts_from_left_to_right() -> None:
    """toolbar R1.3: within a button, the icon comes before the label and the key."""
    toolbar = make_toolbar()
    toolbar.show(["exit"], show_text=True)

    assert drawn(toolbar) == [
        STRIP,
        icon_at(146, EXIT),
        text_at(164, "Exit"),
        text_at(186, "F4"),
    ]


@pytest.mark.parametrize(
    ("visible", "expected"),
    [
        ([], []),
        (["exit"], [(168, EXIT)]),
        (["help"], [(168, HELP)]),
        (["online"], [(168, ONLINE)]),
        (["exit", "help"], [(168, EXIT), (134, HELP)]),
        (["exit", "online"], [(168, EXIT), (134, ONLINE)]),
        (["help", "online"], [(168, HELP), (134, ONLINE)]),
        (["exit", "help", "online"], [(168, EXIT), (134, HELP), (100, ONLINE)]),
    ],
)
def test_hidden_buttons_are_not_drawn_and_leave_no_gap(
    visible: list[str], expected: list[tuple[int, ToolbarItem]]
) -> None:
    """toolbar R2.1: a hidden button is neither drawn nor leaves its space."""
    toolbar = make_toolbar()
    toolbar.show(visible)

    calls = []
    for x, item in expected:
        calls += [icon_at(x, item), text_at(x + 18, item.key.value)]

    assert_bar(drawn(toolbar), *calls)


@pytest.mark.parametrize(
    "visible",
    [
        ["online", "help", "exit"],
        ["help", "online", "exit"],
        {"exit", "help", "online"},
    ],
)
def test_order_of_visible_does_not_change_the_positions(visible: list[str] | set[str]) -> None:
    """toolbar R2.1: the buttons keep their order, whatever the order of ``visible``."""
    toolbar = make_toolbar()
    toolbar.show(visible)

    assert_bar(
        drawn(toolbar),
        icon_at(168, EXIT),
        text_at(186, "F4"),
        icon_at(134, HELP),
        text_at(152, "F3"),
        icon_at(100, ONLINE),
        text_at(118, "F2"),
    )


def test_showing_again_recomputes_the_positions() -> None:
    """toolbar R2.1: a new ``show`` replaces what was visible and moves the buttons."""
    toolbar = make_toolbar()
    toolbar.show(["exit", "help", "online"], show_text=True)
    toolbar.show(["online"])

    assert_bar(drawn(toolbar), icon_at(168, ONLINE), text_at(186, "F2"))


def test_shows_the_label_between_the_icon_and_the_key() -> None:
    """toolbar R2.2: with labels, each button widens by its label and its margin."""
    toolbar = make_toolbar()
    toolbar.show(["exit", "help", "online"], show_text=True)

    # Widths: 54 (exit), 44 (help) and 64 (online).
    assert_bar(
        drawn(toolbar),
        icon_at(146, EXIT),
        text_at(164, "Exit"),
        text_at(186, "F4"),
        icon_at(100, HELP),
        text_at(118, "Aa"),
        text_at(130, "F3"),
        icon_at(34, ONLINE),
        text_at(52, "Online"),
        text_at(84, "F2"),
    )


def test_measures_the_texts_with_the_given_function() -> None:
    """toolbar R2.2: the positions come from ``text_width``, not from a fixed font."""
    toolbar = make_toolbar(RecordingScreen(char_width=7))
    toolbar.show(["exit"], show_text=True)

    # 2 + 16 + (2 + 28) + (2 + 14) + 2 = 66 pixels wide.
    assert_bar(drawn(toolbar), icon_at(134, EXIT), text_at(152, "Exit"), text_at(182, "F4"))


def test_without_shortcuts_the_keys_are_not_drawn_and_the_buttons_shrink() -> None:
    """toolbar R2.3: with shortcuts off, no key is drawn and each button is narrower."""
    toolbar = make_toolbar()
    toolbar.show(["exit", "help", "online"], show_shortcut=False)

    # Each button is 20 pixels wide.
    assert_bar(drawn(toolbar), icon_at(180, EXIT), icon_at(158, HELP), icon_at(136, ONLINE))


def test_without_shortcuts_the_labels_are_still_drawn() -> None:
    """toolbar R2.3: labels and shortcuts are configured independently."""
    toolbar = make_toolbar()
    toolbar.show(["exit", "help"], show_text=True, show_shortcut=False)

    # Widths: 42 (exit) and 32 (help).
    assert_bar(
        drawn(toolbar),
        icon_at(158, EXIT),
        text_at(176, "Exit"),
        icon_at(124, HELP),
        text_at(142, "Aa"),
    )


def test_before_the_first_show_only_the_strip_is_drawn() -> None:
    """toolbar R2.6: a new bar has no visible button and is drawn empty."""
    assert drawn(make_toolbar()) == [STRIP]


@pytest.mark.parametrize("show_text", [False, True])
def test_with_every_button_hidden_only_the_strip_is_drawn(show_text: bool) -> None:
    """toolbar R2.6: with every button hidden, the bar is shown empty."""
    toolbar = make_toolbar()
    toolbar.show(["exit", "help", "online"])
    toolbar.show([], show_text=show_text)

    assert drawn(toolbar) == [STRIP]


@pytest.mark.parametrize("visible", [["unknown"], ["help", "unknown"]])
def test_unknown_identifier_is_rejected_and_nothing_changes(visible: list[str]) -> None:
    """toolbar R2.1: an unknown identifier raises and keeps what was shown."""
    toolbar = make_toolbar()
    toolbar.show(["exit"])
    before = drawn(toolbar)

    with pytest.raises(ValueError):
        toolbar.show(visible, show_text=True, show_shortcut=False)

    assert drawn(toolbar) == before
    assert_bar(before, icon_at(168, EXIT), text_at(186, "F4"))


def test_each_icon_uses_its_own_size_for_its_width_and_height() -> None:
    """toolbar R1.3: with drawings of other sizes, nothing overlaps and each one is centred."""
    wide = PixelSprite(24, 16, (("a" * 24,) * 16,))
    items = (ToolbarItem("wide", wide, "Wide", FunctionKey.F4), HELP)
    toolbar = Toolbar(items, STYLE, POINTER_ICON, RecordingScreen().text_width)
    toolbar.show(["wide", "help"])

    # Widths: 2 + 24 + 2 + 10 + 2 = 40 (wide) and 32 (help).
    assert_bar(
        drawn(toolbar),
        ("sprite", 160, ICON_Y, wide, 0, False),
        text_at(186, "F4"),
        icon_at(126, HELP),
        text_at(144, "F3"),
    )


def test_a_repeated_identifier_in_visible_shows_the_button_once() -> None:
    """toolbar R2.1: ``visible`` chooses which buttons are seen, not how many times."""
    toolbar = make_toolbar()
    toolbar.show(["exit", "exit"])

    assert_bar(drawn(toolbar), icon_at(168, EXIT), text_at(186, "F4"))


def test_unknown_identifier_before_the_first_show_keeps_the_bar_empty() -> None:
    """toolbar R2.6: a rejected first ``show`` leaves the new bar empty."""
    toolbar = make_toolbar()

    with pytest.raises(ValueError):
        toolbar.show(["exit", "Exit"])

    assert drawn(toolbar) == [STRIP]


def test_the_icon_is_centred_with_its_own_height() -> None:
    """toolbar R1.3: a drawing taller than 16 is centred by its own height (regresión de F1)."""
    tall = PixelSprite(16, 24, (("a" * 16,) * 24,))
    item = ToolbarItem("tall", tall, "Tall", FunctionKey.F4)
    style = replace(STYLE, height=29)
    toolbar = Toolbar((item,), style, POINTER_ICON, RecordingScreen().text_width)
    toolbar.show(["tall"])

    # (29 - 24) // 2 = 2
    assert ("sprite", 168, 2, tall, 0, False) in drawn(toolbar)


# With the three buttons and their keys, the buttons cover these columns: exit 166..197,
# help 132..163 and online 98..129. Rows 0..20 belong to the bar.
EXIT_AREA = (166, 32)
HELP_AREA = (132, 32)
ONLINE_AREA = (98, 32)
AREAS = {"exit": EXIT_AREA, "help": HELP_AREA, "online": ONLINE_AREA}
ALL_BUTTONS = ["exit", "help", "online"]
KEYS = [("exit", FunctionKey.F4), ("help", FunctionKey.F3), ("online", FunctionKey.F2)]
EXIT_POINT = (180, 10)
HELP_POINT = (145, 10)


def shown_toolbar(visible: list[str] | None = None) -> Toolbar:
    """Build a toolbar that shows ``visible`` (every button by default) with its keys."""
    toolbar = make_toolbar()
    toolbar.show(ALL_BUTTONS if visible is None else visible)
    return toolbar


def frame_input(
    pointer: tuple[int, int] | None = None,
    click: bool = False,
    keys: tuple[FunctionKey, ...] = (),
    text: str = "",
) -> InputState:
    """Input of one frame with the given mouse and function keys."""
    return InputState(
        confirm=False, text=text, pointer=pointer, click=click, function_keys=frozenset(keys)
    )


def wait(toolbar: Toolbar, frames: int) -> None:
    """Advance ``frames`` frames with no input."""
    for _ in range(frames):
        toolbar.update(frame_input())


def background(button: str, color: int) -> tuple[Any, ...]:
    """Expected call that fills the whole rectangle of ``button`` with all buttons shown."""
    x, width = AREAS[button]
    return ("rect", x, 0, width, 21, color)


def highlights(toolbar: Toolbar) -> list[tuple[Any, ...]]:
    """Rectangles drawn over the strip: the backgrounds of hovered or flashing buttons."""
    calls = drawn(toolbar)
    assert calls[0] == STRIP
    return [call for call in calls[1:] if call[0] == "rect"]


def pointer_calls(toolbar: Toolbar) -> list[tuple[Any, ...]]:
    """Calls that draw the pointer."""
    return [call for call in drawn(toolbar) if call[0] == "sprite" and call[3] == POINTER_ICON]


def pointer_at(x: int, y: int) -> tuple[Any, ...]:
    """Expected call that draws the pointer at ``(x, y)``."""
    return ("sprite", x, y, POINTER_ICON, 0, False)


@pytest.mark.parametrize("point", [(0, 0), (10, 100), (180, 10), (164, 10), (199, 199)])
def test_draws_the_pointer_last_and_at_its_position(point: tuple[int, int]) -> None:
    """toolbar R3.1: the pointer is drawn at the mouse position, on top of everything."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=point))

    assert drawn(toolbar)[-1] == pointer_at(*point)
    assert pointer_calls(toolbar) == [pointer_at(*point)]


def test_draws_the_pointer_on_an_empty_bar() -> None:
    """toolbar R3.1: a bar with no visible button still shows the pointer."""
    toolbar = shown_toolbar([])
    toolbar.update(frame_input(pointer=(180, 10)))

    assert drawn(toolbar) == [STRIP, pointer_at(180, 10)]


def test_the_pointer_follows_the_last_update() -> None:
    """toolbar R3.1: the pointer is where the mouse was in the last frame."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=(10, 50)))
    toolbar.update(frame_input(pointer=(20, 60)))

    assert pointer_calls(toolbar) == [pointer_at(20, 60)]


def test_showing_again_keeps_the_pointer() -> None:
    """toolbar R3.1: a new ``show`` does not remove the pointer."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=(20, 60)))
    toolbar.show(["exit"])

    assert drawn(toolbar)[-1] == pointer_at(20, 60)


def test_before_the_first_update_there_is_no_pointer() -> None:
    """toolbar R3.2: with no mouse position read yet, no pointer or highlight is drawn."""
    toolbar = shown_toolbar()

    assert pointer_calls(toolbar) == []
    assert highlights(toolbar) == []


def test_outside_the_window_there_is_no_pointer_and_no_highlight() -> None:
    """toolbar R3.2: when the mouse leaves the window, pointer and highlight disappear."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=EXIT_POINT))
    toolbar.update(frame_input(pointer=None))

    assert pointer_calls(toolbar) == []
    assert highlights(toolbar) == []


@pytest.mark.parametrize(
    ("point", "button"),
    [
        ((166, 0), "exit"),
        ((197, 0), "exit"),
        ((166, 20), "exit"),
        ((197, 20), "exit"),
        ((132, 0), "help"),
        ((163, 20), "help"),
        ((98, 0), "online"),
        ((129, 20), "online"),
    ],
)
def test_highlights_only_the_button_under_the_pointer(point: tuple[int, int], button: str) -> None:
    """toolbar R3.3: up to its corners, only the button under the pointer is highlighted."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=point))

    assert highlights(toolbar) == [background(button, HOVER)]


@pytest.mark.parametrize(
    "point",
    [
        (198, 10),
        (199, 0),
        (197, 21),
        (166, 21),
        (165, 10),
        (164, 10),
        (131, 10),
        (130, 10),
        (97, 10),
        (10, 100),
    ],
)
def test_no_highlight_or_activation_outside_the_buttons(point: tuple[int, int]) -> None:
    """toolbar R3.5: a click on a gap, on the margin or off the bar activates nothing."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=point, click=True))

    assert highlights(toolbar) == []


def test_highlight_is_drawn_before_the_content_of_its_button() -> None:
    """toolbar R3.3: the background goes under the icon and the key of the button."""
    toolbar = shown_toolbar(["exit"])
    toolbar.update(frame_input(pointer=EXIT_POINT))

    assert drawn(toolbar) == [
        STRIP,
        background("exit", HOVER),
        icon_at(168, EXIT),
        text_at(186, "F4"),
        pointer_at(*EXIT_POINT),
    ]


def test_a_hidden_button_is_not_highlighted_nor_clicked() -> None:
    """toolbar R3.4: only visible buttons respond; the place of a hidden one is empty."""
    toolbar = shown_toolbar(["help"])
    # help has moved to the place of exit, and nothing is left where it was.
    toolbar.update(frame_input(pointer=HELP_POINT, click=True))

    assert highlights(toolbar) == []


@pytest.mark.parametrize(
    ("point", "button"),
    [
        ((166, 0), "exit"),
        ((197, 20), "exit"),
        (HELP_POINT, "help"),
        ((98, 20), "online"),
        ((129, 0), "online"),
    ],
)
def test_click_on_a_button_activates_it(point: tuple[int, int], button: str) -> None:
    """toolbar R3.4: a left click on a visible button activates it, and only it."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=point, click=True))

    assert highlights(toolbar) == [background(button, FLASH)]


def test_the_whole_width_of_a_labelled_button_can_be_clicked() -> None:
    """toolbar R3.4: the clickable rectangle includes the label and the margins."""
    toolbar = make_toolbar()
    toolbar.show(["exit"], show_text=True)
    toolbar.update(frame_input(pointer=(144, 0), click=True))

    # 2 + 16 + (2 + 20) + (2 + 10) + 2 = 54 pixels wide, ending at 198.
    assert highlights(toolbar) == [("rect", 144, 0, 54, 21, FLASH)]


def test_click_without_a_pointer_activates_nothing() -> None:
    """toolbar R3.5: with the mouse outside the window, a click activates nothing."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=EXIT_POINT))
    toolbar.update(frame_input(pointer=None, click=True))

    assert highlights(toolbar) == []


def test_pointing_without_clicking_activates_nothing() -> None:
    """toolbar R3.4: without a click, the button is highlighted but not activated."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=EXIT_POINT))

    assert highlights(toolbar) == [background("exit", HOVER)]


@pytest.mark.parametrize(("button", "key"), KEYS)
def test_function_key_activates_only_its_button(button: str, key: FunctionKey) -> None:
    """toolbar R4.1: the key of a visible button activates it."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(keys=(key,)))

    assert highlights(toolbar) == [background(button, FLASH)]


@pytest.mark.parametrize(("button", "key"), KEYS)
def test_function_key_works_while_the_player_types(button: str, key: FunctionKey) -> None:
    """toolbar R4.1: the key also activates on a frame with typed text."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(keys=(key,), text="abc"))

    assert highlights(toolbar) == [background(button, FLASH)]


def test_typed_text_does_not_activate_any_button() -> None:
    """toolbar R4.1: writing the name of a key in a field is not pressing it."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(text="F4"))

    assert highlights(toolbar) == []


def test_function_key_works_when_the_keys_are_not_shown() -> None:
    """toolbar R2.3: with shortcuts off, the keys still activate their buttons."""
    toolbar = make_toolbar()
    toolbar.show(["exit"], show_shortcut=False)
    toolbar.update(frame_input(keys=(FunctionKey.F4,)))

    # 2 + 16 + 2 = 20 pixels wide, ending at 198.
    assert highlights(toolbar) == [("rect", 178, 0, 20, 21, FLASH)]


@pytest.mark.parametrize(("button", "key"), KEYS)
def test_function_key_of_a_hidden_button_does_nothing(button: str, key: FunctionKey) -> None:
    """toolbar R4.2: the key of a hidden button activates nothing."""
    toolbar = shown_toolbar([other for other in ALL_BUTTONS if other != button])
    toolbar.update(frame_input(keys=(key,)))

    assert highlights(toolbar) == []


def test_function_keys_do_nothing_before_the_first_show() -> None:
    """toolbar R4.2: a new bar has no visible button for any key."""
    toolbar = make_toolbar()
    toolbar.update(frame_input(keys=tuple(FunctionKey)))
    toolbar.show(ALL_BUTTONS)

    assert highlights(toolbar) == []


def test_two_keys_at_once_leave_a_single_flash() -> None:
    """toolbar R5.4: with two keys in the same frame, only one button flashes."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(keys=(FunctionKey.F4, FunctionKey.F3)))

    assert highlights(toolbar) in (
        [background("exit", FLASH)],
        [background("help", FLASH)],
    )


def test_the_key_wins_over_a_click_in_the_same_frame() -> None:
    """toolbar R5.4: with a click and a key at once, only the button of the key flashes."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=HELP_POINT, click=True, keys=(FunctionKey.F4,)))

    assert Counter(highlights(toolbar)) == Counter(
        [background("exit", FLASH), background("help", HOVER)]
    )


@pytest.mark.parametrize(
    "activation",
    [
        frame_input(pointer=EXIT_POINT, click=True),
        frame_input(keys=(FunctionKey.F4,)),
    ],
    ids=["click", "key"],
)
def test_flash_lasts_fifteen_frames_however_activated(activation: InputState) -> None:
    """toolbar R5.1: half a second of flash, with the same look for click and key."""
    toolbar = shown_toolbar()
    toolbar.update(activation)

    for _ in range(14):
        assert highlights(toolbar) == [background("exit", FLASH)]
        toolbar.update(frame_input())
    # Frame 15 is the last one with the flash.
    assert highlights(toolbar) == [background("exit", FLASH)]
    toolbar.update(frame_input())

    assert highlights(toolbar) == []


def test_flash_wins_over_the_highlight_and_then_gives_it_back() -> None:
    """toolbar R5.1: a pointed button shows its flash and, when it ends, the highlight."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=EXIT_POINT, click=True))
    for _ in range(14):
        toolbar.update(frame_input(pointer=EXIT_POINT))
    assert highlights(toolbar) == [background("exit", FLASH)]

    toolbar.update(frame_input(pointer=EXIT_POINT))

    assert highlights(toolbar) == [background("exit", HOVER)]


def test_click_outside_does_not_restart_the_flash() -> None:
    """toolbar R3.5: a click off the buttons does not activate the flashing one again."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(keys=(FunctionKey.F4,)))
    wait(toolbar, 13)
    toolbar.update(frame_input(pointer=(10, 100), click=True))
    assert highlights(toolbar) == [background("exit", FLASH)]

    wait(toolbar, 1)

    assert highlights(toolbar) == []


def test_showing_again_removes_the_flash() -> None:
    """toolbar R5.1: the flash does not survive a new ``show``."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(keys=(FunctionKey.F4,)))
    toolbar.show(ALL_BUTTONS)

    assert highlights(toolbar) == []


@pytest.mark.parametrize("elapsed", [7, 14])
def test_activating_again_restarts_the_count(elapsed: int) -> None:
    """toolbar R5.3: a new activation during the flash counts half a second again."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=EXIT_POINT, click=True))
    wait(toolbar, elapsed)
    toolbar.update(frame_input(keys=(FunctionKey.F4,)))

    wait(toolbar, 14)
    assert highlights(toolbar) == [background("exit", FLASH)]
    wait(toolbar, 1)
    assert highlights(toolbar) == []


@pytest.mark.parametrize("elapsed", [7, 14])
def test_activating_another_button_replaces_the_flash(elapsed: int) -> None:
    """toolbar R5.4: only the last activated button flashes, for its own half second."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(keys=(FunctionKey.F4,)))
    wait(toolbar, elapsed)
    toolbar.update(frame_input(keys=(FunctionKey.F3,)))

    assert highlights(toolbar) == [background("help", FLASH)]
    wait(toolbar, 14)
    assert highlights(toolbar) == [background("help", FLASH)]
    wait(toolbar, 1)
    assert highlights(toolbar) == []


def test_the_key_of_a_hidden_button_does_not_cancel_a_click() -> None:
    """toolbar R4.2: a key that does nothing leaves the click of the same frame working."""
    toolbar = shown_toolbar(["exit"])
    toolbar.update(frame_input(pointer=EXIT_POINT, click=True, keys=(FunctionKey.F3,)))

    assert highlights(toolbar) == [background("exit", FLASH)]


def test_clicking_another_button_replaces_the_flash_and_hovers_none_besides() -> None:
    """toolbar R5.4: with the mouse too, only the last activated button flashes."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=EXIT_POINT, click=True))
    toolbar.update(frame_input(pointer=HELP_POINT, click=True))

    assert highlights(toolbar) == [background("help", FLASH)]


def test_the_flash_goes_on_with_the_mouse_outside_the_window() -> None:
    """toolbar R5.1: leaving the window removes the pointer, not the flash."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=EXIT_POINT, click=True))
    wait(toolbar, 14)

    assert highlights(toolbar) == [background("exit", FLASH)]
    assert pointer_calls(toolbar) == []


def test_drawing_does_not_consume_the_flash() -> None:
    """toolbar R5.1: the half second is counted in frames of ``update``, not in draws."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(keys=(FunctionKey.F4,)))
    for _ in range(40):
        drawn(toolbar)

    assert highlights(toolbar) == [background("exit", FLASH)]


def test_the_highlight_moves_with_the_pointer() -> None:
    """toolbar R3.3: only the button pointed at in the last frame is highlighted."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=EXIT_POINT))
    toolbar.update(frame_input(pointer=HELP_POINT))

    assert highlights(toolbar) == [background("help", HOVER)]


def border(x: int, width: int = 32) -> tuple[Any, ...]:
    """Expected call that draws the border of the marked button that starts at ``x``."""
    return ("rectb", x, 0, width, 21, MARKED)


def borders(toolbar: Toolbar) -> list[tuple[Any, ...]]:
    """Borders drawn by the toolbar."""
    return [call for call in drawn(toolbar) if call[0] == "rectb"]


def marked_toolbar(times: int, visible: list[str] | None = None) -> Toolbar:
    """Build a shown toolbar and call ``mark_next`` ``times`` times."""
    toolbar = shown_toolbar(visible)
    for _ in range(times):
        toolbar.mark_next()
    return toolbar


def test_mark_next_goes_from_right_to_left_and_starts_over_twice() -> None:
    """toolbar R4.3: exit, help, online, then no mark, and the same again."""
    toolbar = shown_toolbar()

    for _ in range(2):
        for button in ALL_BUTTONS:
            assert toolbar.mark_next() is True
            assert toolbar.has_marked is True
            assert borders(toolbar) == [border(AREAS[button][0])]
        assert toolbar.mark_next() is False
        assert toolbar.has_marked is False
        assert borders(toolbar) == []


@pytest.mark.parametrize(
    ("visible", "positions"),
    [
        (["help", "online"], [166, 132]),
        (["exit", "online"], [166, 132]),
        (["online"], [166]),
    ],
)
def test_mark_next_skips_hidden_buttons(visible: list[str], positions: list[int]) -> None:
    """toolbar R4.3: only visible buttons are marked, including a single one."""
    toolbar = shown_toolbar(visible)

    for x in positions:
        assert toolbar.mark_next() is True
        assert borders(toolbar) == [border(x)]
    assert toolbar.mark_next() is False
    assert borders(toolbar) == []
    assert toolbar.mark_next() is True
    assert borders(toolbar) == [border(positions[0])]


@pytest.mark.parametrize("shown", [False, True], ids=["before_show", "all_hidden"])
def test_mark_next_on_an_empty_bar_marks_nothing(shown: bool) -> None:
    """toolbar R4.3: without visible buttons there is nothing to mark."""
    toolbar = make_toolbar()
    if shown:
        toolbar.show([])

    assert toolbar.has_marked is False
    assert toolbar.mark_next() is False
    assert toolbar.mark_next() is False
    assert toolbar.has_marked is False
    assert borders(toolbar) == []


def test_there_is_no_mark_after_creating_or_showing_the_bar() -> None:
    """toolbar R4.3: a new bar, shown or not, has no marked button and no border."""
    assert make_toolbar().has_marked is False
    toolbar = shown_toolbar()

    assert toolbar.has_marked is False
    assert borders(toolbar) == []


def test_showing_again_removes_the_mark() -> None:
    """toolbar R4.3: after a new ``show`` the walk starts at the rightmost button."""
    toolbar = marked_toolbar(2)
    toolbar.show(ALL_BUTTONS)

    assert toolbar.has_marked is False
    assert borders(toolbar) == []
    assert toolbar.mark_next() is True
    assert borders(toolbar) == [border(166)]


def test_a_rejected_show_keeps_the_mark() -> None:
    """toolbar R4.3: a ``show`` with an unknown identifier does not move the mark."""
    toolbar = marked_toolbar(2)

    with pytest.raises(ValueError):
        toolbar.show(["exit", "unknown"])

    assert toolbar.has_marked is True
    assert borders(toolbar) == [border(132)]
    assert toolbar.mark_next() is True
    assert borders(toolbar) == [border(98)]


@pytest.mark.parametrize(
    ("show_text", "show_shortcut", "expected"),
    [
        (True, True, border(144, 54)),
        (False, False, border(178, 20)),
    ],
    ids=["labelled", "icon_only"],
)
def test_the_border_covers_the_whole_rectangle_of_the_button(
    show_text: bool, show_shortcut: bool, expected: tuple[Any, ...]
) -> None:
    """toolbar R4.5: the border has the rectangle that the mouse responds to."""
    toolbar = make_toolbar()
    toolbar.show(["exit"], show_text=show_text, show_shortcut=show_shortcut)
    toolbar.mark_next()

    assert borders(toolbar) == [expected]


def test_the_border_goes_before_the_content_of_its_button() -> None:
    """toolbar R4.5: only the marked button has a border, drawn under its icon."""
    toolbar = marked_toolbar(2, ["exit", "help"])

    assert drawn(toolbar) == [
        STRIP,
        icon_at(168, EXIT),
        text_at(186, "F4"),
        border(132),
        icon_at(134, HELP),
        text_at(152, "F3"),
    ]


@pytest.mark.parametrize(
    ("activation", "color"),
    [
        (frame_input(pointer=EXIT_POINT), HOVER),
        (frame_input(pointer=EXIT_POINT, click=True), FLASH),
    ],
    ids=["hover", "flash"],
)
def test_the_border_goes_between_the_background_and_the_icon(
    activation: InputState, color: int
) -> None:
    """toolbar R4.5: the border is drawn over the hover or flash background."""
    toolbar = marked_toolbar(1, ["exit"])
    toolbar.update(activation)

    assert drawn(toolbar) == [
        STRIP,
        background("exit", color),
        border(166),
        icon_at(168, EXIT),
        text_at(186, "F4"),
        pointer_at(*EXIT_POINT),
    ]


@pytest.mark.parametrize(
    "activation",
    [
        frame_input(pointer=HELP_POINT),
        frame_input(pointer=HELP_POINT, click=True),
        frame_input(keys=(FunctionKey.F2,)),
        frame_input(pointer=None),
    ],
    ids=["hover", "click", "key", "outside"],
)
def test_mouse_and_keys_do_not_move_the_mark(activation: InputState) -> None:
    """toolbar R4.5: ``update`` leaves the border on the marked button."""
    toolbar = marked_toolbar(1)
    toolbar.update(activation)

    assert toolbar.has_marked is True
    assert borders(toolbar) == [border(166)]


def test_mouse_and_keys_do_not_create_a_mark() -> None:
    """toolbar R4.5: activating by click or key does not mark the button."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(pointer=EXIT_POINT, click=True))
    toolbar.update(frame_input(keys=(FunctionKey.F3,)))

    assert toolbar.has_marked is False
    assert borders(toolbar) == []


@pytest.mark.parametrize(("times", "button"), [(1, "exit"), (2, "help"), (3, "online")])
def test_activate_marked_flashes_the_marked_button_and_keeps_it(times: int, button: str) -> None:
    """toolbar R4.6: the marked button flashes and stays marked."""
    toolbar = marked_toolbar(times)
    toolbar.activate_marked()

    assert highlights(toolbar) == [background(button, FLASH)]
    assert toolbar.has_marked is True
    assert borders(toolbar) == [border(AREAS[button][0])]


def test_the_flash_of_the_marked_button_lasts_fifteen_frames() -> None:
    """toolbar R4.6: it is the same flash as a click or a key, and the mark outlives it."""
    toolbar = marked_toolbar(1)
    toolbar.activate_marked()

    wait(toolbar, 14)
    assert highlights(toolbar) == [background("exit", FLASH)]
    wait(toolbar, 1)

    assert highlights(toolbar) == []
    assert borders(toolbar) == [border(166)]


@pytest.mark.parametrize(
    "marks",
    [0, 4],
    ids=["never_marked", "past_the_last"],
)
def test_activate_marked_without_a_mark_does_nothing(marks: int) -> None:
    """toolbar R4.6: with no marked button, nothing is activated."""
    toolbar = marked_toolbar(marks)
    toolbar.activate_marked()

    assert highlights(toolbar) == []
    assert toolbar.has_marked is False


def test_activate_marked_on_a_bar_not_shown_does_nothing() -> None:
    """toolbar R4.6: a new bar has nothing to activate."""
    toolbar = make_toolbar()
    toolbar.activate_marked()
    toolbar.show(ALL_BUTTONS)

    assert highlights(toolbar) == []
    assert toolbar.has_marked is False


def test_activating_the_marked_button_again_restarts_the_count() -> None:
    """toolbar R4.6: a second activation counts half a second again."""
    toolbar = marked_toolbar(1)
    toolbar.activate_marked()
    wait(toolbar, 14)
    toolbar.activate_marked()

    wait(toolbar, 14)
    assert highlights(toolbar) == [background("exit", FLASH)]
    wait(toolbar, 1)
    assert highlights(toolbar) == []


@pytest.mark.parametrize(
    ("activation", "expected"),
    [
        (
            frame_input(pointer=HELP_POINT, click=True),
            [background("exit", FLASH), background("help", HOVER)],
        ),
        (frame_input(keys=(FunctionKey.F3,)), [background("exit", FLASH)]),
    ],
    ids=["click", "key"],
)
def test_activate_marked_wins_over_the_update_of_the_same_frame(
    activation: InputState, expected: list[tuple[Any, ...]]
) -> None:
    """toolbar R4.6: called after ``update``, it wins over a click or a key."""
    toolbar = marked_toolbar(1)
    toolbar.update(activation)
    toolbar.activate_marked()

    assert Counter(highlights(toolbar)) == Counter(expected)


def test_activate_marked_without_a_mark_leaves_the_running_flash_alone() -> None:
    """toolbar R4.6: with no mark, the flash of another button is not restarted nor removed."""
    toolbar = shown_toolbar()
    toolbar.update(frame_input(keys=(FunctionKey.F3,)))
    wait(toolbar, 14)
    toolbar.activate_marked()
    assert highlights(toolbar) == [background("help", FLASH)]

    wait(toolbar, 1)

    assert highlights(toolbar) == []


def test_moving_the_mark_during_a_flash_does_not_move_the_flash() -> None:
    """toolbar R4.6: the flash stays on the activated button while Tab marks the next one."""
    toolbar = marked_toolbar(1)
    toolbar.activate_marked()
    toolbar.mark_next()

    assert highlights(toolbar) == [background("exit", FLASH)]
    assert borders(toolbar) == [border(132)]


def test_activating_another_marked_button_leaves_only_its_flash() -> None:
    """toolbar R5.4: by Intro too, only the last activated button flashes, for its own time."""
    toolbar = marked_toolbar(1)
    toolbar.activate_marked()
    wait(toolbar, 14)
    toolbar.mark_next()
    toolbar.activate_marked()

    wait(toolbar, 14)
    assert highlights(toolbar) == [background("help", FLASH)]
    wait(toolbar, 1)
    assert highlights(toolbar) == []


def test_clicking_the_marked_button_keeps_the_mark() -> None:
    """toolbar R3.6: a click on the marked button itself does not move or remove the mark."""
    toolbar = marked_toolbar(1)
    toolbar.update(frame_input(pointer=EXIT_POINT, click=True))

    assert toolbar.has_marked is True
    assert borders(toolbar) == [border(166)]
    assert toolbar.mark_next() is True
    assert borders(toolbar) == [border(132)]
