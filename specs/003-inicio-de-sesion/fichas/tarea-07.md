# Ficha — inicio-de-sesion, tarea 07

**Spec:** `specs/003-inicio-de-sesion/` · **Tarea:** 07 de `tasks.md` · **Fecha:** 2027-01-01 · **Usuario:** `rogermasias` · **Aprobada por:** `rogermasias` (actualizar los tests que fijan la lista de textos)

## Objetivo

La pantalla de inicio de sesión, con sus ocho textos en los dos idiomas. Todavía no se conecta al juego (tarea 8).

## Criterios

Texto literal de `requirements.md`:

- `inicio-de-sesion R1.3`: SI los datos enviados no corresponden a ninguna Cuenta, EL Sistema DEBERÁ seguir en la Pantalla_De_Inicio_De_Sesión y mostrar `wrong_credentials`.
- `inicio-de-sesion R1.4`: SI el Jugador envía con algún campo vacío, EL Sistema DEBERÁ mostrar `credentials_required`, sin contarlo como Intento_Fallido.
- `inicio-de-sesion R1.5`: MIENTRAS el Jugador no haya entrado, EL Sistema DEBERÁ impedir el paso a la pantalla provisional.
- `inicio-de-sesion R1.7`: MIENTRAS se muestre la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ mostrar sus textos en el Idioma_Activo.
- `inicio-de-sesion R2.1`: CUANDO se abra la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ poner el campo del Correo como Campo_Activo.
- `inicio-de-sesion R2.3`: CUANDO el Jugador pulse Tab, EL Sistema DEBERÁ cambiar de Campo_Activo y señalar cuál es.
- `inicio-de-sesion R2.5`: CUANDO el Jugador pulse Intro, EL Sistema DEBERÁ enviar los datos desde cualquiera de los dos campos.
- `inicio-de-sesion R4.3`: MIENTRAS no haya ninguna Cuenta, EL Sistema DEBERÁ mostrar `no_account` en la Pantalla_De_Inicio_De_Sesión.
- `inicio-de-sesion R5.4`: CUANDO se comprueben unos datos, EL Sistema DEBERÁ vaciar el campo de la Contraseña, sean correctos o no.
- `inicio-de-sesion R6.1`: EL Sistema DEBERÁ mostrar el mismo mensaje cuando el Correo no existe y cuando la Contraseña no es correcta.
- `inicio-de-sesion R6.5`: MIENTRAS dure la Espera, EL Sistema DEBERÁ no comprobar ningún dato y mostrar `too_many_attempts` con los segundos que faltan.

Además, de los campos (componente de la tarea 6): 254 caracteres el correo y 128 la contraseña, que va oculta (R2.6 y R2.7).

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `domain` | `core/src/yunque_core/email_address.py` | Existente | `_MAX_LENGTH` pasa a ser público, `MAX_EMAIL_LENGTH`, para no repetir el 254 |
| `application` | `application/translator.py` | Existente | Ocho `TextId` nuevos, al final, en el orden de la tabla del glosario |
| `infrastructure` | `infrastructure/builtin_translations.py` | Existente | Los ocho textos en `es-ES` y `en-US`, literales de la tabla del glosario de `requirements.md` |
| `presentation` | `presentation/scenes/log_in_scene.py` | Nuevo | `LogInScene` |
| `presentation` | `presentation/layout.py` | Existente | Posiciones y colores del formulario |
| tests | `game/tests/unit/test_log_in_scene.py` | Nuevo | — |
| tests | `game/tests/integration/test_log_in_scene_texts.py` | Nuevo | — |
| tests | `unit/test_translator.py`, `integration/test_builtin_translations.py` | Existentes | Solo se añaden los textos nuevos a lo esperado |

## Interfaz

```python
MAX_EMAIL_LENGTH: Final = 254                       # email_address.py

class LogInScene:                                   # log_in_scene.py
    def __init__(self, log_in: LogIn, translator: Translator,
                 next_scene: Callable[[], Scene]) -> None: ...
    def update(self, input_state: InputState) -> Scene | None: ...
    def draw(self, screen: Screen) -> None: ...

# layout.py
FORM_X = 32; FORM_WIDTH = 192; FIELD_HEIGHT = 14
EMAIL_LABEL_Y = 48; EMAIL_FIELD_Y = 60; PASSWORD_LABEL_Y = 82; PASSWORD_FIELD_Y = 94
FORM_MESSAGE_Y = 124; HELP_Y = 160
FIELD_BORDER_COLOR = 5; ACTIVE_FIELD_BORDER_COLOR = 10
```

- `update`, en este orden: `next_field` cambia de campo; `erase` y `text` van al campo activo; con `submit`, llama a `log_in.execute(correo, contraseña)`. `confirm` no se usa (Espacio confirma y además escribe).
- Con `LoggedIn` devuelve `next_scene()`, que no se llama en ningún otro caso. En los demás, `None`.
- La contraseña se vacía cuando se han comprobado los datos (`LoggedIn` y `WrongCredentials`). El correo se queda. Con `MissingData`, `MustWait` y `NoAccounts` no se comprueba nada y no se vacía.
- `draw`: `log_in_title` centrado en `TITLE_Y`; `email_label` y `password_label` en `FORM_X`; los dos campos con `draw_text_field`; un solo mensaje centrado en `FORM_MESSAGE_Y`; `log_in_help` centrado en `HELP_Y`.
- El mensaje, por este orden: sin cuentas, `no_account`; con espera (`remaining_seconds() > 0`), `too_many_attempts`, un espacio y los segundos; si el último envío dio `MissingData`, `credentials_required`; si dio `WrongCredentials`, `wrong_credentials`; si no, nada.
- La escena no escribe en el log.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R1.3, R6.1 | Unitario | `wrong_credentials` en pantalla | Correo desconocido, no válido y contraseña mala, igual |
| R1.4 | Unitario | `credentials_required`, sin contar fallo | Cada campo vacío y los dos; muchos envíos vacíos no provocan espera |
| R1.5 | Unitario | Solo `LoggedIn` cambia de escena | Espacio (`confirm` y texto) no envía |
| R1.7 | Unitario e integración | Textos en `es-ES` y `en-US` | Caben en los 256 píxeles con la fuente del juego, también la espera con `300` |
| R2.1, R2.3 | Unitario | Foco inicial en el correo; Tab alterna y se ve en el borde | Varios Tab |
| R2.5 | Unitario | Intro envía desde los dos campos | Texto e Intro en el mismo fotograma |
| R2.6, R2.7 | Unitario | Contraseña con asteriscos; 254 y 128 en la escena real | — |
| R4.3 | Unitario | `no_account` sin cuentas, desde el primer fotograma | Enviar sin cuentas |
| R5.4 | Seguridad | La contraseña se vacía al acertar y al fallar; el correo se queda | No se vacía si no se comprobó; ningún dato en el log |
| R6.5 | Unitario | La espera con los segundos que faltan, que bajan; al acabar desaparece | Enviar durante la espera no comprueba (`verify` no se llama) |

Los tests usan el `LogIn` real, con un almacén y un `PasswordHasher` falsos y un reloj falso.

## Fuera de alcance

- `main.py` y cómo arrancar (tarea 8).

## Seguridad

La escena maneja el correo y la contraseña. Controles: contraseña oculta y vaciada tras comprobar (A04), mismo mensaje sea cual sea el fallo (A07), nada en el log (A09) y solo `LoggedIn` deja pasar (A10).

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea una escena y cruza capas |
| `evaluador-seguridad` | Sí | Usuarios y contraseñas |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | `generador` | `LogInScene` sin comportamiento | — |
| 0 | Rojo | `tester` | 53 tests fallan por el comportamiento | — |
| 0 | Verde | `generador` | 1114 tests en verde | — |
| 0 | Verificación | `tester` | 5 tests más; 1119 en verde | F1 |
| 0 | Panel | `evaluador`, `evaluador-arquitectura`, `evaluador-seguridad` | Arquitectura y seguridad, sin hallazgos | F1 (`evaluador`) |
| 1 | Corrección | `generador` y `tester` | `TextId` con `enum.auto()`; las etiquetas de la contraseña, añadidas aparte en dos tests | — |
| 1 | Revisión | `tester` y los tres evaluadores | 1119 tests, cobertura total del 99,91 % y del 100 % en `core/`, quality gate en verde | Ninguno |

**Veredictos del verificador:**

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|
| F1 | Confirmado (importante) | detect-secrets tomaba las etiquetas «Contraseña» y «Password» de dos tests por secretos y habría bloqueado el commit | Corregido sin excepciones: ni `pragma` ni `nosec`, y el baseline no cambia |

**Pendiente para el autor:**

- Como se aprobó, los dos tests de la spec 002 que fijan la lista de textos ganan los ocho nuevos; no se quita ninguna comprobación.
- Menor: en esos tests y en `test_log_in_scene.py` no hay un comentario que explique por qué las etiquetas de la contraseña van aparte.
- Menor: el orden entre borrar y escribir en un mismo fotograma no lo fija ningún test.
- Menor: los dobles de test se repiten en varios ficheros.
- Al terminar una espera vuelve a verse `wrong_credentials`, como dice la ficha.
- La única rama sin cubrir es la salida imposible de un `match` que ya cubre todos los casos.

**Commit de la tarea:** `feat: pantalla de inicio de sesión`
