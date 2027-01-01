# Ficha — inicio-de-sesion, tarea 06

**Spec:** `specs/003-inicio-de-sesion/` · **Tarea:** 06 de `tasks.md` · **Fecha:** 2026-12-31 · **Usuario:** `rogermasias` · **Aprobada por:** `rogermasias` (cambiar los tests de `test_read_input.py`)

## Objetivo

Que el juego lea texto del teclado y tenga un campo de texto reutilizable.

## Criterios

Texto literal de `requirements.md`:

- `inicio-de-sesion R2.2`: CUANDO el Jugador escriba, EL Sistema DEBERÁ añadir los caracteres al final del Campo_Activo, incluidos el espacio, `@`, las tildes y la `ñ`.
- `inicio-de-sesion R2.4`: CUANDO el Jugador pulse Retroceso, EL Sistema DEBERÁ borrar el último carácter del Campo_Activo, y seguir borrando mientras la tecla siga pulsada.
- `inicio-de-sesion R2.6`: EL Sistema DEBERÁ mostrar la Contraseña como un asterisco por carácter.
- `inicio-de-sesion R2.7`: SI un campo ha llegado a su máximo (254 caracteres el Correo y 128 la Contraseña), EL Sistema DEBERÁ no añadir más.
- `inicio-de-sesion R2.8`: SI el texto no cabe en el campo, EL Sistema DEBERÁ mostrar su parte final.

Tab (R2.3) e Intro (R2.5) se leen aquí; lo que hacen en la pantalla es de la tarea 7.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `presentation/shared/input.py` | Existente | `InputState` gana cuatro campos con valor por defecto y `read_input` los lee |
| `presentation` | `presentation/shared/text_field.py` | Nuevo | `TextField`, `TextFieldStyle` y `draw_text_field` |
| tests | `game/tests/unit/test_text_field.py` | Nuevo | — |
| tests | `game/tests/integration/test_read_input.py` | Existente | Lo esperado suma los campos nuevos, sin quitar ninguna comprobación, y casos nuevos |

## Interfaz

```python
# input.py
@dataclass(frozen=True)
class InputState:
    confirm: bool
    text: str = field(default="", repr=False)
    erase: bool = False
    next_field: bool = False
    submit: bool = False

# text_field.py
class TextField:
    def __init__(self, max_length: int, masked: bool = False) -> None: ...
    @property
    def text(self) -> str: ...            # lo escrito, sin enmascarar
    @property
    def masked(self) -> bool: ...
    def type(self, text: str) -> None: ...
    def erase(self) -> None: ...
    def clear(self) -> None: ...

@dataclass(frozen=True)
class TextFieldStyle:
    text_color: int
    border_color: int
    active_border_color: int

def draw_text_field(screen: Screen, field: TextField, x: int, y: int, width: int, height: int,
                    active: bool, style: TextFieldStyle) -> None: ...
```

- `read_input`: `confirm`, como hasta ahora; `text`, `pyxel.input_text`; `erase`, `pyxel.btnp(KEY_BACKSPACE, 15, 2)`; `next_field`, `btnp(KEY_TAB)`; `submit`, `btnp` de Intro (principal o del teclado numérico), no Espacio.
- `type` añade, en orden, solo los caracteres imprimibles (`str.isprintable`, que incluye el espacio), hasta `max_length`; el resto se descarta.
- `erase` quita el último carácter; con el campo vacío no hace nada.
- `draw_text_field`: borde de `(x, y, width, height)` con `active_border_color` si es el activo y `border_color` si no. El texto va dentro, a `x + 3` e `y + 2`. Oculto, un `*` por carácter. Si está activo, lleva detrás un cursor `_`. Se pinta el sufijo más largo que, con el cursor, quepa en `width - 6` píxeles, medido con `screen.text_width`. El cursor reserva su hueco solo en el campo activo.
- El contenido no sale en `repr` (R5.3).

## Comprobado en Pyxel 3.0.8, sin ventana

- `pyxel.input_text` se puede fijar con `set_input_text`, conserva caracteres de control y queda vacío tras `flip`.
- `btnp(tecla, 15, 2)` es cierto en los fotogramas 0, 15, 17, 19…

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R2.2 | Unitario e integración | Escribir añade al final; `read_input` entrega el texto | Espacio, `@`, tildes, `ñ`; varios caracteres a la vez; control (`\t`, `\n`, `\0`) descartados |
| R2.3, R2.5 | Integración | `next_field` y `submit` | Espacio confirma pero no envía; mantener la tecla no repite |
| R2.4 | Unitario e integración | `erase` | Campo vacío; repetición a los 15 fotogramas y cada 2; un carácter de dos bytes |
| R2.6 | Unitario | Oculto: asteriscos en pantalla y `text` real | Ninguna llamada a `screen.text` lleva el secreto |
| R2.7 | Unitario | Máximos | 254 y 255, 128 y 129; una tanda que cruza el límite |
| R2.8 | Unitario | Se pinta el final | Cabe justo; sobra un píxel; activo e inactivo; campo vacío; ancho en el que no cabe nada |
| R5.3 | Seguridad | `repr` de `InputState` y `TextField` sin el texto | — |

## Fuera de alcance

- La escena, el foco entre campos y los textos (tarea 7).
- Mover el cursor, seleccionar y pegar.

## Seguridad

Entra texto del teclado, que puede ser la contraseña. Controles de `design.md`: longitud máxima y solo imprimibles (A10), asteriscos (A04) y `repr` sin contenido (A09).

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea un componente en `presentation/shared/` |
| `evaluador-seguridad` | Sí | Es una entrada externa y maneja la contraseña. La tarea 6 lo daba como opcional |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Campos nuevos de `InputState` y `text_field.py` sin lógica | — |
| 0 | Rojo | tester | 77 tests fallan: la interfaz sin lógica | — |
| 0 | Verde y refactor | generador | 1022 tests, cobertura del 100 % | — |
| 0 | Verificación | tester | 1032 tests, quality gate y `pip-audit` en verde | Ninguno |
| 0 | Evaluación | evaluador | Criterios cumplidos; los tests de la 001 no se debilitan | Ninguno |
| 0 | Evaluación | evaluador-arquitectura | 7 contratos en verde | Ninguno |
| 0 | Evaluación | evaluador-seguridad | Controles de A04, A09 y A10 | Ninguno |

**Veredictos del verificador:**

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|

**Pendiente para el autor:** sin hallazgos. A mano: `@` con AltGr, las tildes y la `ñ`.

**Para la tarea 7:** la contraseña, en un campo `masked` con máximo `MAX_PASSWORD_LENGTH`, y el correo, con 254. Se envía con `submit`, nunca con `confirm`, porque Espacio confirma y además escribe.

**Commit de la tarea:** `feat: lectura del teclado y campo de texto`
