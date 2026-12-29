# Ficha — pantalla-de-carga, tarea 11

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 11 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear los componentes reutilizables de `presentation/shared/` sobre los que se montan las escenas: el puerto `Screen` y su adaptador de Pyxel, `Scene`, la entrada del jugador, la barra de progreso y el texto centrado. Más `RecordingScreen`, el doble de prueba.

## Criterios

Texto literal de `requirements.md`:

- `pantalla-de-carga R1.2`: MIENTRAS se muestre la Pantalla_De_Carga, EL Sistema DEBERÁ mostrar el nombre del juego y la Barra_De_Progreso. (Aquí, la Barra_De_Progreso.)
- `pantalla-de-carga R4.2`: CUANDO el Jugador pulse Intro o Espacio con la Carga terminada, EL Sistema DEBERÁ pasar a la Escena_Siguiente. (Aquí, la lectura de las teclas.)
- `pantalla-de-carga R5.2`: CUANDO la Criatura_Elegida llegue a un extremo de la Zona_De_Paseo, EL Sistema DEBERÁ cambiar su sentido y dibujarla mirando hacia donde camina. (Aquí, el volteo de la imagen.)

## Capas y ficheros

| Capa | Fichero (en `game/src/yunque/presentation/shared/`) | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `screen.py` | Nuevo | `Screen` (puerto) y `PyxelScreen` |
| `presentation` | `scene.py` | Nuevo | `Scene` (puerto) |
| `presentation` | `input.py` | Nuevo | `InputState` y `read_input` |
| `presentation` | `progress_bar.py` | Nuevo | `filled_width` y `draw_progress_bar` |
| `presentation` | `text_layout.py` | Nuevo | `CHAR_WIDTH` y `centered_x` |
| configuración | `pyproject.toml` | Existente | `game/tests/support` en `pythonpath` de pytest y en `mypy_path` |
| tests | `game/tests/support/recording_screen.py` | Nuevo | `RecordingScreen` (lo escribe el tester) |
| tests | `game/tests/unit/test_progress_bar.py` · `test_text_layout.py` | Nuevos | Tests sin Pyxel |
| tests | `game/tests/integration/conftest.py` · `test_pyxel_screen.py` · `test_read_input.py` | Nuevos | Tests con Pyxel sin ventana |

## Interfaz

```python
# screen.py
class Screen(Protocol):
    def clear(self, color: int) -> None: ...
    def text(self, x: int, y: int, text: str, color: int) -> None: ...
    def rect(self, x: int, y: int, width: int, height: int, color: int) -> None: ...    # relleno
    def rectb(self, x: int, y: int, width: int, height: int, color: int) -> None: ...   # solo el borde
    def sprite(self, x: int, y: int, bank: int, u: int, v: int, width: int, height: int,
               transparent_color: int) -> None: ...    # width negativo: imagen volteada

class PyxelScreen:   # implementa Screen con pyxel.cls, text, rect, rectb y blt
    ...

# scene.py
class Scene(Protocol):
    def update(self, input_state: InputState) -> "Scene | None": ...   # la escena nueva, o None
    def draw(self, screen: Screen) -> None: ...

# input.py
@dataclass(frozen=True)
class InputState:
    confirm: bool

def read_input() -> InputState: ...   # confirm: Intro (KEY_RETURN o KEY_KP_ENTER) o Espacio, con pyxel.btnp

# text_layout.py
CHAR_WIDTH: Final = 4                              # ancho de la fuente integrada de Pyxel
def centered_x(text: str, area_width: int) -> int: ...   # (area_width - len(text) * CHAR_WIDTH) // 2

# progress_bar.py
def filled_width(width: int, percent: int) -> int: ...   # width * percent // 100, con percent limitado a 0..100
def draw_progress_bar(screen: Screen, x: int, y: int, width: int, height: int, percent: int,
                      fill_color: int, border_color: int) -> None: ...
```

`draw_progress_bar` dibuja el borde con `rectb(x, y, width, height)` y el relleno con `rect` a 1 píxel por dentro: ancho `filled_width(width - 2, percent)` y alto `height - 2`. Con ancho 0 no dibuja el relleno.

`RecordingScreen` cumple `Screen` y anota cada llamada con sus argumentos, en orden.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R1.2 | Unitario | El relleno de la barra es proporcional al Progreso, con borde y 1 píxel de margen | 0, 1, 50, 99 y 100; fuera de rango; redondeo hacia abajo |
| R1.2 | Unitario | `centered_x` centra el texto | Texto vacío, ancho impar y texto más ancho que la zona |
| R1.2, R5.2 | Integración (Pyxel sin ventana) | `PyxelScreen` pinta en la pantalla: limpiar, texto, rectángulo, borde, imagen, color transparente y volteo | Leyendo píxeles con `pyxel.screen.pget` |
| R4.2 | Integración (Pyxel sin ventana) | `read_input` da `confirm` al pulsar Intro, Intro del teclado numérico o Espacio | Ninguna tecla; otra tecla; la tecla mantenida no repite |

Notas sobre Pyxel 3.0.8, comprobadas:
- `pyxel.init` solo se puede llamar **una vez por proceso** (la segunda lanza un `PanicException`): los tests de integración lo comparten en `conftest.py`;
- `pyxel.set_btn(key, state)` simula una tecla, y el estado de `btnp` cambia al avanzar de fotograma (`pyxel.flip()`).

Cada test cita su criterio en el docstring. Cobertura del 100 % de los ficheros nuevos.

## Fuera de alcance

- Las escenas, los textos, las posiciones y los colores (tareas 12 y 13), y `pyxel.init`, `run` y `load` del juego (tareas 13 y 15).

## Seguridad

No recibe entradas externas, salvo las teclas.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Puertos nuevos y adaptador de Pyxel |
| `evaluador-seguridad` | No | Sin ficheros, red, datos ni dependencias |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | `generador` | LISTO: firmas y `game/tests/support` en la configuración | — |
| 0 | Rojo | `tester` | 52 tests en rojo por `NotImplementedError` | — |
| 0 | Verde y refactor | `generador` | LISTO: 653 tests en verde; `scene.py` sin cubrir, porque ningún test lo importaba | — |
| 0 | Verificación | `tester` | LISTO: añadió 10 casos y `test_scene.py`; 663 tests en verde y cobertura 100 % | Ninguno |
| 0 | Panel | `evaluador` y `evaluador-arquitectura` | LISTO | Ninguno |

**Vueltas de corrección:** 0. Sin hallazgos, no actuó el `verificador`.

### Para tareas siguientes

- La fuente integrada de Pyxel 3.0.8 no dibuja tildes, `ñ`, `¿`, `¡` ni `…` (comprobado): los textos del juego no pueden llevarlos.
- `pyxel.init` solo se puede llamar una vez por proceso, y los tests de integración comparten una ventana de 64 × 64 (`conftest.py`).

### Pendiente para el autor

- **Nota (no es un hallazgo):** `test_read_input.py` tarda unos 10 s, casi toda la suite, probablemente por el test que mantiene la tecla pulsada 90 fotogramas. Se puede acortar.
- **Decisión de detalle:** «Intro» incluye el Intro del teclado numérico.
