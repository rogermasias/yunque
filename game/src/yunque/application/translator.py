"""Texts of the game in the active language, with fallbacks for what is missing."""

import logging
from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum, auto

from yunque.application.languages import Language, Languages

_logger = logging.getLogger(__name__)


class TextId(StrEnum):
    """Identifier of a text shown to the player."""

    LOADING_CREATURES = auto()
    PRESS_TO_CONTINUE = auto()
    COMING_SOON = auto()
    UNEXPECTED_ERROR = auto()
    LOG_IN_TITLE = auto()
    EMAIL_LABEL = auto()
    PASSWORD_LABEL = auto()
    LOG_IN_HELP = auto()
    CREDENTIALS_REQUIRED = auto()
    WRONG_CREDENTIALS = auto()
    TOO_MANY_ATTEMPTS = auto()
    NO_ACCOUNT = auto()


@dataclass(frozen=True)
class Translation:
    """The text of one identifier in one language."""

    language: Language
    text_id: TextId
    text: str


class Translator:
    """Give the text of an identifier in the active language."""

    def __init__(
        self,
        languages: Languages,
        translations: Iterable[Translation],
        active_code: str,
    ) -> None:
        """Build the translator for the language with ``active_code``.

        ``translations`` may be a single-use iterable. If ``active_code`` is not
        the code of any language, the default one becomes active and the code is
        logged as a warning.

        Raise ``ValueError``, without values in the message, if a translation
        belongs to a language that is not in ``languages.all``.
        """
        self._texts: dict[tuple[str, TextId], str] = {}
        for translation in translations:
            if translation.language not in languages.all:
                raise ValueError("translation of a language that is not in the list")
            self._texts[translation.language.code, translation.text_id] = translation.text

        active = languages.find(active_code)
        if active is None:
            _logger.warning("Unknown language %r: using the default one", active_code)
            active = languages.default
        self._fallback_codes = (active.code, languages.default.code)
        self._reported_missing: set[tuple[str, TextId]] = set()

    def text(self, text_id: TextId) -> str:
        """Return the text of ``text_id``. Never raise.

        Use the translation of the active language; if missing, the one of the
        default language; if also missing, the identifier itself. Each missing
        pair of language code and identifier is logged as a warning only once.
        """
        for code in self._fallback_codes:
            text = self._texts.get((code, text_id))
            if text is not None:
                return text
            self._report_missing(code, text_id)
        return text_id.value

    def _report_missing(self, code: str, text_id: TextId) -> None:
        # Texts are asked every frame: each missing pair is logged only the first time.
        if (code, text_id) in self._reported_missing:
            return
        self._reported_missing.add((code, text_id))
        _logger.warning("Missing text %r in language %r", text_id.value, code)
