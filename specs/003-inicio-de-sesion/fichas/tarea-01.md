# Ficha — inicio-de-sesion, tarea 01

**Spec:** `specs/003-inicio-de-sesion/` · **Tarea:** 01 de `tasks.md` · **Fecha:** 2026-12-30 · **Usuario:** `rogermasias`

## Objetivo

Crear en `core/` el correo (`EmailAddress`), que se normaliza y se valida, y el usuario (`User`), con un identificador propio que no depende del correo.

## Criterios

Texto literal de `requirements.md`:

- `inicio-de-sesion R3.1`: EL Sistema DEBERÁ normalizar el Correo: quitar los espacios de alrededor y pasarlo a minúsculas.
- `inicio-de-sesion R3.2`: SI un Correo no tiene la forma `parte@dominio`, tiene espacios dentro o pasa de 254 caracteres, EL Sistema DEBERÁ rechazarlo.
- `inicio-de-sesion R3.4`: EL Sistema DEBERÁ dar a cada Usuario un identificador que no dependa de su Correo.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `domain` | `core/src/yunque_core/email_address.py` | Nuevo | `EmailAddress` e `InvalidEmailError` |
| `domain` | `core/src/yunque_core/user.py` | Nuevo | `User` |
| tests | `core/tests/test_email_address.py`, `core/tests/test_user.py` | Nuevos | Los tests de la tabla |

Se sigue el estilo de `core/src/yunque_core/creature.py`: value object inmutable, error propio que no incluye el valor recibido y constantes `Final`.

## Interfaz

```python
# email_address.py
class InvalidEmailError(ValueError): ...

@dataclass(frozen=True)
class EmailAddress:
    value: str = field(repr=False)          # ya normalizado

    def __post_init__(self) -> None: ...    # InvalidEmailError

    @classmethod
    def parse(cls, text: str) -> "EmailAddress": ...   # normaliza y construye

# user.py
@dataclass(frozen=True)
class User:
    user_id: UUID
    email: EmailAddress
```

Reglas, según `design.md`:
- `parse` quita los espacios de alrededor (`str.strip`) y pasa a minúsculas (`str.lower`).
- Válido: exactamente una `@` con al menos un carácter a cada lado, sin espacios ni caracteres de control o no imprimibles dentro, y 254 caracteres como máximo, contados después de normalizar.
- El constructor rechaza un valor que no esté ya normalizado, y lo que no sea un `str`.
- `InvalidEmailError` dice qué regla falla y nunca incluye el valor recibido, ni en su mensaje ni en una excepción encadenada.
- `User` no genera su identificador: se lo da quien lo crea, porque `core/` no usa el azar.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R3.1 | Unitario | `parse` quita los espacios de alrededor y pasa a minúsculas | Espacios, tabuladores y saltos de línea alrededor; mayúsculas en la parte y en el dominio; un valor ya normalizado no cambia; dos correos que solo difieren en mayúsculas o espacios son iguales y tienen el mismo `hash` |
| R3.1 | Unitario | El constructor rechaza un valor sin normalizar | Con mayúsculas; con espacios alrededor |
| R3.2 | Unitario | `parse` rechaza lo que no tiene la forma `parte@dominio` | Vacío, solo espacios, sin `@`, dos `@`, nada antes, nada después, espacio dentro, carácter de control dentro, 255 caracteres |
| R3.2 | Unitario | Se aceptan los límites | 254 caracteres; una letra a cada lado; 254 con espacios alrededor, que se quitan antes de contar |
| R3.2 | Seguridad | Ni el mensaje ni el `repr` del error contienen el valor; `repr` y `str` de `EmailAddress` tampoco | Un valor reconocible en cada tipo de error; `__cause__` y `__context__` sin el valor |
| R3.2 | Unitario | El constructor rechaza lo que no es `str` | `None`, `bytes`, un entero |
| R3.4 | Unitario | El identificador no depende del correo | Dos usuarios con el mismo correo e identificadores distintos son distintos; al cambiar el correo (`dataclasses.replace`) el identificador se mantiene; `repr` de `User` no contiene el correo; `User` es inmutable |

Los datos usan el dominio reservado `example.com`. Cada test cita su criterio en el docstring (`inicio-de-sesion R3.1`…).

## Fuera de alcance

- Comprobar en ejecución los tipos de `User`: lo cubre mypy.
- Generar el identificador, guardar cuentas, la contraseña y su hash (tareas 3 a 5).
- Validar que el dominio existe o las reglas completas de los correos.

## Seguridad

El correo es una entrada externa y un dato personal. Controles de `design.md`: longitud máxima antes de seguir (A10), solo caracteres imprimibles, `repr=False` y errores sin valores (A09).

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | No | Dos value objects del dominio, sin puertos ni cruces de capas |
| `evaluador-seguridad` | Sí | Entrada externa, usuarios y datos personales |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Dos módulos sin lógica; 695 tests en verde | — |
| 0 | Rojo | tester | 56 tests fallan por la interfaz sin lógica | — |
| 0 | Verde y refactor | generador | 751 tests, cobertura del 100 %; solo cambia `email_address.py` | — |
| 0 | Verificación | tester | 9 casos más (760), quality gate y `pip-audit` en verde | F1 y F2, menores y fuera de spec |
| 0 | Evaluación | evaluador | R3.1, R3.2 y R3.4 cumplidos | Ninguno |
| 0 | Evaluación | evaluador-seguridad | Controles de A09 y A10 con tests negativos; `bandit` sin avisos | Ninguno |

**Veredictos del verificador:** no actuó, porque no hubo hallazgos bloqueantes ni importantes.

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|

**Pendiente para el autor** (menores, fuera de la spec; ninguno exige cambios hoy):
- **Correos con letras no ASCII:** no se normalizan en Unicode. Dos formas de escribir `josé@…` dan correos distintos, y lo mismo pasa con la sigma final griega. El efecto es denegar la entrada, no concederla. Conviene decidirlo en la spec de crear cuentas.
- `EmailAddress.parse` con algo que no sea `str` lanza `AttributeError`, no `InvalidEmailError`. mypy lo impide; la tarea 5 debe tratar la variable ausente antes de llamarlo.

**Commit de la tarea:** `feat: correo y usuario en el dominio`
