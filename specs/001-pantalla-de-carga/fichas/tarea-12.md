# Ficha — pantalla-de-carga, tarea 12

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 12 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear `LoadingScene`, la Pantalla_De_Carga, con sus textos (`texts.py`) y sus posiciones y colores (`layout.py`).

## Criterios

Texto literal de `requirements.md`:

- `pantalla-de-carga R1.2`: MIENTRAS se muestre la Pantalla_De_Carga, EL Sistema DEBERÁ mostrar el nombre del juego y la Barra_De_Progreso.
- `pantalla-de-carga R1.3`: MIENTRAS la Carga no haya terminado, EL Sistema DEBERÁ mostrar el nombre del Paso_De_Carga en curso.
- `pantalla-de-carga R1.4`: MIENTRAS haya una Criatura_Elegida, EL Sistema DEBERÁ mostrarla en la Zona_De_Paseo.
- `pantalla-de-carga R4.1`: CUANDO la Carga haya terminado, EL Sistema DEBERÁ mostrar el aviso "Pulsa Intro para continuar" en lugar del nombre del Paso_De_Carga.
- `pantalla-de-carga R4.2`: CUANDO el Jugador pulse Intro o Espacio con la Carga terminada, EL Sistema DEBERÁ pasar a la Escena_Siguiente.
- `pantalla-de-carga R4.3`: SI el Jugador pulsa Intro o Espacio antes de que termine la Carga, EL Sistema DEBERÁ ignorarlo.

En la escena se ven también `R5.1` a `R5.4`, con `Walker` (tarea 10).

## Capas y ficheros

| Capa | Fichero (en `game/src/yunque/presentation/`) | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `texts.py` | Nuevo | `GAME_NAME` y los textos de la carga |
| `presentation` | `layout.py` | Nuevo | Ventana, posiciones y colores |
| `presentation` | `scenes/__init__.py` · `scenes/loading_scene.py` | Nuevos | `LoadingScene` |
| tests | `game/tests/unit/test_loading_scene.py` | Nuevo | Tests con *fakes* y `RecordingScreen` |

## Interfaz

```python
# texts.py
GAME_NAME: Final = "Realmsmith"
LOADING_CREATURES: Final = "Cargando criaturas"
PRESS_TO_CONTINUE: Final = "Pulsa Intro para continuar"

# layout.py (solo constantes, sin pyxel)
SCREEN_WIDTH: Final = 256;  SCREEN_HEIGHT: Final = 192;  FPS: Final = 30
TITLE_Y: Final = 24
WALK_LEFT: Final = 24;  WALK_RIGHT: Final = 232      # bordes de la Zona_De_Paseo
CREATURE_BOTTOM_Y: Final = 120                        # la criatura apoya aquí: y = CREATURE_BOTTOM_Y - height
WALK_SPEED: Final = 1;  TICKS_PER_FRAME: Final = 8
BAR_X: Final = 48;  BAR_Y: Final = 140;  BAR_WIDTH: Final = 160;  BAR_HEIGHT: Final = 10
MESSAGE_Y: Final = 160
BACKGROUND_COLOR: Final = 1;  TEXT_COLOR: Final = 7
BAR_FILL_COLOR: Final = 11;  BAR_BORDER_COLOR: Final = 7
TRANSPARENT_COLOR: Final = 0                          # el color de las criaturas que no se pinta

# scenes/loading_scene.py
class LoadingScene:      # implementa Scene
    def __init__(
        self,
        choose_creature: ChooseLoadingCreature,
        clock: Clock,
        next_scene: Callable[[], Scene],
        min_duration: float = 2.0,
        extra_steps: Sequence[LoadingStep] = (),
    ) -> None: ...
    def update(self, input_state: InputState) -> Scene | None: ...
    def draw(self, screen: Screen) -> None: ...
```

- La Carga tiene el paso `LOADING_CREATURES`, que ejecuta `choose_creature.execute()` y guarda la Criatura_Elegida, y detrás los `extra_steps`.
- `update`: llama a `Loading.update()`. El fotograma en que aparece la Criatura_Elegida crea su `Walker` (`left = WALK_LEFT`, `right = WALK_RIGHT - width`), que empieza en el borde izquierdo; en los siguientes, `Walker.update()`. El paseo sigue cuando la Carga ha terminado. Si la Carga ha terminado y `input_state.confirm`, devuelve `next_scene()`; si no, `None`. `next_scene` solo se llama entonces.
- `draw`, en este orden: `clear`; el nombre del juego centrado; la criatura, si la hay, con `u + frame * width` y `width` negativo si mira a la izquierda; la barra de progreso; y centrado en `MESSAGE_Y`, el nombre del paso en curso o, con la Carga terminada, `PRESS_TO_CONTINUE`.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R1.2 | Unitario | Nombre del juego centrado y barra con el Progreso de la Carga | Progreso 0 antes del primer `update`, intermedio y 100 |
| R1.3 | Unitario | El nombre del paso en curso mientras carga | Con `extra_steps`, cambia al del siguiente paso |
| R1.4 | Unitario | No se dibuja criatura antes de elegirla; después, sí, apoyada en `CREATURE_BOTTOM_Y` y con sus fotogramas | Criaturas de 16 y 64 píxeles; catálogo no disponible: la de por defecto |
| R4.1 | Unitario | Con la Carga terminada, el aviso y no el nombre del paso | — |
| R4.2 | Unitario | Intro con la Carga terminada devuelve la escena de `next_scene` | Sin `confirm`, `None` |
| R4.3 | Unitario | `confirm` antes de terminar se ignora y no llama a `next_scene` | También con los pasos hechos pero sin la Duración_Mínima |
| R5.1–R5.3 | Unitario | La criatura no sale de la zona, se voltea al dar la vuelta y alterna fotogramas | Muchos fotogramas, con una criatura de 64 |

Las posiciones se comprueban contra las constantes de `layout.py`. Cada test cita su criterio en el docstring. Cobertura del 100 % de los ficheros nuevos.

## Fuera de alcance

- `ComingSoonScene`, `ErrorScene`, `App` y sus textos (tarea 13); `pyxel.init` y `main.py` (tarea 15).
- El nombre de la criatura en pantalla (`design.md`).

## Seguridad

No recibe entradas externas. Si un paso falla, la excepción sube hasta `App` (tarea 13).

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Primera escena: une el caso de uso, la Carga y los componentes |
| `evaluador-seguridad` | No | Sin entradas externas ni dependencias |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | `generador` | LISTO: `texts.py`, `layout.py` y las firmas de `LoadingScene` | — |
| 0 | Rojo | `tester` | 29 tests en rojo por `NotImplementedError` | — |
| 0 | Verde y refactor | `generador` | LISTO: 692 tests en verde, cobertura 100 % y quality gate en verde | — |
| 0 | Verificación | `tester` | LISTO: añadió 4 casos; 696 tests en verde | Ninguno |
| 0 | Panel | `evaluador` y `evaluador-arquitectura` | LISTO | Ninguno |

**Vueltas de corrección:** 0. Sin hallazgos, no actuó el `verificador`.

### Para tareas siguientes

- Tarea 13: si otra escena necesita texto centrado, el dibujo pasa de `loading_scene.py` a `presentation/shared/` (decisión 0032), sin copiarlo.
