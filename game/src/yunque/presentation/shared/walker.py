"""Side-to-side walk of a figure, with its animation frame alternation."""


class Walker:
    """Walk a figure horizontally between two limits, turning around at each end."""

    def __init__(
        self, left: int, right: int, speed: int, frame_count: int, ticks_per_frame: int
    ) -> None:
        """Start at ``left``, facing right, on frame 0.

        Args:
            left: Smallest value of ``x``, inclusive.
            right: Largest value of ``x``, inclusive.
            speed: Pixels advanced on each update.
            frame_count: Number of animation frames.
            ticks_per_frame: Updates that each frame lasts.

        Raises:
            ValueError: If ``left >= right``, or if ``speed``, ``frame_count`` or
                ``ticks_per_frame`` is lower than 1.
        """
        if left >= right:
            raise ValueError("left must be lower than right")
        if min(speed, frame_count, ticks_per_frame) < 1:
            raise ValueError("speed, frame_count and ticks_per_frame must be at least 1")
        self._left = left
        self._right = right
        self._ticks_per_frame = ticks_per_frame
        self._ticks_per_cycle = frame_count * ticks_per_frame
        self._tick = 0
        self._x = left
        self._velocity = speed

    def update(self) -> None:
        """Advance one screen frame.

        Move ``speed`` pixels in the current direction. On reaching or overshooting a
        limit, stay on it and turn around in the same call. Switch to the next
        animation frame every ``ticks_per_frame`` calls, going back to 0 after the
        last one.
        """
        self._tick = (self._tick + 1) % self._ticks_per_cycle
        target = self._x + self._velocity
        self._x = min(max(target, self._left), self._right)
        if not self._left < target < self._right:
            self._velocity = -self._velocity

    @property
    def x(self) -> int:
        """Current horizontal position, within ``[left, right]``."""
        return self._x

    @property
    def facing_left(self) -> bool:
        """Whether the figure is walking towards ``left``."""
        return self._velocity < 0

    @property
    def frame(self) -> int:
        """Current animation frame, from 0 to ``frame_count - 1``."""
        return self._tick // self._ticks_per_frame
