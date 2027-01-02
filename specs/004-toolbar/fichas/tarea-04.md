# Ficha — toolbar, tarea 04

**Spec:** `specs/004-toolbar/` · **Tarea:** 04 de `tasks.md` · **Fecha:** 2027-01-02 · **Usuario:** `rogermasias` · **Aprobada por:** no hizo falta cambiar la spec

## Objetivo

La barra sabe marcar un botón, para llegar a él con Tab, y activar el marcado, para Intro. Las escenas lo usarán en las tareas 6 y 7.

## Criterios

Texto literal de `requirements.md`:

- `toolbar R4.3`: CUANDO el Jugador pulse Tab en la Pantalla_Provisional, EL Sistema DEBERÁ marcar el siguiente Botón visible: la primera vez, el de ajustes; después, usuario, modo online y otra vez ajustes. (En esta tarea: el recorrido de la barra.)
- `toolbar R4.5`: MIENTRAS haya un Botón_Marcado, EL Sistema DEBERÁ señalarlo con un borde, y solo a él: ningún campo DEBERÁ aparecer como Campo_Activo. (En esta tarea: el borde.)
- `toolbar R4.6`: CUANDO el Jugador pulse Intro con un Botón_Marcado, EL Sistema DEBERÁ Activarlo y dejarlo marcado. (En esta tarea: `activate_marked`.)

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `game/src/yunque/presentation/shared/toolbar.py` | Existente | `has_marked`, `mark_next`, `activate_marked` y el borde |

## Interfaz

```python
class Toolbar:
    @property
    def has_marked(self) -> bool: ...
    def mark_next(self) -> bool: ...       # False al pasar del último: no queda ninguno marcado
    def activate_marked(self) -> None: ...
    # show, update y draw, sin cambios de firma
```

Reglas:
- Al crear la barra y tras cada `show` no hay ningún botón marcado. Un `show` rechazado (`ValueError`) no cambia la marca.
- `mark_next`: sin marca, marca el primer botón visible (el de más a la derecha) y devuelve `True`; con marca, pasa al siguiente visible y devuelve `True`; si el marcado era el último, quita la marca y devuelve `False`. Sin botones visibles devuelve `False`.
- `has_marked`: si hay un botón marcado.
- `activate_marked`: activa el botón marcado, con el mismo destello que un clic o una tecla, y lo deja marcado. Sin marca, no hace nada. Se llama después de `update`, así que gana al clic y a la tecla del mismo fotograma.
- `update` (ratón y teclas) no cambia la marca.
- **Dibujo:** en el botón marcado, después del fondo y antes del icono, `rectb` de su rectángulo (el mismo que el del ratón) con `marked_color`.

## Tests

En `game/tests/unit/test_toolbar.py`. Solo se añaden tests.

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R4.3 | Unitario | Recorrido de derecha a izquierda, `False` al final y vuelta a empezar; dos vueltas | Botones ocultos; un solo botón; barra vacía; antes de `show`; `show` quita la marca; un `show` rechazado la conserva |
| R4.5 | Unitario | Un solo borde, en el rectángulo del marcado, entre el fondo y el icono | Sin marca, ningún borde; con fondo de señalado y de destello a la vez; ratón y teclas no mueven la marca |
| R4.6 | Unitario | `activate_marked` enciende el destello del marcado y lo deja marcado | Sin marca, nada; repetido reinicia la cuenta; gana a un clic o tecla del mismo fotograma |

## Fuera de alcance

- Tab e Intro en las escenas (tareas 6 y 7).

## Seguridad

No hay entradas nuevas. La marca es estado de la pantalla; `show` la quita para que no pase de una pantalla a otra.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | No | No crea módulos ni cruza capas |
| `evaluador-seguridad` | No | No toca datos, ficheros, red ni usuarios |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firmas de `has_marked`, `mark_next` y `activate_marked` | — |
| 0 | Rojo | tester | 29 casos fallan con `NotImplementedError` | — |
| 0 | Verde y refactor | generador | 1322 en verde; `toolbar.py` al 100 % | — |
| 0 | Verificación | tester | 4 casos más; 1326 en verde; quality gate completo en verde | Ninguno |
| 0 | Evaluación | evaluador | Las 17 mutaciones detectadas | Ninguno |

**Veredictos del verificador:** no se lanzó; no hubo hallazgos.

**Pendiente para el autor:** nada. Para la ficha 06: tras el `False` de `mark_next`, «Próximamente» tiene que llamarlo otra vez para volver a ajustes (R4.3).

**Commit de la tarea:** el de la tarea 04 en `spec/004-toolbar`.
