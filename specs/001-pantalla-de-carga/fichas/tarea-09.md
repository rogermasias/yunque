# Ficha — pantalla-de-carga, tarea 09

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 9 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear los adaptadores reales de los puertos `Clock` y `RandomSource`: `MonotonicClock` y `SeededRandom`.

## Criterios

Texto literal de `requirements.md`:

- `pantalla-de-carga R3.1`: CUANDO se ejecute el Paso_De_Carga de las criaturas, EL Sistema DEBERÁ elegir al azar una Criatura del Catálogo_De_Criaturas, con la misma probabilidad para todas.
- `pantalla-de-carga R3.2`: CUANDO se use la misma Semilla con el mismo Catálogo_De_Criaturas, EL Sistema DEBERÁ elegir la misma Criatura.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `infrastructure` | `game/src/yunque/infrastructure/monotonic_clock.py` | Nuevo | `MonotonicClock` |
| `infrastructure` | `game/src/yunque/infrastructure/seeded_random.py` | Nuevo | `SeededRandom` |
| tests | `game/tests/integration/test_monotonic_clock.py` · `test_seeded_random.py` | Nuevos | Tests |

## Interfaz

```python
# infrastructure/monotonic_clock.py
class MonotonicClock:                                   # implementa Clock
    def now(self) -> float: ...                         # time.monotonic()


# infrastructure/seeded_random.py
class SeededRandom:                                     # implementa RandomSource
    def __init__(self, seed: int | None = None) -> None: ...
    def randrange(self, n: int) -> int: ...             # de 0 a n - 1
```

`SeededRandom`:
- usa su propio `random.Random`; nunca el generador global del módulo `random`;
- con `seed=None`, la Semilla es `secrets.randbits(64)`. Una Semilla `0` es una Semilla válida y se respeta;
- registra la Semilla usada en el log, en nivel `DEBUG`, para poder repetir una elección;
- `n <= 0` lanza `ValueError`;
- el aviso B311 de bandit se marca con `# nosec B311` y un comentario que explica que la elección no tiene ningún uso de seguridad.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R3.1 | Integración | Cubre todos los índices de 0 a n-1, sin salirse, con un reparto parecido para una Semilla fija | n = 1; n = 0 y negativo, `ValueError` |
| R3.2 | Integración | Dos instancias con la misma Semilla dan la misma secuencia; con `ChooseLoadingCreature` y un catálogo falso, la misma Criatura | Semilla 0; Semillas distintas dan secuencias distintas; usar el `random` global no la altera |
| R3.1, R3.2 | Integración | Sin Semilla, se pide una de 64 bits a `secrets` y se registra en `DEBUG`; registrada, repite la secuencia | `secrets.randbits` sustituido |
| R3.1 | Integración | `MonotonicClock.now()` devuelve el valor de `time.monotonic` y no retrocede | — |

`MonotonicClock` no tiene un criterio propio: sirve a la Carga (R2). Sus tests citan `pantalla-de-carga R2.2`.

Cada test cita su criterio en el docstring. Cobertura del 100 % de los ficheros nuevos.

## Fuera de alcance

- Conectarlos en `main.py` (tarea 15).
- Una Semilla configurable (R3 y punto de duda 8: sin opción de configuración).

## Seguridad

La aleatoriedad no tiene uso de seguridad (`design.md`): basta `random.Random`. La Semilla en el log no es un secreto.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Dos adaptadores nuevos |
| `evaluador-seguridad` | Sí | Aleatoriedad, `# nosec` y log |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | `generador` | LISTO | — |
| 0 | Rojo | `tester` | 28 tests en rojo por `NotImplementedError` | — |
| 0 | Verde y refactor | `generador` | LISTO: 571 tests en verde, cobertura 100 % y quality gate en verde | — |
| 0 | Verificación | `tester` | LISTO: añadió 4 casos; 575 tests en verde | Ninguno |
| 0 | Panel | `evaluador`, `evaluador-arquitectura` y `evaluador-seguridad` | LISTO | Ninguno |

**Vueltas de corrección:** 0. Sin hallazgos, no actuó el `verificador`.

### Pendiente para el autor

- **Nota (no es un hallazgo):** el test que repite la Semilla en otro proceso usa `subprocess.run` sin `timeout`; si el proceso hijo se colgara, la suite también.
