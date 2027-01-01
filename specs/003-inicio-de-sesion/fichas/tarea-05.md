# Ficha — inicio-de-sesion, tarea 05

**Spec:** `specs/003-inicio-de-sesion/` · **Tarea:** 05 de `tasks.md` · **Fecha:** 2026-12-31 · **Usuario:** `rogermasias` · **Aprobada por:** no hizo falta cambiar la spec

## Objetivo

Guardar las cuentas en memoria y crear la cuenta de desarrollo a partir de dos variables de entorno, con su `.env.example`.

## Criterios

Texto literal de `requirements.md`:

- `inicio-de-sesion R3.5`: SI dos Cuentas tienen el mismo Correo normalizado, EL Sistema DEBERÁ rechazar el conjunto de Cuentas.
- `inicio-de-sesion R4.1`: CUANDO arranque el juego, EL Sistema DEBERÁ crear la Cuenta_De_Desarrollo con `YUNQUE_DEV_EMAIL` y `YUNQUE_DEV_PASSWORD`.
- `inicio-de-sesion R4.2`: SI falta alguna de las dos variables, está vacía, el Correo no es válido o la Contraseña pasa de 128 caracteres, EL Sistema DEBERÁ abrirse sin ninguna Cuenta y registrar en el log qué variable falla, sin su valor.
- `inicio-de-sesion R4.4`: EL Repositorio DEBERÁ incluir un `.env.example` con el nombre de las dos variables y sin valores, y excluir `.env`.
- `inicio-de-sesion R5.3`: EL Sistema DEBERÁ no escribir nunca la Contraseña, el Hash_De_Contraseña ni el Correo en el log ni en los mensajes de error.

El "arranque" de R4.1 (que `main.py` llame a estas piezas) es de la tarea 8.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `infrastructure` | `game/src/yunque/infrastructure/in_memory_credential_store.py` | Nuevo | `InMemoryCredentialStore`, que cumple el puerto `CredentialStore` |
| `infrastructure` | `game/src/yunque/infrastructure/development_account.py` | Nuevo | La cuenta de desarrollo, desde las variables |
| raíz | `.env.example` | Nuevo | Los nombres de las dos variables, sin valores |
| tests | `game/tests/integration/test_in_memory_credential_store.py`, `test_development_account.py` | Nuevos | — |

`.gitignore` ya excluye `.env` y permite `.env.example`: no se toca.

## Interfaz

```python
# in_memory_credential_store.py
class DuplicateAccountError(ValueError): ...

class InMemoryCredentialStore:
    def __init__(self, credentials: Iterable[Credential]) -> None: ...   # DuplicateAccountError
    def find(self, email: EmailAddress) -> Credential | None: ...
    def is_empty(self) -> bool: ...

# development_account.py
EMAIL_VARIABLE: Final = "YUNQUE_DEV_EMAIL"
PASSWORD_VARIABLE: Final = "YUNQUE_DEV_PASSWORD"

def development_credentials(environment: Mapping[str, str], hasher: PasswordHasher) -> Credential | None: ...
```

- El almacén copia las cuentas que recibe. El error por correo repetido no contiene el correo ni el hash.
- El módulo no lee `os.environ`: recibe el diccionario.
- El identificador del usuario es un UUID aleatorio (`uuid4`).
- Si algo falla, devuelve `None` y registra un aviso (`WARNING`) por cada variable que falle, con su nombre y el motivo, nunca el valor ni el texto de una excepción. Si fallan las dos, se nombran las dos.
- "Vacía" es la cadena vacía. Una contraseña solo de espacios vale; un correo solo de espacios no es válido.
- La variable ausente se trata antes de llamar a `EmailAddress.parse`.
- El límite es `MAX_PASSWORD_LENGTH` de `application/password_hasher.py`, en caracteres del texto recibido.
- Una contraseña que no se puede codificar en UTF-8 (`Argon2PasswordHasher.hash` lanza `ValueError`) es una variable no válida: es el "no es válida" del punto de duda 1. El error de la biblioteca no se registra ni se encadena.
- Con una variable no válida no se llama a `hash`.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R3.5 | Integración | Dos cuentas con el mismo correo se rechazan | Mismo correo con otras mayúsculas y espacios; correos distintos valen; conjunto vacío |
| R4.1 | Integración | Con las dos variables, sale una credencial con el correo normalizado y el hash de la contraseña; el almacén la encuentra | Dos llamadas dan identificadores distintos; la contraseña no se normaliza ni se recorta antes del `hash`; cambios posteriores en la lista de entrada no afectan al almacén |
| R4.2 | Integración | Sin cuenta y con el log nombrando la variable | Cada variable ausente y vacía; las dos; correo no válido y de solo espacios; 128 y 129 caracteres; contraseña no codificable |
| R4.4 | Integración | `.env.example` existe con las dos variables y sin valores; `.gitignore` excluye `.env` y no `.env.example` | — |
| R5.3 | Seguridad | Ni correo, ni contraseña, ni hash en logs, errores o `repr` | En cada caso de fallo y en el de correo repetido, incluidas las excepciones encadenadas |

Los tests usan un `PasswordHasher` falso y rápido, salvo uno de extremo a extremo con `Argon2PasswordHasher` (incluida la contraseña no codificable). Correos `example.com` y contraseñas inventadas.

## Fuera de alcance

- `main.py`, la lectura de `os.environ` y cómo arrancar (tarea 8).
- La pantalla y el aviso `no_account` (tarea 7).
- Longitud mínima de la contraseña.

## Seguridad

Entra la configuración del entorno, con un correo y una contraseña. Controles de `design.md`: validación y denegación por defecto (A10), nada sensible en logs, errores ni `repr` (A09) y ninguna contraseña en el repositorio (A02).

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea dos módulos y un adaptador de un puerto |
| `evaluador-seguridad` | Sí | Toca configuración, usuarios y contraseñas |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Dos módulos sin lógica | — |
| 0 | Rojo | tester | 46 tests fallan: la interfaz sin lógica y sin `.env.example` | — |
| 0 | Verde y refactor | generador | 943 tests, cobertura del 100 % | — |
| 0 | Verificación | tester | 948 tests, quality gate en verde | T1 y T2 (menores) |
| 0 | Evaluación | evaluador | R3.5, R4.1, R4.2, R4.4 y R5.3 cumplidos | H1 (importante) |
| 0 | Evaluación | evaluador-arquitectura | 7 contratos en verde | Ninguno |
| 0 | Evaluación | evaluador-seguridad | Controles de A02, A04, A09 y A10 | H1 (importante) |
| 0 | Verificación de hallazgos | verificador | H1 confirmado | — |
| 1 | Corrección | tester (el fichero es un test) | Las dos aserciones, en una | — |
| 1 | Verificación y evaluación | tester, evaluador, arquitectura y seguridad | Quality gate en verde y detect-secrets limpio | Ninguno |

**Veredictos del verificador:**

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|
| H1 | Confirmado (importante) | detect-secrets marcaba como secreto el nombre de la variable en `test_development_account.py` (falso positivo) y habría bloqueado el commit | El tester unió las dos aserciones, sin debilitar el test ni añadir excepciones |

**Pendiente para el autor** (no bloquean):
- **T1 (menor, para la tarea 8):** `uv run --env-file` sustituye `$NOMBRE` y corta el valor en ` #` si va sin comillas. La contraseña tiene que ir entre comillas simples y sin comilla simple dentro: hay que decirlo en `.env.example` o en las instrucciones de arranque.
- **T2 (menor, fuera de spec):** una contraseña con un tabulador o un salto de línea crea la cuenta, pero no se puede teclear. Solo deniega.
- Los tests comprueban qué variable nombra el log, pero no el motivo.

**Nota para las siguientes tareas:** `pre-commit run --all-files` no analiza los ficheros sin añadir a Git.

**Commit de la tarea:** `feat: cuentas en memoria y cuenta de desarrollo`
