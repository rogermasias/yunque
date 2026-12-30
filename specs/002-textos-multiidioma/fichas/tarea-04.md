# Ficha — textos-multiidioma, tarea 04

**Spec:** `specs/002-textos-multiidioma/` · **Tarea:** 4 de `tasks.md` · **Fecha:** 2026-12-30 · **Usuario:** `rogermasias`

## Objetivo

Pintar los textos con PixelMplus10, con la fuente de Pyxel de reserva, y centrarlos según el ancho real.

## Criterios

Texto literal de `requirements.md`:

- `textos-multiidioma R2.2`: EL Catálogo_De_Textos DEBERÁ contener solo caracteres que la Fuente_Del_Juego dibuja.
- `textos-multiidioma R2.3`: EL Catálogo_De_Textos DEBERÁ contener solo textos que caben en el ancho de la pantalla con la Fuente_Del_Juego.
- `textos-multiidioma R5.1`: EL Sistema DEBERÁ pintar los textos con la Fuente_Del_Juego, que dibuja las vocales con tilde, la `ü`, la `ñ`, sus mayúsculas, `¿` y `¡`.
- `textos-multiidioma R5.2`: SI la Fuente_Del_Juego no se puede cargar, EL Sistema DEBERÁ seguir funcionando con la Fuente_De_Reserva y registrarlo en el log.
- `textos-multiidioma R5.3`: CUANDO el Sistema pinte un texto centrado, EL Sistema DEBERÁ centrarlo según el ancho de la fuente que esté usando.
- `textos-multiidioma R6.1`: EL Sistema DEBERÁ cargar la Fuente_Del_Juego solo desde una ruta fija dentro del propio juego, sin usar datos que vengan del Jugador.
- `textos-multiidioma R6.2`: CUANDO el Sistema registre que la fuente no se ha podido cargar, EL Sistema DEBERÁ indicar el nombre del fichero, sin su ruta en el equipo.

## Capas y ficheros

| Capa | Fichero (en `game/`) | Nuevo o existente | Qué cambia |
|---|---|---|---|
| recurso | `src/yunque/assets/fonts/PixelMplus10-Regular.ttf` | Nuevo | Copia de `.venv/Lib/site-packages/pyxel/examples/assets/`. SHA-256 `01b5e4aea5a3bbe80463c178e7868d5a34cd75e8ed7bc4d97097ebb1a71af7c7` |
| recurso | `src/yunque/assets/fonts/LICENSE.txt` | Nuevo | La licencia, abajo |
| configuración | `.gitattributes` (raíz) | Existente | `*.ttf binary` |
| `presentation` | `src/yunque/presentation/shared/screen.py` | Existente | `Screen.text_width`; `PyxelScreen` con fuente y reserva |
| `presentation` | `src/yunque/presentation/shared/text_layout.py` | Existente | `centered_x` recibe el ancho; desaparece `CHAR_WIDTH` |
| `presentation` | `src/yunque/presentation/layout.py` | Existente | `CENTER_Y` pasa de 93 a 90, y su comentario |
| — | `src/yunque/main.py` | Existente | `FONT_PATH` y `PyxelScreen(FONT_PATH)` |
| tests | `tests/` (incluido `support/recording_screen.py`) | Nuevos y existentes | Los escribe y adapta el tester |

## Interfaz

```python
# presentation/shared/screen.py
class Screen(Protocol):
    def text_width(self, text: str) -> int:
        """Width in pixels of text with the font in use."""

class PyxelScreen:
    def __init__(self, font_path: Path | None = None) -> None: ...

# presentation/shared/text_layout.py
def centered_x(text_width: int, area_width: int) -> int: ...
def draw_centered_text(screen, text, y, area_width, color) -> None: ...  # usa screen.text_width

# main.py
FONT_PATH: Final[Path]  # importlib.resources: yunque / assets/fonts/PixelMplus10-Regular.ttf
```

- Sin ruta, `PyxelScreen` usa la fuente de Pyxel: `text_width` cuenta solo los caracteres que la hacen avanzar, de U+0020 a U+007F, por `pyxel.FONT_WIDTH` (corregido tras F1: los demás los salta sin ocupar sitio). Mide una sola línea.
- Con ruta, carga `pyxel.Font(str(ruta), 10)` en el constructor, sin necesitar `pyxel.init`; `text` pinta con ella y `text_width` es `font.text_width(text)`.
- Si la carga falla (Pyxel lanza `Exception`, tanto si falta como si está dañada), usa la de Pyxel y registra un `WARNING` con **solo el nombre del fichero**: sin ruta, sin la traza y sin el mensaje de Pyxel, que la contiene.
- `centered_x` sigue redondeando hacia abajo y puede ser negativo.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R2.2 | Integración (`headless_pyxel`) | Cada letra de cada traducción de `TRANSLATIONS` pinta algún píxel con `PyxelScreen(FONT_PATH)` | El espacio, no |
| R2.3 | Integración | Cada traducción mide como mucho `SCREEN_WIDTH` con la fuente del juego | — |
| R5.1 | Integración | `áéíóúüñÁÉÍÓÚÜÑ¿¡` pintan píxeles; el fichero y la licencia están y el hash coincide | `main` construye `PyxelScreen` con `FONT_PATH` |
| R5.2 | Integración | Fuente ausente y fuente dañada (bytes basura en `tmp_path`): se pinta y mide como sin fuente, y hay un aviso | — |
| R5.3 | Unitario e integración | El centrado usa el ancho que da la pantalla, con las dos fuentes | Ancho impar; texto más ancho que la zona |
| R6.1 | Integración | `FONT_PATH` está dentro del paquete `yunque` | — |
| R6.2 | Seguridad | El aviso lleva el nombre y no la ruta ni la carpeta, sin `exc_info` | Los dos fallos |

Los tests que hoy usan `CHAR_WIDTH` o `centered_x(texto, …)` se adaptan sin quitar comprobaciones, y `RecordingScreen` gana `text_width`.

## Licencia (contenido de `LICENSE.txt`)

```
PixelMplus10-Regular.ttf
https://github.com/itouhiro/PixelMplus

Copyright (C) 2013 itouhiro
Copyright (C) 2002-2013 M+ FONTS PROJECT

M+ FONT LICENSE

These fonts are free software.
Unlimited permission is granted to use, copy, and distribute them, with
or without modification, either commercially or noncommercially.
THESE FONTS ARE PROVIDED "AS IS" WITHOUT WARRANTY.
```

## Fuera de alcance

- Las traducciones en las pantallas (tarea 5): "Muy pronto" sigue hasta entonces.
- Citar la fuente en el `README.md` (tarea 7).

## Seguridad

Un fichero de terceros que lee Pyxel, versionado y con ruta fija (controles de `design.md`: A01, A09, A10 y A03). Sin datos del jugador y sin dependencias nuevas.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Cambia el protocolo `Screen`, un componente `shared/` y el composition root |
| `evaluador-seguridad` | Sí | Fichero de terceros, rutas y log |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | `text_width`, `font_path` y `FONT_PATH` sin lógica | — |
| 0 | Rojo | tester | 66 fallos y 4 errores por lo que faltaba; tests de la 001 adaptados a `centered_x(ancho, …)` | — |
| 0 | Verde y refactor | generador | 656 tests en verde, cobertura del 100 % | — |
| 0 | Verificación | tester | 2 casos más; uno falla | F1, F2 |
| 0 | Evaluación | evaluador | Un hallazgo | E1 (= F1) |
| 0 | Evaluación | evaluador-arquitectura | 6 contratos en verde | Ninguno |
| 0 | Evaluación | evaluador-seguridad | bandit sin avisos; 470 fuentes alteradas sin ninguna excepción sin capturar | Ninguno |
| 0 | Verificación de hallazgos | verificador | F1 confirmado | — |
| 1 | Corrección | generador | `text_width` en reserva cuenta solo U+0020 a U+007F | — |
| 1 | Verificación y evaluación | tester y los tres evaluadores | 669 tests en verde, cobertura del 100 % | Ninguno |

**Veredictos del verificador:**

| Id | Veredicto | Evidencia | Qué se hizo |
|---|---|---|---|
| F1 (= E1) | Confirmado | Con la fuente de Pyxel, "España" avanza 20 px y la fórmula daba 24 | Test de regresión y corrección. La fórmula errónea estaba en esta ficha |

Vueltas de corrección: 1.

**Pendiente para el autor:**
- F2 (menor, fuera de la spec): un fichero de fuente truncado puede cargarse sin error y no pintar nada. La fuente va versionada y un test comprueba su huella.
- El punto de duda 3 de `requirements.md` dice que la fuente de Pyxel deja esas letras "en blanco"; en realidad las salta sin ocupar sitio.
- El mapa de carpetas de `CLAUDE.md` ya recoge `src/yunque/assets/`; la carpeta vacía `game/assets/` no se usa.

**Commit de la tarea:** el de `feat:` de la tarea 4 en `spec/002-textos-multiidioma`.
