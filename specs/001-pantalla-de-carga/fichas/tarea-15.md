# Ficha — pantalla-de-carga, tarea 15

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 15 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Que la pantalla sepa pintar un fotograma de un `PixelSprite`. Solo añade: el método `sprite` actual se queda hasta la tarea 16.

## Criterios

- `pantalla-de-carga R1.4`: MIENTRAS haya una Criatura_Elegida, EL Sistema DEBERÁ mostrarla en la Zona_De_Paseo. (Aquí, saber pintarla.)
- `pantalla-de-carga R5.2`: CUANDO la Criatura_Elegida llegue a un extremo de la Zona_De_Paseo, EL Sistema DEBERÁ cambiar su sentido y dibujarla mirando hacia donde camina. (Aquí, pintarla volteada.)

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `presentation` | `game/src/yunque/presentation/shared/screen.py` | Existente | Método `pixel_sprite` en `Screen` y `PyxelScreen` |
| tests | `game/tests/support/recording_screen.py` | Existente | El mismo método en `RecordingScreen` (lo escribe el tester) |
| tests | `game/tests/integration/test_pyxel_screen.py` | Existente | Tests nuevos |

## Interfaz

```python
def pixel_sprite(self, x: int, y: int, sprite: PixelSprite, frame: int, flipped: bool) -> None:
```

- Pinta en `(x, y)`, esquina superior izquierda, el fotograma `frame` de `sprite`, a tamaño real.
- `.` no se pinta: se ve lo que hubiera debajo. Los 16 colores se pintan con su índice, también el `0` (negro).
- `flipped=True` lo pinta reflejado en horizontal, en el mismo rectángulo.
- `frame` fuera de `0 <= frame < len(sprite.frames)`: `ValueError`.
- `PyxelScreen`: la primera vez que pinta un fotograma crea una `pyxel.Image` con sus píxeles (`pset`) y la guarda; después la reutiliza. Dos dibujos iguales comparten la imagen.
- El transparente es un color 17: `pyxel.colors.append(...)` una sola vez, aunque haya varios `PyxelScreen`, y solo cuando `pyxel.init` ya se ha llamado (se hace al pintar, no al construir `PyxelScreen`). Los 16 primeros colores no cambian.
- `RecordingScreen` anota `("pixel_sprite", x, y, sprite, frame, flipped)`.

Comprobado con Pyxel 3.0.8: `pyxel.colors.append` funciona, `blt` admite una `pyxel.Image` y el color 16 como transparente, y un ancho negativo voltea.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R1.4 | Integración | Los píxeles de la pantalla (`pyxel.screen.pget`) son los del dibujo | Los 16 colores, el negro sobre un fondo de otro color, `.` deja el fondo; el fotograma 1 de un dibujo de dos; un dibujo no cuadrado |
| R1.4 | Integración | La caché no confunde dibujos ni fotogramas | Pintar A, B y otra vez A |
| R1.4 | Integración | La paleta crece solo una vez y los 16 colores no cambian | Dos `PyxelScreen` |
| R1.4 | Integración | `frame` no válido | `-1` y `len(frames)` |
| R5.2 | Integración | Volteado | Un dibujo asimétrico, con y sin volteo, en el mismo rectángulo |

La ventana de los tests mide 64 × 64 y Pyxel solo se puede iniciar una vez por proceso (fixture `headless_pyxel`).

## Fuera de alcance

- Cambiar `LoadingScene`, el catálogo o quitar `sprite` (tarea 16).
- Escalar o rotar.

## Seguridad

El dibujo ya llega validado por el dominio. La caché solo crece con los dibujos que se pintan. Sin E/S ni dependencias.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Cambia el puerto `Screen` y su adaptador |
| `evaluador-seguridad` | No | No entra ningún dato externo |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Método `pixel_sprite` sin lógica | — |
| 0 | Rojo | tester | 14 casos fallan por `NotImplementedError` | — |
| 0 | Verde y refactor | generador | Tests y quality gate en verde | — |
| 0 | Verificación | tester | 4 casos más de volteo; 852 tests en verde, cobertura del 100 % | Ninguno |
| 0 | Evaluación | evaluador | Criterios cumplidos | Ninguno |
| 0 | Evaluación | evaluador-arquitectura | 7 contratos cumplidos | Ninguno |

**Veredictos del verificador:** no actuó, porque no hubo hallazgos. Vueltas de corrección: 0.

**Pendiente para el autor:** nada. `RecordingScreen.calls` pasa a admitir `Any`, algo menos preciso.

**Commit de la tarea:** el de `feat:` de la tarea 15 en `spec/001-pantalla-de-carga`.
