# Ficha — textos-multiidioma, tarea 01

**Spec:** `specs/002-textos-multiidioma/` · **Tarea:** 1 de `tasks.md` · **Fecha:** 2026-12-30 · **Usuario:** `rogermasias`

## Objetivo

Crear los idiomas del juego: `Language`, un idioma válido, y `Languages`, la lista con su idioma por defecto.

## Criterios

Texto literal de `requirements.md`:

- `textos-multiidioma R4.1`: EL Sistema DEBERÁ mantener la lista de Idiomas del juego, cada uno con su Código_De_Idioma y su nombre, y con uno de ellos como Idioma_Por_Defecto.
- `textos-multiidioma R4.2`: SI un código no tiene la forma de un Código_De_Idioma, EL Sistema DEBERÁ rechazar el Idioma.
- `textos-multiidioma R4.3`: SI un Idioma no tiene nombre, EL Sistema DEBERÁ rechazarlo.
- `textos-multiidioma R4.4`: SI dos Idiomas tienen el mismo Código_De_Idioma, EL Sistema DEBERÁ rechazar la lista.
- `textos-multiidioma R4.5`: SI el Idioma_Por_Defecto no está en la lista, EL Sistema DEBERÁ rechazarla.

Código_De_Idioma: ISO 639-1 (dos letras minúsculas), un guion y país según la ISO 3166-1 alfa-2 (dos letras mayúsculas). Solo se comprueba la forma: `xx-ZZ` se acepta.

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `application` | `game/src/yunque/application/languages.py` | Nuevo | `Language` y `Languages` |
| tests | `game/tests/unit/test_languages.py` | Nuevo | Tests unitarios |

## Interfaz

```python
@dataclass(frozen=True)
class Language:
    code: str  # "es-ES"
    name: str  # "Español"

class Languages:
    def __init__(self, languages: Sequence[Language], default: Language) -> None: ...
    @property
    def all(self) -> tuple[Language, ...]: ...
    @property
    def default(self) -> Language: ...
    def find(self, code: str) -> Language | None: ...
```

- Los datos no válidos lanzan `ValueError`. El mensaje dice qué campo falla, sin su valor.
- `code` cumple `re.fullmatch(r"[a-z]{2}-[A-Z]{2}", code)`. `name` no está vacío ni es solo espacios. Un `code` o un `name` que no sean `str` también lanzan `ValueError`.
- `all` conserva el orden y es una copia: cambiar después la secuencia de entrada no la altera.
- `default` es el idioma recibido, que tiene que estar en la lista (por igualdad). Una lista vacía se rechaza.
- `find` compara el código exacto, sin cambiar mayúsculas; si no está, devuelve `None`.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R4.1 | Unitario | `all`, `default` y `find` | Un solo idioma; la lista de entrada cambiada después; código desconocido o con otras mayúsculas; `Language` no se puede modificar |
| R4.2 | Unitario | Códigos rechazados, sin el valor en el mensaje; `xx-ZZ` se acepta | `es`, `ES-ES`, `es-es`, `es_ES`, `spa-ES`, `es-ESP`, vacío, con espacios, `es-ES\n`, letras no ASCII, un número |
| R4.3 | Unitario | Nombre rechazado | Vacío, solo espacios, no `str` |
| R4.4 | Unitario | Códigos repetidos | Mismo código con distinto nombre |
| R4.5 | Unitario | Idioma por defecto ajeno | Lista vacía; mismo código con otro nombre |

## Fuera de alcance

- Las traducciones (tarea 2) y los datos del juego (tarea 3).
- Comprobar que el código exista en la norma ISO.

## Seguridad

Sin entradas externas: los idiomas están en el código.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | No | Dos value objects sin puertos ni cruce de capas; lo vigila `lint-imports` |
| `evaluador-seguridad` | No | Sin entradas externas, ficheros, red ni dependencias |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Firmas sin lógica | — |
| 0 | Rojo | tester | 51 tests fallan por `NotImplementedError` | — |
| 0 | Verde y refactor | generador | 567 tests en verde, cobertura del 100 % | — |
| 0 | Verificación | tester | 6 casos más; 573 en verde | Dos menores (F1 y F2) |
| 0 | Evaluación | evaluador | Criterios cumplidos | Ninguno |

**Veredictos del verificador:** no actuó, porque no hubo hallazgos bloqueantes ni importantes. Vueltas de corrección: 0.

**Pendiente para el autor** (menores, fuera de la spec):
- F1: un nombre formado solo por caracteres invisibles, como U+200B, se acepta. Los nombres están en el código.
- F2: una lista con algo que no es un `Language` lanza `AttributeError`, no `ValueError`. Lo impide `mypy`.

**Commit de la tarea:** el de `feat:` de la tarea 1 en `spec/002-textos-multiidioma`.
