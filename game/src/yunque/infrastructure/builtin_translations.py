"""Languages and translations that come with the game."""

from typing import Final

from yunque.application.languages import Language, Languages
from yunque.application.translator import TextId, Translation

SPANISH: Final = Language("es-ES", "Español")
ENGLISH: Final = Language("en-US", "English")
LANGUAGES: Final = Languages((SPANISH, ENGLISH), default=SPANISH)
TRANSLATIONS: Final[tuple[Translation, ...]] = (
    Translation(SPANISH, TextId.LOADING_CREATURES, "Cargando criaturas"),
    Translation(SPANISH, TextId.PRESS_TO_CONTINUE, "Pulsa Intro para continuar"),
    Translation(SPANISH, TextId.COMING_SOON, "Próximamente"),
    Translation(SPANISH, TextId.UNEXPECTED_ERROR, "Ha ocurrido un error. Pulsa Esc para salir."),
    Translation(ENGLISH, TextId.LOADING_CREATURES, "Loading creatures"),
    Translation(ENGLISH, TextId.PRESS_TO_CONTINUE, "Press Enter to continue"),
    Translation(ENGLISH, TextId.COMING_SOON, "Coming soon"),
    Translation(ENGLISH, TextId.UNEXPECTED_ERROR, "Something went wrong. Press Esc to quit."),
)
