# Ficha — toolbar, tarea 02

**Spec:** `specs/004-toolbar/` · **Tarea:** 02 de `tasks.md` · **Fecha:** 2027-01-02 · **Usuario:** `rogermasias` · **Aprobada por:** no hizo falta cambiar la spec

## Objetivo

Crear la barra genérica: se le dan los botones una vez, `show` elige cuáles se ven y con qué textos, y `draw` la dibuja. Sin ratón, teclas ni marca (tareas 3 y 4).

## Criterios

Texto literal de `requirements.md`:

- `toolbar R1.3`: EL Sistema DEBERÁ mostrar de cada Botón visible su Icono y, a la derecha, su Atajo, sin la Etiqueta.
- `toolbar R2.1`: DONDE un Botón esté configurado como oculto, EL Sistema DEBERÁ no mostrarlo ni dejar su hueco.
- `toolbar R2.2`: DONDE la Toolbar esté configurada para enseñar las Etiquetas, EL Sistema DEBERÁ mostrar la de cada Botón visible, en el Idioma_Activo, entre el Icono y el Atajo.
- `toolbar R2.3`: DONDE la Toolbar esté configurada para no enseñar los Atajos, EL Sistema DEBERÁ no mostrarlos, y los Atajos DEBERÁN seguir funcionando. (En esta tarea: no mostrarlos.)
- `toolbar R2.6`: DONDE todos los Botones estén ocultos, EL Sistema DEBERÁ mostrar la barra vacía.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `game/src/yunque/presentation/shared/toolbar.py` | Nuevo | `ToolbarItem`, `ToolbarStyle` y `Toolbar` (`show` y `draw`) |

Genérico: no conoce los botones del juego ni los textos; recibe lo que cambia por parámetros (decisión 0032).

## Interfaz

```python
@dataclass(frozen=True)
class ToolbarItem:
    item_id: str
    icon: PixelSprite
    label: str
    key: FunctionKey          # su valor, "F2", es lo que se enseña
    frame: int = 0            # qué fotograma del icono se dibuja

@dataclass(frozen=True)
class ToolbarStyle:
    width: int                # ancho de la barra (la ventana)
    height: int               # alto de la barra
    text_y: int               # línea de los textos, desde arriba de la pantalla
    background_color: int
    text_color: int
    hover_color: int          # lo usa la tarea 3
    flash_color: int          # lo usa la tarea 3
    marked_color: int         # lo usa la tarea 4

class Toolbar:
    def __init__(self, items: Sequence[ToolbarItem], style: ToolbarStyle,
                 pointer_icon: PixelSprite, text_width: Callable[[str], int]) -> None: ...
    def show(self, visible: Collection[str], show_text: bool = False,
             show_shortcut: bool = True) -> None: ...
    def draw(self, screen: Screen) -> None: ...
```

Reglas:
- La barra ocupa `(0, 0, style.width, style.height)` y empieza sin ningún botón visible.
- `items` se da empezando por el de la **derecha**; ese orden no cambia. El orden en que venga `visible` no importa.
- `show` calcula las posiciones con `text_width`. Un identificador de `visible` que no existe lanza `ValueError`, y no cambia lo que había.
- **Ancho de un botón:** 2 de margen + icono (`icon.width`) + (2 + ancho de la etiqueta, si `show_text`) + (2 + ancho de la tecla, si `show_shortcut`) + 2 de margen. Entre botones y hasta el borde derecho hay 2 píxeles: el primer botón acaba en `width - 2` (exclusivo) y cada siguiente acaba 2 píxeles antes de donde empieza el anterior.
- **Dibujo:** primero la franja (`rect` de toda la barra con `background_color`); después, por botón: el icono en `(x + 2, (height - icon.height) // 2)` con `sprite(..., frame, False)`; la etiqueta, si se enseña, en `x + 2 + icon.width + 2`; la tecla, si se enseña, 2 píxeles después de la etiqueta (o del icono); los textos en `text_y` con `text_color`.
- Los botones ocultos no se dibujan ni ocupan sitio. Con todos ocultos, solo la franja.
- El puntero (`pointer_icon`) se guarda y no se dibuja todavía (tarea 3).

## Tests

En `game/tests/unit/test_toolbar.py`, con `RecordingScreen` (`char_width` 5) y dibujos de prueba de 16 × 16.

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R1.3 | Unitario | Franja primero; por defecto, icono y tecla en sus posiciones exactas, sin etiqueta | Fotograma `frame`; orden de derecha a izquierda |
| R2.1 | Unitario | Ocultos no se dibujan ni dejan hueco: los ocho casos de tres botones | El orden de `visible` no importa; `show` repetido recalcula |
| R2.2 | Unitario | Con `show_text`, etiqueta entre icono y tecla, y posiciones recalculadas con su ancho | Con y sin tecla a la vez |
| R2.3 | Unitario | Con `show_shortcut=False` no se dibujan las teclas y el botón encoge | Con y sin etiqueta |
| R2.6 | Unitario | Con nada visible, y antes del primer `show`, solo la franja | Identificador desconocido: `ValueError` sin cambiar lo visible |

## Fuera de alcance

- Puntero, señalado, clic, teclas, destello (tarea 3) y marca (tarea 4).
- Los botones del juego, los colores de `layout.py` y los textos (tarea 5); la comprobación de que caben con la fuente real (`R2.5`, tarea 5).
- El aspecto de activado del modo online (`R2.4`, tarea 5).

## Seguridad

Sin entradas externas, ficheros ni datos: dibuja lo que recibe del programa. No aplica ningún control de `design.md`.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Crea un módulo nuevo en `presentation/shared/`, que debe ser genérico |
| `evaluador-seguridad` | No | No toca entradas externas, ficheros, red ni datos |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | `ToolbarItem`, `ToolbarStyle` y `Toolbar` sin lógica | — |
| 0 | Rojo | tester | 24 casos fallan con `NotImplementedError` | — |
| 0 | Verde y refactor | generador | `BLOQUEADO`: 22 verdes; 2 tests con posiciones mal calculadas (0 px entre botones en uno; el icono sin sus 2 px de margen en otro) | — |
| 0 | Rojo (corrección) | tester | Corregidos los números de esos 2 tests, aprobado por `rogermasias` el 2027-01-02; ninguna comprobación quitada | — |
| 0 | Verificación | tester | 3 casos más; 1226 en verde; quality gate en verde | F1 y F2 del tester, fuera de spec |
| 0 | Evaluación | evaluador y evaluador-arquitectura | Arquitectura sin hallazgos (7 contratos) | F1 |
| 1 | Regresión | tester | Test nuevo del centrado con un icono de 24 de alto; en verde, y en rojo con la mutación `style.height - 16` | — |

**Veredictos del verificador:**

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|
| F1: ningún test comprueba que el centrado del icono use su alto | Confirmado (hueco de los tests, no del código) | La mutación `style.height - 16` dejaba los 27 tests en verde | Un test nuevo. `toolbar.py` no cambia, así que no hubo paso de corrección del generador ni otra vuelta del panel: lo comprobó el especificador con la suite entera (1227 en verde) |

**Pendiente para el autor:** dos casos menores fuera de la spec, que solo se dan por un error del propio programa: un `frame` que el icono no tiene solo falla al dibujar, y dos botones con el mismo identificador se aceptan.

**Commit de la tarea:** el de la tarea 02 en `spec/004-toolbar`.
