# Ficha — toolbar, tarea 03

**Spec:** `specs/004-toolbar/` · **Tarea:** 03 de `tasks.md` · **Fecha:** 2027-01-02 · **Usuario:** `rogermasias` · **Aprobada por:** no hizo falta cambiar la spec

## Objetivo

La barra responde al ratón y a las teclas de función: señala el botón de debajo del puntero, activa con clic o tecla, muestra el destello y dibuja el puntero.

## Criterios

Texto literal de `requirements.md`:

- `toolbar R2.3`: DONDE la Toolbar esté configurada para no enseñar los Atajos, EL Sistema DEBERÁ no mostrarlos, y los Atajos DEBERÁN seguir funcionando. (En esta tarea: siguen funcionando.)
- `toolbar R3.1`: MIENTRAS el ratón esté dentro de la ventana en una pantalla con Toolbar, EL Sistema DEBERÁ mostrar el Puntero en su posición, por encima de todo lo demás.
- `toolbar R3.2`: SI el ratón está fuera de la ventana, EL Sistema DEBERÁ no mostrar el Puntero ni resaltar ningún Botón_Señalado.
- `toolbar R3.3`: MIENTRAS haya un Botón_Señalado, EL Sistema DEBERÁ resaltar su fondo, y solo el suyo.
- `toolbar R3.4`: CUANDO el Jugador haga clic con el botón izquierdo en un Botón visible, EL Sistema DEBERÁ Activarlo.
- `toolbar R3.5`: SI el Jugador hace clic fuera de los Botones, EL Sistema DEBERÁ no Activar ninguno.
- `toolbar R4.1`: CUANDO el Jugador pulse el Atajo de un Botón visible, EL Sistema DEBERÁ Activarlo, también mientras escribe en un campo.
- `toolbar R4.2`: SI el Jugador pulsa el Atajo de un Botón oculto, EL Sistema DEBERÁ no hacer nada.
- `toolbar R5.1`: CUANDO se Active un Botón, EL Sistema DEBERÁ mostrar su Destello durante medio segundo, con el mismo aspecto sea cual sea la forma de Activarlo.
- `toolbar R5.3`: SI se Activa un Botón durante su propio Destello, EL Sistema DEBERÁ empezar a contar otra vez el medio segundo.
- `toolbar R5.4`: SI se Activa otro Botón durante un Destello, EL Sistema DEBERÁ mostrar solo el Destello del último.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `game/src/yunque/presentation/shared/toolbar.py` | Existente | `update`, el destello, el señalado y el puntero |

## Interfaz

```python
class Toolbar:
    def update(self, input_state: InputState) -> None: ...
    # show y draw, sin cambios de firma
```

Reglas:
- **Rectángulo de un botón:** `x <= px < x + ancho` y `0 <= py < style.height`, con el ancho entero del botón (márgenes incluidos). El hueco entre botones y lo de fuera de la barra no son de ningún botón.
- **Señalado:** el botón cuyo rectángulo contiene `input_state.pointer` del último `update`. Con `pointer=None`, ninguno.
- **Clic:** con `input_state.click` y el puntero sobre un botón visible, lo activa.
- **Tecla:** cada tecla de `function_keys` activa el botón visible que la tenga, aunque las teclas no se enseñen. La de un botón oculto no hace nada.
- **Varios en el mismo fotograma:** gana la tecla sobre el clic. Con dos teclas a la vez, hay un solo destello (cuál de los dos no está fijado).
- **Destello:** dura 15 fotogramas. El `update` que activa deja el destello puesto; tras 14 `update` más sigue, y en el 15.º desaparece. Activar otra vez empieza la cuenta de nuevo; activar otro botón sustituye al anterior.
- `show` quita el destello. No quita el puntero.
- **Dibujo:** la franja; por botón, primero su fondo, si toca (`rect` de su rectángulo con `flash_color` si destella; si no, con `hover_color` si está señalado), y después el icono y los textos como ahora; y, lo último, el puntero: `sprite(px, py, pointer_icon, 0, False)`, si hay puntero.

## Tests

En `game/tests/unit/test_toolbar.py`. Solo se añaden tests; los existentes no se tocan.

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R3.1, R3.2 | Unitario | Puntero el último, en su posición; sin puntero, no se dibuja | Antes del primer `update`; barra vacía; puntero fuera de la barra |
| R3.3 | Unitario | Fondo del señalado, solo el suyo, antes del icono | Las cuatro esquinas, un píxel fuera, el hueco entre dos, botón oculto |
| R3.4, R3.5 | Unitario | Clic activa; fuera, nada | Bordes, hueco, sin puntero, sin clic |
| R4.1, R4.2, R2.3 | Unitario | Tecla activa solo su botón, también con texto escrito y sin teclas a la vista; la de un oculto, nada | Dos teclas a la vez; antes de `show` |
| R5.1 | Unitario | 15 fotogramas exactos, mismo color con clic y tecla; el destello gana al señalado | Fotogramas 15 y 16 |
| R5.3, R5.4 | Unitario | Reiniciar la cuenta; otro botón sustituye | A mitad y en el último fotograma |

## Fuera de alcance

- Marca, `mark_next`, `activate_marked` y el borde (tarea 4).
- Las escenas (tareas 6 y 7).

## Seguridad

La única entrada son el ratón y las teclas ya leídos. `update` no usa `input_state.text`. Con el puntero fuera de la ventana (`None`) no hay señalado ni clic (`design.md`, A10).

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | No | No crea módulos ni cruza capas |
| `evaluador-seguridad` | No | No toca datos, ficheros, red ni usuarios |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firma de `update` | — |
| 0 | Rojo | tester | 60 casos fallan con `NotImplementedError`; en las líneas existentes solo cambia un import | — |
| 0 | Verde y refactor | generador | 1288 en verde; `toolbar.py` al 100 % | — |
| 0 | Verificación | tester | 5 casos más; 1293 en verde; quality gate en verde | Ninguno |
| 0 | Evaluación | evaluador | 18 de 19 mutaciones detectadas | Ninguno |

**Veredictos del verificador:** no se lanzó; no hubo hallazgos.

**Pendiente para el autor:** nada. Nota: ningún test fija que un `show` rechazado conserve el destello; el código lo conserva.

**Commit de la tarea:** el de la tarea 03 en `spec/004-toolbar`.
