# Ficha — textos-multiidioma, tarea 02

**Spec:** `specs/002-textos-multiidioma/` · **Tarea:** 2 de `tasks.md` · **Fecha:** 2026-12-30 · **Usuario:** `rogermasias`

## Objetivo

Dar el texto de un identificador en el idioma activo, con alternativas cuando algo falta.

## Criterios

Texto literal de `requirements.md`:

- `textos-multiidioma R1.1`: CUANDO el juego necesite un texto, EL Sistema DEBERÁ obtenerlo con su Identificador_De_Texto y el Idioma_Activo.
- `textos-multiidioma R3.1`: SI falta una Traducción en el Idioma_Activo, EL Sistema DEBERÁ mostrar la del Idioma_Por_Defecto.
- `textos-multiidioma R3.2`: SI falta también en el Idioma_Por_Defecto, EL Sistema DEBERÁ mostrar el Identificador_De_Texto.
- `textos-multiidioma R3.3`: SI el Idioma_Activo no es uno de los Idiomas del juego, EL Sistema DEBERÁ usar el Idioma_Por_Defecto.
- `textos-multiidioma R3.4`: CUANDO el Sistema use una alternativa de los criterios 1 a 3, EL Sistema DEBERÁ registrarlo en el log una sola vez por caso, con el Código_De_Idioma y, si lo que falta es un texto, su Identificador_De_Texto.
- `textos-multiidioma R4.6`: SI una Traducción es de un Idioma que no está en la lista, EL Sistema DEBERÁ rechazar el Catálogo_De_Textos.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `application` | `game/src/yunque/application/translator.py` | Nuevo | `TextId`, `Translation` y `Translator` |
| tests | `game/tests/unit/test_translator.py` | Nuevo | Tests unitarios |

Usa `Language` y `Languages` de `application/languages.py`.

## Interfaz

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

- El constructor lanza `ValueError`, sin valores en el mensaje, si una traducción es de un idioma que no está en `languages.all` (por igualdad, no solo por código). `translations` puede ser un iterable de un solo uso.
- `text` devuelve la traducción del idioma activo; si no está, la del de por defecto; si no está, el identificador (`"coming_soon"`). Nunca lanza.
- Si `active_code` no es de ningún idioma, el activo es el de por defecto y se registra ese código.
- Los avisos son `WARNING` de `logging`. Un aviso por cada par (código, identificador) que falta, una sola vez aunque se pida muchas veces (cada fotograma). Si falta en los dos idiomas, hay un aviso por cada uno. Si el activo es el de por defecto, no se repite.
- El idioma desconocido se avisa una sola vez, solo con su código.
- Cuando no falta nada, no se registra nada.
- Las traducciones repetidas no están especificadas: las impide el test de datos de la tarea 3.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R1.1 | Unitario | Da el texto del idioma activo, para cada `TextId` y cada idioma | Los valores de `TextId` son los de la interfaz |
| R3.1 | Unitario | Falta en el activo: el del idioma por defecto | Falta todo el idioma activo |
| R3.2 | Unitario | Falta en los dos: el identificador | Sin ninguna traducción; activo igual al de por defecto |
| R3.3 | Unitario | Código desconocido: idioma por defecto | Vacío; otras mayúsculas |
| R3.4 | Unitario (`caplog`) | Un aviso por caso, con código e identificador | Pedir muchas veces; dos identificadores distintos; idioma desconocido; sin faltas no hay avisos |
| R4.6 | Unitario | Idioma ajeno | Mismo código con otro nombre; iterable de un solo uso |

## Fuera de alcance

- Las traducciones del juego (tarea 3) y las pantallas (tarea 5).

## Seguridad

Sin entradas externas: idiomas y textos están en el código.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | Sí | Módulo nuevo de `application` que usarán las tres pantallas |
| `evaluador-seguridad` | No | Sin entradas externas, ficheros, red ni dependencias |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firmas sin lógica | — |
| 0 | Rojo | tester | 36 tests fallan por `NotImplementedError`; el de los valores de `TextId` ya pasa | — |
| 0 | Verde y refactor | generador | 610 tests en verde, cobertura del 100 % | — |
| 0 | Verificación | tester | 2 casos más; 612 en verde | Ninguno |
| 0 | Evaluación | evaluador | Criterios cumplidos | Ninguno |
| 0 | Evaluación | evaluador-arquitectura | 6 contratos en verde | Ninguno |

**Veredictos del verificador:** no actuó, porque no hubo hallazgos. Vueltas de corrección: 0.

**Pendiente para el autor:** nada.

**Commit de la tarea:** el de `feat:` de la tarea 2 en `spec/002-textos-multiidioma`.
