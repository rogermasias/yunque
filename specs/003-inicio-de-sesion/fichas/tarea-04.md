# Ficha — inicio-de-sesion, tarea 04

**Spec:** `specs/003-inicio-de-sesion/` · **Tarea:** 04 de `tasks.md` · **Fecha:** 2026-12-30 · **Usuario:** `rogermasias`

## Objetivo

Proteger las contraseñas con Argon2id: el adaptador `Argon2PasswordHasher` del puerto `PasswordHasher`, y el contrato que limita `argon2` a `infrastructure/`.

`argon2-cffi` 25.1.0 y sus tres dependencias ya están instaladas, con la confirmación de `rogermasias` (2026-12-30), y los dos locks actualizados.

## Criterios

Texto literal de `requirements.md`:

- `inicio-de-sesion R5.1`: EL Sistema DEBERÁ guardar de la Contraseña solo su Hash_De_Contraseña, calculado con Argon2id y una sal aleatoria distinta en cada Cuenta.
- `inicio-de-sesion R5.2`: EL Sistema DEBERÁ calcular el Hash_De_Contraseña con unos parámetros iguales o superiores al mínimo de OWASP: 19 MiB de memoria, 2 pasadas y 1 hilo.
- `inicio-de-sesion R5.3`: EL Sistema DEBERÁ no escribir nunca la Contraseña, el Hash_De_Contraseña ni el Correo en el log ni en los mensajes de error.
- `inicio-de-sesion R5.5`: SI un Hash_De_Contraseña está dañado o no se puede comprobar, EL Sistema DEBERÁ denegar la entrada y registrarlo en el log, sin su valor.

El registro en el log de R5.5 ya lo hace `LogIn` (tarea 3).

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `infrastructure` | `game/src/yunque/infrastructure/argon2_password_hasher.py` | Nuevo | `Argon2PasswordHasher` |
| raíz | `pyproject.toml` | Existente | Contrato de import-linter: `argon2` solo en `infrastructure` |
| tests | `game/tests/integration/test_argon2_password_hasher.py` | Nuevo | Los tests de la tabla, con Argon2id real |

## Interfaz

```python
class Argon2PasswordHasher:                      # cumple yunque.application.password_hasher.PasswordHasher
    def __init__(self) -> None: ...
    def hash(self, password: str) -> str: ...
    def verify(self, password_hash: str, password: str) -> bool: ...   # UnreadableHashError
```

Comportamiento, según `design.md`:
- Argon2id con 64 MiB (`memory_cost=65536`), 3 pasadas, 4 hilos, sal aleatoria de 16 bytes y hash de 32 bytes. Los parámetros se escriben en el código como constantes con nombre; no se usan los de por defecto de la biblioteca. El constructor no admite cambiarlos.
- `hash` y `verify` normalizan la contraseña con NFKC antes de usarla.
- `verify` devuelve `True` si coincide y `False` si no coincide.
- `verify` lanza `UnreadableHashError` si el hash está dañado o no se puede comprobar, sea cual sea el error de la biblioteca (formato no válido, fallo de verificación que no sea "no coincide", texto que no es ASCII).
- Una contraseña que no se puede codificar en UTF-8 (un sustituto suelto): `verify` devuelve `False`, y `hash` lanza `ValueError`.
- Ningún error que salga del adaptador lleva la contraseña ni el hash: ni en su mensaje, ni en `__cause__` ni en `__context__`. Ojo: `UnicodeEncodeError` guarda el texto entero, así que no puede quedar encadenado.

El contrato de import-linter es de tipo `forbidden`, con `forbidden_modules = ["argon2"]` para `yunque_core`, `yunque.application`, `yunque.presentation` y `yunque.main`, y con `allow_indirect_imports`, porque `main.py` importa los adaptadores.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R5.1 | Integración | El hash es Argon2id, no contiene la contraseña y la misma contraseña da dos hashes distintos; la buena se verifica y otra no | Contraseña con tildes, `ñ` y espacios; la misma `ñ` escrita de dos formas (compuesta y descompuesta) es la misma; mayúsculas distintas no lo son |
| R5.2 | Integración | La cabecera del hash lleva `m=65536,t=3,p=4`, una sal de 16 bytes y un hash de 32 | Cada uno, igual o superior al mínimo de OWASP |
| R5.5 | Seguridad | Un hash dañado lanza `UnreadableHashError`, nunca `True` ni otra excepción | Vacío, texto cualquiera, truncado, con un carácter cambiado en la cabecera, no ASCII y con un sustituto suelto |
| R5.3 | Seguridad | Ni el mensaje ni la cadena de excepciones llevan la contraseña o el hash; nada en el log ni en `repr` | Contraseña no codificable en `hash` y en `verify` |

Cada test cita su criterio en el docstring. Contraseñas inventadas; el pre-commit pasa detect-secrets. No se comprueban tiempos en los tests: se miden en la tarea y se anota el resultado abajo (menos de 0,5 s).

## Fuera de alcance

- Volver a calcular hashes con parámetros antiguos (`check_needs_rehash`): no hay hashes guardados.
- Las cuentas en memoria (tarea 5) y la conexión en `main.py` (tarea 8).

## Seguridad

Control de A04 (Argon2id por encima del mínimo, sal por cuenta), A09 (errores sin valores), A10 (todo error deniega) y A03 (dependencia con licencia compatible, fijada con hash en los dos locks y limitada a `infrastructure/`).

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Adaptador nuevo y contrato de import-linter |
| `evaluador-seguridad` | Sí | Contraseñas y dependencia nueva |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | `Argon2PasswordHasher` sin lógica | — |
| 0 | Rojo | tester | 33 tests fallan por la interfaz sin lógica | — |
| 0 | Verde y refactor | generador | 881 tests, cobertura del 100 %; contrato de import-linter comprobado rompiéndolo | Avisa del NUL |
| 0 | Verificación | tester | 892 tests, quality gate y `pip-audit` en verde | F1 (bloqueante), F2 (menor), F3 (fuera de spec) |
| 0 | Evaluación | evaluador | R5.1 a R5.3 cumplidos; R5.5, no del todo por F1 | Ninguno propio |
| 0 | Evaluación | evaluador-arquitectura | 7 contratos en verde | A1 (menor) |
| 0 | Evaluación | evaluador-seguridad | Controles de A03, A04, A09 y A10 | Propone F1 como importante |
| 0 | Verificación de hallazgos | verificador | F1 confirmado, reproducido de extremo a extremo | — |
| 1 | Regresión | tester | 3 casos en rojo: no se lanzaba el error | — |
| 1 | Corrección | generador | 895 tests en verde; rechaza el NUL antes de llamar a la biblioteca | — |
| 1 | Verificación y evaluación | tester, evaluador, arquitectura y seguridad | Quality gate en verde | Ninguno |

**Veredictos del verificador:**

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|
| F1 | Confirmado (importante) | Con la contraseña correcta, un hash con `\0` y basura detrás entraba con `LoggedIn`, sin registrar el daño (R5.5) | Test de regresión y corrección |

**Tiempo medido:** `hash` y `verify`, unos 49 ms de mediana en el equipo del autor (límite: 500 ms).

**Pendiente para el autor** (no bloquean):
- **F2 (menor):** algunos hashes dañados pero bien formados devuelven `False` en vez de `UnreadableHashError`: deniegan, pero no se registran como dañados.
- **F3 (fuera de spec):** `verify` acepta la variante y los parámetros que traiga el hash guardado, sin máximo de coste. Hoy solo existen en memoria; hay que fijar un mínimo y un máximo en la spec de SQLite.
- **A1 (menor):** el contrato de `argon2` no incluye `yunque.__main__`, igual que el de `pyxel`.

**Para la tarea 5:** `Argon2PasswordHasher.hash` lanza `ValueError` si la contraseña no se puede codificar en UTF-8, y el puerto `PasswordHasher` todavía no lo dice. La cuenta de desarrollo tiene que tratarlo como una variable no válida (R4.2).

**Commit de la tarea:** `feat: contraseñas protegidas con Argon2id`
