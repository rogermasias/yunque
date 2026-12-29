"""Strict reading of JSON files with a size limit."""

import json
import math
from pathlib import Path
from typing import NoReturn


class JsonFileError(Exception):
    """A JSON file cannot be read. The message gives the reason."""


def read_json(path: Path, max_bytes: int) -> object:
    """Return the value of the JSON file at ``path``, of at most ``max_bytes`` bytes."""
    return _parse(_decode(_read_bytes(path, max_bytes)))


def _read_bytes(path: Path, max_bytes: int) -> bytes:
    try:
        with path.open("rb") as file:
            content = file.read(max_bytes + 1)
    except (OSError, ValueError):
        # ValueError: the path cannot name a file (it has a null character).
        raise JsonFileError("the file cannot be read") from None
    if len(content) > max_bytes:
        raise JsonFileError("the file is too large")
    return content


def _decode(content: bytes) -> str:
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise JsonFileError("the file is not UTF-8 text") from None


def _parse(text: str) -> object:
    # The causes are suppressed: they can carry parts of the file content.
    try:
        value: object = json.loads(
            text,
            object_pairs_hook=_unique_keys,
            parse_constant=_reject_non_finite,
            parse_float=_finite_float,
        )
    except RecursionError:
        raise JsonFileError("the JSON is nested too deeply") from None
    except json.JSONDecodeError:
        raise JsonFileError("the file is not valid JSON") from None
    except ValueError:
        # The only other ValueError of json.loads is the integer digit limit.
        raise JsonFileError("a number has too many digits") from None
    return value


def _unique_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise JsonFileError("an object has duplicate keys")
    return result


def _reject_non_finite(_text: str) -> NoReturn:
    raise JsonFileError("a number is not finite")


def _finite_float(text: str) -> float:
    number = float(text)
    if not math.isfinite(number):
        _reject_non_finite(text)
    return number
