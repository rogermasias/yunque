# Ficha — pantalla-de-carga, tarea 13

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 13 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear la Escena_Siguiente provisional (`ComingSoonScene`), la del error genérico (`ErrorScene`) y `App`, que cambia de escena y protege `update` y `draw`.

## Criterios

Texto literal de `requirements.md`:

- `pantalla-de-carga R4.2`: CUANDO el Jugador pulse Intro o Espacio con la Carga terminada, EL Sistema DEBERÁ pasar a la Escena_Siguiente.
- `pantalla-de-carga R7.2`: SI se produce cualquier otro error inesperado, EL Sistema DEBERÁ mostrar el mismo mensaje genérico, sin la traza, y registrar el detalle en el log.

## Capas y ficheros

| Capa | Fichero (en `game/src/yunque/presentation/`) | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `scenes/coming_soon_scene.py` · `scenes/error_scene.py` | Nuevos | Las dos escenas |
| `presentation` | `app.py` | Nuevo | `App` |
| `presentation` | `shared/text_layout.py` | Existente | `draw_centered_text`: el texto centrado pasa aquí con su segundo uso (decisión 0032) |
| `presentation` | `scenes/loading_scene.py` | Existente | Usa `draw_centered_text` en lugar de su función privada, sin cambiar lo que se ve |
| `presentation` | `texts.py` · `layout.py` | Existentes | `COMING_SOON`, `UNEXPECTED_ERROR` y `CENTER_Y` |
| tests | `game/tests/unit/test_scenes.py` · `test_app.py` y `test_text_layout.py` | Nuevos y existente | Tests |

## Interfaz

```python
# texts.py
COMING_SOON: Final = "Muy pronto"
UNEXPECTED_ERROR: Final = "Ha ocurrido un error. Pulsa Esc para salir."

# layout.py
CENTER_Y: Final = 93           # línea de texto centrada en vertical (la fuente mide 6 de alto)

# shared/text_layout.py
def draw_centered_text(screen: Screen, text: str, y: int, area_width: int, color: int) -> None: ...

# scenes/coming_soon_scene.py  y  scenes/error_scene.py
class ComingSoonScene:   # implementa Scene
class ErrorScene:        # implementa Scene

# app.py
class App:
    def __init__(self, first_scene: Scene, screen: Screen, read_input: Callable[[], InputState]) -> None: ...
    def update(self) -> None: ...
    def draw(self) -> None: ...
    def run(self) -> None: ...     # pyxel.run(self.update, self.draw)
```

- Las dos escenas no cambian nunca de escena (`update` devuelve `None`): `draw` limpia la pantalla con `BACKGROUND_COLOR` y escribe su texto centrado en `CENTER_Y` con `TEXT_COLOR`.
- `App.update`: lee la entrada, llama a `scene.update` y, si devuelve una escena, pasa a ella.
- `App.draw`: llama a `scene.draw(screen)`.
- Si `update` (también `read_input`) o `draw` lanzan una `Exception`, `App` la registra con `logger.exception` y pasa a `ErrorScene`; si fue en `draw`, la dibuja en ese mismo fotograma.
- Con `ErrorScene` ya puesta, una excepción no se vuelve a capturar (no hay nada mejor que mostrar, y así no se llena el log a 30 por segundo).
- `KeyboardInterrupt` y `SystemExit` no se capturan.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R4.2 | Unitario | `App` pasa a la escena que devuelve `update` y sigue en la misma con `None`; pasa la entrada leída | Varios fotogramas |
| R4.2 | Unitario | `ComingSoonScene` muestra "Muy pronto" centrado y no cambia | También con `confirm` |
| R7.2 | Seguridad (negativo) | Con una excepción en `update`, en `read_input` o en `draw`, se ve el mensaje genérico, sin traza ni texto de la excepción, y el detalle va al log | Un marcador en el mensaje de la excepción; el log tiene `exc_info` |
| R7.2 | Seguridad (negativo) | Con `ErrorScene` puesta, el error no se vuelve a capturar; `KeyboardInterrupt` y `SystemExit` pasan | — |
| R4.2 | Unitario | `run` entrega `update` y `draw` a `pyxel.run` | `pyxel.run` sustituido |
| R1.2 | Unitario | `draw_centered_text` escribe en `centered_x` | — |

Cada test cita su criterio en el docstring. Cobertura del 100 % de los ficheros nuevos. No se modifican los tests de `LoadingScene`.

## Fuera de alcance

- `main.py`, `pyxel.init` y la carga de los recursos (tarea 15).

## Seguridad

Controles de `design.md`: A10 (al Jugador, un mensaje genérico; el detalle, con `logger.exception`).

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | `App`, y un componente que pasa a `shared/` |
| `evaluador-seguridad` | Sí | Manejo de errores y lo que ve el Jugador |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | `generador` | LISTO | — |
| 0 | Rojo | `tester` | 32 tests en rojo por `NotImplementedError` | — |
| 0 | Verde y refactor | `generador` | LISTO: 728 tests en verde; `draw_centered_text` pasa a `shared/` | — |
| 0 | Verificación | `tester` | HALLAZGOS: añadió 11 casos; 739 tests en verde y cobertura 100 % | F1 |
| 0 | Panel | `evaluador`, `evaluador-arquitectura` y `evaluador-seguridad` | LISTO | Ninguno propio |
| 0 | Verificación de hallazgos | `verificador` | F1: confirmado, fuera de spec y de gravedad menor | — |

**Vueltas de corrección:** 0.

### Hallazgo F1 (aceptado por `rogermasias` el 2026-12-29: se deja y se anota)

Con `ErrorScene` ya puesta, `App.update` sigue leyendo el teclado. Si la lectura fallara una y otra vez, el mensaje genérico se vería un solo fotograma y el juego se cerraría. Solo se ha provocado con un lector falso: no se conoce ningún fallo real que lo cause. El código cumple esta ficha y ningún criterio de la spec.

### Para tareas siguientes

- Tarea 15: un fallo de Pyxel (`PanicException`) hereda de `BaseException`, así que `App` no lo captura y no se ve el mensaje genérico. Al escribir `main.py`, fijar el orden de `pyxel.init` y la carga de los recursos.
- Tarea 17: `design.md` no nombra `draw_centered_text`, y algunos nombres de tests de su plan no coinciden con los reales.
