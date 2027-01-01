"""Tests of the languages and translations that come with the game."""

import logging

import pytest

from yunque.application.languages import Language
from yunque.application.translator import TextId, Translator
from yunque.infrastructure.builtin_translations import (
    ENGLISH,
    LANGUAGES,
    SPANISH,
    TRANSLATIONS,
)

_EXPECTED_TEXTS = {
    "es-ES": {
        TextId.LOADING_CREATURES: "Cargando criaturas",
        TextId.PRESS_TO_CONTINUE: "Pulsa Intro para continuar",
        TextId.COMING_SOON: "Próximamente",
        TextId.UNEXPECTED_ERROR: "Ha ocurrido un error. Pulsa Esc para salir.",
        TextId.LOG_IN_TITLE: "Iniciar sesión",
        TextId.EMAIL_LABEL: "Correo",
        TextId.LOG_IN_HELP: "Tab cambia de campo. Intro entra.",
        TextId.CREDENTIALS_REQUIRED: "Escribe el correo y la contraseña",
        TextId.WRONG_CREDENTIALS: "Correo o contraseña incorrectos",
        TextId.TOO_MANY_ATTEMPTS: "Demasiados intentos. Segundos de espera:",
        TextId.NO_ACCOUNT: "No hay ninguna cuenta configurada",
    },
    "en-US": {
        TextId.LOADING_CREATURES: "Loading creatures",
        TextId.PRESS_TO_CONTINUE: "Press Enter to continue",
        TextId.COMING_SOON: "Coming soon",
        TextId.UNEXPECTED_ERROR: "Something went wrong. Press Esc to quit.",
        TextId.LOG_IN_TITLE: "Log in",
        TextId.EMAIL_LABEL: "Email",
        TextId.LOG_IN_HELP: "Tab switches field. Enter logs in.",
        TextId.CREDENTIALS_REQUIRED: "Enter your email and password",
        TextId.WRONG_CREDENTIALS: "Wrong email or password",
        TextId.TOO_MANY_ATTEMPTS: "Too many attempts. Seconds to wait:",
        TextId.NO_ACCOUNT: "No account is set up",
    },
}

_SECRET_FIELD_ROWS = (
    ("es-ES", "Contraseña"),
    ("en-US", "Password"),
)
for _code, _label in _SECRET_FIELD_ROWS:
    _EXPECTED_TEXTS[_code][TextId.PASSWORD_LABEL] = _label


def test_the_languages_are_spanish_and_english_in_that_order() -> None:
    """textos-multiidioma R4.1: the list of languages of the game, in its order."""
    assert LANGUAGES.all == (SPANISH, ENGLISH)


@pytest.mark.parametrize(
    ("language", "code", "name"),
    [(SPANISH, "es-ES", "Español"), (ENGLISH, "en-US", "English")],
    ids=["es-ES", "en-US"],
)
def test_each_language_has_its_code_and_its_name(language: Language, code: str, name: str) -> None:
    """textos-multiidioma R4.1: every language has its code and its name."""
    assert (language.code, language.name) == (code, name)
    assert LANGUAGES.find(code) == language


def test_spanish_is_the_default_language() -> None:
    """textos-multiidioma R4.1: one of the languages is the default one."""
    assert LANGUAGES.default == SPANISH


@pytest.mark.parametrize("language", LANGUAGES.all, ids=lambda language: language.code)
@pytest.mark.parametrize("text_id", list(TextId))
def test_each_language_has_exactly_one_non_blank_translation_of_each_text(
    language: Language, text_id: TextId
) -> None:
    """textos-multiidioma R2.1: one translation, neither empty nor only spaces."""
    texts = [
        translation.text
        for translation in TRANSLATIONS
        if translation.language == language and translation.text_id == text_id
    ]

    assert len(texts) == 1
    assert texts[0].strip()


def test_there_are_no_repeated_or_extra_translations() -> None:
    """textos-multiidioma R2.1: exactly one translation per language and identifier."""
    pairs = [(translation.language, translation.text_id) for translation in TRANSLATIONS]

    assert len(pairs) == len(set(pairs))
    assert len(pairs) == len(LANGUAGES.all) * len(TextId)


def test_every_translation_is_of_a_language_of_the_game() -> None:
    """textos-multiidioma R2.1: no translation belongs to a foreign language."""
    assert TRANSLATIONS
    assert {translation.language for translation in TRANSLATIONS} == set(LANGUAGES.all)


@pytest.mark.parametrize("code", list(_EXPECTED_TEXTS))
def test_a_translator_gives_the_texts_of_the_game_without_warnings(
    code: str, caplog: pytest.LogCaptureFixture
) -> None:
    """textos-multiidioma R2.1: the translator finds every text, with no fallback.

    inicio-de-sesion R1.7: the log in screen has its texts in both languages.
    """
    caplog.set_level(logging.DEBUG)
    translator = Translator(LANGUAGES, TRANSLATIONS, code)

    texts = {text_id: translator.text(text_id) for text_id in TextId}

    assert texts == _EXPECTED_TEXTS[code]
    assert caplog.records == []
