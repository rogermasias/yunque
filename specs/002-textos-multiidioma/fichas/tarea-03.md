# Ficha — textos-multiidioma, tarea 03

**Spec:** `specs/002-textos-multiidioma/` · **Tarea:** 3 de `tasks.md` · **Fecha:** 2026-12-30 · **Usuario:** `rogermasias`

## Objetivo

Definir en memoria los idiomas del juego y sus traducciones.

## Criterios

Texto literal de `requirements.md`:

- `textos-multiidioma R2.1`: EL Catálogo_De_Textos DEBERÁ tener, en cada Idioma, exactamente una Traducción no vacía de cada Identificador_De_Texto.
- `textos-multiidioma R4.1`: EL Sistema DEBERÁ mantener la lista de Idiomas del juego, cada uno con su Código_De_Idioma y su nombre, y con uno de ellos como Idioma_Por_Defecto.

Idiomas: `es-ES` "Español" (por defecto) y `en-US` "English", en ese orden.

| Identificador | `es-ES` | `en-US` |
|---|---|---|
| `loading_creatures` | Cargando criaturas | Loading creatures |
| `press_to_continue` | Pulsa Intro para continuar | Press Enter to continue |
| `coming_soon` | Próximamente | Coming soon |
| `unexpected_error` | Ha ocurrido un error. Pulsa Esc para salir. | Something went wrong. Press Esc to quit. |

## Capas y ficheros

| Capa | Fichero | Nuevo o existente | Qué cambia |
|---|---|---|---|
| `infrastructure` | `game/src/yunque/infrastructure/builtin_translations.py` | Nuevo | Los datos |
| tests | `game/tests/integration/test_builtin_translations.py` | Nuevo | Tests de los datos, junto a `test_builtin_creatures.py` |

## Interfaz

```python
SPANISH: Final = Language("es-ES", "Español")
ENGLISH: Final = Language("en-US", "English")
LANGUAGES: Final = Languages((SPANISH, ENGLISH), default=SPANISH)
TRANSLATIONS: Final[tuple[Translation, ...]]
```

En el paso de interfaz, `TRANSLATIONS` queda vacía, para que el rojo falle por los datos que faltan.

## Tests

| Criterio | Tipo | Qué comprueba | Casos límite y de error |
|---|---|---|---|
| R4.1 | Integración | Los idiomas, su orden, sus nombres y el de por defecto | — |
| R2.1 | Integración | Una traducción no vacía de cada `TextId` en cada idioma de `LANGUAGES.all` | Sin repetidas; sin texto de solo espacios; ninguna de un idioma ajeno |
| R2.1 | Integración | Los textos son los de la tabla, y un `Translator` con estos datos no registra avisos | En los dos idiomas |

## Fuera de alcance

- Que la fuente dibuje las letras y el ancho (R2.2 y R2.3, tarea 4).
- Las pantallas (tarea 5).

## Seguridad

Sin entradas externas: datos en el código.

## Evaluación (decisión 0031)

| Especialista | ¿Actúa? | Por qué |
|---|---|---|
| `evaluador-arquitectura` | No | Solo datos, con el mismo patrón que `builtin_creatures.py`; lo vigila `lint-imports` |
| `evaluador-seguridad` | No | Sin entradas externas, ficheros, red ni dependencias |

## Registro del bucle

| Vuelta | Paso | Rol | Resultado | Hallazgos |
|---|---|---|---|---|
| 0 | Interfaz | generador | Idiomas definidos y `TRANSLATIONS` vacía | — |
| 0 | Rojo | tester | 12 tests fallan por las traducciones que faltan; los 4 de R4.1 ya pasan | — |
| 0 | Verde | generador | 628 tests en verde, cobertura del 100 % | — |
| 0 | Verificación | tester | Sin casos nuevos | Ninguno |
| 0 | Evaluación | evaluador | Criterios cumplidos | Ninguno |

**Veredictos del verificador:** no actuó, porque no hubo hallazgos. Vueltas de corrección: 0.

**Pendiente para el autor:** nada. El plan de tests de `design.md` llama "unitario" a lo que aquí es un test de integración; se comprueba lo mismo.

**Commit de la tarea:** el de `feat:` de la tarea 3 en `spec/002-textos-multiidioma`.
