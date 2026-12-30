# Ficha — pantalla-de-carga, tarea 16

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 16 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Cambiar el catálogo en fichero y los dibujos en bancos de imágenes por un catálogo en memoria con `PixelSprite` (decisión 0035), y retirar lo que sobra.

## Criterios

- `pantalla-de-carga R1.4`: MIENTRAS haya una Criatura_Elegida, EL Sistema DEBERÁ mostrarla en la Zona_De_Paseo.
- `pantalla-de-carga R3.4`: SI el Catálogo_De_Criaturas no se puede usar (requisito 6), EL Sistema DEBERÁ elegir la Criatura_Por_Defecto. (El catálogo vacío tampoco se puede usar.)
- `pantalla-de-carga R5.2`: al llegar a un extremo, cambiar de sentido y dibujarla mirando hacia donde camina.
- `pantalla-de-carga R6.4`: SI dos Criaturas del Catálogo_De_Criaturas tienen el mismo identificador, EL Sistema DEBERÁ rechazar el catálogo.
- `pantalla-de-carga R6.5`: indicar el campo que falla, sin su valor.

## Capas y ficheros

| Capa | Fichero (relativo a `game/src/yunque/`) | Cambio |
|---|---|---|
| `application` | `creature_catalog.py` | `CatalogEntry.sprite` pasa a `PixelSprite`. Nuevo `InvalidCatalogError`. Se quitan `SpriteFrames` e `InvalidSpriteError` |
| `infrastructure` | `in_memory_creature_catalog.py` | Nuevo |
| `infrastructure` | `builtin_creatures.py` | Nuevo: `ANVIL` |
| `infrastructure` | `json_creature_catalog.py`, `game_assets.py`, `shared/` | Se borran |
| `presentation` | `scenes/loading_scene.py`, `layout.py` | Pinta con el método nuevo; se quita `TRANSPARENT_COLOR` |
| `presentation` | `shared/screen.py` | Se quita el `sprite` antiguo, y `pixel_sprite` pasa a llamarse `sprite` |
| — | `pyproject.toml` | Se quita el contrato de import-linter de `infrastructure.shared` |
| tests | `game/tests/` | Se borran `test_json_creature_catalog.py`, `test_json_files.py`, `test_safe_paths.py` y los tests de `SpriteFrames`; se adaptan los demás y `RecordingScreen`. Cambian porque ha cambiado la spec |

## Interfaz

```python
# application/creature_catalog.py
class InvalidCatalogError(ValueError): ...

@dataclass(frozen=True)
class CatalogEntry:
    creature: Creature
    sprite: PixelSprite

# CatalogUnavailableError y CreatureCatalogSource no cambian.

# infrastructure/in_memory_creature_catalog.py
class InMemoryCreatureCatalog:
    def __init__(self, entries: Sequence[CatalogEntry]) -> None: ...
    def load(self) -> Sequence[CatalogEntry]: ...

# infrastructure/builtin_creatures.py
ANVIL: Final[CatalogEntry]

# presentation/shared/screen.py
def sprite(self, x: int, y: int, sprite: PixelSprite, frame: int, flipped: bool) -> None: ...
```

- `InMemoryCreatureCatalog`: guarda una copia inmutable de las entradas, en su orden. Con dos identificadores iguales, `InvalidCatalogError` al construirse, con el campo (`entries[2].creature_id`, índice de la repetida) y sin el valor. Sin entradas, `load()` registra un aviso y lanza `CatalogUnavailableError`.
- `ANVIL`: `Creature("anvil", "Anvil")` y un `PixelSprite` de 32 × 32 con dos fotogramas distintos, mirando a la derecha, apoyado en la fila de abajo y con las esquinas de arriba transparentes. Es el único contenido del catálogo y la Criatura_Por_Defecto (lo une `main.py` en la tarea 17).
- `LoadingScene`: el paseo usa `sprite.width` y `len(sprite.frames)`; pinta `screen.sprite(x, CREATURE_BOTTOM_Y - height, sprite, walker.frame, walker.facing_left)`.
- `RecordingScreen` anota `("sprite", x, y, sprite, frame, flipped)`.
- `ChooseLoadingCreature` no cambia.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R1.4 | Unitario | La escena pinta el dibujo de la elegida en su sitio, solo después de elegirla | Alturas distintas; 1 y 2 fotogramas |
| R5.2 | Unitario | `flipped` según el sentido, y el fotograma del paseo | Los dos extremos |
| R6.4 | Seguridad | Identificadores repetidos | Seguidos y separados; el mismo objeto dos veces; distintos, se acepta |
| R6.5 | Seguridad | El error nombra el campo, sin el identificador | Con un identificador marcador |
| R3.4 | Unitario e integración | Catálogo vacío: `CatalogUnavailableError` y aviso; el caso de uso devuelve la de reserva | |
| R1.4 | Integración | `ANVIL` cumple lo que dice la ficha y es estable | |

## Fuera de alcance

- `main.py` (tarea 17). Añadir criaturas en ejecución y SQLite.

## Seguridad

Desaparece toda la lectura de ficheros. A06 y A09 de `design.md`.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea un adaptador, cambia un puerto y quita módulos y un contrato |
| `evaluador-seguridad` | Sí | Retira controles de seguridad y añade uno |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Tipos nuevos, módulos sin lógica y retirada del catálogo en fichero | — |
| 0 | Rojo | tester | 53 tests fallan; 395 borrados por el cambio de spec y 24 nuevos (de 852 a 481) | — |
| 0 | Verde y refactor | generador | 481 tests y quality gate en verde | — |
| 0 | Verificación | tester | 8 casos más (píxeles reales del yunque, dibujos no cuadrados); 489 en verde, cobertura del 100 % | Ninguno |
| 0 | Evaluación | evaluador | Criterios cumplidos; no se perdió ninguna comprobación vigente | Ninguno |
| 0 | Evaluación | evaluador-arquitectura | 6 contratos cumplidos | Ninguno |
| 0 | Evaluación | evaluador-seguridad | Controles implementados | Ninguno |

**Veredictos del verificador:** no actuó, porque no hubo hallazgos. Vueltas de corrección: 0.

**Pendiente, anotado por los evaluadores:**
- tarea 17: `main.py` tiene que construir el catálogo dentro de la zona protegida, porque `InvalidCatalogError` salta al construirlo;
- tarea 18: algunos docstrings citan `R6.3` y ahora ese criterio trata solo del Dibujo;
- tarea 19: nombrar `InvalidCatalogError` en `design.md` y marcar los puntos de duda 6 y 7 como sustituidos;
- para cuando lleguen criaturas de fuera: el catálogo y la caché de imágenes no tienen límite de tamaño.

**Commit de la tarea:** el de `feat:` de la tarea 16 en `spec/001-pantalla-de-carga`.
