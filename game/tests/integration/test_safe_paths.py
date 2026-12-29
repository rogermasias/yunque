"""Tests for the safe resolution of relative paths inside a base folder.

Every file lives under ``tmp_path``; the escaping inputs never climb above it.
"""

import builtins
import io
import os
import subprocess
import sys
from pathlib import Path
from typing import NoReturn

import pytest

from yunque.infrastructure.shared.safe_paths import UnsafePathError, resolve_inside

MARKER = "secret_marker_7f3a"


@pytest.fixture
def base(tmp_path: Path) -> Path:
    """Base folder with files, a subfolder, a sibling folder and an outside file."""
    folder = tmp_path / "assets"
    (folder / "sub").mkdir(parents=True)
    (folder / "file.txt").write_text("inside", encoding="utf-8")
    (folder / "sub" / "deep.txt").write_text("deep", encoding="utf-8")
    (tmp_path / "assets2").mkdir()
    (tmp_path / "assets2" / "x").write_text("sibling", encoding="utf-8")
    (tmp_path / "x").write_text("outside", encoding="utf-8")
    return folder


def _fail_if_resolved(self: Path, strict: bool = False) -> NoReturn:
    raise AssertionError("the filesystem was touched before rejecting the path")


def _link_dir(link: Path, target: Path) -> None:
    """Create a directory link: a symlink or, on Windows without permission, a junction."""
    try:
        link.symlink_to(target, target_is_directory=True)
        return
    except (OSError, NotImplementedError) as error:
        reason = f"cannot create symbolic links: {error}"
    if sys.platform == "win32":
        junction = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(target)],
            capture_output=True,
            check=False,
        )
        if junction.returncode == 0:
            return
        reason = f"{reason}; mklink /J failed with code {junction.returncode}"
    pytest.skip(reason)


@pytest.mark.parametrize(
    ("relative", "parts"),
    [
        ("file.txt", ("file.txt",)),
        ("sub/deep.txt", ("sub", "deep.txt")),
        ("sub/../file.txt", ("file.txt",)),
        ("./file.txt", ("file.txt",)),
        ("sub", ("sub",)),
    ],
)
def test_valid_path_returns_the_resolved_path(
    base: Path, relative: str, parts: tuple[str, ...]
) -> None:
    """pantalla-de-carga R6.4: a path that stays inside is returned resolved."""
    assert resolve_inside(base, relative) == base.resolve().joinpath(*parts)


@pytest.mark.parametrize("relative", ["missing.txt", "sub/missing.txt", "no_dir/missing.txt"])
def test_missing_file_is_accepted_and_not_created(base: Path, relative: str) -> None:
    """pantalla-de-carga R6.4: the file does not need to exist and is not created."""
    result = resolve_inside(base, relative)

    assert result == base.resolve() / relative
    assert not result.exists()


def test_relative_base_dir_gives_an_absolute_path(
    base: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R6.4: the base folder is resolved too."""
    monkeypatch.chdir(base.parent)

    result = resolve_inside(Path("assets"), "file.txt")

    assert result == base.resolve() / "file.txt"
    assert result.is_absolute()


@pytest.mark.parametrize(
    "relative",
    [
        "../x",
        "sub/../../x",
        f"..{os.sep}x",
        "../assets2/x",
        "../assets2",
        "..",
        "../missing.txt",
        "",
        ".",
        "sub/..",
    ],
)
def test_path_leaving_the_folder_is_rejected(base: Path, relative: str) -> None:
    """pantalla-de-carga R6.4: what leaves the folder, or is the folder, is rejected."""
    with pytest.raises(UnsafePathError):
        resolve_inside(base, relative)


@pytest.mark.parametrize(
    "relative",
    [
        "/x",
        "\\x",
        "C:\\x",
        "C:/x",
        "C:x",
        "c:sub/deep.txt",
        "\\\\server\\share\\x",
        "//server/share/x",
    ],
)
def test_absolute_or_drive_path_is_rejected_without_touching_the_filesystem(
    base: Path, monkeypatch: pytest.MonkeyPatch, relative: str
) -> None:
    """pantalla-de-carga R6.4: Windows and POSIX absolute, rooted and drive paths."""
    with monkeypatch.context() as patch:
        patch.setattr(Path, "resolve", _fail_if_resolved)
        with pytest.raises(UnsafePathError):
            resolve_inside(base, relative)


def test_absolute_path_pointing_inside_the_folder_is_rejected(
    base: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """pantalla-de-carga R6.4: an absolute path is rejected even if it points inside."""
    absolute = str(base.resolve() / "file.txt")

    with monkeypatch.context() as patch:
        patch.setattr(Path, "resolve", _fail_if_resolved)
        with pytest.raises(UnsafePathError):
            resolve_inside(base, absolute)


@pytest.mark.parametrize("relative", ["\0", "fi\0le.txt", "file.txt\0.png", "../\0x"])
def test_null_character_is_rejected_without_touching_the_filesystem(
    base: Path, monkeypatch: pytest.MonkeyPatch, relative: str
) -> None:
    """pantalla-de-carga R6.4: a path with the null character is rejected."""
    with monkeypatch.context() as patch:
        patch.setattr(Path, "resolve", _fail_if_resolved)
        with pytest.raises(UnsafePathError):
            resolve_inside(base, relative)


@pytest.mark.parametrize("error", [OSError, ValueError, RuntimeError])
def test_resolution_error_is_an_unsafe_path_without_the_path(
    base: Path, monkeypatch: pytest.MonkeyPatch, error: type[Exception]
) -> None:
    """pantalla-de-carga R6.4: any resolution error rejects the path, without echoing it."""

    def fail(self: Path, strict: bool = False) -> NoReturn:
        raise error(f"cannot resolve {self}")

    with monkeypatch.context() as patch:
        patch.setattr(Path, "resolve", fail)
        with pytest.raises(UnsafePathError) as caught:
            resolve_inside(base, f"{MARKER}.txt")

    assert str(caught.value)
    assert MARKER not in str(caught.value)


@pytest.mark.parametrize("relative", ["outside_link/x", "outside_link", "sub/../outside_link/x"])
def test_link_pointing_outside_is_rejected(base: Path, relative: str) -> None:
    """pantalla-de-carga R6.4: a link that points outside the folder is rejected."""
    _link_dir(base / "outside_link", base.parent / "assets2")

    with pytest.raises(UnsafePathError):
        resolve_inside(base, relative)


def test_link_staying_inside_returns_the_real_path(base: Path) -> None:
    """pantalla-de-carga R6.4: a link that stays inside is resolved and accepted."""
    _link_dir(base / "inner_link", base / "sub")

    assert resolve_inside(base, "inner_link/deep.txt") == base.resolve() / "sub" / "deep.txt"


def test_link_pointing_to_the_folder_itself_is_rejected(base: Path) -> None:
    """pantalla-de-carga R6.4: the folder itself is not valid, even through a link."""
    _link_dir(base / "self_link", base)

    with pytest.raises(UnsafePathError):
        resolve_inside(base, "self_link")


def test_base_dir_that_is_a_link_is_resolved(base: Path) -> None:
    """pantalla-de-carga R6.4: the path must stay inside the resolved base folder."""
    linked_base = base.parent / "linked_assets"
    _link_dir(linked_base, base)

    assert resolve_inside(linked_base, "file.txt") == base.resolve() / "file.txt"


def test_no_file_is_opened(base: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """pantalla-de-carga R6.4: neither accepted nor rejected paths open a file."""

    def fail_open(*args: object, **kwargs: object) -> NoReturn:
        raise AssertionError("a file was opened")

    expected = base.resolve() / "file.txt"
    rejected = False

    with monkeypatch.context() as patch:
        patch.setattr(builtins, "open", fail_open)
        patch.setattr(io, "open", fail_open)
        patch.setattr(os, "open", fail_open)
        patch.setattr(Path, "open", fail_open)
        accepted = resolve_inside(base, "file.txt")
        try:
            resolve_inside(base, "../x")
        except UnsafePathError:
            rejected = True

    assert accepted == expected
    assert rejected


@pytest.mark.parametrize(
    "relative",
    [
        f"../{MARKER}",
        f"sub/../../{MARKER}",
        f"/{MARKER}",
        f"C:\\{MARKER}",
        f"\\\\server\\share\\{MARKER}",
        f"{MARKER}\0",
        f"{MARKER}/..",
    ],
)
def test_error_message_does_not_include_the_path(base: Path, relative: str) -> None:
    """pantalla-de-carga R6.4: the message names the rule, never the received path."""
    with pytest.raises(UnsafePathError) as caught:
        resolve_inside(base, relative)

    assert str(caught.value)
    assert MARKER not in str(caught.value)


@pytest.mark.parametrize("relative", ["outside_link/missing.txt", "outside_link/no_dir/x"])
def test_missing_file_behind_an_outside_link_is_rejected(base: Path, relative: str) -> None:
    """pantalla-de-carga R6.4: an outside link is followed even if the file is missing."""
    _link_dir(base / "outside_link", base.parent / "assets2")

    with pytest.raises(UnsafePathError):
        resolve_inside(base, relative)


@pytest.mark.parametrize("relative", ["dangling_link", "dangling_link/x"])
def test_dangling_link_pointing_outside_is_rejected(base: Path, relative: str) -> None:
    """pantalla-de-carga R6.4: a link to a missing target outside the folder is rejected."""
    target = base.parent / "removed"
    target.mkdir()
    _link_dir(base / "dangling_link", target)
    target.rmdir()

    with pytest.raises(UnsafePathError):
        resolve_inside(base, relative)


def test_link_loop_is_rejected(base: Path) -> None:
    """pantalla-de-carga R6.4: a path that cannot be resolved because of a loop is rejected."""
    other = base / "other_loop"
    other.mkdir()
    _link_dir(base / "loop", other)
    other.rmdir()
    _link_dir(other, base / "loop")

    with pytest.raises(UnsafePathError):
        resolve_inside(base, "loop")
