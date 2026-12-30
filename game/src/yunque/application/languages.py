"""Languages of the game: a valid language and the list with its default one."""

import re
from collections.abc import Sequence
from dataclasses import dataclass

_CODE_PATTERN = re.compile(r"[a-z]{2}-[A-Z]{2}")


@dataclass(frozen=True)
class Language:
    """A language of the game.

    ``code`` has the form of an ISO 639-1 language and an ISO 3166-1 alpha-2
    country (for example ``es-ES``); ``name`` is the non-blank name shown to
    the player. Invalid data raises ``ValueError``, naming the field without
    its value.
    """

    code: str
    name: str

    def __post_init__(self) -> None:
        """Validate the code and the name."""
        if not isinstance(self.code, str) or not _CODE_PATTERN.fullmatch(self.code):
            raise ValueError("invalid language code")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("invalid language name")


class Languages:
    """The list of languages of the game, with one of them as the default."""

    def __init__(self, languages: Sequence[Language], default: Language) -> None:
        """Build the list from ``languages``, keeping its order.

        Raise ``ValueError`` if the list is empty, two languages share a code
        or ``default`` is not in the list.
        """
        self._all = tuple(languages)
        self._by_code = {language.code: language for language in self._all}
        if len(self._by_code) != len(self._all):
            raise ValueError("repeated language code")
        # An empty list is rejected here too: it cannot contain the default.
        if default not in self._all:
            raise ValueError("default language is not in the list")
        self._default = default

    @property
    def all(self) -> tuple[Language, ...]:
        """Every language, in the order received."""
        return self._all

    @property
    def default(self) -> Language:
        """The default language."""
        return self._default

    def find(self, code: str) -> Language | None:
        """Return the language with exactly this code, or ``None`` if there is none."""
        return self._by_code.get(code)
