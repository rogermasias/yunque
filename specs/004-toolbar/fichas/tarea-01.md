# Ficha — toolbar, tarea 01

**Spec:** `specs/004-toolbar/` · **Tarea:** 01 de `tasks.md` · **Fecha:** 2027-01-02 · **Usuario:** `rogermasias` · **Aprobada por:** no hizo falta cambiar la spec

## Objetivo

La lectura del teclado aprende a leer también el ratón (posición y clic izquierdo) y las teclas de función F2, F3 y F4. Nada más las usa todavía.

## Criterios

Texto literal de `requirements.md`:

- `toolbar R3.2`: SI el ratón está fuera de la ventana, EL Sistema DEBERÁ no mostrar el Puntero ni resaltar ningún Botón_Señalado. (En esta tarea: la posición leída es `None` fuera de la ventana.)
- `toolbar R5.5`: MIENTRAS el Jugador mantenga pulsado el ratón, el Atajo o Intro, EL Sistema DEBERÁ contarlo como una sola vez.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `game/src/yunque/presentation/shared/input.py` | Existente | `FunctionKey`, tres campos nuevos en `InputState` y su lectura en `read_input` |

## Interfaz

```python
class FunctionKey(StrEnum):
    F2 = "F2"
    F3 = "F3"
    F4 = "F4"

@dataclass(frozen=True)
class InputState:
    # lo que ya tiene (confirm, text, erase, next_field, submit) y, al final:
    pointer: tuple[int, int] | None = None   # None fuera de la ventana
    click: bool = False                      # botón izquierdo
    function_keys: frozenset[FunctionKey] = frozenset()
```

Reglas de `read_input`:
- `pointer`: `(pyxel.mouse_x, pyxel.mouse_y)` si `0 <= x < pyxel.width` y `0 <= y < pyxel.height`; si no, `None`.
- `click`: `pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT)`, sin repetición.
- `function_keys`: las de F2, F3 y F4 pulsadas en este fotograma, con `btnp` sin repetición.
- El docstring del módulo y de la función se actualizan para incluir el ratón.

## Tests

En `game/tests/integration/test_read_input.py` (Pyxel sin ventana, ventana de 64 × 64 del `conftest.py`).

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R3.2 | Integración | La posición del puntero | Dentro; las cuatro esquinas (0,0), (63,0), (0,63), (63,63); fuera por cada lado: x=-1, y=-1, x=64, y=64, y muy lejos → `None` |
| R3.2 | Integración | El clic | Se lee en el fotograma en que se pulsa; soltar no es un clic; el botón derecho y el central no cuentan |
| R5.5 | Integración | Clic, F2, F3 y F4 se cuentan una sola vez | Mantener 90 fotogramas; volver a pulsar tras soltar cuenta otra vez; dos teclas a la vez llegan las dos; F1 y F5 no cuentan; F2 no escribe texto |

**Tests que cambian** (aprobado por `rogermasias` el 2027-01-02, solo se añade a lo esperado): los que comparan la lectura entera esperan ahora `pointer=(0, 0)`, la posición de Pyxel sin ventana. `release_all` debe soltar también el botón izquierdo y las teclas nuevas y devolver el ratón a `(0, 0)`, porque es un estado global de Pyxel. No se quita ninguna comprobación. Cada test nuevo cita `toolbar R<n>.<m>` en su docstring.

## Fuera de alcance

- La barra, los iconos y las escenas (tareas 2 en adelante).
- Enseñar el puntero: lo dibuja la barra.

## Seguridad

La entrada nueva es la posición del ratón, que puede estar fuera de la ventana; se normaliza a `None` (control de `design.md`, A10). No hay ficheros, red ni datos guardados. `text` sigue fuera de `repr`.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | No | No crea módulos, puertos ni adaptadores, ni cruza capas |
| `evaluador-seguridad` | No | Solo lee teclas y el ratón; no cambia cómo se trata lo escrito |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | `FunctionKey` y los tres campos; 1161 tests en verde | — |
| 0 | Rojo | tester | 50 tests nuevos o cambiados fallan porque no se leen el ratón ni las teclas | — |
| 0 | Verde y refactor | generador | 1193 tests en verde; `input.py` al 100 % | — |
| 0 | Verificación | tester | 6 casos más; 1199 en verde; quality gate en verde | T1 |
| 0 | Evaluación | evaluador | Sin hallazgos | — |

**Veredictos del verificador:**

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|
| T1: el puntero podría no pasar a `None` al salir de una ventana real | Descartado (Windows) | Pyxel 3.0.8 consulta la posición global del cursor en cada fotograma (`poll_events.rs`, `SDL_GetGlobalMouseState`) | Se comprueba a mano en el paso 11 de `tasks.md` |

**Pendiente para el autor:** ningún hallazgo. Dos notas: en Linux con Wayland o en la web, Pyxel lee el ratón de otra forma y el puntero podría quedarse en el borde al salir; y a menos de un píxel del juego por fuera del borde izquierdo o superior, la posición se lee como 0.

**Commit de la tarea:** el de la tarea 01 en `spec/004-toolbar`.
