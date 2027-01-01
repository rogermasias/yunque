# Diseño — Inicio de sesión

Requisitos: [requirements.md](requirements.md) · **Estado:** Aprobado · **Aprobado por:** `rogermasias` (2026-12-30; capturas de Pyxel, el 2027-01-01)

## Resumen técnico

Entre la carga y la pantalla provisional aparece una escena nueva con dos campos de texto. Al enviar, un caso de uso, `LogIn`, busca la cuenta y comprueba la contraseña con dos puertos: uno para las credenciales y otro para el hash. Hoy sus adaptadores son la memoria y Argon2id.

El juego aprende a leer texto del teclado, con un campo reutilizable. Se añade una dependencia, `argon2-cffi`.

## Diseño por capas

Rutas relativas a `core/src/yunque_core/` y a `game/src/yunque/`.

| Capa | Fichero | Contenido |
|---|---|---|
| domain | `email_address.py` (nuevo) | `EmailAddress` e `InvalidEmailError` |
| domain | `user.py` (nuevo) | `User` |
| application | `credential_store.py` (nuevo) | `Credential` y el puerto `CredentialStore` |
| application | `password_hasher.py` (nuevo) | El puerto `PasswordHasher`, `UnreadableHashError` y `MAX_PASSWORD_LENGTH` |
| application | `attempt_limiter.py` (nuevo) | `AttemptLimiter`: los fallos seguidos y la espera |
| application | `log_in.py` (nuevo) | `LogIn` y sus resultados |
| application | `translator.py` | Ocho `TextId` nuevos |
| infrastructure | `argon2_password_hasher.py` (nuevo) | `Argon2PasswordHasher` |
| infrastructure | `in_memory_credential_store.py` (nuevo) | `InMemoryCredentialStore` |
| infrastructure | `development_account.py` (nuevo) | Crea la cuenta desde las variables de entorno |
| infrastructure | `builtin_translations.py` | Los textos nuevos, en los dos idiomas |
| presentation | `shared/input.py` | `InputState` gana el texto escrito y tres acciones |
| presentation | `shared/text_field.py` (nuevo) | `TextField` y `draw_text_field` |
| presentation | `scenes/log_in_scene.py` (nuevo) | `LogInScene` |
| presentation | `layout.py` | Posiciones y colores del formulario |
| presentation | `shared/capture.py` (nuevo), `shared/scene.py` y `app.py` | Las escenas privadas y la anulación de las capturas |
| — | `main.py` | Las conexiones |
| raíz | `.env.example` (nuevo), `pyproject.toml` | Las variables, sin valores, y un contrato nuevo de import-linter |

### Usuario y correo (`core/`)

```python
@dataclass(frozen=True)
class EmailAddress:
    value: str = field(repr=False)      # ya normalizado
    @classmethod
    def parse(cls, text: str) -> "EmailAddress": ...

@dataclass(frozen=True)
class User:
    user_id: UUID
    email: EmailAddress
```

- `parse` quita los espacios de alrededor, pasa a minúsculas y valida: una sola `@` con algo a cada lado, sin espacios ni caracteres de control y 254 caracteres como máximo. El constructor rechaza un valor sin normalizar.
- `InvalidEmailError` dice qué regla falla, nunca el valor.
- El identificador lo genera quien crea la cuenta, no `core/`, que no usa el azar.

### Puertos y caso de uso (`application/`)

```python
@dataclass(frozen=True)
class Credential:
    user: User
    password_hash: str = field(repr=False)

class CredentialStore(Protocol):
    def find(self, email: EmailAddress) -> Credential | None: ...
    def is_empty(self) -> bool: ...

class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...
    def verify(self, password_hash: str, password: str) -> bool: ...

class AttemptLimiter:
    def __init__(self, clock: Clock) -> None: ...
    def remaining_seconds(self) -> int: ...      # 0 si se puede intentar
    def record_failure(self) -> None: ...
    def reset(self) -> None: ...

class LogIn:
    def __init__(self, credentials: CredentialStore, hasher: PasswordHasher,
                 limiter: AttemptLimiter) -> None: ...
    has_accounts: bool
    def remaining_seconds(self) -> int: ...
    def execute(self, email: str, password: str) -> LogInResult: ...

LogInResult = LoggedIn | WrongCredentials | MissingData | MustWait | NoAccounts
```

`execute`, en este orden:
1. Sin cuentas, `NoAccounts`. En plena espera, `MustWait`. Con algún campo vacío, `MissingData`. En los tres casos no comprueba nada.
2. Busca la credencial. Si el correo no es válido o no existe, usa un **hash de relleno**, que se calcula una vez al crear `LogIn`.
3. Llama siempre a `verify`, una sola vez.
4. Entra solo si **había credencial y** la contraseña coincide. Acertar el hash de relleno no sirve.
5. Si falla, lo apunta en el limitador; si entra, lo pone a cero.

- `verify` devuelve `False` si no coincide y lanza `UnreadableHashError` si el hash está dañado. `LogIn` lo registra y deniega la entrada.
- Una contraseña de más de 128 caracteres se trata como incorrecta, aunque el campo ya lo impide.
- Esperas: 30, 60, 120, 240 y 300 segundos. El tiempo sale del reloj monótono, así que cambiar la hora del equipo no la salta.
- El log registra que alguien ha entrado, que ha fallado o que empieza una espera, sin ningún dato de la cuenta.

### Argon2id (`argon2_password_hasher.py`)

| Parámetro | Valor | Mínimo de OWASP |
|---|---|---|
| Memoria | 64 MiB | 19 MiB |
| Pasadas | 3 | 2 |
| Hilos | 4 | 1 |
| Sal | 16 bytes aleatorios, los pone la biblioteca | — |

- Es el segundo perfil recomendado del RFC 9106, pensado para equipos sin mucha memoria. Se escribe en el código, para que no dependa de los valores por defecto de la biblioteca.
- Se mide en su tarea: tiene que tardar menos de 0,5 segundos. Mientras tanto, la imagen se queda quieta un instante; no merece la pena un hilo aparte.
- Antes de calcular el hash, normaliza la contraseña en Unicode (NFKC). Así, una `ñ` escrita de dos formas distintas es la misma.
- El hash lleva dentro sus parámetros, así que se podrán subir sin invalidar los que ya existan.

### Cuenta de desarrollo (`development_account.py`)

`development_credentials(environment, hasher)` devuelve la credencial o ninguna. Recibe las variables como un diccionario, para probarlo sin tocar el entorno. El juego no lee el fichero `.env`: lo carga uv.

```bash
uv run --env-file .env --package yunque python -m yunque
```

Sin uv, las dos variables se definen en la terminal; se explicará en `docs/entorno/sin-uv.md`.

### Teclado y campo de texto (`presentation/shared/`)

```python
@dataclass(frozen=True)
class InputState:
    confirm: bool                              # Intro o Espacio, como hasta ahora
    text: str = field(default="", repr=False)  # lo escrito en este fotograma
    erase: bool = False                        # Retroceso, con repetición
    next_field: bool = False                   # Tab
    submit: bool = False                       # solo Intro

class TextField:
    def __init__(self, max_length: int, masked: bool = False) -> None: ...
    text: str
    def type(self, text: str) -> None: ...
    def erase(self) -> None: ...
    def clear(self) -> None: ...
```

- El texto sale de `pyxel.input_text`, que ya aplica la distribución del teclado. Solo se admiten caracteres imprimibles.
- Retroceso repite a los 15 fotogramas (medio segundo) y después cada 2.
- El campo enseña el final del texto cuando no cabe, con un cursor fijo. El borde del Campo_Activo es de otro color.

### Escena (`log_in_scene.py`)

`LogInScene(log_in, translator, next_scene)`, con `next_scene` como fábrica sin argumentos, igual que `LoadingScene`. Debajo de los campos se muestra un solo mensaje, por este orden: no hay cuenta, espera con sus segundos, resultado del último envío o nada.

El resultado `LoggedIn` lleva el `User`. Todavía ninguna pantalla lo necesita, así que no se pasa a la siguiente.

### Capturas de Pyxel (`presentation/`)

- Una escena puede declararse privada (`PrivateScene`, en `shared/scene.py`). `LogInScene` lo es.
- `block_capture()`, en `shared/capture.py`, suelta la tecla Alt (`pyxel.set_btn`) y descarta la grabación (`pyxel.reset_screencast`).
- `App` la llama antes de actualizar una escena privada, también en el fotograma en que se sale de ella. Las demás escenas conservan las capturas.
- Pyxel mira sus atajos antes que nuestro código: si la tecla Alt y el número llegan en el mismo fotograma, no se puede evitar (riesgo aceptado).

## Flujo

```mermaid
sequenceDiagram
    participant J as Jugador
    participant S as LogInScene
    participant L as LogIn
    participant C as CredentialStore
    participant H as PasswordHasher
    J->>S: escribe y pulsa Intro
    S->>L: execute(correo, contraseña)
    L->>C: find(correo)
    C-->>L: credencial o nada
    L->>H: verify(hash real o de relleno, contraseña)
    H-->>L: coincide o no
    L-->>S: resultado
    S->>S: vacía la contraseña
    alt ha entrado
        S-->>J: pantalla provisional
    else no ha entrado
        S-->>J: mensaje
    end
```

## Seguridad (SSDLC)

| Activo | Amenaza (OWASP Top 10 2025) | Control | Criterio |
|---|---|---|---|
| La contraseña guardada | A04: recuperarla a partir de lo guardado | Argon2id con sal por cuenta, por encima del mínimo de OWASP | R5.1, R5.2 |
| Los datos de la cuenta | A09: acaban en el log, en un error o en un `repr` | `repr=False` en correo, hash y texto escrito; errores sin valores; tests que los buscan | R5.3 |
| La contraseña en pantalla | A04: se queda a la vista o en el campo | Asteriscos, y el campo se vacía después de cada comprobación | R2.6, R5.4 |
| La cuenta | A07: averiguar qué correos existen | El mismo mensaje y una comprobación en todos los casos | R6.1, R6.2 |
| La cuenta | A07: probar contraseñas | Espera creciente tras 5 fallos, con el reloj monótono | R6.3 a R6.6 |
| La entrada | A10: un fallo deja entrar | Todo lo que no sea una coincidencia deniega la entrada | R1.5, R5.5 |
| El juego | A10: textos enormes o caracteres raros | Longitud máxima y solo caracteres imprimibles | R2.7 |
| El repositorio | A02: una contraseña en el código | Variables de entorno, `.env` ignorado, `.env.example` sin valores y detect-secrets | R4.4 |
| El correo en pantalla | A02: un atajo de Pyxel guarda una imagen del inicio de sesión sin que nadie la pida | Escena privada: se suelta Alt y se descarta la grabación en cada fotograma | R5.6, R5.7 |
| La cadena de suministro | A03: una dependencia alterada o vulnerable | Versiones y hashes en los dos locks, `pip-audit`, y `argon2` permitido solo en `infrastructure/` | — |

**Dependencias nuevas:** `argon2-cffi` 25.1.0 y las tres que arrastra (`argon2-cffi-bindings`, `cffi` y `pycparser`). `argon2-cffi` y `argon2-cffi-bindings` son MIT; las licencias de las otras dos se comprueban antes de instalarlas. Coste: 0 €.

**Riesgos aceptados** (decisión [0038](../../docs/decisiones/0038-inicio-de-sesion-local.md)): no protege frente a quien controla el equipo, la espera se reinicia al cerrar y la contraseña puede quedar un tiempo en la memoria del proceso. También puede verla en las variables de entorno quien ya tenga acceso a la sesión del equipo: es una cuenta solo de desarrollo.

Además (decisión [0039](../../docs/decisiones/0039-capturas-de-pyxel-en-el-inicio-de-sesion.md)): con Alt y el número en el mismo fotograma, Pyxel guarda la captura, y las del sistema operativo quedan fuera del control del juego.

## Plan de tests (TDD, decisión 0020)

| Criterio | Qué se comprueba | Tipo |
|---|---|---|
| R1.1, R1.2 | El juego real, sin ventana: carga, inicio de sesión con la cuenta y pantalla provisional | integración |
| R1.3, R1.4 | Mensaje de cada resultado; un envío con un campo vacío no cuenta como fallo | unitario |
| R1.5 | Ningún resultado que no sea `LoggedIn` cambia de escena | unitario |
| R1.6 | Se entra con la red bloqueada | seguridad |
| R1.7 | La escena en `es-ES` y en `en-US`; los textos nuevos caben y la fuente los dibuja | unitario e integración |
| R2.1 a R2.5 | Foco, escritura (espacio, `@`, tildes, `ñ`), Tab, Retroceso con repetición e Intro desde los dos campos | unitario e integración |
| R2.6 a R2.8 | Asteriscos, 254 y 255 caracteres, 128 y 129, y el final de un texto largo | unitario |
| R3.1 a R3.3 | Correos válidos y no válidos, mayúsculas, espacios y los límites de longitud | unitario |
| R3.4 | Dos usuarios con el mismo correo tienen identificadores distintos | unitario |
| R3.5 | Dos cuentas con el mismo correo, también con otras mayúsculas | integración |
| R4.1 a R4.3 | Cuenta creada; cada variable ausente, vacía o no válida; el aviso en pantalla | integración |
| R4.4 | `.env.example` sin valores y `.env` ignorado por Git | integración |
| R5.1, R5.2 | La misma contraseña da dos hashes distintos, con Argon2id y los parámetros previstos | integración |
| R5.3 | Ni correo, ni contraseña, ni hash en logs, errores o `repr`, también cuando algo falla | seguridad |
| R5.4 | La contraseña se vacía al acertar y al fallar; el correo se queda | unitario |
| R5.5 | Un hash dañado no deja entrar y queda registrado | seguridad |
| R5.6, R5.7 | `App` anula las capturas antes de actualizar una escena privada, también al salir y si falla; nunca en las demás. En Pyxel sin ventana, Alt queda suelta. Los atajos reales, a mano | unitario e integración |
| R6.1, R6.2 | Correo desconocido, no válido y contraseña incorrecta: el mismo resultado y una llamada a `verify`; el hash de relleno no deja entrar | seguridad |
| R6.3 a R6.6 | 4 y 5 fallos, cada espera, un instante antes y después de acabar, el máximo y la vuelta a cero | unitario, con reloj falso |

Los tests de `LogIn` usan un hash falso y rápido. Argon2id real, solo en los de su adaptador y en los del juego completo.

Cambian los tests de las specs 001 y 002 que esperan "Próximamente" justo después de la carga, porque ahora está el inicio de sesión en medio. No se les quita ninguna comprobación. En la 001 se anota que la Escena_Siguiente es ahora la de inicio de sesión.

Antes, en la tarea 6, cambian los de `test_read_input.py` (001), que comparan el `InputState` entero: a lo esperado se suman los campos nuevos (aprobado por `rogermasias` el 2026-12-31). Lo mismo, en la tarea 7, con los de la 002 que fijan la lista de textos, y en lo que queda de la spec con cualquier otra lista que este diseño amplíe.

**A mano, porque sin ventana no se puede comprobar:** `@`, `#` y `|` con AltGr, las tildes y la `ñ`; que `#` y `|` no dejan ficheros en el escritorio, y que un Alt+3 después de entrar no enseña el inicio de sesión.

## Decisiones de diseño

- **El hash no está en `User`.** El usuario circulará por el juego; su hash solo lo necesita `LogIn`.
- **El límite de intentos es del equipo, no de cada correo.** Así no se esquiva cambiando de correo.
- **La espera va en su propia clase**, para probarla sola y porque `LogIn` ya tiene bastante.
- **Los resultados son tipos, no textos.** La escena elige el mensaje, y mypy avisa si se olvida alguno.
- **El número de segundos se pinta detrás del texto**, porque el traductor todavía no admite valores dentro de las frases.
- **Exportar el juego a la web** (decisión 0003): `argon2-cffi` tiene una parte compilada. Antes de hacerlo habrá que comprobar que funciona en el navegador; si no, basta con otro adaptador.
