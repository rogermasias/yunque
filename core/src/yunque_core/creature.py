"""Creature value object of the game domain."""

import re
from dataclasses import dataclass
from typing import Final

_MIN_TEXT_LENGTH: Final = 1
_MAX_ID_LENGTH: Final = 32
_MAX_NAME_LENGTH: Final = 24
_ID_PATTERN: Final = re.compile(rf"[a-z0-9_-]{{{_MIN_TEXT_LENGTH},{_MAX_ID_LENGTH}}}")


class InvalidCreatureError(ValueError):
    """A creature does not meet the domain rules."""


@dataclass(frozen=True)
class Creature:
    """A creature with a stable identifier and a display name."""

    creature_id: str
    name: str

    def __post_init__(self) -> None:
        """Check the domain rules when the creature is built.

        Raises:
            InvalidCreatureError: If the identifier or the name breaks a rule.
                The message never includes the received value.
        """
        _check_identifier(self.creature_id)
        _check_name(self.name)


def _check_is_str(field: str, value: object) -> None:
    if type(value) is not str:
        raise InvalidCreatureError(f"{field} must be a str")


def _check_identifier(creature_id: str) -> None:
    _check_is_str("creature_id", creature_id)
    if _ID_PATTERN.fullmatch(creature_id) is None:
        raise InvalidCreatureError(
            f"creature_id must have {_MIN_TEXT_LENGTH} to {_MAX_ID_LENGTH} "
            "characters from a-z, 0-9, '_' and '-'"
        )


def _check_name(name: str) -> None:
    _check_is_str("name", name)
    if not (_MIN_TEXT_LENGTH <= len(name) <= _MAX_NAME_LENGTH and name.isprintable()):
        raise InvalidCreatureError(
            f"name must have {_MIN_TEXT_LENGTH} to {_MAX_NAME_LENGTH} printable characters"
        )
