# Ficha — inicio-de-sesion, tarea 02

**Spec:** `specs/003-inicio-de-sesion/` · **Tarea:** 02 de `tasks.md` · **Fecha:** 2026-12-30 · **Usuario:** `rogermasias`

## Objetivo

Crear `AttemptLimiter`, que cuenta los fallos seguidos y dice cuántos segundos hay que esperar antes de volver a comprobar unos datos.

## Criterios

Texto literal de `requirements.md`:

- `inicio-de-sesion R6.3`: CUANDO haya 5 Intentos_Fallidos seguidos, con cualquier Correo, EL Sistema DEBERÁ iniciar una Espera de 30 segundos.
- `inicio-de-sesion R6.4`: CUANDO haya otro Intento_Fallido después de una Espera, EL Sistema DEBERÁ iniciar otra del doble de duración, hasta un máximo de 5 minutos.
- `inicio-de-sesion R6.6`: CUANDO el Jugador entre, EL Sistema DEBERÁ poner a cero los Intentos_Fallidos y la duración de la Espera.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `application` | `game/src/yunque/application/attempt_limiter.py` | Nuevo | `AttemptLimiter` |
| tests | `game/tests/unit/test_attempt_limiter.py` | Nuevo | Los tests de la tabla, con un reloj falso |

Usa el puerto que ya existe, `yunque.application.shared.clock.Clock`, con un reloj monótono.

## Interfaz

```python
class AttemptLimiter:
    def __init__(self, clock: Clock) -> None: ...
    def remaining_seconds(self) -> int: ...   # 0 si se puede intentar
    def record_failure(self) -> None: ...
    def reset(self) -> None: ...
```

Comportamiento, según `design.md`:
- Los fallos 1 a 4 no hacen esperar. El 5.º inicia una Espera de 30 s. Cada fallo posterior inicia otra: 60, 120, 240 y 300 s, y a partir de ahí siempre 300.
- `remaining_seconds` devuelve los segundos que faltan redondeados hacia arriba, y 0 cuando la Espera ha terminado. Justo después del fallo que la inicia devuelve su duración exacta, sea cual sea el valor del reloj.
- `reset` pone a cero los fallos y la duración, y termina cualquier Espera.
- El limitador no sabe de correos: los fallos se cuentan todos juntos.
- No se llama a `record_failure` mientras dura una Espera (lo garantiza `LogIn`, tarea 3).

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R6.3 | Unitario | Sin fallos y con 1 a 4 fallos no hay espera; con el 5.º, 30 s | El instante justo antes de acabar (queda 1), el de acabar (0) y después (0); redondeo hacia arriba con fracciones; 30 exactos aunque el reloj empiece en un valor con decimales |
| R6.4 | Unitario | Cada fallo tras una espera la duplica | 60, 120, 240, 300 y 300 otra vez; terminar de esperar no pone el contador a cero |
| R6.6 | Unitario | `reset` pone todo a cero | Durante una espera; después de él hacen falta otra vez 5 fallos y la primera espera vuelve a ser de 30 s; `reset` sin fallos |

El reloj falso se define en el propio test y lo avanza el test. Sin `time.sleep`. Cada test cita su criterio en el docstring (`inicio-de-sesion R6.x`).

## Fuera de alcance

- Guardar la espera entre ejecuciones (riesgo aceptado, decisión 0038).
- Mostrar los segundos y no comprobar datos durante la espera (tareas 3 y 7).

## Seguridad

Control de A07 de `design.md`: espera creciente con el reloj monótono, de modo que cambiar la hora del equipo no la salta.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea un módulo nuevo en `application/`, que usa un puerto (`tasks.md` no lo proponía) |
| `evaluador-seguridad` | Sí | Es un control contra adivinar contraseñas |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | `AttemptLimiter` sin lógica | — |
| 0 | Rojo | tester | 28 tests fallan por la interfaz sin lógica | — |
| 0 | Verde y refactor | generador | 788 tests, cobertura del 100 % | — |
| 0 | Verificación | tester | 3 casos más (791), quality gate y `pip-audit` en verde | Ninguno |
| 0 | Evaluación | evaluador | R6.3, R6.4 y R6.6 cumplidos | Ninguno |
| 0 | Evaluación | evaluador-arquitectura | `lint-imports` en verde | Ninguno |
| 0 | Evaluación | evaluador-seguridad | Control de A07 con tests negativos | Ninguno |

**Veredictos del verificador:** no actuó, porque no hubo hallazgos.

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|

**Pendiente para el autor:** nada.

**Para la tarea 3** (notas de los evaluadores): `LogIn` tiene que consultar `remaining_seconds` antes de comprobar o de registrar un fallo, con un test de que durante la Espera ni la contraseña correcta entra. **Para la tarea 8:** una sola instancia del limitador en cada ejecución.

**Commit de la tarea:** `feat: espera tras varios intentos fallidos seguidos`
