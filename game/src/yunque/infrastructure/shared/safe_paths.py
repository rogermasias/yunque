"""Safe resolution of relative paths inside a base folder."""

from pathlib import Path, PurePosixPath, PureWindowsPath


class UnsafePathError(Exception):
    """A path does not stay inside its base folder."""


def resolve_inside(base_dir: Path, relative: str) -> Path:
    """Return the resolved path of ``relative`` inside ``base_dir``.

    Links are followed, the file does not need to exist and it is never opened.

    Raises:
        UnsafePathError: if the path is not relative, cannot be resolved or does
            not end up strictly inside ``base_dir``. The message never includes it.
    """
    _reject_unsafe_text(relative)
    try:
        base = base_dir.resolve()
        target = (base / relative).resolve()
    except (OSError, ValueError, RuntimeError) as error:
        raise UnsafePathError("the path cannot be resolved") from error
    if target == base or not target.is_relative_to(base):
        raise UnsafePathError("the path does not stay inside the base folder")
    return target


def _reject_unsafe_text(relative: str) -> None:
    """Reject, without touching the filesystem, what can never be a relative path.

    Both Windows and POSIX rules apply on every system.
    """
    if "\0" in relative:
        raise UnsafePathError("the path has a null character")
    if PureWindowsPath(relative).anchor or PurePosixPath(relative).anchor:
        raise UnsafePathError("the path is absolute or has a drive or a root")
