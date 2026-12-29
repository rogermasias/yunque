"""Integration tests of the strict JSON reader, with real files in tmp_path."""

import io
import sys
from pathlib import Path
from typing import Any

import pytest

from yunque.infrastructure.shared.json_files import JsonFileError, read_json

BOM = b"\xef\xbb\xbf"
LIMIT = 100_000
MARKER = "SECRETMARKER"


def _write(folder: Path, content: bytes, name: str = "data.json") -> Path:
    path = folder / name
    path.write_bytes(content)
    return path


def _reason(path: Path, max_bytes: int = LIMIT) -> str:
    with pytest.raises(JsonFileError) as error:
        read_json(path, max_bytes)
    return str(error.value)


class _CountingFile(io.FileIO):
    """Binary file that records how many bytes are read from it."""

    def __init__(self, path: Path, served: list[int]) -> None:
        super().__init__(path, "r")
        self._served = served

    def read(self, size: int | None = -1) -> bytes:
        data = super().read(size) or b""
        self._served.append(len(data))
        return data

    def readall(self) -> bytes:
        data = super().readall()
        self._served.append(len(data))
        return data

    def readinto(self, buffer: Any) -> int:
        count = super().readinto(buffer) or 0
        self._served.append(count)
        return count


# Valid files


@pytest.mark.parametrize("prefix", [b"", BOM], ids=["no-bom", "bom"])
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ('{"name": "Dragón", "tags": ["ñandú", "águila"]}', None),
        ('[1, 2.5, -3, true, false, null, "é"]', [1, 2.5, -3, True, False, None, "é"]),
        ("42", 42),
        ('"texto"', "texto"),
        ("1.5e3", 1500.0),
        ("  {}\n\n", {}),
    ],
    ids=["object", "list", "number", "string", "exponent", "whitespace"],
)
def test_returns_the_value_of_a_valid_file(
    tmp_path: Path, prefix: bytes, text: str, expected: object
) -> None:
    """pantalla-de-carga R6.2: a strict JSON file is read, with or without BOM."""
    if expected is None:
        expected = {"name": "Dragón", "tags": ["ñandú", "águila"]}
    path = _write(tmp_path, prefix + text.encode("utf-8"))

    assert read_json(path, LIMIT) == expected


def test_accepts_the_same_key_in_different_objects(tmp_path: Path) -> None:
    """pantalla-de-carga R6.2: a key repeated in sibling objects is not a duplicate."""
    path = _write(tmp_path, b'[{"a": 1}, {"a": 2, "b": {"a": 3}}]')

    assert read_json(path, LIMIT) == [{"a": 1}, {"a": 2, "b": {"a": 3}}]


def test_accepts_non_finite_words_inside_strings(tmp_path: Path) -> None:
    """pantalla-de-carga R6.2: the words NaN and Infinity are valid as text."""
    path = _write(tmp_path, b'["NaN", "Infinity", "-Infinity", "1e999"]')

    assert read_json(path, LIMIT) == ["NaN", "Infinity", "-Infinity", "1e999"]


# Size


def test_accepts_a_file_of_exactly_max_bytes(tmp_path: Path) -> None:
    """pantalla-de-carga R6.2: a file of the limit size is admitted."""
    content = b'"' + b"a" * 48 + b'"'
    path = _write(tmp_path, content)

    assert read_json(path, len(content)) == "a" * 48


def test_rejects_a_file_of_max_bytes_plus_one(tmp_path: Path) -> None:
    """pantalla-de-carga R6.2: a file one byte over the limit is discarded."""
    content = b'"' + b"a" * 48 + b'"'
    path = _write(tmp_path, content)

    with pytest.raises(JsonFileError):
        read_json(path, len(content) - 1)


def test_counts_bytes_not_characters(tmp_path: Path) -> None:
    """pantalla-de-carga R6.2: the size limit applies to bytes."""
    content = '"ññññ"'.encode()
    path = _write(tmp_path, content)

    with pytest.raises(JsonFileError):
        read_json(path, len(content) - 1)


def test_counts_the_bom_in_the_size(tmp_path: Path) -> None:
    """pantalla-de-carga R6.2: the BOM bytes are part of the file size."""
    path = _write(tmp_path, BOM + b"[]")

    with pytest.raises(JsonFileError):
        read_json(path, 4)


def test_does_not_read_a_huge_file_entirely(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R6.2: at most max_bytes + 1 bytes are read."""
    max_bytes = 100
    path = _write(tmp_path, b'"' + b"a" * 5_000_000 + b'"')
    served: list[int] = []
    real_open = io.open

    def counting_open(file: Any, mode: str = "r", *args: Any, **kwargs: Any) -> Any:
        if not isinstance(file, (str, Path)) or Path(file) != path:
            return real_open(file, mode, *args, **kwargs)
        raw = _CountingFile(path, served)
        buffering = args[0] if args else kwargs.get("buffering", -1)
        if "b" not in mode:
            return io.TextIOWrapper(io.BufferedReader(raw), encoding="utf-8")
        return raw if buffering == 0 else io.BufferedReader(raw, max_bytes + 1)

    monkeypatch.setattr("io.open", counting_open)
    monkeypatch.setattr("builtins.open", counting_open)

    with pytest.raises(JsonFileError):
        read_json(path, max_bytes)

    # A buffered reader may fill one buffer of max_bytes + 1 and no more.
    assert served, "the file was not read through open()"
    assert sum(served) <= max_bytes + 1


# Missing or unreadable


def test_rejects_a_missing_file(tmp_path: Path) -> None:
    """pantalla-de-carga R6.2: a file that does not exist is discarded."""
    with pytest.raises(JsonFileError):
        read_json(tmp_path / "missing.json", LIMIT)


def test_rejects_a_folder(tmp_path: Path) -> None:
    """pantalla-de-carga R6.2: a folder cannot be read as a JSON file."""
    folder = tmp_path / "data.json"
    folder.mkdir()

    with pytest.raises(JsonFileError):
        read_json(folder, LIMIT)


def test_rejects_a_file_that_cannot_be_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R6.2: a permission error is reported as JsonFileError."""
    path = _write(tmp_path, b"{}")

    def denied(*args: Any, **kwargs: Any) -> Any:
        raise PermissionError(13, "Permission denied", str(path))

    monkeypatch.setattr("io.open", denied)
    monkeypatch.setattr("builtins.open", denied)

    with pytest.raises(JsonFileError):
        read_json(path, LIMIT)


# Not strict JSON


@pytest.mark.parametrize(
    "content",
    [
        b"",
        b"   \n",
        BOM,
        b'{"a": ',
        b"[1, 2",
        b'"open',
        b"{} {}",
        b"[1]x",
        b"[1, 2,]",
        b'{"a": 1,}',
        b'// comment\n{"a": 1}',
        b'{"a": 1 /* comment */}',
        b"{'a': 1}",
        b"{a: 1}",
        BOM + BOM + b"{}",
        b'"line\nbreak"',
        '{"a": "ñ"}'.encode("latin-1"),
        '{"a": 1}'.encode("utf-16"),
        '{"a": 1}'.encode("utf-16-le"),
        '{"a": 1}'.encode("utf-32"),
        b'"\xff\xfe"',
    ],
    ids=[
        "empty",
        "blank",
        "only-bom",
        "cut-object",
        "cut-list",
        "open-string",
        "two-values",
        "trailing-garbage",
        "trailing-comma-list",
        "trailing-comma-object",
        "line-comment",
        "block-comment",
        "single-quotes",
        "unquoted-key",
        "double-bom",
        "control-character",
        "latin-1",
        "utf-16",
        "utf-16-no-bom",
        "utf-32",
        "invalid-bytes",
    ],
)
def test_rejects_content_that_is_not_strict_json(tmp_path: Path, content: bytes) -> None:
    """pantalla-de-carga R6.2: content that is not valid UTF-8 JSON is discarded."""
    path = _write(tmp_path, content)

    with pytest.raises(JsonFileError):
        read_json(path, LIMIT)


@pytest.mark.parametrize(
    "text",
    [
        "NaN",
        "Infinity",
        "-Infinity",
        '{"a": NaN}',
        "[1, Infinity]",
        "[[-Infinity]]",
        "1e999",
        "-1e999",
        '{"a": [1.5E+999]}',
        "1" * 400 + ".0",
    ],
)
def test_rejects_non_finite_numbers(tmp_path: Path, text: str) -> None:
    """pantalla-de-carga R6.2: NaN, Infinity and overflowing numbers are discarded."""
    path = _write(tmp_path, text.encode())

    with pytest.raises(JsonFileError):
        read_json(path, LIMIT)


def test_rejects_an_integer_with_too_many_digits(tmp_path: Path) -> None:
    """pantalla-de-carga R6.2: an integer over the digit limit is discarded."""
    digits = sys.get_int_max_str_digits() + 1
    path = _write(tmp_path, b"1" * digits)

    with pytest.raises(JsonFileError):
        read_json(path, LIMIT)


@pytest.mark.parametrize(
    "text",
    [
        '{"a": 1, "a": 2}',
        '{"a": 1, "a": 1}',
        '{"x": {"a": 1, "a": 2}}',
        '[{"x": [{"a": 1, "b": 2, "a": 3}]}]',
        '{"a": 1, "\\u0061": 2}',
    ],
    ids=["top", "same-value", "nested", "deeply-nested", "escaped"],
)
def test_rejects_duplicate_keys(tmp_path: Path, text: str) -> None:
    """pantalla-de-carga R6.2: duplicate keys at any level discard the file."""
    path = _write(tmp_path, text.encode())

    with pytest.raises(JsonFileError):
        read_json(path, LIMIT)


@pytest.mark.parametrize(
    "content",
    [b"[" * 40_000 + b"]" * 40_000, b'{"a":' * 15_000 + b"1" + b"}" * 15_000],
    ids=["lists", "objects"],
)
def test_rejects_very_deep_nesting(tmp_path: Path, content: bytes) -> None:
    """pantalla-de-carga R6.2: excessive nesting is discarded without crashing."""
    path = _write(tmp_path, content)

    with pytest.raises(JsonFileError):
        read_json(path, LIMIT)


# The reason does not leak content or path


@pytest.mark.parametrize(
    ("content", "max_bytes"),
    [
        (f'{{"{MARKER}": '.encode(), LIMIT),
        (f"[{MARKER}]".encode(), LIMIT),
        (f'"{MARKER}ñ"'.encode("latin-1"), LIMIT),
        (f'{{"{MARKER}": 1, "{MARKER}": 2}}'.encode(), LIMIT),
        (f'{{"x": {{"{MARKER}": 1, "{MARKER}": 2}}}}'.encode(), LIMIT),
        (f'["{MARKER}", NaN]'.encode(), LIMIT),
        (f'["{MARKER}", 1e999]'.encode(), LIMIT),
        (f'"{MARKER}"'.encode(), 5),
    ],
    ids=[
        "broken",
        "bare-word",
        "not-utf-8",
        "duplicate-key",
        "nested-duplicate-key",
        "nan",
        "overflow",
        "too-big",
    ],
)
def test_reason_includes_no_content_and_no_path(
    tmp_path: Path, content: bytes, max_bytes: int
) -> None:
    """pantalla-de-carga R6.2 (R6.5): the reason has no content, key or path."""
    path = _write(tmp_path, content, name=f"{MARKER}-file.json")

    reason = _reason(path, max_bytes)

    assert reason
    assert MARKER not in reason
    assert str(tmp_path) not in reason
    assert tmp_path.name not in reason


@pytest.mark.parametrize("kind", ["missing", "folder"])
def test_reason_of_an_unreadable_path_includes_no_path(tmp_path: Path, kind: str) -> None:
    """pantalla-de-carga R6.2 (R6.5): the reason of a read failure has no path."""
    path = tmp_path / f"{MARKER}.json"
    if kind == "folder":
        path.mkdir()

    reason = _reason(path)

    assert reason
    assert MARKER not in reason
    assert tmp_path.name not in reason


def test_rejects_a_path_with_a_null_character(tmp_path: Path) -> None:
    """pantalla-de-carga R6.2: a path that cannot name a file raises JsonFileError."""
    with pytest.raises(JsonFileError):
        read_json(tmp_path / "data\0.json", LIMIT)
