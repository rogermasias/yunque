"""Translators with the texts that come with the game, for the tests."""

from yunque.application.translator import Translator
from yunque.infrastructure.builtin_translations import LANGUAGES, TRANSLATIONS


def game_translator(code: str = "es-ES") -> Translator:
    """A ``Translator`` of the texts of the game whose active language is ``code``."""
    return Translator(LANGUAGES, TRANSLATIONS, code)
