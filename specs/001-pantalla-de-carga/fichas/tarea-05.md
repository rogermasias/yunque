# Ficha — pantalla-de-carga, tarea 05

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 5 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear la Carga: ejecuta los Pasos_De_Carga de uno en uno y calcula el Progreso con un reloj inyectado.

## Criterios

Texto literal de `requirements.md`:

- `pantalla-de-carga R2.1`: EL Sistema DEBERÁ ejecutar los Pasos_De_Carga uno detrás de otro, en el orden definido, y como mucho uno por cada fotograma de pantalla.
- `pantalla-de-carga R2.2`: EL Sistema DEBERÁ calcular el Progreso como el menor de dos valores: la fracción de Pasos_De_Carga terminados y la fracción de la Duración_Mínima transcurrida, de 0 a 100.
- `pantalla-de-carga R2.3`: CUANDO se hayan terminado todos los Pasos_De_Carga y haya transcurrido la Duración_Mínima, EL Sistema DEBERÁ dar la Carga por terminada, con el Progreso a 100.
- `pantalla-de-carga R2.4`: SI el reloj devuelve un instante anterior al de la lectura previa, EL Sistema DEBERÁ mantener el Progreso que ya mostraba, para que nunca disminuya.
- `pantalla-de-carga R2.5`: SI no hay ningún Paso_De_Carga, EL Sistema DEBERÁ calcular el Progreso solo con el tiempo transcurrido.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `application` | `game/src/yunque/application/shared/clock.py` | Nuevo | Puerto `Clock` |
| `application` | `game/src/yunque/application/shared/loading.py` | Nuevo | `LoadingStep` y `Loading` |
| tests | `game/tests/unit/test_loading.py` | Nuevo | Tests unitarios con un reloj falso |

## Interfaz

```python
# application/shared/clock.py
class Clock(Protocol):
    def now(self) -> float:
        """Return the seconds of a monotonic clock."""


# application/shared/loading.py
@dataclass(frozen=True)
class LoadingStep:
    name: str
    run: Callable[[], None]


class Loading:
    def __init__(self, steps: Sequence[LoadingStep], min_duration: float, clock: Clock) -> None: ...

    def update(self) -> None:
        """Run the next pending step, if any, and refresh the progress."""

    @property
    def progress(self) -> int: ...          # 0 to 100

    @property
    def finished(self) -> bool: ...

    @property
    def current_step_name(self) -> str | None: ...
```

Reglas:
- El tiempo empieza a contar en el primer `update()`, no al crear la Carga: se lee el reloj antes de ejecutar el primer paso. El tiempo transcurrido de cada `update()` se mide después de ejecutar su paso.
- Cada `update()` ejecuta como mucho un paso, el siguiente pendiente. Los pasos se copian al construir.
- `progress` es un entero, redondeado hacia abajo, del menor de las dos fracciones. Sin pasos, solo la del tiempo. Con `min_duration` menor o igual que 0, la fracción del tiempo es 1.
- `finished` es cierto cuando no quedan pasos y ha transcurrido `min_duration`. Solo entonces `progress` vale 100. Una vez terminada, sigue terminada.
- `progress` nunca disminuye.
- `current_step_name`: el nombre del siguiente paso pendiente; si ya se han ejecutado todos pero la Carga no ha terminado, el del último (R1.3); `None` si ha terminado o no hay pasos. Antes del primer `update()`, el del primer paso.
- Antes del primer `update()`: `progress` 0 y `finished` falso.
- Si un paso lanza una excepción, se propaga (la trata `App`, R7.2).
- Ni `time` ni `datetime`: solo el `Clock` inyectado.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R2.1 | Unitario | Los pasos se ejecutan en orden, uno por `update()` | Ninguno antes del primer `update()`; ninguno se repite; más `update()` que pasos |
| R2.2 | Unitario | El Progreso es el menor de las dos fracciones | Mandan los pasos; manda el tiempo; redondeo hacia abajo; justo antes de la Duración_Mínima no llega a 100 |
| R2.3 | Unitario | Termina con todos los pasos y la Duración_Mínima, con 100 | Exactamente en la Duración_Mínima; con tiempo de sobra pero un paso pendiente, no termina; el tiempo cuenta desde el primer `update()` |
| R2.4 | Unitario | El reloj que retrocede no baja el Progreso ni deshace el final | También retrocediendo antes del instante inicial |
| R2.5 | Unitario | Sin pasos, solo el tiempo | 0, la mitad y 100 |
| R2.2 (R1.3) | Unitario | `current_step_name` | Antes de empezar, entre pasos, todos hechos sin terminar, terminada y sin pasos |
| R2.1 | Unitario | La excepción de un paso se propaga | — |

El reloj falso va en los tests. Cada test cita su criterio en el docstring. Cobertura del 100 % de los ficheros nuevos.

## Fuera de alcance

- `MonotonicClock` (tarea 9), la barra de progreso (tarea 11) y la escena (tarea 12).

## Seguridad

Sin datos externos, ficheros ni red.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea dos módulos y un puerto (la tarea proponía solo el funcional) |
| `evaluador-seguridad` | No | Sin entradas externas, ficheros, red ni dependencias |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firmas sin lógica | — |
| 0 | Rojo | tester | 26 tests fallan por `NotImplementedError` | — |
| 0 | Verde y refactor | generador | Tests y quality gate en verde | — |
| 0 | Verificación | tester | 4 casos más; 239 tests en verde, cobertura del 100 % | T1, T2 y T3, menores |
| 0 | Evaluación | evaluador | — | F1, menor (el mismo que T2) |
| 0 | Evaluación | evaluador-arquitectura | — | Ninguno |

**Veredictos del verificador:**

El verificador no actuó: no hubo hallazgos bloqueantes ni importantes. Vueltas de corrección: 0.

**Pendiente para el autor:**
- **T2 y F1 (menor, redacción de R2.4):** si el reloj retrocede justo cuando termina un paso, el Progreso puede subir. Nunca baja, que es la finalidad del criterio, y con un reloj monótono no ocurre. La lectura literal ("mantener el que ya mostraba") pediría aclarar R2.4.
- **T1 (menor, fuera de spec):** un paso que llamara a `update()` de su propia Carga se ejecutaría dos veces. Ningún paso previsto tiene acceso a la Carga.
- **Reintento:** un paso que lanza una excepción queda pendiente, y otro `update()` lo volvería a ejecutar. `App` pasa a la escena de error (tarea 13), así que no se repite.

**Para la tarea 17:** alinear los nombres de tests de `design.md`.

**Commit de la tarea:** el de `feat:` de la tarea 5 en `spec/001-pantalla-de-carga`.
