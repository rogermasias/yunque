# Ficha — pantalla-de-carga, tarea 01

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 1 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear la Criatura del dominio, un value object con identificador y nombre que no se puede construir si no cumple los límites, y su error, `InvalidCreatureError`.

## Criterios

Texto literal de `requirements.md`. Esta tarea cubre solo la parte de cada criterio que habla del identificador y del nombre:

- `pantalla-de-carga R6.2`: SI el fichero no existe, no es JSON válido, no cumple el esquema o supera los límites de tamaño, de número de criaturas o de longitud de los textos, EL Sistema DEBERÁ descartarlo entero y usar la Criatura_Por_Defecto.
- `pantalla-de-carga R6.3`: SI dos Criaturas tienen el mismo identificador, o algún Fotograma_De_Animación tiene un tamaño no admitido o queda fuera de su Banco_De_Imágenes, EL Sistema DEBERÁ descartar el catálogo entero y usar la Criatura_Por_Defecto.

Límites (decisión 6 de `requirements.md`): identificador de 1 a 32 caracteres (`a-z`, `0-9`, `_` y `-`); nombre de 1 a 24 caracteres imprimibles. La unicidad de los identificadores es del catálogo (tarea 8), no de la Criatura.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `domain` | `core/src/yunque_core/creature.py` | Nuevo | `Creature` e `InvalidCreatureError` |
| tests | `core/tests/test_creature.py` | Nuevo | Tests unitarios |

No se crea `shared/`.

## Interfaz

```python
class InvalidCreatureError(ValueError):
    """A creature does not meet the domain rules."""


@dataclass(frozen=True)
class Creature:
    creature_id: str
    name: str
```

Las reglas se comprueban al construir (`__post_init__`). Cualquier incumplimiento lanza `InvalidCreatureError`.

El mensaje del error dice qué campo y qué regla fallan, y **nunca incluye el valor recibido**: acaba en el log (R6.5).

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R6.2 | Unitario | Longitud del identificador y del nombre | Válidos: identificador de 1 y de 32 caracteres; nombre de 1 y de 24. No válidos: vacíos, identificador de 33 y nombre de 25 |
| R6.2 | Unitario | Caracteres del identificador | Válidos: `a`, `z`, `0`, `9`, `_`, `-`. No válidos: mayúsculas, espacio, punto, `/`, letra con tilde, dígitos que no son ASCII (por ejemplo, `١`) y un salto de línea al final (`"abc\n"`) |
| R6.2 | Unitario | Nombre imprimible (`str.isprintable()`) | Válidos: con espacios y con tildes. No válidos: salto de línea, tabulador, carácter nulo y secuencia de escape ANSI |
| R6.2 | Seguridad | El mensaje del error no incluye el valor | Con un identificador y un nombre no válidos que llevan un texto marcador |
| R6.3 | Unitario | La Criatura es inmutable y dos con los mismos datos son iguales | Asignar un campo lanza `FrozenInstanceError` |

Cada test cita su criterio en el docstring. Cobertura del 100 % de `creature.py`, en líneas y ramas.

## Fuera de alcance

- Leer el catálogo, comprobar los tipos del JSON y los identificadores repetidos (tarea 8).
- Dónde está dibujada la criatura (`SpriteFrames`, tarea 3).
- Cualquier estadística o comportamiento de juego (decisión 0008).

## Seguridad

Los dos campos vienen de un fichero externo. El control de `design.md` es A08 (parser estricto y fichero rechazado entero) y A09 (ni el valor en el log ni texto que falsee líneas del log). Sin dependencias, sin E/S.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea un módulo del dominio, el primero del proyecto |
| `evaluador-seguridad` | Sí | Valida una entrada externa |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firmas sin lógica | — |
| 0 | Rojo | tester | 37 tests fallan por `NotImplementedError` | — |
| 0 | Verde y refactor | generador | Tests en verde y quality gate en verde | — |
| 0 | Verificación | tester | 19 casos más; 61 tests en verde, cobertura del 100 % | T1 y T2, menores |
| 0 | Evaluación | evaluador | Sin hallazgos; 10 mutaciones del código, todas detectadas por los tests | — |
| 0 | Evaluación | evaluador-arquitectura | Sin hallazgos en el cambio | — |
| 0 | Evaluación | evaluador-seguridad | Sin hallazgos | — |

**Veredictos del verificador:**

El verificador no actuó: no hubo hallazgos bloqueantes ni importantes. Vueltas de corrección: 0.

**Pendiente para el autor:**
- **T1 (menor, fuera de spec):** un nombre de solo espacios, o con caracteres que no se ven (por ejemplo, U+3164), cumple `str.isprintable()` y se acepta. Hoy el nombre no se muestra en pantalla.
- **T2 (menor, para la tarea 8):** con un valor que no es texto sale `TypeError` o `AttributeError`, no `InvalidCreatureError`. El parser del catálogo tiene que comprobar los tipos antes de construir la `Creature`, con tests negativos.
- **Fuera del cambio (tarea 5):** el contrato de import-linter de `core` solo prohíbe `yunque` y `pyxel`, así que no detecta otras librerías, aunque su nombre lo promete.

**Commit de la tarea:** el de `feat:` de la tarea 1 en `spec/001-pantalla-de-carga`.

## Corrección del panel final (2026-12-29)

- **F1 (es el pendiente T2): confirmado y corregido.** `Creature` no comprobaba los tipos: con un valor que no era texto salía un `TypeError` o un `AttributeError`, sin indicar el campo (R6.5). T2 se había dejado al parser del catálogo, que la decisión 0035 eliminó.
- Regresión en rojo (10 casos, `test_rejects_value_that_is_not_an_exact_str`), corrección en `creature.py` (tipo exacto `str`) y revisión del `tester` y de los tres evaluadores, sin hallazgos. Una vuelta.
- Nota: el texto de los criterios de esta ficha es el de cuando se escribió; el vigente es el de `requirements.md`.
