"""Tests of ``Walker``, the side-to-side walk of a figure."""

import pytest

from yunque.presentation.shared.walker import Walker


def make_walker(
    left: int = 10,
    right: int = 30,
    speed: int = 5,
    frame_count: int = 2,
    ticks_per_frame: int = 8,
) -> Walker:
    """Build a walker with overridable defaults."""
    return Walker(
        left=left,
        right=right,
        speed=speed,
        frame_count=frame_count,
        ticks_per_frame=ticks_per_frame,
    )


def walk(walker: Walker, updates: int) -> list[tuple[int, bool]]:
    """Update ``updates`` times and record position and facing after each one."""
    trace: list[tuple[int, bool]] = []
    for _ in range(updates):
        walker.update()
        trace.append((walker.x, walker.facing_left))
    return trace


def test_starts_on_the_left_facing_right_on_the_first_frame() -> None:
    """pantalla-de-carga R5.1: the walk starts at the left end of the area."""
    walker = make_walker()

    assert (walker.x, walker.facing_left, walker.frame) == (10, False, 0)


def test_advances_speed_pixels_on_each_update() -> None:
    """pantalla-de-carga R5.1: the creature moves at constant speed."""
    walker = make_walker(left=10, right=100, speed=3)

    positions = [x for x, _ in walk(walker, 5)]

    assert positions == [13, 16, 19, 22, 25]


@pytest.mark.parametrize(
    ("left", "right", "speed"),
    [
        (0, 20, 1),
        (0, 20, 5),
        (10, 30, 7),
        (0, 5, 50),
        (7, 8, 3),
        (-20, -3, 4),
    ],
)
def test_never_leaves_the_walking_area(left: int, right: int, speed: int) -> None:
    """pantalla-de-carga R5.1: the creature never leaves the walking area."""
    walker = make_walker(left=left, right=right, speed=speed)

    positions = [x for x, _ in walk(walker, 500)]

    assert all(left <= x <= right for x in positions)
    assert left in positions
    assert right in positions


def test_speed_is_constant_between_the_ends() -> None:
    """pantalla-de-carga R5.1: away from the ends every step is ``speed`` pixels."""
    walker = make_walker(left=0, right=23, speed=5)

    previous = walker.x
    for _ in range(200):
        walker.update()
        if walker.x not in (0, 23):
            assert abs(walker.x - previous) == 5
        previous = walker.x


def test_turns_around_on_reaching_each_end_exactly() -> None:
    """pantalla-de-carga R5.2: on reaching an end it turns in the same update."""
    walker = make_walker(left=10, right=20, speed=5)

    trace = walk(walker, 6)

    assert trace == [
        (15, False),
        (20, True),
        (15, True),
        (10, False),
        (15, False),
        (20, True),
    ]


def test_stays_on_each_end_when_the_step_would_overshoot_it() -> None:
    """pantalla-de-carga R5.2: an overshooting step stops at the end and turns."""
    walker = make_walker(left=10, right=22, speed=5)

    trace = walk(walker, 7)

    assert trace == [
        (15, False),
        (20, False),
        (22, True),
        (17, True),
        (12, True),
        (10, False),
        (15, False),
    ]


def test_bounces_between_both_ends_when_speed_exceeds_the_width() -> None:
    """pantalla-de-carga R5.2: a step wider than the area alternates the ends."""
    walker = make_walker(left=0, right=5, speed=50)

    trace = walk(walker, 4)

    assert trace == [(5, True), (0, False), (5, True), (0, False)]


@pytest.mark.parametrize("ticks_per_frame", [1, 8])
def test_alternates_both_frames_at_a_constant_rate(ticks_per_frame: int) -> None:
    """pantalla-de-carga R5.3: the two frames alternate every ``ticks_per_frame``."""
    walker = make_walker(ticks_per_frame=ticks_per_frame)

    frames = [walker.frame]
    for _ in range(ticks_per_frame * 6 - 1):
        walker.update()
        frames.append(walker.frame)

    assert frames == ([0] * ticks_per_frame + [1] * ticks_per_frame) * 3


def test_frame_rate_does_not_change_when_turning_around() -> None:
    """pantalla-de-carga R5.3: turning around does not reset the animation."""
    walker = make_walker(left=0, right=2, speed=1, ticks_per_frame=3)

    frames = []
    for _ in range(18):
        walker.update()
        frames.append(walker.frame)

    assert frames == [(tick // 3) % 2 for tick in range(1, 19)]


def test_cycles_through_every_frame_and_goes_back_to_the_first() -> None:
    """pantalla-de-carga R5.3: after the last frame comes frame 0 again."""
    walker = make_walker(frame_count=3, ticks_per_frame=2)

    frames = []
    for _ in range(8):
        walker.update()
        frames.append(walker.frame)

    assert frames == [0, 1, 1, 2, 2, 0, 0, 1]


def test_single_frame_is_always_shown() -> None:
    """pantalla-de-carga R5.4: with one frame, that frame is always shown."""
    walker = make_walker(frame_count=1, ticks_per_frame=1)

    frames = {walker.frame}
    for _ in range(100):
        walker.update()
        frames.add(walker.frame)

    assert frames == {0}


@pytest.mark.parametrize(("left", "right"), [(10, 10), (11, 10), (0, -5)])
def test_rejects_a_walking_area_without_width(left: int, right: int) -> None:
    """pantalla-de-carga R5.1: ``left`` must be lower than ``right``."""
    with pytest.raises(ValueError):
        make_walker(left=left, right=right)


@pytest.mark.parametrize("speed", [0, -1])
def test_rejects_a_speed_lower_than_one(speed: int) -> None:
    """pantalla-de-carga R5.1: the creature must move."""
    with pytest.raises(ValueError):
        make_walker(speed=speed)


@pytest.mark.parametrize("frame_count", [0, -1])
def test_rejects_a_frame_count_lower_than_one(frame_count: int) -> None:
    """pantalla-de-carga R5.4: there is at least one animation frame."""
    with pytest.raises(ValueError):
        make_walker(frame_count=frame_count)


@pytest.mark.parametrize("ticks_per_frame", [0, -1])
def test_rejects_ticks_per_frame_lower_than_one(ticks_per_frame: int) -> None:
    """pantalla-de-carga R5.3: each frame lasts at least one update."""
    with pytest.raises(ValueError):
        make_walker(ticks_per_frame=ticks_per_frame)
