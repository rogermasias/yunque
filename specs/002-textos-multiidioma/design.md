# Diseño — Textos multiidioma

Requisitos: [requirements.md](requirements.md) · **Estado:** Aprobado · **Aprobado por:** `rogermasias` (2026-12-30)

## Resumen técnico

Las pantallas dejan de usar textos fijos y los piden a un `Translator`, que los busca por identificador en el idioma activo. Además, la pantalla pinta con una fuente que viaja con el juego y es ella quien mide el ancho de cada texto para centrarlo.

No cambia nada en `core/` ni se añaden dependencias.

## Diseño por capas

| Capa | Fichero (en `game/src/yunque/`) | Contenido |
|---|---|---|
| application | `languages.py` (nuevo) | `Language` y `Languages` |
| application | `translator.py` (nuevo) | `TextId`, `Translation` y `Translator` |
| infrastructure | `builtin_translations.py` (nuevo) | Los idiomas y las traducciones del juego, en memoria |
| presentation | `shared/screen.py` | `Screen` gana `text_width`; `PyxelScreen` acepta una fuente |
| presentation | `shared/text_layout.py` | Centra con el ancho que da la pantalla. Desaparece `CHAR_WIDTH` |
| presentation | `scenes/` | Las tres escenas reciben el `Translator` |
| presentation | `app.py` | Recibe la escena de error ya creada |
| presentation | `texts.py` | Solo queda `GAME_NAME` |
| presentation | `layout.py` | `CENTER_Y` pasa a 90, porque la letra es más alta |
| — | `main.py` | `LANGUAGE = "es-ES"`, la ruta de la fuente y las conexiones |
| recursos | `assets/fonts/` (nuevo) | `PixelMplus10-Regular.ttf` y `LICENSE.txt` |

### Idiomas (`languages.py`)

```python
@dataclass(frozen=True)
class Language:
    code: str   # "es-ES": fullmatch de [a-z]{2}-[A-Z]{2}
    name: str   # "Español"; no vacío ni solo espacios

class Languages:
    def __init__(self, languages: Sequence[Language], default: Language) -> None: ...
    all: tuple[Language, ...]
    default: Language
    def find(self, code: str) -> Language | None: ...
```

Los datos no válidos lanzan `ValueError`: código mal formado, nombre vacío, códigos repetidos o un idioma por defecto que no está en la lista.

### Traducciones (`translator.py`)

```python
class TextId(StrEnum):
    LOADING_CREATURES = "loading_creatures"
    PRESS_TO_CONTINUE = "press_to_continue"
    COMING_SOON = "coming_soon"
    UNEXPECTED_ERROR = "unexpected_error"

@dataclass(frozen=True)
class Translation:
    language: Language
    text_id: TextId
    text: str

class Translator:
    def __init__(self, languages: Languages, translations: Iterable[Translation],
                 active_code: str) -> None: ...
    def text(self, text_id: TextId) -> str: ...
```

- El constructor lanza `ValueError` si una traducción es de un idioma que no está en la lista.
- `text` prueba el idioma activo, después el de por defecto y, si no está, devuelve el identificador. Nunca lanza una excepción.
- Cada caso de alternativa se registra una sola vez.
- Un identificador mal escrito en el código lo detecta mypy.

### Fuente y medida del texto (`screen.py`)

- `PyxelScreen(font_path: Path | None = None)`. Sin ruta, usa la fuente de Pyxel. Con ruta, carga `pyxel.Font(ruta, 10)`; si falla, usa la de Pyxel y lo anota en el log. Cargar la fuente no necesita `pyxel.init`.
- `text_width(text)` devuelve el ancho con la fuente en uso. Así el centrado sirve para las dos fuentes, sin suponer que cada letra mide 4 o 5 píxeles.
- `centered_x(text_width, area_width)` recibe ya el ancho.

## Flujo

```mermaid
sequenceDiagram
    participant M as main
    participant T as Translator
    participant S as Escena
    participant P as PyxelScreen
    M->>P: crea con la ruta de la fuente
    M->>T: crea con idiomas, traducciones y "es-ES"
    M->>S: crea las escenas con el Translator
    loop cada fotograma
        S->>T: text(TextId)
        T-->>S: texto del idioma activo
        S->>P: text_width(texto)
        S->>P: text(x, y, texto)
    end
```

`main.py` crea el `Translator` y la escena de error antes de preparar la primera escena, para poder mostrar el error si esa preparación falla.

## Seguridad (SSDLC)

| Activo | Amenaza (OWASP Top 10 2025) | Control | Criterio |
|---|---|---|---|
| El equipo del jugador | A01: abrir un fichero distinto del previsto | Ruta fija dentro del paquete, sin datos del jugador | R6.1 |
| Los datos del equipo en el log | A09: registrar rutas con el nombre del usuario | El log lleva solo el nombre del fichero, sin la traza ni el mensaje de Pyxel | R6.2 |
| El juego | A10: una fuente ausente o dañada lo detiene | Se captura el error y se usa la fuente de Pyxel | R5.2 |
| El repositorio | A03: un recurso de terceros alterado o sin licencia | El fichero se copia del Pyxel que ya instala `uv.lock`, va versionado con su licencia y se anota su huella | — |

Huella SHA-256 de `PixelMplus10-Regular.ttf` (1,1 MB): `01b5e4aea5a3bbe80463c178e7868d5a34cd75e8ed7bc4d97097ebb1a71af7c7`.

**Licencia:** M+ FONT LICENSE ([origen](https://github.com/itouhiro/PixelMplus)). Permite usar, copiar, modificar y distribuir, también con fines comerciales; es compatible con la AGPL (decisión 0029). Coste: 0 €.

**Riesgos aceptados:** ninguno.

## Plan de tests (TDD, decisión 0020)

| Criterio | Qué se comprueba | Tipo |
|---|---|---|
| R1.1, R1.2 | Cada escena pide sus textos al `Translator` y los pinta en `es-ES` y en `en-US` | unitario |
| R1.3 | `main.py` arranca en `es-ES` | integración |
| R1.4 | El nombre del juego es el mismo en los dos idiomas | unitario |
| R2.1 | Cada idioma tiene una sola traducción, no vacía, de cada `TextId` | unitario |
| R2.2 | Cada letra de cada traducción pinta algún píxel con la fuente del juego (el espacio, no) | integración |
| R2.3 | Cada traducción mide 256 píxeles o menos con la fuente del juego | integración |
| R3.1 a R3.3 | Falta en el idioma activo, falta en los dos e idioma activo desconocido | unitario |
| R3.4 | Un solo aviso por caso, con el código y el identificador | unitario |
| R4.1 | La lista de idiomas y el idioma por defecto | unitario |
| R4.2 a R4.6 | Códigos y nombres no válidos, repetidos, idioma por defecto y traducción de un idioma ajeno | unitario |
| R5.1 | Las vocales con tilde, `ü`, `ñ`, sus mayúsculas, `¿` y `¡` pintan píxeles | integración |
| R5.2 | Fuente ausente y fuente dañada: se pinta con la de Pyxel y se registra | integración |
| R5.3 | El texto queda centrado con las dos fuentes | integración |
| R6.1 | La ruta que usa `main.py` está dentro del paquete `yunque` | integración |
| R6.2 | El aviso lleva el nombre del fichero y no su ruta | seguridad |

Los tests de la spec 001 que usan `texts.*`, `CHAR_WIDTH`, "Muy pronto" o los constructores de antes se adaptan, porque cambia la spec. No se les quita ninguna comprobación.

## Decisiones de diseño

- **La pantalla mide el texto.** En lugar de cambiar `CHAR_WIDTH` de 4 a 5, `Screen` da el ancho real, así que el centrado no depende de la fuente.
- **La fuente va dentro del paquete** (`yunque/assets/`), para que viaje con el juego al empaquetarlo. La carpeta vacía `game/assets/` no se usa.
- **Sin puerto para las traducciones.** Son listas en memoria; cuando haya SQLite, otro adaptador dará las mismas listas.
- **`PyxelScreen` recibe la ruta**, porque está en `shared/` y no debe saber qué fuente usa este juego (decisión 0032).
- **Los datos no válidos fallan al arrancar.** Están en el código y los tests los comprueban; no se añade una alternativa para ellos.
