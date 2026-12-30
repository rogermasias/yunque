# Ficha — pantalla-de-carga, tarea 04

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 4 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear el caso de uso que elige la criatura de la Pantalla_De_Carga, y el puerto de aleatoriedad que usa.

## Criterios

Texto literal de `requirements.md`:

- `pantalla-de-carga R3.1`: CUANDO se ejecute el Paso_De_Carga de las criaturas, EL Sistema DEBERÁ elegir al azar una Criatura del Catálogo_De_Criaturas, con la misma probabilidad para todas.
- `pantalla-de-carga R3.3`: SI el Catálogo_De_Criaturas tiene una sola Criatura, EL Sistema DEBERÁ elegir esa.
- `pantalla-de-carga R3.4`: SI el Catálogo_De_Criaturas no se puede usar (requisito 6), EL Sistema DEBERÁ elegir la Criatura_Por_Defecto.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `application` | `game/src/yunque/application/shared/__init__.py` | Nuevo | Paquete, solo con su docstring |
| `application` | `game/src/yunque/application/shared/random_source.py` | Nuevo | Puerto `RandomSource` |
| `application` | `game/src/yunque/application/choose_loading_creature.py` | Nuevo | `ChooseLoadingCreature` |
| tests | `game/tests/unit/test_choose_loading_creature.py` | Nuevo | Tests unitarios con *fakes* |
| configuración | `pyproject.toml` (raíz) | Existente | Contrato: `application.shared` no importa el resto de `application`. Lo hace el especificador |

## Interfaz

```python
# application/shared/random_source.py
class RandomSource(Protocol):
    def randrange(self, n: int) -> int:
        """Return an integer from 0 to n - 1, all with the same probability."""


# application/choose_loading_creature.py
class ChooseLoadingCreature:
    def __init__(
        self,
        source: CreatureCatalogSource,
        random_source: RandomSource,
        fallback: CatalogEntry,
    ) -> None: ...

    def execute(self) -> CatalogEntry:
        """Return a random catalog entry, or the fallback if the catalog is unavailable."""
```

- `execute()` llama a `source.load()` una vez y elige con `choose` de `yunque_core.shared.random_choice`, pasándole `random_source.randrange`.
- Si `load()` lanza `CatalogUnavailableError`, devuelve `fallback` sin pedir ningún número al azar. No vuelve a registrar el motivo: eso es del adaptador (R6.5, tarea 8).
- Cualquier otra excepción se propaga: la trata `App` (R7.2).
- Registra en nivel `INFO`, con `logging`, el identificador de la criatura devuelta (decisión de diseño de `design.md`). No registra el nombre ni nada más del catálogo.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R3.1 | Unitario | Devuelve la entrada del índice que da el `RandomSource` falso, al que pide `n` = número de entradas, una vez | Primera y última |
| R3.3 | Unitario | Con una sola entrada, devuelve esa | — |
| R3.4 | Unitario | Con `CatalogUnavailableError`, devuelve `fallback` y no pide azar | — |
| R3.4 | Unitario | Otra excepción del catálogo se propaga | Por ejemplo, `RuntimeError` |
| R3.1 | Unitario | El log `INFO` lleva el identificador elegido, también con `fallback` | `caplog`; el nombre de la criatura no aparece |

Los *fakes* (`FakeCatalogSource` y `FakeRandomSource`) van en los tests. Cada test cita su criterio en el docstring. Cobertura del 100 % de los ficheros nuevos.

## Fuera de alcance

- `SeededRandom` (tarea 9), `JsonCreatureCatalog` (tarea 8) y la Criatura_Por_Defecto real (tarea 8).
- La Carga y los pasos (tarea 5).

## Seguridad

Sin entradas nuevas: el catálogo ya llega validado. El identificador cumple las reglas de `Creature`, así que no puede falsear líneas del log.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Caso de uso, puerto nuevo y primer `shared/` de `application` |
| `evaluador-seguridad` | No | Sin entradas externas, ficheros, red ni dependencias |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firmas sin lógica | — |
| 0 | Rojo | tester | 10 tests fallan por `NotImplementedError` | — |
| 0 | Verde y refactor | generador | Tests y quality gate en verde | — |
| 0 | Verificación | tester | 3 casos más; 209 tests en verde, cobertura del 100 % | Ninguno |
| 0 | Evaluación | evaluador | — | Ninguno |
| 0 | Evaluación | evaluador-arquitectura | — | Ninguno |

**Veredictos del verificador:**

El verificador no actuó: no hubo hallazgos. Vueltas de corrección: 0.

**Para la tarea 8:** un catálogo sin criaturas tiene que lanzar `CatalogUnavailableError`; si `load()` devolviera una lista vacía, el caso de uso fallaría en vez de usar la Criatura_Por_Defecto.

**Para la tarea 17:** en `design.md`, el plan de tests nombra tests que se llaman de otra forma, y la línea de las tildes dice "Se comprueba con la tarea 4", que no dibuja nada.

**Commit de la tarea:** el de `feat:` de la tarea 4 en `spec/001-pantalla-de-carga`.
