# Ficha — pantalla-de-carga, tarea 03

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 3 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Definir en `application` dónde está dibujada una criatura (`SpriteFrames`), la entrada del catálogo (`CatalogEntry`), el puerto que lo carga (`CreatureCatalogSource`) y su error (`CatalogUnavailableError`).

## Criterios

Texto literal de `requirements.md`. Esta tarea cubre la parte del tamaño de los fotogramas y del Banco_De_Imágenes:

- `pantalla-de-carga R6.3`: SI dos Criaturas tienen el mismo identificador, o algún Fotograma_De_Animación tiene un tamaño no admitido o queda fuera de su Banco_De_Imágenes, EL Sistema DEBERÁ descartar el catálogo entero y usar la Criatura_Por_Defecto.

Límites (decisiones 5 y 6 de `requirements.md`, y glosario): lados de 16 a 64 píxeles, en múltiplos de 8; uno o dos Fotogramas_De_Animación; cada Banco_De_Imágenes mide 256 × 256. Pyxel tiene 3 bancos (0 a 2, `design.md`).

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `application` | `game/src/yunque/application/creature_catalog.py` | Nuevo | Todo lo de la interfaz |
| tests | `game/tests/unit/test_creature_catalog.py` | Nuevo | Tests unitarios |

No se crea `application/shared/` (llega con la tarea 4).

## Interfaz

```python
class InvalidSpriteError(ValueError):
    """Sprite frames do not fit the image bank rules."""


class CatalogUnavailableError(Exception):
    """The creature catalog cannot be used. The message gives the reason."""


@dataclass(frozen=True)
class SpriteFrames:
    bank: int
    u: int
    v: int
    width: int
    height: int
    frame_count: int


@dataclass(frozen=True)
class CatalogEntry:
    creature: Creature
    sprite: SpriteFrames


class CreatureCatalogSource(Protocol):
    def load(self) -> Sequence[CatalogEntry]:
        """Return the catalog entries, or raise CatalogUnavailableError."""
```

Reglas de `SpriteFrames`, comprobadas al construir (`__post_init__`); cualquier incumplimiento lanza `InvalidSpriteError`:
- `bank` de 0 a 2;
- `width` y `height` de 16 a 64 y múltiplos de 8;
- `frame_count` 1 o 2;
- `u` y `v` mayores o iguales que 0;
- los fotogramas van seguidos en horizontal desde `(u, v)` y caben en el banco: `u + width * frame_count <= 256` y `v + height <= 256`.

El mensaje del error dice qué campo y qué regla fallan, y **nunca incluye el valor recibido** (R6.5). Las reglas de `SpriteFrames` suponen enteros: comprobar los tipos del JSON es del parser (tarea 8).

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R6.3 | Unitario | Tamaños admitidos | Válidos: 16 y 64, y 24. No válidos: 8, 15, 17, 20 (múltiplo de 4, pero no de 8), 63, 65, 72, 0 y negativo, en ancho y en alto |
| R6.3 | Unitario | Banco y número de fotogramas | Válidos: banco 0 y 2; 1 y 2 fotogramas. No válidos: -1 y 3; 0 y 3 |
| R6.3 | Unitario | Dentro del banco | Justo al borde (`u + width * frame_count == 256`, `v + height == 256`) y un píxel fuera, también por el segundo fotograma; `u` o `v` negativos |
| R6.3 (R6.5) | Seguridad | El mensaje no incluye el valor | Con un valor no válido reconocible |
| R6.3 | Unitario | Inmutabilidad e igualdad de los value objects | `FrozenInstanceError` |
| R6.3 | Unitario | El puerto | Un *fake* que lo implementa devuelve entradas o lanza `CatalogUnavailableError`, que conserva el motivo |

Cada test cita su criterio en el docstring. Cobertura del 100 % de `creature_catalog.py`.

## Fuera de alcance

- Los identificadores repetidos, el JSON y los tipos (tarea 8).
- El caso de uso y `RandomSource` (tarea 4).

## Seguridad

Los datos vienen de un fichero externo. Controles de `design.md`: A08 (límites estrictos) y A09 (sin el valor en el mensaje). Sin dependencias, sin E/S, sin Pyxel.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea un módulo y un puerto |
| `evaluador-seguridad` | Sí | Valida datos de una entrada externa |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firmas sin lógica | — |
| 0 | Rojo | tester | 68 tests fallan por `NotImplementedError` | — |
| 0 | Verde y refactor | generador | Tests y quality gate en verde | — |
| 0 | Verificación | tester | 20 casos más; 194 tests en verde, cobertura del 100 % | Ninguno |
| 0 | Evaluación | evaluador | Un hueco en los tests | F1, importante |
| 0 | Evaluación | evaluador-arquitectura | — | Ninguno |
| 0 | Evaluación | evaluador-seguridad | — | Ninguno |
| 0 | Verificación de hallazgos | verificador | F1 confirmado con mutaciones: con un paso de 4 o de 2 pasaban los 89 tests | F1 confirmado |
| 1 | Regresión | tester | Añade el valor 20; en una copia mutada, los dos casos nuevos fallan | — |
| 1 | Evaluación de la corrección | evaluador | 196 tests en verde | Ninguno |

**Veredictos del verificador:**
- **F1, confirmado:** ningún test distinguía "múltiplo de 8" de "múltiplo de 4 o de 2". El origen estaba en la lista de valores de esta ficha. El código de producto era correcto, así que la corrección es solo del test.

Vueltas de corrección: 1. En la corrección solo se relanzó el evaluador funcional: el cambio es un valor en un test, sin nada que revisar de arquitectura ni de seguridad.

**Para la tarea 8:** el parser tiene que comprobar los tipos antes de construir `SpriteFrames`, porque hoy acepta `NaN` en `u` y `v`, y `true` o `1.5` en `bank`, `u`, `v` y `frame_count`; con un texto o `null` lanza `TypeError`. Sus tests deben incluir un decimal.

**Fuera del cambio (lo avisó el evaluador-seguridad):** el comando documentado para ejecutar el juego usaba `--package game`, y el paquete se llama `yunque`. Corregido en `CLAUDE.md`, `README.md`, `docs/entorno/sin-uv.md` y `tasks.md`.

**Commit de la tarea:** el de `feat:` de la tarea 3 en `spec/001-pantalla-de-carga`.
