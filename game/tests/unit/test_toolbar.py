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

from yunque.presentation.shared.input import FunctionKey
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
