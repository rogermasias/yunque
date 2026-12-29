"""Window size, positions and colors of the screens."""

from typing import Final

SCREEN_WIDTH: Final = 256
SCREEN_HEIGHT: Final = 192
FPS: Final = 30

TITLE_Y: Final = 24
CENTER_Y: Final = 93
"""Line of the text centered vertically (the font is 6 pixels high)."""

# Edges of the walking area.
WALK_LEFT: Final = 24
WALK_RIGHT: Final = 232
CREATURE_BOTTOM_Y: Final = 120
"""The creature stands on this line: its ``y`` is ``CREATURE_BOTTOM_Y - height``."""
WALK_SPEED: Final = 1
TICKS_PER_FRAME: Final = 8

BAR_X: Final = 48
BAR_Y: Final = 140
BAR_WIDTH: Final = 160
BAR_HEIGHT: Final = 10

MESSAGE_Y: Final = 160

# Colors are indexes of the Pyxel palette.
BACKGROUND_COLOR: Final = 1
TEXT_COLOR: Final = 7
BAR_FILL_COLOR: Final = 11
BAR_BORDER_COLOR: Final = 7
TRANSPARENT_COLOR: Final = 0
"""Color of the creature images that is not drawn."""
