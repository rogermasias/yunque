# Ficha — inicio-de-sesion, tarea 03

**Spec:** `specs/003-inicio-de-sesion/` · **Tarea:** 03 de `tasks.md` · **Fecha:** 2026-12-30 · **Usuario:** `rogermasias`

## Objetivo

Crear los puertos de las cuentas y del hash de contraseñas, y el caso de uso `LogIn`, que decide si unos datos dejan entrar.

## Criterios

Texto literal de `requirements.md`:

- `inicio-de-sesion R1.4`: SI el Jugador envía con algún campo vacío, EL Sistema DEBERÁ mostrar `credentials_required`, sin contarlo como Intento_Fallido.
- `inicio-de-sesion R3.3`: SI el Jugador envía un Correo que no es válido, EL Sistema DEBERÁ responder como en el criterio 3 del requisito 1.
- `inicio-de-sesion R5.3`: EL Sistema DEBERÁ no escribir nunca la Contraseña, el Hash_De_Contraseña ni el Correo en el log ni en los mensajes de error.
- `inicio-de-sesion R5.5`: SI un Hash_De_Contraseña está dañado o no se puede comprobar, EL Sistema DEBERÁ denegar la entrada y registrarlo en el log, sin su valor.
- `inicio-de-sesion R6.1`: EL Sistema DEBERÁ mostrar el mismo mensaje cuando el Correo no existe y cuando la Contraseña no es correcta.
- `inicio-de-sesion R6.2`: SI el Correo no existe o no es válido, EL Sistema DEBERÁ hacer igualmente una comprobación con Argon2id y los mismos parámetros, para que el tiempo de respuesta no revele qué Correos existen.
- `inicio-de-sesion R6.5`: MIENTRAS dure la Espera, EL Sistema DEBERÁ no comprobar ningún dato y mostrar `too_many_attempts` con los segundos que faltan.

Los mensajes en pantalla son de la tarea 7: aquí cada caso es un tipo de resultado.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `application` | `game/src/yunque/application/credential_store.py` | Nuevo | `Credential` y el puerto `CredentialStore` |
| `application` | `game/src/yunque/application/password_hasher.py` | Nuevo | El puerto `PasswordHasher`, `UnreadableHashError` y `MAX_PASSWORD_LENGTH` |
| `application` | `game/src/yunque/application/log_in.py` | Nuevo | `LogIn` y sus resultados |
| tests | `game/tests/unit/test_log_in.py` | Nuevo | Los tests de la tabla, con dobles de los dos puertos y un reloj falso |

Usa `yunque_core.email_address.EmailAddress`, `yunque_core.user.User` y `yunque.application.attempt_limiter.AttemptLimiter`.

## Interfaz

```python
# credential_store.py
@dataclass(frozen=True)
class Credential:
    user: User
    password_hash: str = field(repr=False)

class CredentialStore(Protocol):
    def find(self, email: EmailAddress) -> Credential | None: ...
    def is_empty(self) -> bool: ...

# password_hasher.py
MAX_PASSWORD_LENGTH: Final = 128

class UnreadableHashError(Exception): ...

class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...
    def verify(self, password_hash: str, password: str) -> bool: ...   # UnreadableHashError

# log_in.py
@dataclass(frozen=True)
class LoggedIn:
    user: User
@dataclass(frozen=True)
class WrongCredentials: ...
@dataclass(frozen=True)
class MissingData: ...
@dataclass(frozen=True)
class MustWait:
    seconds: int
@dataclass(frozen=True)
class NoAccounts: ...

LogInResult = LoggedIn | WrongCredentials | MissingData | MustWait | NoAccounts

class LogIn:
    def __init__(self, credentials: CredentialStore, hasher: PasswordHasher,
                 limiter: AttemptLimiter) -> None: ...
    @property
    def has_accounts(self) -> bool: ...
    def remaining_seconds(self) -> int: ...
    def execute(self, email: str, password: str) -> LogInResult: ...
```

Comportamiento de `execute`, en este orden:
1. Sin cuentas, `NoAccounts`. En plena Espera, `MustWait` con los segundos que faltan. Con el correo o la contraseña vacíos (`""`), `MissingData`. En los tres casos no llama a `verify` ni toca el limitador. Un correo de solo espacios no está vacío: es un correo no válido.
2. Busca la credencial con `EmailAddress.parse`. Si el correo no es válido o no existe, usa un **hash de relleno**, calculado con `hasher.hash` una sola vez, al crear `LogIn`.
3. Llama a `verify` exactamente una vez.
4. Devuelve `LoggedIn` solo si **había credencial y** la contraseña coincide. Acertar el hash de relleno no sirve.
5. Si falla, `limiter.record_failure()` y `WrongCredentials` (también en el fallo que inicia la Espera). Si entra, `limiter.reset()`.

Además:
- Una contraseña de más de `MAX_PASSWORD_LENGTH` caracteres se trata como incorrecta: `verify` se llama una vez, contra el hash de relleno y con los primeros 128 caracteres, y su resultado se ignora. Cuenta como fallo.
- Si `verify` lanza `UnreadableHashError`, deniega (`WrongCredentials`, cuenta como fallo) y lo registra con nivel de error, **sin** `exc_info` ni el hash.
- El log registra que alguien ha entrado, que ha fallado, que empieza una espera o que un hash no se puede leer, sin correo, contraseña, hash ni identificador.
- `has_accounts` es `not credentials.is_empty()`.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| — (R1.2, base) | Unitario | Datos correctos: `LoggedIn` con su usuario; el limitador queda a cero | Correo con mayúsculas y espacios alrededor; 128 caracteres de contraseña |
| R1.4 | Unitario | Campos vacíos: `MissingData`, sin `verify` ni fallo | Uno, otro y los dos; 5 envíos vacíos no provocan espera; contraseña de solo espacios sí se comprueba |
| R3.3, R6.1 | Seguridad | Correo desconocido, no válido y contraseña incorrecta: el mismo resultado | Correo de solo espacios |
| R6.2 | Seguridad | Exactamente una llamada a `verify` en todos esos casos, contra el hash de relleno si no hay credencial; `hash` se llama una sola vez, al construir | Acertar el hash de relleno (un doble que siempre dice que sí) no deja entrar |
| R6.5 | Seguridad | Durante la Espera, `MustWait` con sus segundos: ni la contraseña correcta entra, `verify` no se llama y el fallo no se cuenta | Al acabar la Espera se vuelve a comprobar; el 5.º fallo devuelve `WrongCredentials` |
| R5.5 | Seguridad | `verify` lanza `UnreadableHashError`: `WrongCredentials`, cuenta como fallo y queda en el log sin el hash | El hash puesto también en el mensaje de la excepción no llega al log |
| R5.3 | Seguridad | Ni correo, ni contraseña, ni hash en los logs de todos los caminos, ni en el `repr` de `Credential`, de los resultados ni de `LogIn` | Con un marcador reconocible en cada dato |
| — | Unitario | Sin cuentas: `NoAccounts`, sin `verify`; `has_accounts` | Contraseña de 129 caracteres: `WrongCredentials` aunque sea el comienzo de la buena; `verify` una vez con 128 caracteres |

Los dobles se definen en el propio test; el hasher falso es rápido y cuenta sus llamadas. Cada test cita su criterio en el docstring.

## Fuera de alcance

- Argon2id y su adaptador (tarea 4), las cuentas en memoria (tarea 5), la pantalla (tarea 7) y `main.py` (tarea 8).
- Normalizar la contraseña en Unicode (lo hace el adaptador).

## Seguridad

Es el control de A07 (mismo resultado y mismo trabajo, espera), A09 (log y `repr` sin datos), A10 (todo lo que no sea una coincidencia deniega; longitud máxima) y A04 (el hash no sale de `Credential`). Secciones "Puertos y caso de uso" y "Seguridad (SSDLC)" de `design.md`.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea dos puertos y un caso de uso |
| `evaluador-seguridad` | Sí | Autenticación, usuarios y contraseñas |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Dos puertos y `LogIn` sin lógica | — |
| 0 | Rojo | tester | 44 tests fallan por el constructor sin lógica | — |
| 0 | Verde y refactor | generador | 835 tests, cobertura del 100 %; solo cambia `log_in.py` | — |
| 0 | Verificación | tester | 13 casos más (848), quality gate y `pip-audit` en verde | Ninguno |
| 0 | Evaluación | evaluador | Los 7 criterios cumplidos | Ninguno |
| 0 | Evaluación | evaluador-arquitectura | `lint-imports` en verde | Ninguno |
| 0 | Evaluación | evaluador-seguridad | Controles de A04, A07, A09 y A10 con tests negativos | Ninguno |

**Veredictos del verificador:** no actuó, porque no hubo hallazgos.

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|

**Pendiente para el autor:** nada.

**Para la tarea 4** (notas del tester y de los evaluadores): `LogIn` solo captura `UnreadableHashError`. El adaptador tiene que convertir en él, o en `False`, cualquier otro error al comprobar, incluida una contraseña que no se puede codificar en UTF-8, con su test. Y `hash` tiene que usar los mismos parámetros para el hash de relleno que para las cuentas.

**Commit de la tarea:** `feat: caso de uso de inicio de sesión`
