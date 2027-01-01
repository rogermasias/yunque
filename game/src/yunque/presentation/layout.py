"""Window size, positions and colors of the screens."""

from typing import Final

SCREEN_WIDTH: Final = 256
SCREEN_HEIGHT: Final = 192
FPS: Final = 30

TITLE_Y: Final = 24
CENTER_Y: Final = 90
"""Line of the text centered vertically, with the font of the game."""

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

# Log in form.
FORM_X: Final = 32
FORM_WIDTH: Final = 192
FIELD_HEIGHT: Final = 14
EMAIL_LABEL_Y: Final = 48
EMAIL_FIELD_Y: Final = 60
PASSWORD_LABEL_Y: Final = 82
PASSWORD_FIELD_Y: Final = 94
FORM_MESSAGE_Y: Final = 124
HELP_Y: Final = 160

# Colors are indexes of the Pyxel palette.
BACKGROUND_COLOR: Final = 1
TEXT_COLOR: Final = 7
BAR_FILL_COLOR: Final = 11
BAR_BORDER_COLOR: Final = 7
FIELD_BORDER_COLOR: Final = 5
ACTIVE_FIELD_BORDER_COLOR: Final = 10
