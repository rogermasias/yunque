# Ficha — inicio-de-sesion, tarea 12

**Spec:** `specs/003-inicio-de-sesion/` · **Tarea:** 12 de `tasks.md` · **Fecha:** 2027-01-01 · **Usuario:** `rogermasias` · **Aprobada por:** `rogermasias`

## Objetivo

Que escribir en el inicio de sesión no deje capturas de Pyxel en el escritorio, conservando las capturas en el resto del juego ([decisión 0039](../../../docs/decisiones/0039-capturas-de-pyxel-en-el-inicio-de-sesion.md)).

## Criterios

Texto literal de `requirements.md`:

- `inicio-de-sesion R5.6`: MIENTRAS se muestre la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ anular los Atajos_De_Captura, salvo si AltGr o Alt y el número llegan en el mismo fotograma.
- `inicio-de-sesion R5.7`: CUANDO el Jugador salga de la Pantalla_De_Inicio_De_Sesión, EL Sistema DEBERÁ no conservar imágenes de ella en la grabación de pantalla.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| presentation | `presentation/shared/capture.py` | Nuevo | `block_capture()` |
| presentation | `presentation/shared/scene.py` | Existente | Puerto `PrivateScene` |
| presentation | `presentation/app.py` | Existente | Anula las capturas antes de actualizar una escena privada |
| presentation | `presentation/scenes/log_in_scene.py` | Existente | Se declara privada |
| tests | `game/tests/` (unitarios de `App` e integración) | — | Ver "Tests" |

## Interfaz

```python
# shared/scene.py
@runtime_checkable
class PrivateScene(Protocol):
    """A scene that shows data that must not end up in a screen capture."""
    private: bool

# shared/capture.py
def block_capture() -> None: ...   # pyxel.set_btn(pyxel.KEY_ALT, False); pyxel.reset_screencast()

# app.py
class App:
    def __init__(self, first_scene, screen, read_input, error_scene,
                 block_capture: Callable[[], None] = block_capture) -> None: ...

# log_in_scene.py
class LogInScene:
    private: bool = True
```

- `App.update`: si la escena activa es `PrivateScene` con `private` verdadero, llama a `block_capture` **antes** de `scene.update`, también en el fotograma en que se sale de ella. Un fallo de `block_capture` enseña la escena de error, como el de una escena.
- Las demás escenas no la llaman.
- `main.py` no cambia.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R5.6 | Unitario (`App`, con `block_capture` falso) | Se llama una vez por fotograma en una escena privada, antes de su `update` | Nunca en una escena no privada ni con `private` falso; si falla, escena de error |
| R5.6 | Unitario | `LogInScene` es privada; las demás escenas del juego, no | — |
| R5.6 | Integración (Pyxel sin ventana) | `block_capture` deja la tecla Alt suelta (comprobado después de `pyxel.flip`) y descarta la grabación | El texto escrito se sigue leyendo |
| R5.6 | Integración | El juego real anula las capturas mientras está el inicio de sesión, y no antes | — |
| R5.7 | Unitario e integración | También en el fotograma en que se sale; después, ya no | Espacio e Intro fallidos no cambian de escena y se sigue anulando |

Los atajos reales de Pyxel no se pueden probar sin ventana: van a la prueba a mano (tarea 11). **Ningún test puede escribir en el escritorio.**

## Fuera de alcance

- Las capturas del sistema operativo.

## Seguridad

Protege el correo en pantalla (A02 y A04). Riesgo aceptado: Alt y el número en el mismo fotograma.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Un puerto y un módulo nuevos, y cambia `App` |
| `evaluador-seguridad` | Sí | Datos de cuenta en pantalla |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | `generador` | `block_capture`, `PrivateScene` y el parámetro de `App`, sin comportamiento | — |
| 0 | Rojo | `tester` | 14 tests fallan porque no se anula nada | — |
| 0 | Verde | `generador` | 1158 tests en verde y uno en rojo, mal medido en el propio test | — |
| 0 | Verificación | `tester` | Corregida solo la medición de ese test, sin cambiar lo esperado; con tres mutantes sigue fallando sin la anulación. 2 tests más; 1161 en verde, cobertura del 99,92 % y quality gate en verde | F1 (menor) |
| 0 | Panel | `evaluador`, `evaluador-arquitectura`, `evaluador-seguridad` | Sin hallazgos importantes. Con el juego real, `#` y `\|` ya no guardan nada y el Alt+3 de después de entrar no enseña el inicio de sesión | F1 |

**Veredictos del verificador:**

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|

**Pendiente para el autor:**

- F1 (menor): en el primer fotograma del inicio de sesión todavía no se ha anulado. Con Alt pulsado desde la carga, se guardaría una imagen del formulario vacío, sin datos. Se puede precisar en R5.6 o corregir.
- Si una escena privada se abre algún día con datos ya a la vista, F1 pasa a ser importante.
- Probar a mano con un teclado real (tarea 11): las pruebas usan pulsaciones simuladas.

**Commit de la tarea:** `fix: sin capturas de Pyxel en el inicio de sesión`
