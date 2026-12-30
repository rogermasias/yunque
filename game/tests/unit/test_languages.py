"""Unit tests for the languages of the game."""

from dataclasses import FrozenInstanceError, replace

import pytest

from yunque.application.languages import Language, Languages


def _spanish() -> Language:
    return Language(code="es-ES", name="Español")


def _english() -> Language:
    return Language(code="en-GB", name="English")


def test_all_keeps_the_order_of_the_languages() -> None:
    """textos-multiidioma R4.1: the list keeps every language, in the order received."""
    languages = Languages([_spanish(), _english()], default=_spanish())

    assert languages.all == (_spanish(), _english())


def test_each_language_has_its_code_and_name() -> None:
    """textos-multiidioma R4.1: each language has its code and its name."""
    language = Language(code="es-ES", name="Español")

    assert (language.code, language.name) == ("es-ES", "Español")


def test_default_is_the_one_received() -> None:
    """textos-multiidioma R4.1: one of the languages is the default one."""
    languages = Languages([_spanish(), _english()], default=_english())

    assert languages.default == _english()


def test_a_single_language_is_a_valid_list() -> None:
    """textos-multiidioma R4.1: a list of one language, which is its default."""
    languages = Languages([_spanish()], default=_spanish())

    assert languages.all == (_spanish(),)
    assert languages.default == _spanish()


def test_all_does_not_change_when_the_input_list_changes() -> None:
    """textos-multiidioma R4.1: the list is a copy of the input sequence."""
    source = [_spanish()]
    languages = Languages(source, default=_spanish())

    source.append(_english())
    source.remove(_spanish())

    assert languages.all == (_spanish(),)
    assert languages.find("en-GB") is None


def test_find_returns_the_language_with_that_code() -> None:
    """textos-multiidioma R4.1: a language is found by its code."""
    languages = Languages([_spanish(), _english()], default=_spanish())

    assert languages.find("en-GB") == _english()


@pytest.mark.parametrize("code", ["fr-FR", "en-gb", "EN-GB", "en", "", " en-GB"])
def test_find_returns_none_for_an_unknown_code(code: str) -> None:
    """textos-multiidioma R4.1: only the exact code is found, without changing case."""
    languages = Languages([_spanish(), _english()], default=_spanish())

    assert languages.find(code) is None


@pytest.mark.parametrize("field", ["code", "name"])
def test_a_language_cannot_be_modified(field: str) -> None:
    """textos-multiidioma R4.1: a language is immutable."""
    language = Language(code="es-ES", name="Español")

    with pytest.raises(FrozenInstanceError):
        setattr(language, field, "en-GB")


@pytest.mark.parametrize(
    "code",
    [
        "es",
        "ES-ES",
        "es-es",
        "es_ES",
        "spa-ES",
        "es-ESP",
        "",
        "  ",
        " es-ES",
        "es-ES ",
        "es ES",
        "es-ES\n",
        "ñs-ES",
        "es-ÉS",
        # Cyrillic lookalikes of "es" and "ES"
        "\u0435\u0455-ES",
        "es-\u0415\u0405",
    ],
)
def test_a_code_without_the_right_form_is_rejected(code: str) -> None:
    """textos-multiidioma R4.2: a code without the form of a language code is rejected."""
    with pytest.raises(ValueError, match="code"):
        Language(code=code, name="Español")


@pytest.mark.parametrize("code", [1234, None, b"es-ES"])
def test_a_code_that_is_not_text_is_rejected(code: object) -> None:
    """textos-multiidioma R4.2: a code that is not text is rejected with ValueError."""
    with pytest.raises(ValueError, match="code"):
        Language(code=code, name="Español")  # type: ignore[arg-type]


@pytest.mark.parametrize("code", ["spa-ES", "es_ES", "SECRET-VALUE", 987654])
def test_the_code_error_does_not_show_the_value(code: object) -> None:
    """textos-multiidioma R4.2: the error names the field, without its value."""
    with pytest.raises(ValueError) as error:
        Language(code=code, name="Español")  # type: ignore[arg-type]

    message = str(error.value)
    assert "code" in message
    assert str(code) not in message


def test_only_the_form_of_the_code_is_checked() -> None:
    """textos-multiidioma R4.2: a well formed code that is not in ISO is accepted."""
    language = Language(code="xx-ZZ", name="Unknown")

    assert language.code == "xx-ZZ"


@pytest.mark.parametrize("name", ["", " ", "   ", "\t\n", None, 1234, b"English"])
def test_a_language_without_name_is_rejected(name: object) -> None:
    """textos-multiidioma R4.3: an empty, blank or non text name is rejected."""
    with pytest.raises(ValueError, match="name"):
        Language(code="es-ES", name=name)  # type: ignore[arg-type]


def test_the_name_error_does_not_show_the_value() -> None:
    """textos-multiidioma R4.3: the error names the field, without its value."""
    with pytest.raises(ValueError) as error:
        Language(code="es-ES", name=987654)  # type: ignore[arg-type]

    message = str(error.value)
    assert "name" in message
    assert "987654" not in message


@pytest.mark.parametrize("name", ["Español", "Castellano"])
def test_two_languages_with_the_same_code_are_rejected(name: str) -> None:
    """textos-multiidioma R4.4: a list with a repeated code is rejected."""
    languages = [_spanish(), _english(), Language(code="es-ES", name=name)]

    with pytest.raises(ValueError, match="code") as error:
        Languages(languages, default=languages[0])

    assert "es-ES" not in str(error.value)


def test_a_default_language_outside_the_list_is_rejected() -> None:
    """textos-multiidioma R4.5: the default language has to be in the list."""
    languages = [_spanish()]
    default = _english()

    with pytest.raises(ValueError, match="default"):
        Languages(languages, default=default)


def test_an_empty_list_is_rejected() -> None:
    """textos-multiidioma R4.5: an empty list cannot contain the default language."""
    default = _spanish()

    with pytest.raises(ValueError):
        Languages([], default=default)


def test_a_default_with_the_same_code_but_other_name_is_rejected() -> None:
    """textos-multiidioma R4.5: the default language is matched by equality."""
    languages = [_spanish(), _english()]
    default = Language(code="es-ES", name="Castellano")

    with pytest.raises(ValueError, match="default"):
        Languages(languages, default=default)


def test_a_copy_with_an_invalid_code_is_rejected() -> None:
    """textos-multiidioma R4.2: a language copied with another code is validated too."""
    with pytest.raises(ValueError, match="code"):
        replace(_spanish(), code="es")


def test_a_copy_without_name_is_rejected() -> None:
    """textos-multiidioma R4.3: a language copied with a blank name is rejected."""
    with pytest.raises(ValueError, match="name"):
        replace(_spanish(), name=" ")


@pytest.mark.parametrize("name", ["\u00a0", "\u2003\u3000", "\r\n"])
def test_a_name_of_unicode_blanks_is_rejected(name: str) -> None:
    """textos-multiidioma R4.3: a name made only of any kind of space is no name."""
    with pytest.raises(ValueError, match="name"):
        Language(code="es-ES", name=name)


def test_the_default_error_does_not_show_the_value() -> None:
    """textos-multiidioma R4.5: the error names the field, without its value."""
    default = Language(code="fr-FR", name="SECRET-VALUE")

    with pytest.raises(ValueError, match="default") as error:
        Languages([_spanish()], default=default)

    message = str(error.value)
    assert "fr-FR" not in message
    assert "SECRET-VALUE" not in message
