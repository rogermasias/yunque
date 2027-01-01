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
    Translation(SPANISH, TextId.LOG_IN_TITLE, "Iniciar sesión"),
    Translation(SPANISH, TextId.EMAIL_LABEL, "Correo"),
    Translation(SPANISH, TextId.PASSWORD_LABEL, "Contraseña"),
    Translation(SPANISH, TextId.LOG_IN_HELP, "Tab cambia de campo. Intro entra."),
    Translation(SPANISH, TextId.CREDENTIALS_REQUIRED, "Escribe el correo y la contraseña"),
    Translation(SPANISH, TextId.WRONG_CREDENTIALS, "Correo o contraseña incorrectos"),
    Translation(SPANISH, TextId.TOO_MANY_ATTEMPTS, "Demasiados intentos. Segundos de espera:"),
    Translation(SPANISH, TextId.NO_ACCOUNT, "No hay ninguna cuenta configurada"),
    Translation(ENGLISH, TextId.LOADING_CREATURES, "Loading creatures"),
    Translation(ENGLISH, TextId.PRESS_TO_CONTINUE, "Press Enter to continue"),
    Translation(ENGLISH, TextId.COMING_SOON, "Coming soon"),
    Translation(ENGLISH, TextId.UNEXPECTED_ERROR, "Something went wrong. Press Esc to quit."),
    Translation(ENGLISH, TextId.LOG_IN_TITLE, "Log in"),
    Translation(ENGLISH, TextId.EMAIL_LABEL, "Email"),
    Translation(ENGLISH, TextId.PASSWORD_LABEL, "Password"),
    Translation(ENGLISH, TextId.LOG_IN_HELP, "Tab switches field. Enter logs in."),
    Translation(ENGLISH, TextId.CREDENTIALS_REQUIRED, "Enter your email and password"),
    Translation(ENGLISH, TextId.WRONG_CREDENTIALS, "Wrong email or password"),
    Translation(ENGLISH, TextId.TOO_MANY_ATTEMPTS, "Too many attempts. Seconds to wait:"),
    Translation(ENGLISH, TextId.NO_ACCOUNT, "No account is set up"),
)
