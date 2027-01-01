"""Unit tests for the translator of the texts of the game."""

import logging
from collections.abc import Iterable

import pytest

from yunque.application.languages import Language, Languages
from yunque.application.translator import TextId, Translation, Translator

_SPANISH = Language(code="es-ES", name="Español")
_ENGLISH = Language(code="en-GB", name="English")


def _languages(default: Language = _SPANISH) -> Languages:
    return Languages([_SPANISH, _ENGLISH], default=default)


def _translation(language: Language, text_id: TextId) -> Translation:
    return Translation(language, text_id, f"{language.code}:{text_id.value}")


def _all_of(*languages: Language) -> list[Translation]:
    return [_translation(language, text_id) for language in languages for text_id in TextId]


def _translator(
    translations: Iterable[Translation],
    active_code: str,
    default: Language = _SPANISH,
) -> Translator:
    return Translator(_languages(default), translations, active_code)


def _warnings(caplog: pytest.LogCaptureFixture) -> list[str]:
    assert all(record.levelno == logging.WARNING for record in caplog.records)
    return [record.getMessage() for record in caplog.records]


def test_the_text_identifiers_are_the_ones_of_the_interface() -> None:
    """textos-multiidioma R1.1: every text of the game has its identifier.

    inicio-de-sesion R1.7: the texts of the log in screen have theirs too.
    """
    assert [text_id.value for text_id in TextId] == [
        "loading_creatures",
        "press_to_continue",
        "coming_soon",
        "unexpected_error",
        "log_in_title",
        "email_label",
        "password_label",
        "log_in_help",
        "credentials_required",
        "wrong_credentials",
        "too_many_attempts",
        "no_account",
    ]


@pytest.mark.parametrize("language", [_SPANISH, _ENGLISH], ids=lambda language: language.code)
@pytest.mark.parametrize("text_id", list(TextId))
def test_gives_the_text_of_the_active_language(language: Language, text_id: TextId) -> None:
    """textos-multiidioma R1.1: a text is obtained by its identifier and the active language."""
    translator = _translator(_all_of(_SPANISH, _ENGLISH), language.code)

    assert translator.text(text_id) == f"{language.code}:{text_id.value}"


def test_a_missing_translation_falls_back_to_the_default_language() -> None:
    """textos-multiidioma R3.1: the default language is used for the missing text only."""
    translations = [*_all_of(_SPANISH), _translation(_ENGLISH, TextId.PRESS_TO_CONTINUE)]
    translator = _translator(translations, "en-GB")

    assert translator.text(TextId.COMING_SOON) == "es-ES:coming_soon"
    assert translator.text(TextId.PRESS_TO_CONTINUE) == "en-GB:press_to_continue"


@pytest.mark.parametrize("text_id", list(TextId))
def test_a_language_without_translations_uses_the_default_one(text_id: TextId) -> None:
    """textos-multiidioma R3.1: the whole active language is missing."""
    translator = _translator(_all_of(_SPANISH), "en-GB")

    assert translator.text(text_id) == f"es-ES:{text_id.value}"


def test_the_fallback_is_the_default_language_not_the_first_one() -> None:
    """textos-multiidioma R3.1: the default language may not be the first of the list."""
    translator = _translator(_all_of(_ENGLISH), "es-ES", default=_ENGLISH)

    assert translator.text(TextId.COMING_SOON) == "en-GB:coming_soon"


@pytest.mark.parametrize("text_id", list(TextId))
def test_a_text_missing_in_both_languages_gives_the_identifier(text_id: TextId) -> None:
    """textos-multiidioma R3.2: without translations, the identifier is shown."""
    translator = _translator([], "en-GB")

    assert translator.text(text_id) == text_id.value


def test_a_text_missing_in_the_default_active_language_gives_the_identifier() -> None:
    """textos-multiidioma R3.2: the active language is the default one."""
    translator = _translator(_all_of(_ENGLISH), "es-ES")

    assert translator.text(TextId.COMING_SOON) == "coming_soon"


@pytest.mark.parametrize("code", ["fr-FR", "", "en-gb", "EN-GB"])
def test_an_unknown_code_uses_the_default_language(code: str) -> None:
    """textos-multiidioma R3.3: a code of no language activates the default one."""
    translator = _translator(_all_of(_SPANISH, _ENGLISH), code)

    assert translator.text(TextId.COMING_SOON) == "es-ES:coming_soon"


def test_nothing_is_logged_when_nothing_is_missing(caplog: pytest.LogCaptureFixture) -> None:
    """textos-multiidioma R3.4: without fallbacks, there are no warnings."""
    caplog.set_level(logging.DEBUG)
    translator = _translator(_all_of(_SPANISH, _ENGLISH), "en-GB")

    for text_id in TextId:
        translator.text(text_id)

    assert caplog.records == []


def test_a_missing_text_is_logged_only_once(caplog: pytest.LogCaptureFixture) -> None:
    """textos-multiidioma R3.4: one warning per case, with the code and the identifier."""
    caplog.set_level(logging.DEBUG)
    translator = _translator(_all_of(_SPANISH), "en-GB")

    texts = {translator.text(TextId.COMING_SOON) for _ in range(100)}

    assert texts == {"es-ES:coming_soon"}
    [warning] = _warnings(caplog)
    assert "en-GB" in warning
    assert "coming_soon" in warning


def test_each_missing_identifier_is_logged(caplog: pytest.LogCaptureFixture) -> None:
    """textos-multiidioma R3.4: two missing identifiers are two cases."""
    caplog.set_level(logging.DEBUG)
    translator = _translator(_all_of(_SPANISH), "en-GB")

    for _ in range(3):
        translator.text(TextId.COMING_SOON)
        translator.text(TextId.PRESS_TO_CONTINUE)

    first, second = _warnings(caplog)
    assert "en-GB" in first
    assert "coming_soon" in first
    assert "en-GB" in second
    assert "press_to_continue" in second


def test_a_text_missing_in_both_languages_is_logged_for_each(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """textos-multiidioma R3.4: missing in the active and in the default language."""
    caplog.set_level(logging.DEBUG)
    translator = _translator([], "en-GB")

    for _ in range(3):
        translator.text(TextId.COMING_SOON)

    warnings = _warnings(caplog)
    assert len(warnings) == 2
    assert all("coming_soon" in warning for warning in warnings)
    assert sum("en-GB" in warning for warning in warnings) == 1
    assert sum("es-ES" in warning for warning in warnings) == 1


def test_a_text_missing_in_the_default_active_language_is_logged_once(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """textos-multiidioma R3.4: the default and the active language are a single case."""
    caplog.set_level(logging.DEBUG)
    translator = _translator([], "es-ES")

    for _ in range(3):
        translator.text(TextId.COMING_SOON)

    [warning] = _warnings(caplog)
    assert "es-ES" in warning
    assert "coming_soon" in warning


@pytest.mark.parametrize("code", ["fr-FR", "en-gb"])
def test_an_unknown_code_is_logged_only_once(code: str, caplog: pytest.LogCaptureFixture) -> None:
    """textos-multiidioma R3.4: the unknown language is logged once, with its code only."""
    caplog.set_level(logging.DEBUG)
    translator = _translator(_all_of(_SPANISH, _ENGLISH), code)

    for _ in range(3):
        for text_id in TextId:
            translator.text(text_id)

    [warning] = _warnings(caplog)
    assert code in warning
    assert not any(text_id.value in warning for text_id in TextId)


def test_an_empty_code_is_logged_only_once(caplog: pytest.LogCaptureFixture) -> None:
    """textos-multiidioma R3.4: an empty code is an unknown language too."""
    caplog.set_level(logging.DEBUG)
    translator = _translator(_all_of(_SPANISH, _ENGLISH), "")

    for _ in range(3):
        translator.text(TextId.COMING_SOON)

    assert len(_warnings(caplog)) == 1


def test_an_unknown_code_and_a_missing_text_are_two_cases(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """textos-multiidioma R3.4: the unknown language and the missing text are both logged."""
    caplog.set_level(logging.DEBUG)
    translator = _translator([], "fr-FR")

    for _ in range(3):
        assert translator.text(TextId.COMING_SOON) == "coming_soon"

    language_warning, text_warning = _warnings(caplog)
    assert "fr-FR" in language_warning
    assert "es-ES" in text_warning
    assert "coming_soon" in text_warning


@pytest.mark.parametrize(
    "foreign",
    [
        Language(code="fr-FR", name="Français"),
        Language(code="es-ES", name="Castellano"),
    ],
    ids=["unknown_code", "same_code_other_name"],
)
def test_a_translation_of_a_foreign_language_is_rejected(foreign: Language) -> None:
    """textos-multiidioma R4.6: the language of a translation has to be in the list."""
    translations = [
        *_all_of(_SPANISH, _ENGLISH),
        Translation(foreign, TextId.COMING_SOON, "SECRET-VALUE"),
    ]

    with pytest.raises(ValueError) as error:
        _translator(translations, "es-ES")

    message = str(error.value)
    assert foreign.code not in message
    assert foreign.name not in message
    assert "SECRET-VALUE" not in message


def test_a_single_use_iterable_of_translations_is_read() -> None:
    """textos-multiidioma R4.6: validating the catalog does not lose its translations."""
    translator = _translator(iter(_all_of(_SPANISH, _ENGLISH)), "en-GB")

    for text_id in TextId:
        assert translator.text(text_id) == f"en-GB:{text_id.value}"


def test_a_foreign_language_in_a_single_use_iterable_is_rejected() -> None:
    """textos-multiidioma R4.6: a generator of translations is validated too."""
    french = Language(code="fr-FR", name="Français")
    translations = (_translation(language, TextId.COMING_SOON) for language in (_SPANISH, french))

    with pytest.raises(ValueError):
        _translator(translations, "es-ES")


def test_an_equal_language_of_the_list_is_accepted() -> None:
    """textos-multiidioma R4.6: a language of the list is matched by value, not by object."""
    spanish_again = Language(code="es-ES", name="Español")
    translator = _translator([_translation(spanish_again, TextId.COMING_SOON)], "es-ES")

    assert translator.text(TextId.COMING_SOON) == "es-ES:coming_soon"


def test_a_text_missing_only_in_the_default_language_is_not_a_fallback(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """textos-multiidioma R3.4: without using an alternative, there are no warnings."""
    caplog.set_level(logging.DEBUG)
    translator = _translator(_all_of(_ENGLISH), "en-GB")

    for text_id in TextId:
        assert translator.text(text_id) == f"en-GB:{text_id.value}"

    assert caplog.records == []
