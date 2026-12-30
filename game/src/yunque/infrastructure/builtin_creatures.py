"""Creatures that come with the game.

A drawing has one text per row and one character per pixel: ``.`` is transparent and
each hexadecimal digit is a color of the Pyxel palette.
"""

from typing import Final

from yunque.application.creature_catalog import CatalogEntry
from yunque_core.creature import Creature
from yunque_core.pixel_sprite import PixelSprite

# The anvil is a little living anvil with a forge ember on top. It faces right.
_EMBER_FIRST: Final = (
    "................................",
    "...........8....................",
    "..........88....................",
    ".........8988...................",
    "......8..89988..................",
    "......88899a988.................",
    ".......89aaaa98.................",
    ".......89aa77a98................",
)

_EMBER_SECOND: Final = (
    "................................",
    "................................",
    "........8.......................",
    "........88...8..................",
    ".......8988..8..................",
    ".......8999888..................",
    "......899aaa98..................",
    ".......89aa77a98................",
)

# Head (the face of the anvil, with the heel on the left and the horn on the right),
# waist and base.
_BODY: Final = (
    "..2222222222222222222222222.....",
    "..2677777776666666666666666222..",
    "..266666666666666666666666666622",
    "..2dddddddddddddddddddddddddddd2",
    "..2dddddddddd777ddd777ddddd552..",
    "..2555ddddddd711ddd711dddd52....",
    "...255ddddddd711ddd711ddd52.....",
    "....25ddddddd777ddd777dd52......",
    "....25ddd99ddddddddddd9552......",
    "....25dddddddddd1dd1ddd552......",
    "....255dddddddddd11dd55552......",
    ".....22222222222222222222.......",
    ".........255ddddddd552..........",
    ".........255ddddddd552..........",
    ".......225ddddddddddd522........",
    "......2666666666666666662.......",
    "......2ddddddddddddddddd2.......",
    "......2555555555555555552.......",
    "......2222222222222222222.......",
)

# Legs apart.
_LEGS_STRIDE: Final = (
    "........2552.......2552.........",
    ".......2552.........2552........",
    "......2552...........2552.......",
    ".....244442..........244442.....",
    ".....222222..........222222.....",
)

# Legs passing under the body.
_LEGS_PASSING: Final = (
    "..........2552...2552...........",
    "..........2552...2552...........",
    "..........2552...2552...........",
    "..........244442.244442.........",
    "..........222222.222222.........",
)

ANVIL: Final[CatalogEntry] = CatalogEntry(
    creature=Creature(creature_id="anvil", name="Anvil"),
    sprite=PixelSprite(
        width=32,
        height=32,
        frames=(
            _EMBER_FIRST + _BODY + _LEGS_STRIDE,
            _EMBER_SECOND + _BODY + _LEGS_PASSING,
        ),
    ),
)
