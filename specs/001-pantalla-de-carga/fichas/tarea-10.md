# Ficha — pantalla-de-carga, tarea 10

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 10 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear `Walker`, el paseo de una figura de lado a lado, con su alternancia de fotogramas. Es lógica pura, sin Pyxel, y es el primer módulo de `presentation/shared/`.

## Criterios

Texto literal de `requirements.md`:

- `pantalla-de-carga R5.1`: MIENTRAS se muestre la Criatura_Elegida, EL Sistema DEBERÁ desplazarla en horizontal, a velocidad constante y sin salir de la Zona_De_Paseo.
- `pantalla-de-carga R5.2`: CUANDO la Criatura_Elegida llegue a un extremo de la Zona_De_Paseo, EL Sistema DEBERÁ cambiar su sentido y dibujarla mirando hacia donde camina.
- `pantalla-de-carga R5.3`: MIENTRAS la Criatura_Elegida camine, EL Sistema DEBERÁ alternar sus dos Fotogramas_De_Animación a un ritmo constante.
- `pantalla-de-carga R5.4`: SI la Criatura_Elegida solo tiene un Fotograma_De_Animación, EL Sistema DEBERÁ mostrar siempre ese.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `game/src/yunque/presentation/shared/__init__.py` | Nuevo | Paquete de componentes reutilizables |
| `presentation` | `game/src/yunque/presentation/shared/walker.py` | Nuevo | `Walker` |
| configuración | `pyproject.toml` | Existente | Contrato de `import-linter`: `yunque.presentation.shared` no importa el resto de `presentation` (igual que los otros `shared`) |
| tests | `game/tests/unit/test_walker.py` | Nuevo | Tests |

## Interfaz

```python
# presentation/shared/walker.py
class Walker:
    def __init__(
        self, left: int, right: int, speed: int, frame_count: int, ticks_per_frame: int
    ) -> None: ...
    def update(self) -> None: ...          # un fotograma de pantalla
    @property
    def x(self) -> int: ...
    @property
    def facing_left(self) -> bool: ...
    @property
    def frame(self) -> int: ...            # de 0 a frame_count - 1
```

- `left` y `right` son el menor y el mayor valor de `x`, los dos incluidos.
- Empieza en `x = left`, mirando a la derecha y en el fotograma 0.
- Cada `update()` avanza `speed` píxeles en su sentido. Si llega a un extremo o lo sobrepasaría, se queda en el extremo y cambia de sentido en ese mismo `update()`.
- El fotograma cambia cada `ticks_per_frame` llamadas a `update()` y vuelve a 0 después del último.
- `ValueError` si `left >= right`, o si `speed`, `frame_count` o `ticks_per_frame` son menores que 1.
- No sabe qué dibuja ni importa `pyxel`.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R5.1 | Unitario | Avanza `speed` por `update()` y no sale nunca de `[left, right]` en muchas vueltas | Paso que no encaja con el ancho; `speed` mayor que el ancho; argumentos no válidos |
| R5.2 | Unitario | Al llegar a cada extremo se queda en él, cambia de sentido y `facing_left` lo refleja | Llegada exacta y sobrepasando; los dos extremos |
| R5.3 | Unitario | Alterna 0 y 1 cada `ticks_per_frame`, a ritmo constante, también al dar la vuelta | `ticks_per_frame` 1 y 8 |
| R5.4 | Unitario | Con `frame_count` 1, el fotograma es siempre 0 | — |

Cada test cita su criterio en el docstring. Cobertura del 100 % del fichero nuevo.

## Fuera de alcance

- Dibujar, los valores concretos de la Zona_De_Paseo y la escena (tareas 11 y 12).
- En la tarea 12, el `right` del `Walker` es el borde derecho de la zona **menos el ancho de la criatura**, para que una criatura de 64 píxeles no se salga.

## Seguridad

No recibe entradas externas.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Primer paquete `presentation/shared/` y un contrato de capas nuevo |
| `evaluador-seguridad` | No | Lógica pura, sin entradas externas ni dependencias |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | `generador` | LISTO: paquete, firmas y contrato de `import-linter` | — |
| 0 | Rojo | `tester` | 26 tests en rojo por `NotImplementedError` | — |
| 0 | Verde y refactor | `generador` | LISTO: 601 tests en verde, cobertura 100 % y quality gate en verde | — |
| 0 | Verificación | `tester` | LISTO, sin tests nuevos; comprobó con una sonda que el contrato nuevo detecta la violación | Ninguno |
| 0 | Panel | `evaluador` y `evaluador-arquitectura` | LISTO | Ninguno |

**Vueltas de corrección:** 0. Sin hallazgos, no actuó el `verificador`.

### Para tareas siguientes

- Tarea 12: `Walker` lanza `ValueError` si `left >= right`, así que la Zona_De_Paseo tiene que ser más ancha que la criatura más grande (64 píxeles).
- Tarea 17: los nombres de los tests del plan de `design.md` no coinciden con los reales.
