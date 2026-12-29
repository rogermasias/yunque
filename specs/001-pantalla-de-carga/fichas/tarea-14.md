# Ficha — pantalla-de-carga, tarea 14

**Spec:** `specs/001-pantalla-de-carga/` · **Tarea:** 14 de `tasks.md` · **Fecha:** 2026-12-29 · **Usuario:** `rogermasias`

## Objetivo

Crear el Dibujo de una criatura en el dominio: `PixelSprite`, un value object que no se puede construir si no cumple las reglas, y su error, `InvalidPixelSpriteError`. Solo añade; no cambia nada de lo que existe.

## Criterios

- `pantalla-de-carga R6.1`: EL Sistema DEBERÁ validar cada Criatura y su Dibujo al crearlos, antes de usarlos. (Aquí, el Dibujo.)
- `pantalla-de-carga R6.3`: SI un Dibujo tiene un tamaño no admitido, filas que no cuadran con ese tamaño, caracteres no admitidos, un número de fotogramas no admitido o un fotograma sin ningún píxel pintado, EL Sistema DEBERÁ rechazarlo.
- `pantalla-de-carga R6.5`: CUANDO el Sistema rechace una Criatura, un Dibujo o un catálogo, EL Sistema DEBERÁ indicar el campo que falla, sin su valor. (Aquí, el Dibujo.)

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `domain` | `core/src/yunque_core/pixel_sprite.py` | Nuevo | `PixelSprite` e `InvalidPixelSpriteError` |
| tests | `core/tests/test_pixel_sprite.py` | Nuevo | Tests unitarios |

## Interfaz

```python
TRANSPARENT_PIXEL: Final = "."
PIXEL_COLORS: Final = "0123456789abcdef"


class InvalidPixelSpriteError(ValueError):
    """A drawing does not meet the domain rules."""


@dataclass(frozen=True)
class PixelSprite:
    width: int
    height: int
    frames: tuple[tuple[str, ...], ...]
```

Reglas, comprobadas en `__post_init__`; cualquier incumplimiento lanza `InvalidPixelSpriteError`:

- `width` y `height`: enteros (un `bool` o un `float` no valen), de 16 a 64 y múltiplos de 8. No tienen que ser iguales.
- `frames`: una tupla de 1 o 2 fotogramas. Cada fotograma, una tupla de exactamente `height` filas. Cada fila, un `str` de exactamente `width` caracteres de `TRANSPARENT_PIXEL` o `PIXEL_COLORS` (las mayúsculas no valen).
- Cada fotograma tiene al menos un píxel distinto de `.`.
- Las listas no valen, aunque tengan el contenido correcto: el objeto tiene que ser inmutable y poder ser clave de un diccionario (lo usará `PyxelScreen` en la tarea 15).
- Un tipo equivocado también es `InvalidPixelSpriteError`, nunca `TypeError` ni `AttributeError`.

El mensaje indica el campo (`width`, `height`, `frames`, `frames[1]` o `frames[1][3]`, con índices desde 0) y la regla, y **nunca el valor recibido**.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R6.1 | Unitario | Un Dibujo válido se construye, es inmutable, comparable y hashable | 1 y 2 fotogramas; 16×16, 64×64 y 16×64; los 16 colores y el `.`; un solo píxel pintado |
| R6.3 | Seguridad | Tamaños | 8, 15, 17, 72, 0, negativo, `True`, `16.0`, `"16"` |
| R6.3 | Seguridad | Fotogramas | Ninguno, 3; fotograma que no es tupla, `frames` que es lista |
| R6.3 | Seguridad | Filas | Una de más y de menos; fila corta y larga; fila que no es `str` |
| R6.3 | Seguridad | Caracteres | `g`, `A`, espacio, salto de línea, carácter nulo, dígito que no es ASCII |
| R6.3 | Seguridad | Fotograma vacío | Todo `.`, también solo el segundo |
| R6.5 | Seguridad | El mensaje nombra el campo y no incluye el valor | Con un texto marcador y con la ruta `frames[1][3]` |

Cada test cita su criterio en el docstring. Cobertura del 100 % de `pixel_sprite.py`.

## Fuera de alcance

- Pintar el Dibujo (tarea 15), el catálogo y el yunque (tarea 16).
- Estadísticas o comportamiento de juego (decisión 0008).

## Seguridad

Hoy los datos vienen del código, pero la regla es la misma para los que lleguen de SQLite, la API o la IA (decisión 0035). A06 y A09 en `design.md`. Python puro, sin E/S ni dependencias.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | No | Un value object más en el dominio, como `Creature` |
| `evaluador-seguridad` | Sí | Valida datos que en el futuro vendrán de fuera |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firmas sin lógica | — |
| 0 | Rojo | tester | 86 de 88 tests fallan por `NotImplementedError`; los otros 2 comprueban constantes de la interfaz | — |
| 0 | Verde y refactor | generador | Tests en verde y quality gate en verde | — |
| 0 | Verificación | tester | 7 casos más (subclases que mienten, filas traspuestas, revalidación); 834 tests en verde, cobertura del 100 % | Ninguno |
| 0 | Evaluación | evaluador | Criterios cumplidos | Ninguno |
| 0 | Evaluación | evaluador-seguridad | A06 y A09 implementados | Ninguno |

**Veredictos del verificador:** no actuó, porque no hubo hallazgos. Vueltas de corrección: 0.

**Pendiente para el autor:** nada. Una nota del evaluador para más adelante: el error de una fila dice el campo, pero no cuál de las reglas falla (tipo, longitud o carácter); si los dibujos llegan de la IA o de la API, convendrá un mensaje por regla.

**Commit de la tarea:** el de `feat:` de la tarea 14 en `spec/001-pantalla-de-carga`.
